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
    for k,v in load(TR/'graphics/battle-records.en.json').items():
        if k!='ee:292a88':assert result.setdefault(rows[k]['jp'],v)==v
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
    # Use space between the texture name terminator and kerning row.
    # One row before the table has no kerning data.
    import kerning
    for a in range(0x39cb2c,0x39dad8,68):
        end=a+64 if a==0x39cb2c else a+(kerning.TABLE-0x39cb70)
        start=a+elf[a-BIAS:end-BIAS].index(0)+1
        assert not any(elf[start-BIAS:end-BIAS])
        spans.append((start,end))
    spans.sort()
    # Reserve one byte for the link between groups.
    pool=spans[14:-9]
    start,end=pool[51]
    assert end==0x39ca54
    pool[51]=(start,end-1)
    # [stride][key][NUL][length][English][NUL]. The key terminator
    # doubles as the zero offset consumed by the insertion adapter.
    entries=sorted((k.encode('cp932')+bytes([0,len(v)])+v.encode('ascii')+bytes(1)
                    for k,v in labels(rows).items()),key=len,reverse=True)
    records=[]
    for start,end in sorted(pool,key=lambda r:r[1]-r[0]):
        pos=start
        while entries:
            i=next((j for j,r in enumerate(entries) if pos+1+len(r)<=end),None)
            if i is None:break
            data=entries.pop(i)
            records.append((pos,data))
            pos+=len(data)+1
    assert not entries,len(entries)
    records.sort()
    groups=[[r for r in records if r[0]<0x39cb2c],[r for r in records if r[0]>=0x39cb2c]]
    for n,group in enumerate(groups):
        for i,(addr,data) in enumerate(group):
            if i+1<len(group):
                end=group[i+1][0]
            else:
                end=addr+1+len(data)
                if n and not any(lo<=end<hi for lo,hi in spans):
                    end=next(lo for lo,hi in spans if lo>end)
                if not n:assert end<=0x39ca53
                put(end,bytes([255 if not n else 0]))
            assert len(data)<end-addr<255,(hex(addr),hex(end))
            put(addr,bytes([end-addr])+data)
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
    change(0x212e10,word(0x27bdff70),word(0x27bdfd30))
    change(0x213134,word(0x27bd0090),word(0x27bd02d0))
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
    j 0x39e2a8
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

    inline=assemble(Path(__file__).with_name('inline_labels.s').read_text())
    assert len(inline)<=9*68
    for i in range(8):
        assert not any(inline[i*68+44:min((i+1)*68,536)])
        put(0x39e2a8+i*68,inline[i*68:i*68+44])
    put(0x39e4c0,inline[536:])

    # Forest shares its spelling with the surname Mori. Only this terrain
    # constructor should resolve it as a landscape.
    assert elf[0x3b38e8-BIAS:0x3b38ec-BIAS]==word(0x24a52988)
    forest=load(TR/'graphics/battle-records.en.json')['ee:292a88'].encode('ascii')
    assert len(forest)<8
    change(0x392988,rows['ee:292a88']['jp'].encode('cp932')+bytes(6),forest.ljust(8,b'\0'))

    # Preserve the NUL-terminated actor keys used by strcmp at 0x23674c.
    # Store the English insertion length and caption before the actor ID.
    actors=load(TR/'graphics/actors.en.json')
    assert len(actors)==43
    for j in range(43):
        p=0x273520+j*76
        k=f'ee:{p:06x}'
        jp=rows[k]['jp'].encode('cp932')+bytes(1)
        en=actors[k].encode('ascii')
        assert elf[p:p+len(jp)]==jp and len(jp)+len(en)+2<=30
        assert elf[p+30:p+76]==src[p+30:p+76]
        caption=bytes([len(en)])+en+bytes(1)
        change(p+BIAS+len(jp),bytes(len(caption)),caption)

    # Typewriter dialogue needs the display copy before concatenation.
    # 146960 only copies the string at actor+64. Leave the adjacent calls
    # that select an actor by name alone.
    for pc,reg in [(0x166064,23),(0x1662bc,18),(0x166560,23),(0x166914,18),(0x166b10,16)]:
        move=pc-4 if reg==16 else pc+4
        change(move,word((reg<<21)|0x282d),word(0x24050040|(reg<<21)))
        change(pc,jump(0x146960),jump(make))
