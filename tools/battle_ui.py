"""Fixed display slots in the SCPS-15104 battle overlay, including NUL padding."""
import hashlib
import re
import unicodedata
import struct

# Slots terminate before the name markers, END strings and the shared empty line.
NARRATION={}
for start,widths in [
    (0xc06e0,[16]*5),
    (0xc0740,[32]*8+[24]*2+[32]*10+[24]*2+[32]),
    (0xc3f60,[32]),(0xc3f90,[8,24,24]),
    (0xc3fe0,[48,32,48,32,32,32,40]),
    (0xc40f8,[16,8,24]),
    (0xc4140,[32,48,24,16,24,24,16,8,32,32,32,40,16,24,48,32,32,48,
              32,32,16,32,32,48,24,24,32,48,32,48,32,48,32,48,32,32,32,48,
              32,48,40,24,32,32,32,32,48,24,24,32,32])]:
    for size in widths:
        NARRATION[start]=size
        start+=size

def verify_narration(src,out,labels):
    assert set(labels)==set(NARRATION) and len(labels)==93
    assert src[0xbaa40:0xbace0]==out[0xbaa40:0xbace0]
    pointers=[p-0x453300 for p, in struct.iter_unpack('<I',src[0xbaa40:0xbace0])]
    story=[p for p in labels if p>=0xc3f60]
    assert len(story)==65
    assert sorted(p for p in pointers if p in labels)==sorted(story+[0xc4108,0xc43a0])
    for p in set(pointers)-set(labels):
        control=src[p:src.index(0,p)+1]
        assert control[:-1] in (b'',b'NAMEINSERT',b'MNAMESTART',b'NAMESTART',b'END')
        assert out[p:p+len(control)]==control
    clean=bytearray(out)
    for p,t in labels.items():
        n=NARRATION[p]
        assert len(t)<n and out[p:p+n]==t.ljust(n,b'\0'),hex(p)
        clean[p:p+n]=src[p:p+n]
    return clean

SIZES={
    **dict.fromkeys([0xbbec0,0xbbf08,0xbbf10,0xbf8f8,0xbf968,0xbf9a0,0xbf9a8,0xbf9d0,0xbfaf8,
                     *range(0xbfbb8,0xbfbe0,8),*range(0xc2ca8,0xc2cd0,8),
                     *range(0xc38c8,0xc38f0,8),*range(0xc6e68,0xc6ec0,8)],8),
    **dict.fromkeys([0xbbeb0,0xbbec8,0xbbed8,0xbbee8,0xbbef8,0xbf910,0xbf920,0xbf980,0xbf990,0xbf9b0,
                     0xbfa38,0xbfa48,0xbfa58,0xbfa68,0xbfb00,0xbfb10,0xbfb20,0xbfba8,
                     *range(0xc0be8,0xc0c38,16),0xc3d60,0xc3e30,0xc6700,0xc6780,0xc67d8,0xc67e8,
                     0xc67f8,0xc6830,0xc68b8,0xc68c8,0xc68d8,0xc68e8,0xc6928,0xc6dc0,
                     0xc6ec0,0xc6ed0,0xc6ee0,0xc6ef0,0xc7788,0xc7798],16),
    **dict.fromkeys([0xc0c38,0xc2bd0,0xc2be8,0xc2c60,0xc2c78,0xc2c90,0xc2ce0,0xc3670,
                     0xc3e60,0xc3ea0,0xc4940,0xc68a0,0xc7770],24),
    **dict.fromkeys([0xc0c50,*range(0xc2b10,0xc2bd0,32),0xc2c00,0xc2c20,0xc2c40,
                     *range(0xc3bc0,0xc3d60,32),*range(0xc3d70,0xc3e30,32),
                     0xc3e40,0xc3e80,0xc6e30,0xc7730,0xc7750],32)}

STATUS={
    0xc0a18:8,0xc0a40:16,0xc0a80:8,0xc6c98:16,0xc6ca8:8,0xc6cb0:8,
    0xc6fa8:24,0xc7630:8,0xc7728:8,
    0xbf9c0:16,0xc6c28:24,
    **dict.fromkeys([0xc4928,0xc4930,0xc4938,*range(0xc7140,0xc7168,8),
                     0xc71a8,0xc71b0,0xc71b8,*range(0xc71e0,0xc7200,8),
                     *range(0xc7208,0xc7230,8),0xc7238],8),
    **dict.fromkeys([0xc3610,0xc4958,0xc7168,0xc7178,0xc7188,0xc7198,0xc71c0,0xc71d0],16),
    0xc6fc0:24}

