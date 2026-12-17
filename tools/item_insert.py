"""English item labels in dialogue. Never modify the source string or record."""
from pathlib import Path
from addresses import EE_FILE_BIAS as BIAS
from display_names import jump

SITE, ORIGINAL, ENTRY = 0x1d18e8, 0x37af58, 0x39b670
# Aligned tails of nine fixed texture names. Leave metadata between names intact.
SLOTS = ((0,48),(68,44),(136,48),(204,44),(272,48),(352,44),(420,40),(492,32),(556,28))
PROGRAM = bytes.fromhex('235007011f004b2d1700601141000c3c280f8c8d140080110000000000068c8d1100801100000000060000100000000004008b8d17fe6b25060060150000000008008c8d03008011e9010d240900001000000000d6eb0d080000000000008e8df6ffc01104008c250800cb9101006f310300e01542580b00090000100900cf250c00cb8d060000101000cf8d10006a1521c0e0000000eb91000019930100ef250b00791501001827faff0817000000000c00001000000000ffffad25dcffa01500000000d2ff0010000000000400cb8d17fe6b2521586d01cdff60150000000009000010a0ffbd275000bfaf4000a4af4400a5af4800a6af4c00a9af3000aeaf3000a52760eb0d0c2000a42707000010000000002000a89301000a31030040152100a7270d000010424008002800a78f0a0000102400a88f000000004000a48f4400a58f4800a68f4c00a98f181e040c2140e800090000103400a2af2000a4272421040cffff05245000bf8f3400a28f0800e0036000bd27')


def assemble():
    import keystone as ks
    source=Path(__file__).with_suffix('.s').read_text()
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS64+ks.KS_MODE_LITTLE_ENDIAN)
    # .org is relative to the first fragment. All absolute jumps are in segment zero.
    code=bytes(asm.asm('\n'.join(line.split('#')[0] for line in source.splitlines()),0)[0])
    used=bytearray(len(code))
    for p,n in SLOTS:used[p:p+n]=code[p:p+n]
    assert bytes(used)==code and len(code)==584
    return b''.join(code[p:p+n] for p,n in SLOTS)


def changes():
    yield SITE,jump(ORIGINAL),jump(ENTRY)
    offset=0
    for p,n in SLOTS:
        yield ENTRY+p,bytes(n),PROGRAM[offset:offset+n]
        offset+=n
    assert offset==len(PROGRAM)


def apply(elf,*,reverse=False):
    for pc,old,new in changes():
        p=pc-BIAS
        if reverse:old,new=new,old
        assert elf[p:p+len(old)]==old,hex(pc)
        if pc!=SITE:assert elf[p-1]==0
        elf[p:p+len(new)]=new
