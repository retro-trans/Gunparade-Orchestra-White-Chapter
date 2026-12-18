"""Free mode event identifiers, UI fragments and non-text map references."""
import struct
from collections import defaultdict
import free_ui as f

def audit_routines(rows,values):
    from build import SRC,TR,load
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    w=lambda i:f.u32(src,i)
    records=load(TR/'reference/free-routines.en.json')
    assert len(records)==45 and values=={'free:0c0ec8':'Unknown'}
    assert w(0x900b8)==0xc116b70 and w(0x900bc)==0x24a541c8
    assert w(0x90070)==0xc1385c0
    allowed={
        'item':{0xc11d754,0xc11be88,0xc11da40},
        'schedule':{0xc118918},'flag':{0xc0404f0},'token':{0xc07460c},
        'action':{0xc058e20,0xc11cc94,0xc116d70,0xc11df5c,0xc11e744},
        'location':{0xc05a998,0xc116d70,0xc119420,0xc11cef8,0xc11df5c,0xc08a3d8,0xc0531c0},
        'role':{0xc05a174,0xc11d514,0xc059f50,0xc11fcf8,0xc061a54},
        'npc':{0xc116d70,0xc124870,0xc1266b4,0xc126704,0xc1267e0},
        'procurement':{0xc11b1e0},'stat':{0xc11a3e0},'page':{0xc116dc0},
        'blank':{0xc0838b4},'separator':{0xc11768c}}
    wrappers={0xc116b70,0xc116d8c,0xc116e84,0xc116ea0,0xc116da0,0xc051a58}
    sites=set()
    pointers=set()
    for k,r in records.items():
        p=rows[k]['offset']
        assert f.string(src,p)==rows[k]['jp'].encode('cp932')
        assert r['en'].isascii() and (r['sites'] or r['pointers'])
        for ref in r['pointers']:
            i=int(ref,16)
            assert w(i)==f.BASE+p
            pointers.add(i)
        for ref in r['sites']:
            i=int(ref,16)
            sites.add(i)
            op=w(i)
            reg=op>>21&31
            assert op>>26==9 and op&65535==(p+f.BASE)&65535
            assert 0x3c000000+(reg<<16)+((p+f.BASE+32768)>>16) in [w(x) for x in range(i-48,i,4)]
            call=next(w(x) for x in range(i-4,i+144,4) if w(x)>>26==3 and w(x) not in wrappers)
            assert call in allowed[r['kind']],ref
    assert len(sites)==98
    assert pointers==set(range(0xba080,0xba090,4))|set(range(0xbefe0,0xbf018,8))
    # Damage lookup feeds action 0x73. The seven role records are copied at startup.
    for i,op in [(0x16b30,0x2442d380),(0x16b74,0x2442d380),(0x16920,0xc11df5c),
                 (0x16930,0xc119248),(0x16934,0x24050073),(0x3eb7c,0x263122e0),
                 (0x3eb94,0xc04d232),(0x3ebdc,0x2e430007),(0x3ebe4,0x26310008),
                 (0x195ac,0xc11df5c),(0x195b8,0x24050012)]:
        assert w(i)==op,hex(i)
    # Static constructors follow the data region. Three adjacent string
    # objects are compared with the current location and selected by index.
    routes=load(TR/'reference/free-route-keys.en.json')
    assert routes=={'free:0bcb50':'School Route','free:0bcb58':'School Gate'}
    for j,p in enumerate((0xbcb50,0xbc2a8,0xbcb58)):
        i=0xc3a00+j*48
        assert w(i+16)==0x2484f320+j*12
        assert w(i+20)==0xc116b70 and w(i+24)==0x24a50000+((p+f.BASE)&65535)
        assert f.string(src,p)==rows[f'free:{p:06x}']['jp'].encode('cp932')
    assert w(0x23d10)==0x2610f320 and w(0x23d18)==0xc1176c8
    assert w(0x23d2c)==0x2a220003 and w(0x23d34)==0x2610000c
    assert w(0x23dd4)==0x24040003 and w(0x23dec)==0x2442f320
    return set(records)|set(routes)

