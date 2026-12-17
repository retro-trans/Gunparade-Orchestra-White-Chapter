"""Additional exact display matches in verified unused atlas margins."""
import struct
from addresses import EE_FILE_BIAS as BIAS

ATLAS=0x378770
TAIL=ATLAS+17*256+140
START=TAIL+20
LIMIT=0x37ad80-85  # result_labels.HEAD
MISS=0x37ae74
NEXT=0x37ae70
RET=0x37aea4

def branch(pc,target):
    assert (target-pc)%4==0 and abs(target-pc)<0x1fffc
    return ((target-pc-4)//4)&65535

# The main terminator is in 37Bxxx. The second terminator is in 37Axxx.
# v0 was cleared in the delay slot. Never restart a second time.
PROGRAM=struct.pack('<5I',0x312a1000,                 # andi t2,t1,0x1000
                    0x11400000|branch(TAIL+4,RET),  # beqz t2,ret
                    0x3c090037,                     # lui t1,0x37
                    0x10000000|branch(TAIL+12,NEXT),
                    0x35290000|(START&65535))

def aliases(rows,translations,base,deferred):
    extra={}
    for key in sorted(deferred):
        jp,en=rows[key]['jp'],translations[key]
        if jp in base:assert base[jp]==en
        else:assert extra.setdefault(jp,en)==en
    assert len(extra)==49
    return extra

def primary(names,extra):
    # Three names fit in the space recovered by indexing every 32nd item.
    primary=dict(names)
    rest=dict(extra)
    for size in (28,27,27):
        jp=next(j for j,v in sorted(rest.items()) if len(j.encode('cp932'))+len(v)+3==size)
        primary[jp]=rest.pop(jp)
    return primary,rest

def layout(extra):
    records=[]
    for jp,en in extra.items():
        data=jp.encode('cp932')+b'\0'+en.encode('ascii')+b'\0'
        records.append((len(data)+1,data))
    records.sort()
    # Row 17 is wider. Reserve the largest entries and pack the small
    # triples first. Leave the existing result labels in row 37 alone.
    groups=[(50,24,22),(12,26,28),(44,22),(38,28),(17,24,25),
            (20,22,24),(21,21,24),(21,22,23)]
    runs=[]
    for sizes in groups:
        run=[]
        for size in sizes:
            i=next(i for i,(n,_) in enumerate(records) if n==size)
            run.append(records.pop(i))
        runs.append(run)
    runs.extend(records[i:i+2] for i in range(0,len(records),2))
    assert len(runs)==20
    entries=[]
    for y,run in enumerate(runs,17):
        p=START if y==17 else ATLAS+256*y+190
        for n,data in run:
            entries.append((p,data))
            p+=n
        assert p<=ATLAS+256*(y+1)
    assert entries[0][0]==START and p<LIMIT and not p&0x1000
    result={p:b'\0',TAIL:PROGRAM}
    for (addr,data),end in zip(entries,[a for a,_ in entries[1:]]+[p],strict=True):
        assert len(data)<end-addr<=255
        result[addr]=bytes([end-addr])+data
    return result

def check_space(elf,parts):
    # Use both retail glyph maps, including one texel of filtering margin.
    used=set()
    for addr,count,fmt in [(0x37cb30,94,'<HHBBBBH'),(0x37c770,96,'<5H')]:
        for i in range(count):
            x,y,w,h,*_=struct.unpack_from(fmt,elf,addr-BIAS+10*i)
            assert x+w<=512 and y+h<=37
            for row in range(max(0,y-1),y+h+1):
                used.update(range(ATLAS+256*row+max(0,x-1)//2,
                                  ATLAS+256*row+min(512,x+w+2)//2))
    for addr,data in parts.items():
        assert TAIL<=addr and addr+len(data)<=LIMIT
        assert not used.intersection(range(addr,addr+len(data))),hex(addr)
        assert not any(elf[addr-BIAS:addr-BIAS+len(data)])
        used.update(range(addr,addr+len(data)))

def install(elf,extra):
    parts=layout(extra)
    check_space(elf,parts)
    assert struct.unpack_from('<I',elf,MISS-BIAS)[0]==0x11400000|branch(MISS,RET)
    struct.pack_into('<I',elf,MISS-BIAS,0x11400000|branch(MISS,TAIL))
    for addr,data in parts.items():
        elf[addr-BIAS:addr-BIAS+len(data)]=data
    verify(elf,extra)

def verify(elf,extra):
    assert elf[TAIL-BIAS:TAIL-BIAS+len(PROGRAM)]==PROGRAM
    assert struct.unpack_from('<I',elf,MISS-BIAS)[0]==0x11400000|branch(MISS,TAIL)
    p=START-BIAS
    found={}
    while elf[p]:
        end=p+elf[p]
        assert end<LIMIT-BIAS and not elf[end-1]
        jp,en,_=bytes(elf[p+1:end+1]).split(b'\0',2)
        assert jp not in found
        found[jp]=en
        p=end
    assert found=={j.encode('cp932'):v.encode('ascii') for j,v in extra.items()}
