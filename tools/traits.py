"""Keep the status trait list, item prerequisites and EE checks in sync."""
import re,struct
from addresses import EE_FILE_BIAS

# Each addiu supplies a string to the constructor before the call to
# 14e090, which compares the three equipped trait names at record +4.
SITES=(0x14582c,0x1458c8,0x1458fc,0x145930,0x145964,0x145998,
       0x145a34,0x145ad0,0x145b80,0x145bb0,0x145c18,0x145c48,
       0x145c78,0x145ca8,0x145d10,0x145d40,0x145d70,0x145da0,
       0x145e08,0x145e38,0x145e68,0x145e98)
BASE=0x380000-EE_FILE_BIAS
START,END=0x1c40,0x1d60
SWAPS=((0x1c70,0x1cb8),(0x1cb0,0x1cd8),(0x1d30,0x1c88))

def references(elf):
    for pc in SITES:
        lo,op=struct.unpack_from('<HH',elf,pc-EE_FILE_BIAS)
        assert op==0x24a5 and START<=lo<END and lo%8==0
        yield pc,lo

def relocate(elf,changes):
    swaps={a:b for x,y in SWAPS for a,b in ((x,y),(y,x))}
    refs=list(references(elf))
    offsets=sorted(lo for _,lo in refs)
    assert len(set(offsets))==len(changes)==22
    sizes={a:b-a for a,b in zip(offsets,offsets[1:]+[END])}
    for pc,src in refs:
        dst=swaps.get(src,src)
        en=changes[BASE+src]
        assert len(en)<sizes[dst],en
        elf[BASE+dst:BASE+dst+sizes[dst]]=en.ljust(sizes[dst],b'\0')
        struct.pack_into('<H',elf,pc-EE_FILE_BIAS,dst)

def table(buf,prefix):
    lines=re.findall(rb'(?m)^\s*'+prefix+rb'(\d+)\s+([^\r\n;]+);',buf)
    assert [int(k) for k,_ in lines]==list(range(336 if prefix==b'n' else 489))
    return [re.findall(rb'"([^"]*)"',line) for _,line in lines]

def verify(before,after,original,translated,items,inventory):
    links={}
    for a,b in zip(table(original,b'n'),table(translated,b'n'),strict=True):
        assert len(a)==len(b)==5 and a[2:]==b[2:]
        assert all(s and s.isascii() for s in b[:2])
        assert links.setdefault(a[0],b[0])==b[0]
    assert len(links)==len(set(links.values()))==334
    keys=set()
    for (pc,src),(end,dst) in zip(references(before),references(after),strict=True):
        assert pc==end
        s=before[BASE+src:BASE+END].split(b'\0',1)[0]
        assert after.startswith(links[s]+b'\0',BASE+dst)
        keys.add(s)
    assert len(keys)==22
    count=0
    texts=0
    for a,b in zip(table(items,b'i'),table(inventory,b'i'),strict=True):
        assert len(a)==len(b)==9 and a[0]==b[0] and a[3:6]==b[3:6]
        for old,new in zip(a[1:3],b[1:3]):
            assert bool(old)==bool(new) and old.count(b'\\n')==new.count(b'\\n')
            star='★'.encode('cp932')
            assert old.count(star)==new.count(star) and new.replace(star,b'').isascii()
            texts+=bool(new)
        for old,new in zip(a[6:],b[6:]):
            if old:
                assert old in keys and links[old]==new
                count+=1
            else:assert not new
    assert (count,texts)==(22,801)