def audit_free_events(rows,values,metrics):
    from build import SRC,TR,load,measured
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    w=lambda i:f.u32(src,i)
    key=lambda p:f'free:{p:06x}'
    records=load(TR/'reference/free-event-keys.en.json')
    offsets={rows[k]['offset']:item for k,item in records.items()}
    assert len(records)==len(offsets)==136
    sites=defaultdict(list)
    pointers=defaultdict(list)
    for n,(op,) in enumerate(struct.iter_unpack('<I',src)):
        i=n*4
        if op-f.BASE in offsets:pointers[op-f.BASE].append(hex(i))
        if i>=0xba000 or op>>26 not in (9,13,25):continue
        for j in range(i-4,max(0,i-52),-4):
            hi=w(j)
            if hi>>16!=0x3c00+(op>>21&31):continue
            p=((hi&65535)<<16)+(op&65535)-f.BASE
            if op&32768 and op>>26!=13:p-=65536
            if p in offsets:sites[p].append(hex(i))
            break
    allowed={
        'compare':{0xc116d70},
        'schedule':{0xc117948,0xc11d514},
        'action':{0xc119420,0xc11df5c},
        'event':{0xc05268c,0xc058e20,0xc11d8f8,0xc11d924,0xc11d994,0xc11d9d8},
        'flag':{0xc0520d8,0xc0520f8,0xc05268c,0xc05270c,0xc058de4,0xc058e20,0xc058f00,0xc11df5c},
        'training':{0xc0404f0,0xc051ab4},
        'stat':{0xc0404f0,0xc051ab4,0xc051e3c,0xc051ea8,0xc051ee0,0xc051f50,
                0xc116d70,0xc11768c,0xc1176c8,0xc11a2dc,0xc11e4fc}}
    wrappers={0xc116b70,0xc116d8c,0xc116e84,0xc116ea0,0xc116da0,0xc051a58}
    for p,item in offsets.items():
        assert f.string(src,p)==rows[key(p)]['jp'].encode('cp932')
        assert item['sites']==sites[p] and item['pointers']==pointers[p]
        assert (sites[p] or pointers[p]) and item['en'].isascii()
        kind=item['kind']
        for site in sites[p]:
            x=int(site,16)
            if kind=='drive':
                assert w(x-4)==0xc116d8c
                if x!=0xd74c:assert w(x+4)==0x10000000+(0xd750-x-8)//4
                continue
            if x in (0x21cec,0x1f5a8):
                assert (p,x) in ((0xbc128,0x21cec),(0xbc170,0x1f5a8))
                assert w(x+44 if x==0x21cec else x+8) in wrappers
                continue
            call=next(w(j) for j in range(x-4,x+108,4) if w(j)>>26==3 and w(j) not in wrappers)
            assert call in allowed[kind],(site,kind,hex(call))
    assert sum(map(len,sites.values()))==314 and sum(map(len,pointers.values()))==16
    for i,op in {0xd540:0xc116d70,0xd5d8:0xc116d70,0xd754:0xc051ab4,0xd788:0x2a420008,
                 0x16730:0x2442d370,0xa6df8:0x2610e150,0xa6e0c:0xc1176c8,
                 0x23134:0xc1176c8,0xaf208:0xc11768c,0xaf20c:0x24c65d30,0xaf214:0xc080564,
                 0xaf288:0x1000ffdd,0xaf28c:0x3c060051}.items():assert w(i)==op,hex(i)
    assert values=={key(0xc1ab8):'+',key(0xc1ad0):'-',key(0xc2a30):"'s spot"}
    for x in (0x96f00,0x96f90,0x970e8):
        assert w(x)==(0x24a54dd0 if x==0x970e8 else 0x24a54db8)
        assert w(x+4)==0xc11e744 and w(x+52)==0xc068a00
    assert measured('Hard-Boiled Penguin'+values[key(0xc2a30)],*metrics)[1]<=526
    # These candidates decode the pointer words themselves as Shift JIS.
    words={0xba7a8,0xba7c8,0xba7cc,0xba7ec,0xba7f0,0xba810,0xba814,0xba97c,0xba99c,0xba9a0,0xba9c0}
    assert words<={f.MAP+36*j+k for j in range(27) for k in (0,32)}
    for i in words:
        assert f.ROOM_LO<=w(i)-f.BASE<f.ROOM_HI
    assert w(0xbbaf8)==f.BASE+0xbbae8 and f.string(src,0xbbae8)==b'std::exception'
    # Home is inserted into the display vector. Selection reads a separate
    # table at 0x50e180 + 20 * index, independent of the displayed string.
    home=key(0xc2940)
    assert records[home]==dict(en='Home',kind='schedule',sites=['0xadb20'],pointers=[])
    assert w(0xadb1c)==0xc116b70 and w(0xadb44)==0xc117948
    assert [w(i) for i in range(0xadea8,0xadec4,4)]==[
        0x51880,0x3c020051,0x651821,0x2442e180,0x31880,0x431021,0x8c450000]
    print('Free events',len(records)-1,'keys, 12 non-text addresses and three UI fragments')
    return (set(records)-{home})|{key(i) for i in words|{0xbbaf8}}
