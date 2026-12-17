"""Translate the tutorial map's private destination before reverse lookup."""
import struct
from free_ui import BASE, MAP
from addresses import EE_FILE_BIAS

HEAD,TAIL,TABLE=0x3a4cc8,0x3aa338,0x384708
SITE,TITLE=0x50249c,0x502508
PROGRAM=(
    bytes.fromhex('0000488e6e66093c0c6929350f0009150000a89001000831020000110100a9240800a98c2150000000002b9140610a00040060110100292521504c01faff001021504b01cea80e08ffff4a31a06e110800000000'),
    bytes.fromhex('3800083c084708355100093cf0d929251b000c2400000b95ffff8c2505006a1102000825fbff801524002925a06e110800000000706b11080000258d'))

def assemble():
    import keystone as ks
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS64+ks.KS_MODE_LITTLE_ENDIAN)
    def code(addr,body):
        return bytes(asm.asm('.set noreorder\n'+body,addr)[0])
    head=code(HEAD,'''
        lw $8,0($18)
        lui $9,0x666e
        ori $9,$9,0x690c
        bne $8,$9,miss
        lbu $8,0($5)
        andi $8,$8,1
        beqz $8,inline
        addiu $9,$5,1
        lw $9,8($5)
    inline:
        addu $10,$0,$0
    loop:
        lbu $11,0($9)
        sll $12,$10,5
        beqz $11,ready
        addiu $9,$9,1
        addu $10,$10,$12
        b loop
        addu $10,$10,$11
    ready:
        j 0x3aa338
        andi $10,$10,65535
    miss:
        j 0x45ba80
        nop
    ''')
    tail=code(TAIL,'''
        lui $8,0x38
        ori $8,$8,0x4708
        lui $9,0x51
        addiu $9,$9,-0x2610
        addiu $12,$0,27
    scan:
        lhu $11,0($8)
        addiu $12,$12,-1
        beq $11,$10,found
        addiu $8,$8,2
        bnez $12,scan
        addiu $9,$9,36
        j 0x45ba80
        nop
    found:
        j 0x45adc0
        lw $5,0($9)
    ''')
    assert len(head)<=88 and len(tail)<=72
    return head,tail

def labels(original):
    names=[]
    hashes=[]
    for i in range(27):
        off=struct.unpack_from('<I',original,MAP+36*i+32)[0]-BASE
        name=original[off:original.index(0,off)]
        h=0
        for b in name:h=(33*h+b)&65535
        names.append(name)
        hashes.append(h)
    assert len(set(hashes))==27 and 0 not in hashes
    return names,struct.pack('<27H',*hashes)

def changes(original):
    head,tail=PROGRAM
    _,table=labels(original)
    assert struct.unpack_from('<I',original,SITE-BASE)[0]==0xc000000|0x45ba80//4
    assert struct.unpack_from('<I',original,TITLE-BASE)[0]==0xc000000|0x45da30//4
    # The header uses the destination alone, without a possessive suffix.
    return {HEAD:head,TAIL:tail,TABLE:table,SITE:struct.pack('<I',0xc000000|HEAD//4),
            TITLE:struct.pack('<I',0xc000000|0x45ba80//4)}

def install(ee,overlay,original):
    for p,b in changes(original).items():
        if p>=BASE:
            i=p-BASE
            assert overlay[i:i+len(b)]==original[i:i+len(b)]
            overlay[i:i+len(b)]=b
        else:
            i=p-EE_FILE_BIAS
            assert ee[i-1:i+len(b)]==bytes(len(b)+1),hex(p)
            ee[i:i+len(b)]=b
