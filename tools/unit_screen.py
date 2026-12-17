"""Unit setup and mission tables, SCPS-15104 file offsets."""
import struct
from addresses import EE_FILE_BIAS as BIAS
from free_ui import fixed_slot, string, u32

START,END=0x29f3c8,0x29f578
AREAS=tuple(range(START,0x29f440,8))+tuple(range(0x29f448,0x29f478,8))
MISSIONS=(0x29f480,0x29f480,0x29f490,0x29f490,0x29f4a0,0x29f4b0,0x29f4c8,
          0x29f4d8,0x29f4e0,0x29f4f0,0x29f500,0x29f510,0x29f520,0x29f530,
          0x29f548,0x29f550,0x29f560)
REFS={base+4*i:p for base,items in ((0x2756d0,AREAS),(0x275730,MISSIONS))
      for i,p in enumerate(items)}
FIELDS=(0x2a52e0,0x2a52f0,0x2a52f8,0x2a5308,0x2a5318,0x2a5328,
        *range(0x2a5338,0x2a5370,8),*range(0x2a5370,0x2a5411,16),
        0x2a5418,0x2a5440,*range(0x2a5448,0x2a5489,16))
SITES=(*range(0x276fa0,0x277004,4),*range(0x277010,0x277028,4))
FIXED=FIELDS+(0x2a5260,0x2a5280)
OFFSETS=set(FIXED+AREAS+MISSIONS)

def key(p):
    return f'ee:{p:06x}'

def install(elf,labels):
    pool=bytearray()
    addresses={}
    for site,p in REFS.items():
        assert u32(elf,site)==BIAS+p
        if p not in addresses:
            addresses[p]=BIAS+START+len(pool)
            raw=labels[key(p)].encode('ascii')
            assert raw and b'\0' not in raw
            pool.extend(raw.ljust((len(raw)//4+1)*4,b'\0'))
    assert len(pool)<=END-START
    for site,p in REFS.items():
        struct.pack_into('<I',elf,site,addresses[p])
    elf[START:END]=pool.ljust(END-START,b'\0')
    for p in FIXED:
        data=fixed_slot(elf,p,labels[key(p)].encode('ascii'))
        elf[p:p+len(data)]=data

def verify(src,elf,labels):
    assert len(src)==len(elf)
    clean=bytearray(elf)
    cursor=START
    seen={}
    for site,p in REFS.items():
        assert u32(src,site)==BIAS+p
        q=u32(elf,site)-BIAS
        if p not in seen:
            assert q==cursor and q<END
            seen[p]=q
            raw=string(elf,q)
            assert raw==labels[key(p)].encode('ascii')
            end=q+len(raw)
            cursor=(end+4)&~3
            assert cursor<=END and not any(elf[end:cursor])
        assert q==seen[p]
        clean[site:site+4]=src[site:site+4]
    assert not any(elf[cursor:END])
    clean[START:END]=src[START:END]
    for site,p in zip(SITES,FIELDS,strict=True):
        assert u32(src,site)==u32(elf,site)==BIAS+p
    for p in FIXED:
        data=fixed_slot(src,p,labels[key(p)].encode('ascii'))
        assert elf[p:p+len(data)]==data
        clean[p:p+len(data)]=src[p:p+len(data)]
    return bytes(clean)

def audit(rows,values,metrics):
    from gpo import SRC
    from build import measured
    src=(SRC/'SCPS_151.04').read_bytes()
    assert values.keys()=={key(p) for p in OFFSETS}
    for p in OFFSETS:
        assert string(src,p)==rows[key(p)]['jp'].encode('cp932')
        assert measured(values[key(p)],*metrics)[1]<=234
    assert [4*i for i,(v,) in enumerate(struct.iter_unpack('<I',src))
            if START<=v-BIAS<END]==list(REFS)
    for site,op in {0x187a94:0x24c655d0,0x187aa8:0x24030015,0x187b34:0x24c65630,
                    0x1b2428:0xc0a1e88,0x1b2460:0xc0a1e60,0x1ce1d4:0xc0a1e88}.items():
        assert u32(src,site)==op
    dst=bytearray(src)
    install(dst,values)
    assert verify(src,dst,values)==src
    for p in (START,END-1,0x2756d0,0x275734,0x27573c,SITES[0],FIXED[-1]):
        bad=dst.copy()
        bad[p]^=1
        try:verify(src,bad,values)
        except (AssertionError,ValueError):pass
        else:raise AssertionError(('unit screen corruption',p))
    print('Unit setup',len(values),'labels,',len(REFS),'area and mission references')
