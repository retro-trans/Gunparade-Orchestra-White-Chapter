"""Validate the status panel against the free mode overlay."""
import free_ui as f

def audit_status(rows,values,metrics):
    from build import SRC,TR,WORK,load,measured
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    w=lambda i:f.u32(src,i)
    key=lambda p:f'free:{p:06x}'
    ref=load(TR/'reference/status-fields.en.json')
    profile={rows[k]['jp']:t for k,t in load(TR/'reference/profile-fields.en.json').items()}
    # Verify the ten stat keys copied to stack slots and the twenty skills.
    offsets=[w(i)-f.BASE for i in range(0xb7530,0xb7558,4)]
    loads={w(i)&65535 for i in range(0x1a80,0x1b10,4) if w(i)>>26==49}
    assert set(range(0xa830,0xa858,4))<=loads
    assert [w(i) for i in (0x19e8,0x1ca4,0x1cb8,0x1d04,0x1d10)]==[
        0x27b60080,0x8ec50000,0xc051dc0,0x2a63000a,0x26d60004]
    def source(i):
        assert w(i)>>16==0x24a5
        return 0x500000+(w(i)&65535)-f.BASE
    skills=[source(i) for i in range(0x2c8c,0x2df4,4) if w(i)>>16==0x24a5]
    assert skills==list(range(0xbb4e0,0xbb580,8))
    assert w(0x2e44)==0xc051ab4 and w(0x2e54)==0x2aa20014
    offsets.extend(skills)
    for site,call in ((0x188c,0x18b0),(0x1958,0x1960),(0x307c,0x3094)):
        assert w(call)==0xc051ab4
        offsets.append(source(site))
    for p in offsets:
        assert ref[key(p)]==profile[rows[key(p)]['jp']]
    for site,op in ((0x350,0xc059f50),(0x28b8,0xc05268c),(0x69a0,0xc058e20)):
        assert op in [w(i) for i in range(site,site+52,4)]
        offsets.append(source(site))
    assert ref.keys()=={key(p) for p in offsets}
    assert source(0x2a34)==0xbb4d8 and w(0x2a64)==0xc05268c
    assert w(0x298c)==0xc116814 and w(0x6d80)==0x2442a980
    assert [w(i)&65535 for i in range(0x7970,0x79ac,12)]==[230,180,130,80,30]
    assert w(0x79b8)==0x2442a9a0
    assert [w(i) for i in (0x1c40,0xb3cb0,0xb3cc4)]==[0xc116b1c]*3
    assert f.refs(src,0xbb898,0xbb910)=={i:p for i,p in zip(f.STATUS_PTR,f.STATUS) if p!=0xbb4d8}
    assert values.keys()=={key(p) for p in f.STATUS}
    terms=load(WORK/'glossary/terms.json')['terms']
    for p in offsets+list(f.STATUS):
        assert f.string(src,p)==rows[key(p)]['jp'].encode('cp932')
    for p in f.STATUS[:6]:
        assert values[key(p)]==terms[rows[key(p)]['jp']]
        assert measured(values[key(p)],*metrics)[1]<=208
    assert [values[key(p)] for p in f.STATUS[6:]]==[f'[{c}]' for c in 'EDCBAS']
    print('Status panel',len(ref),'keys and',len(values),'labels')
    return set(ref)
