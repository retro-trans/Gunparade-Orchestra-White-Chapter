"""Repack display strings, leaving meal indices and plate keys alone."""
import re
import struct
from addresses import EE_FILE_BIAS

# File offsets in SCPS_151.04. The menu has four price/stat lists and a
# separate set of description references. Water and several effects repeat.
POOLS = (
    (0x284598, 0x284890, ((0x26cb80, 24), (0x26cd00, 32)), 36),
    (0x28c9d0, 0x28ca50, ((0x26d560, 10),), 8),
)

def pooled(p):
    return any(a <= p < b for a,b,_,_ in POOLS)

def pointers(data, tables):
    for offset, count in tables:
        for i in range(count):
            site = offset + i*4
            value, = struct.unpack_from('<I', data, site)
            if value:
                yield site, value - EE_FILE_BIAS

def install(elf, edits):
    for a,b,tables,count in POOLS:
        refs = dict(pointers(elf,tables))
        keys = sorted(p for p in edits if a <= p < b)
        assert len(keys) == count and set(keys) == set(refs.values())
        assert keys == [a+m.start() for m in re.finditer(rb'[^\x00]+',elf[a:b])]
        pool = bytearray()
        moved = {}
        for p in keys:
            old,new = edits[p]
            assert elf.startswith(old+b'\0',p) and new.isascii()
            moved[p] = a + len(pool)
            pool += new+b'\0'
            pool += bytes(-len(pool)%4)
        assert len(pool) <= b-a
        elf[a:b] = pool.ljust(b-a,b'\0')
        for site,p in refs.items():
            struct.pack_into('<I',elf,site,moved[p]+EE_FILE_BIAS)
        print('Shop',hex(a),len(keys),'labels',len(refs),'references',len(pool),'of',b-a)

def verify(old, new, labels):
    # Compare each original slot to its English text, independent of the
    # relocation order. Include null slots and repeated pointers.
    for a,b,tables,_ in POOLS:
        before, after = dict(pointers(old,tables)), dict(pointers(new,tables))
        assert before.keys() == after.keys()
        for site,p in before.items():
            q = after[site]
            expected = labels[f'ee:{p:06x}'].encode('ascii') + b'\0'
            assert a <= q <= b-len(expected) and not q%4
            assert new.startswith(expected,q), (hex(site),hex(q))
    for a,b in ((0x26cbe0,0x26cd00),(0x26cd80,0x26cde0),(0x28c8c8,0x28c8f8)):
        assert old[a:b] == new[a:b]
    print('Verified shop titles, meal slots, effects, prices and parameter keys')

def check_state(path):
    """Read the loaded display tables from a cold boot save state."""
    import zipfile
    from build import SRC, TR, load
    original = (SRC/'SCPS_151.04').read_bytes()
    with zipfile.ZipFile(path) as z:
        assert z.getinfo('eeMemory.bin').file_size == 0x2000000
        ram = z.read('eeMemory.bin')
    elf = ram[EE_FILE_BIAS:EE_FILE_BIAS+len(original)]
    labels = load(TR/'shops.en.json')
    verify(original,elf,labels)
    for key,text in labels.items():
        p = int(key[3:],16)
        if not pooled(p):
            assert elf.startswith(text.encode('ascii')+b'\0',p), key
    print(len(labels),'shop texts verified in EE memory')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('state')
    check_state(parser.parse_args().state)
