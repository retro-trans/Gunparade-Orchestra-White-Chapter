"""Resolve labels only on display copies, retaining script and save keys."""
import re,struct
from gpo import *
from addresses import EE_FILE_BIAS as BIAS
from display_names import jump

def slots(elf):
    for base,n in [(0x39b8d0,66),(0x39dad8,12),(0x39de10,26)]:
        for i in range(n):
            a=base+i*68
            s=elf[a-BIAS:a-BIAS+64].rstrip(b'\0')
            assert re.fullmatch(rb'[a-zA-Z0-9_]+',s),(hex(a),s)
            yield a+len(s)+1,a+64

def labels(rows):
    result={}
    for c in load(WORK/'glossary/character-display.json')['characters']:
        for k in ('firstName','familyName','shortName'):
            field=c['fields'][k]
            jp=rows[field['source']]['jp']
            en=field['en']
            if jp:
                previous=result.setdefault(jp,en)
                assert previous==en
    for k,v in load(TR/'graphics/result-stats.en.json').items():
        result[rows[k]['jp']]=v
    return result

def install(elf,rows):
    import keystone as ks
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS64+ks.KS_MODE_LITTLE_ENDIAN)
    def assemble(src):
        return bytes(asm.asm('.set noreorder\n'+'\n'.join(x.split('#')[0] for x in src.splitlines()),0)[0])
    def put(addr,data):
        p=addr-BIAS
        assert any(lo<=addr and addr+len(data)<=hi for lo,hi in spans),hex(addr)
        assert not any(elf[p:p+len(data)]),hex(addr)
        elf[p:p+len(data)]=data
    spans=list(slots(elf))
    entries=[]
    for k,v in labels(rows).items():
        entries.append(k.encode('cp932')+b'\0'+v.encode('ascii')+bytes((0,0,len(v))))
    entries.sort(key=len,reverse=True)
    groups=[]
    for lo,hi in [(14,66),(66,104)]:
        records=[]
        # Reserve two bytes immediately before each span for the previous
        # label's insertion offset and length. Skip all texture metadata.
        for idx,(start,end) in enumerate(spans[lo:hi],lo):
            pos=start+2
            while entries:
                i=next((j for j,r in enumerate(entries) if pos+1+len(r)<=end-(hi-1==idx)),None)
                if i is None:break
                data=entries.pop(i)
                records.append((pos,data))
                pos+=len(data)+1
        groups.append(records)
    assert not entries,len(entries)
    for n,records in enumerate(groups):
        stop=records[-1][0]+1+len(records[-1][1])
        if not any(lo<=stop<hi for lo,hi in spans):stop=next(lo+2 for lo,hi in spans if lo>stop)
        # The last two bytes before the next record are the insert span.
        for i,(addr,data) in enumerate(records):
            end=records[i+1][0] if i+1<len(records) else stop
            if end-addr>=255:
                assert i+1==len(records)
                end=addr+1+len(data)
                stop=end
            put(addr,bytes([end-addr])+data[:-2])
            put(end-2,data[-2:])
        put(stop,bytes([255 if not n else 0]))
    src=Path(__file__).with_suffix('.s').read_text()
    for label,group in zip(('TABLE','SECOND'),groups):
        src=src.replace(label,hex(group[0][0]&65535))
    code=assemble(src)
    head=0x39b8d0+20
    for i,(start,end) in enumerate(spans[:14]):
        a=head+68*i
        assert start<=a and not any(code[i*68+44:(i+1)*68])
        put(a,code[i*68:i*68+44])
    def change(addr,old,new):
        p=addr-BIAS
        assert elf[p:p+len(old)]==old and len(old)==len(new),hex(addr)
        elf[p:p+len(new)]=new
    def word(i):return struct.pack('<I',i)
    change(0x37ae68,bytes.fromhex('3700093c70b02935'),jump(head,False)+word(0))
    make=head+204
    change(0x262d28,jump(0x1085d0),jump(make))
    change(0x212e10,word(0x27bdff70),word(0x27bdff50))
    change(0x213134,word(0x27bd0090),word(0x27bd00b0))
    # Only the renderer sees the copy. The source object's length, pointer
    # and ownership are unchanged even when a translation is longer.
    setup=assemble(f"""
    addiu $4,$sp,144
    jal {hex(make)}
    addiu $5,$21,80
    lbu $23,144($sp)
    andi $3,$23,1
    bnez $3,heap
    addiu $4,$sp,145
    b ready
    srl $23,$23,1
    heap:
    lw $23,148($sp)
    lw $4,152($sp)
    ready:
    sw $4,160($sp)
    beqz $23,empty
    addu $18,$zero,$zero
    j 0x212ec8
    nop
    empty:
    j 0x21310c
    nop
    """)
    loop=assemble("""
    lw $3,160($sp)
    addiu $5,$18,1
    addu $3,$3,$18
    lbu $22,0($3)
    addiu $4,$3,1
    andi $16,$22,255
    j 0x212f14
    nop
    addiu $4,$sp,144
    jal 0x108490
    addiu $5,$zero,-1
    ld $31,128($sp)
    j 0x213114
    .word 0x7bb70070
    """)
    src=(SRC/'SCPS_151.04').read_bytes()
    for a,b,data in [(0x212e60,0x212ec8,setup),(0x212ec8,0x212f14,loop)]:
        change(a,src[a-BIAS:b-BIAS],data.ljust(b-a,b'\0'))
    change(0x21310c,src[0x21310c-BIAS:0x213114-BIAS],jump(0x212ee8,False)+word(0))
    # The normal loop exit originally skipped the first epilogue instruction
    # because its own delay slot already loaded ra. All exits must now run
    # the destructor and restore the caller's full 128-bit s7.
    change(0x212fb8,word(0x10000055),word(0x10000054))
    # Two save list formatters share %-20s. Resolve the source name just
    # before formatting, leaving the memory card record untouched.
    save=assemble("""
    addu $15,$31,$zero
    jal 0x37ae68
    addu $8,$6,$zero
    movn $6,$2,$2
    j 0x134510
    addu $31,$15,$zero
    """)
    assert len(save)<=32
    change(0x212ea8,bytes(len(save)),save)
    for pc in (0x2515f0,0x251c24):
        change(pc,jump(0x134510),jump(0x212ea8))
