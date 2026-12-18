"""English display labels in the free mode overlay for SCPS-15104."""
import struct

BASE=0x453300
ACTIVITIES={0xbbd78,0xbbd80,0xbbd90,0xbbda0,0xbbdb8,0xbc110,0xbc198,0xbc1e8,
            0xbc1f8,0xbc290,0xbc328,0xbc370,0xbc510,0xbc530,0xbc550,0xbc800,
            0xbc850,0xc0210,0xbeb10,0xbeb28}
APPEARANCE={*range(0xbd958,0xbd9b8,8),0xbda00,0xbda08,0xbda18,0xbda20,0xbda30,0xbda40}
RECOVERY={0xbdb88,0xbdc98,0xbf908,0xbf918}
STATUS=(0xbb898,0xbb8a8,0xbb8b0,0xbb8c0,0xbb8d0,0xbb4d8,*range(0xbb8e0,0xbb910,8))
STATUS_PTR=(*range(0xb7680,0xb7698,4),*range(0xb76a0,0xb76b8,4))
NOTICES={
    0xc0ec8,
    *STATUS,
    0xc1ab8,0xc1ad0,0xc2a30,
    *range(0xc3568,0xc35c8,8),
    0xc2988,0xc2990,
    *RECOVERY,
    *APPEARANCE,
    *ACTIVITIES,
    # Motion previews, debug menu and navigation warnings.
    0xbd160,0xbd170,0xbd188,0xbd198,0xbd1b0,0xbd1c0,0xbd1e0,0xbd200,0xbd220,
    0xbd240,0xbd260,0xbd290,0xbd2c0,0xbd2e0,0xbd300,0xbd318,0xbd330,0xbd348,
    0xbd358,0xbd370,0xbd388,0xbd398,0xbd3a8,0xbd3b8,0xbd3c8,0xbd3e0,0xbd3f8,
    0xbd408,0xbd420,0xbd438,0xbd450,0xbd468,0xbd480,0xbd4a0,0xbd4c0,0xbd4d8,
    0xbd4f0,0xbd510,0xbd530,0xbd540,0xbd560,0xbd590,0xbd5b0,0xbd5c0,0xbd5d8,
    0xbd5f0,0xbd610,0xbd630,0xbd650,0xbd680,0xbd6b0,0xbd6d0,0xbd6f0,0xbd728,
    0xbd740,0xbd758,0xbd770,0xbd788,0xbd7a0,0xbd7b8,0xbd7d0,0xbd7f0,0xbd820,
    0xbd850,0xbd870,0xbd8a0,0xbd8d0,0xbd900,0xbd928,0xbd938,0xbd948,0xbda50,
    0xbda60,0xbda80,0xbda98,0xbdac0,0xbdad8,0xbdae8,0xbdaf8,0xbdb10,0xbdb28,
    0xbdb40,0xbdb58,0xbdb68,0xbdb78,0xbdb90,0xbdba8,0xbdbb8,0xbdbc8,0xbdbd8,
    0xbdc28,0xbdc50,0xbdc60,0xbdc80,0xbdcc0,0xbe510,0xbe670,0xc1090,0xc10b0,
    # Free-roam scene, navigation and UI messages in fixed slots.
    0xbcbe0,0xbcc00,0xbcd30,0xbcdb8,0xbcf70,0xbd110,0xbd140,0xbdea0,0xbded0,
    0xbdef0,0xbdf20,0xbdf40,0xbdf60,0xbdf80,0xbdfa0,0xbdfc0,0xbdfe0,0xbe010,
    0xbe030,0xbe050,0xbe070,0xbe090,0xbe0c0,0xbe0f0,0xbe130,0xbe150,0xbe170,
    0xbe190,0xbe1b0,0xbe1d0,0xbe1f0,0xbe210,0xbe230,0xbe250,0xbe270,0xbe2a0,
    0xbe2c0,0xbe2e0,0xbe300,0xbe320,0xbe340,0xbe370,0xbe3a0,0xbe3c0,0xbe3e0,
    0xbe400,0xbe430,0xbe450,0xbe470,0xbe490,0xbe4c0,0xbe4f0,0xbe5c0,0xbe5e0,
    0xbe600,0xbe630,0xbe6b0,0xbe6e0,0xbe8c0,0xbe8e0,0xbe930,0xbe950,0xbe980,
    0xbe9d0,0xbe9f0,0xbea48,0xbea60,0xbea80,0xbeaa0,0xbeae0,0xc04c0,0xc06e0,
    0xc0ea0,0xc0ed0,0xc0f00,0xc0f70,0xc10e0,0xc11e0,0xc1230,0xc1290,0xc12f0,
    0xc1350,0xc13c0,0xc13f0,0xc1a80,0xc1cd0,0xc1e70,0xc1ee0,0xc1f10,0xc1f50,
    0xc2450,0xc2a00,0xc2a50,
    0xbb790,0xbdaa8,0xbeb40,0xbecb0,0xbecf0,0xbed20,0xbed80,0xbeda0,0xbedf0,
    0xbee60,0xbee80,0xbeea0,0xbf8f0,0xbf930,0xbf960,0xbf998,0xbf9b0,0xbf9c0,
    0xbf9d0,0xbfa18,0xbfa20,0xbfa30,0xbfa50,0xbfa98,0xbfaa0,0xbfab8,0xbfac8,
    0xbfad0,0xbfaf0,0xbfb30,0xbfb50,0xbfb60,0xbfb70,0xbfb80,0xbfbc0,0xbfbf0,
    0xbfc20,0xbfc40,0xbfc70,0xbfc80,0xc2560,0xc25a0,0xc25f0,0xc2658,0xc2670,
    0xc28b8,0xc28e8,0xc2910,0xc2920,0xc2940,0xc2950,0xc2998,0xc29b0,0xc2a70,0xc2ad0,0xc2b10
}

