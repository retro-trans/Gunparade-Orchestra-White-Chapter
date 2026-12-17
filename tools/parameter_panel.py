"""Parameter viewer, class fields and lookup tables in SCPS-15104."""
from addresses import EE_FILE_BIAS as BIAS
from free_ui import string,fixed_slot,u32

def audit(rows,groups,metrics):
    from build import SRC,WORK,TR,load,measured
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda i:u32(src,i)
    key=lambda i:f'ee:{i:06x}'
    labels=groups['parameter-panel.en.json']
    ref=load(TR/'reference/parameter-keys.en.json')
    profile=groups['profile-classes.en.json']
    fields=load(TR/'reference/profile-fields.en.json')
    skills={rows[k]['jp']:t for k,t in fields.items()}
    names=[item['en'] for item in load(WORK/'glossary/characters.json')['characters']]
    def table(base,n):
        return [w(base+4*j)-BIAS for j in range(n)]
    classes=table(0x26c520,9)
    styles=table(0x26caa0,12)
    assert classes==list(range(0x281f58,0x281fa0,8))
    assert labels.keys()=={key(i) for i in classes+styles+[0x282ff8,0x283330]}
    assert labels.keys().isdisjoint(ref)
    for j,p in enumerate(classes):
        k=f'free:{0xc3580+8*j:06x}'
        assert rows[k]['jp']==rows[key(p)]['jp'] and labels[key(p)]==profile[k]
    assert w(0x47d6c)==0x2442c420 and w(0x47d7c)==0xc04ed60
    assert src.count((0xc051f18).to_bytes(4,'little'))==6
    for x in (0x57a58,0xdcb3c,0x1a6968,0x1b41a4,0x1b5a00,0x1b5e8c):
        assert w(x)==0xc051f18
        if x>=0x1a6968:assert w(x+12)==0xc0ae158 and w(x+16)==0x24050015
    assert w(0x57980)==0x2841000d and w(0x5799c)==0x2442c99c
    assert w(0x579a8)==0xc04d144 and w(0x579ac)==0x24a52f70
    assert w(0x57358)==0x24a52ef8 and w(0x58cfc)==0x24a53230
    assert w(0x58d30)==0x2a020014
    header=labels[key(0x283330)]
    assert header.endswith(chr(10)+' ') and len(header)==42
    assert len(set(header[j:j+2] for j in range(0,40,2)))==20
    dst=bytearray(src)
    for k,t in labels.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        field=fixed_slot(src,p,t.encode('ascii'))
        dst[p:p+len(field)]=field
        rendered=groups['stat-readouts.en.json']['ee:283070']%t if p in styles else t
        assert measured(rendered.splitlines()[0],*metrics)[1]<=(96 if p in classes else 526)
    for p in classes+styles+[0x282ff8,0x283330]:
        assert string(dst,p)==labels[key(p)].encode('ascii')
    # The parameter constructor registers each original key with a numeric ID.
    ids={}
    for i in range(0x41c00,0x44500,4):
        if w(i)!=0xc07320c:continue
        loads=[j for j in range(i-28,i,4) if w(j)>>16==0x24a5 and w(j-4)==0xc04ed60]
        if not loads:continue
        p=0x380000+(w(loads[-1])&65535)-BIAS
        if key(p) not in ref:continue
        n,=[w(j)&65535 for j in range(loads[-1],i,4) if w(j)>>16==0x2405]
        assert n not in ids
        ids[n]=p
    assert set(ids)=={10,12,13,14,15,*range(19,76)}-{65,70,74}
    assert w(0x50214)==0x2652c590 and w(0x50254)==0xc05268c and w(0x50294)==0x2a620011
    assert w(0x55054)==0x2631c830 and w(0x550cc)==0x2a420005 and w(0x550f0)==0x26d6c844
    assert w(0x5510c)==0x28630010 and w(0x552a8)==0xc05268c
    assert w(0x56ff8)==0x28610016 and w(0x57028)==0x2442c910 and w(0x57044)==0xc0520d8
    records={'stat':ids,'medal':dict(enumerate(table(0x26c690,17))),
             'event':dict(enumerate(table(0x26c930,16))),
             'character':dict(enumerate(table(0x26ca10,22)))}
    assert len(ref)==sum(map(len,records.values()))==114
    for kind,items in records.items():
        for n,p in items.items():
            entry=ref[key(p)]
            assert entry['index']==n and entry['kind']==kind and entry['en'].isascii()
            jp=rows[key(p)]['jp']
            assert string(dst,p)==jp.encode('cp932')
            if kind=='character':
                digits=''.join(c for c in jp if c.isdigit())
                assert entry['en']==f'{names[n]} {int(digits)} Flag'
            if kind=='stat' and n>=36:
                skill=rows[key(ids[36+(n-36)%20])]['jp']
                assert entry['en']==skills[skill]+(' Experience' if n>=56 else '')
    print('Parameter panel',len(labels),'labels and',len(ref),'lookup keys')
    return set(ref)
