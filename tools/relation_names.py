"""Translate the two temporary character labels in HumanRelations."""
import struct
from addresses import EE_FILE_BIAS
from free_ui import BASE
from gpo import WORK, load

SITES = (0x4e8918,0x4e8930)
ENTRY = 0x514ca8
COPY = 0x3aa230
TABLE = (0x384748,0x3962f8,0x3963b8,0x396484)
POOL = 0x379900

PROGRAM=(
    bytes.fromhex('0000a8900000899025482801010029310f0020152150a0000d0000112158000001004c9140690b0021586d0121586c01feff0825faff001d01004a25ffff6b31030060113800083c8ca80e0848470835a06d110800000000'),
    bytes.fromhex('0000099502000a9507002b1104000825fbff201539000c3cf9ff401525408a01a06d110800000000424b0a000700282d0300292523482801ff1f4a313800083c0099082521400a014058090000008ba000000a91ffff292501008aa001008424fbff201d010008250800e003010080a0'))

def code():
    import keystone as ks
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS64+ks.KS_MODE_LITTLE_ENDIAN)
    def assemble(at,src):
        return bytes(asm.asm('.set noreorder\n'+src,at)[0])
    a=assemble(ENTRY,'''
        lbu $8,0($5)
        lbu $9,0($4)
        or $9,$9,$8
        andi $9,$9,1
        bnez $9,miss
        addu $10,$5,$0
        beqz $8,miss
        addu $11,$0,$0
    hash:
        lbu $12,1($10)
        sll $13,$11,5
        addu $11,$11,$13
        addu $11,$11,$12
        addiu $8,$8,-2
        bgtz $8,hash
        addiu $10,$10,1
        andi $11,$11,65535
        beqz $11,miss
        lui $8,0x38
        j 0x3aa230
        ori $8,$8,0x4748
    miss:
        j 0x45b680
        nop
    ''')
    b=assemble(COPY,'''
    scan:
        lhu $9,0($8)
        lhu $10,2($8)
        beq $9,$11,found
        addiu $8,$8,4
        bnez $9,scan
        lui $12,0x39
        bnez $10,scan
        or $8,$12,$10
        j 0x45b680
        nop
    found:
        srl $9,$10,13
        sltiu $8,$9,7
        addiu $9,$9,3
        subu $9,$9,$8
        andi $10,$10,8191
        lui $8,0x38
        addiu $8,$8,-26368
        addu $8,$8,$10
        sll $11,$9,1
        sb $11,0($4)
    copy:
        lbu $10,0($8)
        addiu $9,$9,-1
        sb $10,1($4)
        addiu $4,$4,1
        bgtz $9,copy
        addiu $8,$8,1
        jr $31
        sb $0,1($4)
    ''')
    return a,b

def parts(ee,rows):
    first,last=PROGRAM
    assert len(first)<=88 and len(last)<=112
    patches={ENTRY:first,COPY:last}
    names={}
    table=bytearray()
    hashes=set()
    for c in load(WORK/'glossary/character-display.json')['characters']:
        fields=c['fields']
        short=fields['shortName']
        key=rows[short['source']]['jp'].encode('cp932')
        name=short['en']
        # Three bits encode 2..8 or 10 letters. Distinguish the two Yukis.
        if len(name)==9 or len(name)>10 or c['charaId']==36:
            name=fields['firstName']['en']
        raw=name.encode('ascii')
        h=0
        for byte in key:h=(33*h+byte)&65535
        assert h and h not in hashes and 0<len(key)<=10
        hashes.add(h)
        names[key]=name
        start=POOL-EE_FILE_BIAS
        pos=ee.find(raw,start,0x37ad20-EE_FILE_BIAS)-start
        if pos<0:
            pos=ee.find(raw,0x37b070-EE_FILE_BIAS,0x37b4f0-EE_FILE_BIAS)-start
        assert 0<=pos<8192 and len(raw) in (*range(2,9),10),name
        table.extend(struct.pack('<HH',h,pos|(min(7,len(raw)-2)<<13)))
    assert len(names)==69
    for i,p in enumerate(TABLE):
        n=68 if i<3 else 72
        link=TABLE[i+1]&65535 if i<3 else 0
        patches[p]=bytes(table[:n])+struct.pack('<HH',0,link)
        del table[:n]
    assert not table
    return patches,names

def install(ee,overlay,rows):
    patches,names=parts(ee,rows)
    assert len(set(names.values()))==69
    for p,data in patches.items():
        dest,base=(overlay,BASE) if p>=BASE else (ee,EE_FILE_BIAS)
        i=p-base
        assert dest[i:i+len(data)]==bytes(len(data)),hex(p)
        dest[i:i+len(data)]=data
    for p in SITES:
        i=p-BASE
        assert struct.unpack_from('<I',overlay,i)[0]==0x0c000000|0x45b680//4
        # Both original callers immediately replace v0 with 1.
        assert struct.unpack_from('<I',overlay,0x4e8924-BASE)[0]==0x24020001
        assert struct.unpack_from('<I',overlay,0x4e8938-BASE)[0]==0x24020001
        struct.pack_into('<I',overlay,i,0x0c000000|ENTRY//4)
    return names