HONOR_CALLS=(0x4fc750-0x453300,0x4fd734-0x453300)
FACTION_FALLBACK=0x4fb320-0x453300
FACTION_LOOKUP=0x4fa620-0x453300

def verify_status(src,out,labels):
    assert set(labels)==set(STATUS) and len(labels)==41
    assert struct.unpack_from('<3I',out,0xbbd40)==tuple(0x453300+p for p in (0xc7140,0xc7148,0xc7150))
    assert out[0xc7200:0xc7208]==src[0xc7200:0xc7208]
    clean=bytearray(out)
    assert struct.unpack_from('<II',out,FACTION_FALLBACK-4)==(0x0c000000|(0x4539b0>>2),0x24a5a2b3)
    assert struct.unpack_from('<I',out,FACTION_LOOKUP)[0]==0x24a5a2a8
    clean[FACTION_FALLBACK:FACTION_FALLBACK+4]=src[FACTION_FALLBACK:FACTION_FALLBACK+4]
    assert labels[0xbf9c0]+out[0xbf9d0:out.index(0,0xbf9d0)]==b'Scipio Joins'
    for q in HONOR_CALLS:
        assert struct.unpack_from('<II',out,q-4)==(0x0c000000|(0x1348c8>>2),0x24a59f33)
        clean[q:q+4]=src[q:q+4]
    for p,n in STATUS.items():
        t=labels[p]
        if p in (0xc6c28,0xc6fa8):
            assert out[p:p+11]==src[p:p+11]
            p+=11
            n-=11
        assert len(t)<n and out[p:p+n]==t.ljust(n,b'\0'),hex(p)
        if p in (0xc4928,0xc4930,0xc4938):
            assert t.startswith(b' ') and t.endswith(b' ')
        clean[p:p+n]=src[p:p+n]
    return clean

def rebuild(src,changes):
    assert hashlib.sha256(src).hexdigest()=='46f4c0379d753d53c4693bfe6c9434d58b2dcf14ed7a5edb8d7e8c74cfc2c2a6'
    sizes=SIZES|NARRATION if any(p in NARRATION for p,_,_ in changes) else SIZES
    if any(p in STATUS for p,_,_ in changes):sizes=sizes|STATUS
    assert len(changes)==len(sizes) and {p for p,_,_ in changes}==set(sizes)
    out=bytearray(src)
    for p,old,new in changes:
        n=sizes[p]
        assert len(old)<n and src[p:p+n]==old.ljust(n,b'\0'),hex(p)
        assert len(new)<n and b'\0' not in new,hex(p)
        if p==0xc6fc0:
            assert old.count(b'%')==new.count(b'%')==1 and old.endswith(b'%s\n') and new.endswith(b'%s\n')
        else:assert b'%' not in new,hex(p)
        a,b=(s.decode('cp932') for s in (old,new))
        assert a.count('\n')==b.count('\n') and a.endswith('\n')==b.endswith('\n')
        assert a.count('％')==b.count('％')
        if '％' in a:
            assert re.findall(r'\d+%',unicodedata.normalize('NFKC',a))==re.findall(r'\d+%',b.replace('％','%')),hex(p)
        if p in (0xc6c28,0xc6fa8):
            # Only the status copies and empty-name fallback use the padding.
            assert len(old)==10 and len(new)==12
            load=0x24a50000|((p+0x453300)&65535)
            for q in (HONOR_CALLS if p==0xc6c28 else (FACTION_FALLBACK,)):
                assert struct.unpack_from('<I',src,q)[0]==load
                struct.pack_into('<I',out,q,load+11)
            p+=11
            n-=11
        out[p:p+n]=new.ljust(n,b'\0')
    if STATUS.keys()<=sizes.keys():
        verify_status(src,out,{p:t for p,_,t in changes if p in STATUS})
    if NARRATION.keys()<=sizes.keys():
        verify_narration(src,out,{p:t for p,_,t in changes if p in NARRATION})
    return bytes(out)