def fixed_slot(src,p,english):
    old = string(src,p)
    size = max(len(old),len(english))+1
    assert p%8==0 and size<=(len(old)//8+1)*8,hex(p)
    assert not any(src[p+len(old):p+size]) and b'\0' not in english
    return english.ljust(size,b'\0')
MAP=0x50d9d0-BASE
DAILY=0x50ddc0-BASE
ROOM_LO,ROOM_HI=0xbfd30,0xbff50
DAY_FIELDS=[0xc1430,0xc1440,0xc1448,0xc1450,0xc1458]
# Date text is assembled by two routines. Month and day use the same source
# strings as Monday and Sunday. Point the suffix loads at separate punctuation.
OPS={
    0x49ba6c:(0x24a52b60,0x24a52ba0),
    0x50690c:(0x24a56918,0x24a56970),
    0x50696c:(0x24a56948,0x24a56974)
}
# Two compatible integer-to-string helpers in the original executable.
# Change only calendar calls to the ASCII-digit implementation.
for pc in (0x49ba20,0x49ba40,0x49ba78,0x506898,0x5068f8,0x506958):
    OPS[pc]=(0x0c068d00,0x0c068d28)
SIZES={0xbdcb0:16,0xbe840:32,0xbe868:8,0xbeb68:8,0xbeb70:24,0xbeb88:8,0xbeb90:8,
       **dict.fromkeys(range(0xbf860,0xbf898,8),8),
       0xbf8a0:8,0xbf8a8:8,0xbf8b0:8,0xbf8b8:16,0xbf8c8:16,0xbf8d8:8,0xbf8e0:16,
       0xc1470:32,0xc1490:48,0xc14c0:48,0xc14f0:48,0xc1520:24,
       0xc26d8:16,**dict.fromkeys(range(0xc3618,0xc3690,8),8)}
def u32(d,p):return struct.unpack_from('<I',d,p)[0]
def string(d,p):return d[p:d.index(0,p)]
def refs(d,lo,hi):
    return {4*j:v-BASE for j,(v,) in enumerate(struct.iter_unpack('<I',d)) if BASE+lo<=v<BASE+hi}
def status_pool(src,en):
    # One trait is also a lookup key. Keep its original bytes intact.
    pool=bytearray()
    for site,p in zip(STATUS_PTR,STATUS,strict=True):
        assert u32(src,site)==BASE+p
        t=en[p]
        assert t and t.isascii() and 0 not in t
        pool.extend(t.ljust((len(t)//4+1)*4,bytes(1)))
    assert len(pool)<=0xbb910-0xbb898
    return pool.ljust(0xbb910-0xbb898,bytes(1))

def verify_status(src,out,en,clean):
    cursor=0xbb898
    for site,p in zip(STATUS_PTR,STATUS,strict=True):
        assert u32(src,site)==BASE+p and u32(out,site)==BASE+cursor
        assert string(out,cursor)==en[p]
        end=cursor+len(en[p])
        cursor=(end+4)&~3
        assert cursor<=0xbb910 and not any(out[end:cursor])
        clean[site:site+4]=src[site:site+4]
    assert not any(out[cursor:0xbb910])
    assert out[0xbb4d8:0xbb4e0]==src[0xbb4d8:0xbb4e0]
    clean[0xbb898:0xbb910]=src[0xbb898:0xbb910]

def rebuild_ui(src,edits):
    out=bytearray(src)
    en={}
    for p,old,new in edits:
        assert string(src,p)==old and new.isascii() and p not in en
        en[p]=new
        if p in NOTICES and p not in STATUS:
            field=fixed_slot(src,p,new)
            out[p:p+len(field)]=field
    if set(STATUS).intersection(en):
        out[0xbb898:0xbb910]=status_pool(src,en)
        cursor=0xbb898
        for site in STATUS_PTR:
            struct.pack_into('<I',out,site,BASE+cursor)
            cursor=(out.index(0,cursor)+4)&~3
    for p,n in SIZES.items():
        assert len(en[p])<n and not any(src[src.index(0,p):p+n]),hex(p)
        out[p:p+n]=en[p].ljust(n,b'\0')
    assert en[0xc3670]==en[0xbf8a0]==b'/' and en[0xbf8a8]==b', '
    out[0xc3674:0xc3676]=en[0xbf8a8]
    for pc,(old,new) in OPS.items():
        assert u32(src,pc-BASE)==old
        struct.pack_into('<I',out,pc-BASE,new)
    # Repack NUL-terminated map IDs and labels, preserving word alignment.
    def relocate(lo,hi,ptrs):
        assert set(refs(src,lo,hi))==set(ptrs)
        pos=start=lo
        for ptr in ptrs:
            p=u32(src,ptr)-BASE
            assert p==start or (start<p and not any(src[start:p]))
            old=string(src,p)
            start=p+len(old)+1
            val=en.get(p,old)
            struct.pack_into('<I',out,ptr,BASE+pos)
            out[pos:pos+len(val)]=val
            pos+=len(val)
            size=4-pos%4
            out[pos:pos+size]=bytes(size)
            pos+=size
        assert pos<=hi and not any(src[start:hi])
        out[pos:hi]=bytes(hi-pos)
        print('Overlay pool',hex(lo),pos-lo,'of',hi-lo,'bytes')
    relocate(ROOM_LO,ROOM_HI,[MAP+j*36+k for j in range(27) for k in (0,32)])
    relocate(0xc1430,0xc1470,[DAILY+j*4 for j in range(5)])
    verify_ui(src,out,en)
    return bytes(out)
def verify_ui(src,out,en):
    """Verify labels via original row addresses. Revert only allowed bytes in a copy."""
    clean=bytearray(out)
    expected=set(SIZES)|set(DAY_FIELDS)
    for j in range(27):
        p=MAP+36*j
        old,new=u32(src,p)-BASE,u32(out,p)-BASE
        assert ROOM_LO<=new<ROOM_HI and new%4==0 and string(src,old)==string(out,new)
        assert src[p+4:p+32]==out[p+4:p+32]
        a,b=u32(src,p+32)-BASE,u32(out,p+32)-BASE
        assert ROOM_LO<=b<ROOM_HI and b%4==0 and string(out,b)==en[a]
        expected.add(a)
        clean[p:p+36]=src[p:p+36]
    for j,p in enumerate(DAY_FIELDS):
        q=DAILY+j*4
        x=u32(out,q)-BASE
        assert u32(src,q)==BASE+p and 0xc1430<=x<0xc1470 and x%4==0 and string(out,x)==en[p]
        clean[q:q+4]=src[q:q+4]
    assert u32(out,DAILY+12)==0x514750 # two direct references to Daily Reports
    assert len(expected)==74 and set(en)-NOTICES==expected
    if set(STATUS).intersection(en):
        verify_status(src,out,en,clean)
    for p in NOTICES.intersection(en).difference(STATUS):
        field=fixed_slot(src,p,en[p])
        assert out[p:p+len(field)]==field
        clean[p:p+len(field)]=src[p:p+len(field)]
    for p,n in SIZES.items():
        assert string(out,p)==en[p]
        tail=out[p+len(en[p])+1:p+n]
        if p==0xc3670:assert tail==b'\0\0, \0\0'
        else:assert not any(tail)
        clean[p:p+n]=src[p:p+n]
    for pc,(old,new) in OPS.items():
        p=pc-BASE
        assert u32(out,p)==new and u32(src,p)==old
        clean[p:p+4]=src[p:p+4]
    for a,b in ((ROOM_LO,ROOM_HI),(0xc1430,0xc1470)):clean[a:b]=src[a:b]
    return clean
