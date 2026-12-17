"""War status substitutions and battle report labels in SCPS-15104."""
from addresses import EE_FILE_BIAS as BIAS
from free_ui import string,u32,fixed_slot

MATCH=(0x2956f8,0x295700,0x2957f8,0x295800)
def key(p):
    return f'ee:{p:06x}'

def audit(rows,groups,metrics):
    from build import SRC,TR,load,measured
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda i:u32(src,i)
    def table(base,count):
        return [w(base+4*i)-BIAS for i in range(count)]
    status=table(0x26cfd0,5)
    ranks=table(0x26d270,6)
    results=table(0x277e40,5)
    missions=table(0x277e60,4)
    labels=groups['war-status.en.json']
    assert len(labels)==40
    dst=bytearray(src)
    edits=[]
    for k,t in labels.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        field=fixed_slot(src,p,t.encode('ascii'))
        dst[p:p+len(field)]=field
        assert string(dst,p)==t.encode('ascii')
        edits.append((p,len(field)))
        assert measured(t,*metrics)[1]<=170
    assert w(0x7bf40)==0x2442ced0 and w(0x7bf54)==0x8c450000
    assert [w(i) for i in (0x3f5c4,0x14a830,0x14b4e0,0x14c408)]==[0xc05ef88]*4
    assert [labels[key(p)] for p in status]==['Losing','Behind','Even','Ahead','Winning']
    for x,p in zip((0x14a844,0x14a85c,0x14ab10,0x14ab28),MATCH):
        assert w(x-4)==0xc04eda4 and w(x)==0x24a50000+((p+BIAS)&65535)
        for i in status:
            assert (string(src,p)==string(src,i))==(string(dst,p)==string(dst,i))
    for i in ranks+results+missions:
        assert string(dst,i)==labels[key(i)].encode('ascii')
    for start,end,base,count in ((0xad900,0xad958,0x26d270,6),(0x1c1e20,0x1c1e90,0x277e40,5),
                                 (0x1c1e20,0x1c1e90,0x277e60,4)):
        loads={w(i)&65535 for i in range(start,end,4) if w(i)>>26==49}
        assert {(base+BIAS+4*i)&65535 for i in range(count)}<=loads
    assert [labels[key(i)] for i in ranks]==list('SABCDE')
    for j,t in enumerate('SABC'):
        assert labels[key(0x2950a8+8*j)]==t and w(0x1424e0+76*j)==0xc04ee14
    assert w(0x1c1f54)==0xc0b1924 and w(0x1c65c8)==0xc04f3a4 and w(0x1c6600)==0x24060007
    for i,j in zip(results,table(0x277ea0,5)):
        assert labels[key(i)]==groups['result-screen.en.json'][key(j)]
        for p in missions:
            text=labels[key(p)]+labels[key(i)]
            assert text.count(' ')==1 and measured(text,*metrics)[1]<=234
    for x in (0x14b294,0x14b2ac,0x14b354,0x14b36c,0x14b3f0,0x14b408,0x14b420):
        assert w(x-4)==0xc056f24 and key(0x390000+(w(x)&65535)-BIAS) in labels
    assert w(0x172974)==0xc080564
    for x in (0x17e4d0,0x17e4e0,0x17e534,0x17e544,0x17e658,0x17e674):
        assert w(x)==0xc04d232
    assert labels[key(0x29a848)].endswith(' ')
    for p,n in edits:dst[p:p+n]=src[p:p+n]
    assert dst==src

    # Indexed character conversion pairs end with a double -1 sentinel.
    assert w(0xa1b5c)==0x24846d70 and w(0xa1b68)==0x24840008
    assert w(0x287268)==w(0x28726c)==0xffffffff
    for p in range(0x286e70,0x287268,8):
        assert 0x8000<=w(p)<=65535 and 0x8400<=w(p+4)<0x8800
    binary={key(i) for i in range(0x286e70,0x287268,4) if key(i) in rows}
    assert len(binary)==36
    # Animal feeding and treatment check the inventory names, at 52-byte strides.
    records=load(TR/'reference/battle-checks.en.json')
    items={rows[k]['jp']:t for k,t in load(TR/'status-names.en.json').items() if k.startswith('10199:')}
    for base,count in ((0x2999e0,12),(0x299ca0,4)):
        for j in range(count):
            k=key(w(base+52*j)-BIAS)
            assert records[k]['en']==items[rows[k]['jp']]
    assert w(0x299b80)==0x299990+BIAS
    assert w(0x17371c)==w(0x1738fc)==0xc04eda4 and w(0x173cf4)==0x24020004 and w(0x173d04)==0x2402000c
    assert w(0x548cc)==0xc09cedc and w(0x548fc)==0xc09ceec and w(0x54930)==0xc04f620
    assert w(0xc8f38)==0xc0723ac and w(0xc8f68)==0xc051d00
    assert w(0x1e27c4)==0xc04f620 and w(0x1e27d8)==0x2a220005
    assert len(records)==74
    for k,r in records.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        assert r['en'].isascii() and (r['sites'] or r['group']=='animal item')
        for site in r['sites']:
            x=int(site,16)
            assert w(x)==0x24a50000+((p+BIAS)&65535)
            ops={w(i) for i in range(x-4,x+100,4)}
            if r['group']=='cast':assert 0xc0b899c in ops
            elif r['group']=='lookup':assert ops&{0xc058f00,0xc05270c,0xc0520d8,0xc054a00,0xc04eda4}
            elif p in (0x2896e0,0x2896e8):assert 0xc0602b0 in ops
            elif 0xc8fb0<=x<0xca000:assert 0xc04ee14 in ops
            elif x in (0xc84ac,0xc85c8,0xc8524,0xc860c):assert 0xc04ee14 in ops
            else:assert ops&{0xc051ab4,0xc051e3c}
    print('War status',len(labels),'labels, 20 comparison cases, 20 report headings')
    return set(records)|binary|{key(0x299b80)}
