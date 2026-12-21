"""SCPS-15104 selection menus and telepathy location labels."""
import struct
from free_ui import fixed_slot, string, u32

# place.chara returns this sentinel at the end of group enumeration.
# Scripts compare the literal bytes. "None" is a reference translation only.
NO_CHARACTER=0x2844a8
ROOM=0x28aa58
COPY=0x28afa0
SITE=0xe80e8
COMPARE=(0xe5084,0xe5344,0xe56a0,0xe5a08,0xeaf58)
FIELDS={
    0x28a940:(0xe2104,),0x28ad28:(0xe7f20,),0x28ad38:(0xe80b8,),
    0x28ad50:(0xe8118,),0x28af88:(0xeb828,),0x28af98:(0xeb840,),
    0x28d738:(0x10ba40,0x10ba94)}

def install(out,translations):
    name=translations['ee:28aa58'].encode('ascii')
    assert len(name)<16 and not any(out[COPY:COPY+16])
    assert u32(out,SITE)==0x24a5a958
    out[COPY:COPY+16]=name.ljust(16,b'\0')
    struct.pack_into('<I',out,SITE,0x24a5aea0)

def verify(src,out,translations):
    assert len(src)==len(out)
    assert string(out,NO_CHARACTER)==string(src,NO_CHARACTER)==bytes.fromhex('82c882b5')
    for site in (0x6b1dc,0x6b4fc,0x6bbac,0x6bd38,0x6bd84):
        assert u32(out,site)==0x24a543a8
    assert string(out,ROOM)==string(src,ROOM)
    assert u32(out,SITE-4)==0xc041de8 and u32(out,SITE)==0x24a5aea0
    assert string(out,COPY)==translations['ee:28aa58'].encode('ascii')
    for i in COMPARE:
        assert u32(out,i-4)==0xc04eda4 and u32(out,i)==0x24a5a958
    for p,sites in FIELDS.items():
        assert string(out,p)==translations[f'ee:{p:06x}'].encode('ascii')
        for i in sites:
            assert u32(out,i)==0x24a50000+((p-256)&65535)
    for i in (0xe211c,0xe81f0,0xeb980):
        assert u32(out,i)==0xc05cbe0

def verify_groups(ee,member):
    """Match both compiled invitation paths against the installed return value."""
    import re
    marker=string(ee,NO_CHARACTER)+b'\0'
    for bank,extra in ((10178,{91}),(10180,{117,135})):
        data=member(bank)
        found=[]
        for hit in re.finditer(rb'place\x00.{0,9}?chara\x00',data,re.S):
            pos=hit.start()
            command=re.findall(rb'CS_(\d{3})_001\x00',data[:pos])[-1]
            assert marker in data[hit.end():pos+60],(bank,command)
            found.append(int(command))
        assert sorted(found)==sorted({22,23,32,44,138,141}|extra),(bank,found)

def audit(rows,values,metrics):
    from build import SRC,TR,load,measured
    src=(SRC/'SCPS_151.04').read_bytes()
    out=bytearray(src)
    assert values.keys()=={f'ee:{p:06x}' for p in (*FIELDS,ROOM,NO_CHARACTER,0x289a90,0x289aa8)}
    for k,t in values.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        assert measured(t,*metrics)[1]<=208
        if p in FIELDS:
            field=fixed_slot(src,p,t.encode('ascii'))
            out[p:p+len(field)]=field
    install(out,values)
    verify(src,out,values)
    assert not any(0x38aea0<=v<0x38aeb0 for v, in struct.iter_unpack('<I',src))
    # Pet name fragments are expanded to the full key before the lookup.
    for p,site,op in [(0x28ac78,0xe7d1c,0xc0602b0),(0x28ac90,0xe7d40,0xc041de8),
                      (0x28aca8,0xe7d54,0xc0602b0),(0x28acc0,0xe7d78,0xc041de8),
                      (0x28ace0,0xe7d8c,0xc0602b0),(0x28ace0,0xe7db0,0xc041de8),
                      (0x28acf0,0xe7dc4,0xc0602b0),(0x28ad00,0xe7de8,0xc041de8)]:
        assert string(src,p)==rows[f'ee:{p:06x}']['jp'].encode('cp932')
        assert u32(src,site)==0x24a50000+((p-256)&65535)
        assert op in (u32(src,site-4),u32(src,site+4))
    assert u32(src,0xe7e50)==0xc1237fc and u32(src,0xe7e0c)==0x24460002
    records=load(TR/'reference/activity-keys.en.json')
    assert len(records)==30 and sum(len(v['sites']) for v in records.values())==66
    w=lambda i:u32(src,i)
    for k,item in records.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932') and item['en'].isascii()
        for site in item['sites']:
            x=int(site,16)
            op=w(x)
            reg=op>>21&31
            assert op>>26==9 and op&65535==(p-256)&65535
            assert 0x3c000000+(reg<<16)+((p+0xfff00+32768)>>16) in [w(i) for i in range(x-48,x,4)]
            ops={w(i) for i in range(x-4,x+104,4) if w(i)>>26==3}
            if p in (0x294768,0x294770,0x297ff8,0x298000):
                assert 0xc0675a0 in ops
            elif p in (0x293648,0x295448,0x298190):
                assert 0xc0602b0 in ops
            elif p in (0x2a4508,0x2a4518):
                assert 0xc05268c in ops
            elif p==0x295038:
                assert ops&{0xc059f50,0xc05ca40}
    # The selected training/food policy is stored in the event flags.
    assert w(0xea134)==0x27a600c0 and w(0xea138)==0xc058cf0
    assert w(0x14040c)==w(0x140434)==0xc09013c
    assert w(0x146628)==0xc056f24 and w(0x1597ac)==0xc051ab4
    return set(records)
