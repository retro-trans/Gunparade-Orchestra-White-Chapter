"""Character history substitutions, activities and inventory lookup checks."""
from collections import Counter
from addresses import EE_FILE_BIAS as BIAS
from free_ui import string,u32

def audit(rows,groups,metrics):
    from build import SRC,TR,load,measured
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda i:u32(src,i)
    key=lambda p:f'ee:{p:06x}'
    values=groups['life-history.en.json']
    acts=groups['free-activities.en.json']
    assert w(0x2b5e3c)==BIAS+0x53e30
    activity=set()
    for x in (0x53e9c,0x53ebc,0x53ed4,0x53f18,0x53f30,0x53f48):
        assert w(x-4)==0xc04ed60 and w(x)>>16==0x24a5
        p=0x380000+(w(x)&65535)-BIAS
        activity.add(p)
        assert values[key(p)]==next(t for k,t in acts.items() if rows[k]['jp']==rows[key(p)]['jp'])
    assert len(activity)==4
    # Two script substitutions return the age and the selected outcome.
    assert w(0xdc544)==0xc055594 and w(0xdc598)==0xc0555a8
    assert w(0x55784)==0x2442c870 and w(0x557cc)==0xc055588
    assert [w(i) for i in range(0x557d4,0x557ec,4)]==[
        0x1118c0,0x21080,0x712021,0x3c030037,0x42880,0x2463c880]
    ages=[w(0x26c970+4*j)-BIAS for j in range(4)]
    assert [values[key(i)] for i in ages]==['Age 6','Age 12','Age 15','Age 18']
    stages=[[w(0x26c980+36*j+4*n)-BIAS for n in range(9)] for j in range(4)]
    assert [sum(p!=0x281728 for p in stage) for stage in stages]==[4,5,9,6]
    assert not string(src,0x281728)
    history=set(ages)|{p for stage in stages for p in stage if p!=0x281728}
    assert len(history)==24 and values.keys()=={key(p) for p in activity|history}
    dst=bytearray(src)
    undo=[]
    order=sorted(activity|history)
    for p,end in zip(order,order[1:]+[0x282da8]):
        raw=string(src,p)
        assert raw==rows[key(p)]['jp'].encode('cp932')
        t=values[key(p)].encode('ascii')
        size=max(len(raw),len(t))+1
        assert p+size<=end and not any(src[p+len(raw):p+size])
        dst[p:p+size]=t.ljust(size,bytes(1))
        assert string(dst,p)==t
        undo.append((p,size))
    widths=[]
    for age,stage in zip(ages,stages):
        for p in stage:
            if p==0x281728:continue
            text=string(dst,age)+b' - '+string(dst,p)
            widths.append(measured(text.decode('ascii'),*metrics)[1])
    assert max(widths)<=526
    for p,size in undo:dst[p:p+size]=src[p:p+size]
    assert dst==src

    records=load(TR/'reference/inventory-events.en.json')
    sources=load(TR/'status-names.en.json')|load(TR/'locations.en.json')|load(TR/'reference/scene-keys.en.json')
    sources.update({k:t['en'] for k,t in load(TR/'reference/parameter-keys.en.json').items()})
    assert Counter(t['group'] for t in records.values())==dict(inventory=71,placement=28,
        condition=27,medal=18,hospital=3)
    assert {rows[k]['offset'] for k,t in records.items() if not t['source']}=={
        0x2828f8,0x282920,0x282958,0x282a90,0x282ab0,0x282ad0}
    for k,item in records.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        alias=item['source']
        if alias:
            assert item['en']==sources[alias]
            if p!=0x283f58:assert rows[k]['jp']==rows[alias]['jp']
        assert item['sites'] or item['pointers']
        for site in item['pointers']:assert w(int(site,16))==p+BIAS
        for site in item['sites']:
            x=int(site,16)
            assert w(x)==0x24a50000+((p+BIAS)&65535)
            if item['group']=='condition':
                assert any(w(i) in (0xc058cf0,0xc058de4,0xc058e20) for i in range(x,x+100,4))
            if item['group']=='hospital':assert w(x+52)==0xc052510
    # Twelve rows of five possible items, followed by seven item/stat tests.
    for i in range(0x26c780,0x26c870,4):assert records[key(w(i)-BIAS)]['source'].startswith('10199:')
    for j in range(7):
        for delta in (0,4):
            v=w(0x26c870+12*j+delta)
            if v:assert records[key(v-BIAS)]['source'].startswith('10199:')
    for x,op in {0x5338c:0x2463c680,0x533e4:0xc05498c,0x53878:0x2610c770,
                 0x53894:0xc054a00,0x538c0:0xc054a00,0x5391c:0x2a820007,
                 0x53230:0xc0519f8,0x5327c:0xc0519f8,0x53724:0xc0549c0}.items():
        assert w(x)==op
    for j in range(5):assert w(0x53058+72*j)==0xc072ab0
    for x in [0x60f98+104*j for j in range(15)]+[0x616dc]:
        assert w(x)==0xc05b6d8
        for delta in (48,32):
            assert w(x-delta)>>16==0x24a5
            assert records[key(0x380000+(w(x-delta)&65535)-BIAS)]['group']=='placement'
    for i in range(17):
        p=w(0x26caf0+4*i)-BIAS
        assert records[key(p)]['source']==key(w(0x26c690+4*i)-BIAS)
    for x in (0x66338,0x66558):
        assert w(x)==0x24a53e58 and w(x+24)==0x24a53ed8
        assert w(x-4)==0xc04eda4 and w(x+20)==0xc041de8
    assert w(0x66384)==w(0x665a4)==0xc05268c
    print('History and activities',len(values),'widest history sample',max(widths),'keys',len(records))
    return set(records)
