"""Show additional roster text in a disposable cast picker. Never confirm."""
import argparse
import re
import struct
import zipfile
from build import WORK, SRC, TR, VERSION, load, slot
from debug import STATES, own
from check_inventory import read


def roster(texts):
    """Retain the first occurrence of each numeric character ID."""
    data = slot(11247)
    result = {}
    for m in re.finditer(rb'(?m)^[ \t]*c\d+\s+(-?\d+),?[ \t]+"([^"]+)"\s*,\s*"([^"]*)"',data):
        n = int(m[1])
        if n < 0:continue
        k = f'11247:{m.start(2):06x}'
        b = f'11247:{m.start(3):06x}' if m[3] else None
        if n in result:
            a,c = result[n]
            assert texts[a]==texts[k] and texts.get(c)==texts.get(b)
        else:result[n]=(k,b)
    assert set(result)==set(range(69))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--page',type=int,choices=range(1,5))
    args = parser.parse_args()
    prefix = 'v'+VERSION.replace('.', '')
    state = max(STATES.glob(prefix+'_cast01_*.p2s'))
    dst = SRC/((f'roster{args.page}-' if args.page else 'picker-')+state.name)
    rows = {r['id']:r for r in load(SRC/'rows.json') if r['id'].startswith('11247:')}
    aliases = load(WORK.parent/'docs/display-aliases.json')['entries']
    keys = [k for k in sorted(aliases) if aliases[k]['group']=='cast_01'][1:]
    assert len(keys)==22
    texts = {k:v for root in (TR, TR/'scripts') for f in root.glob('*.en.json')
             for k,v in load(f).items() if k in rows}
    entries = roster(texts)
    targets = list(range(16,22)) if not args.page else list(range(22,69))[(args.page-1)*12:args.page*12]
    with zipfile.ZipFile(state) as z:
        ram = bytearray(z.read('eeMemory.bin'))
        # The first chapter's records precede the two later rosters.
        def find(n):
            k,b = entries[n]
            name = rows[k]['jp'].encode('cp932')
            bio = texts[b].encode('ascii') if b else b''
            hits = [p for p in range(0x18e0000,0x18ea000,16)
                    if struct.unpack_from('<I',ram,p-4)[0]==n
                    and read(ram,p)==name and read(ram,p+16)==bio]
            assert hits,(n,hits)
            return hits[0]
        pairs = [(find(i),find(target)) for i,target in enumerate(targets,1)]
        # The picker caches a separate contiguous list of all 22 name keys.
        base = 0x18ea200
        assert all(read(ram,base+12*i)==rows[k]['jp'].encode('cp932')
                   for i,k in enumerate(keys))
        for i,(p,q) in enumerate(pairs,1):
            target = targets[i-1]
            u,v = base+12*i,q if args.page else base+12*target
            p,q = p+16,q+16
            ram[p:p+12],ram[q:q+12] = ram[q:q+12],ram[p:p+12]
            ram[u:u+12],ram[v:v+12] = ram[v:v+12],ram[u:u+12]
            print(hex(p),hex(q),texts[entries[target][0]])
        if not args.write:return
        assert not own()
        with zipfile.ZipFile(dst,'x') as out:
            for item in z.infolist():
                out.writestr(item,ram if item.filename=='eeMemory.bin' else z.read(item))
    with zipfile.ZipFile(dst) as z:assert z.testzip() is None
    print(dst)


if __name__=='__main__':
    main()
