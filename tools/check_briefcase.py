"""Check CS125 and CS127 text, name assignments and inventory selections."""
from itertools import product
import argparse
import re
from build import (OUT, WORK, TR, VERSION, DATA, load, archive, readat, unpack,
                   measured, slot, rebuild, original, payload)
from compiled import sections, parse, SOCK_KEYS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    metrics=load(WORK/'ui'/f'build-{VERSION}.json')['metrics']
    english=load(TR/'campus.en.json')
    campus=load(TR/'campus.json')
    with OUT.open('rb') as disc, original().open('rb') as base:
        files=archive(disc)
        pristine=archive(base)
        def member(i):
            x=files[i]
            return unpack(readat(disc,DATA+x.offset,x.stored),x)
        for i,count in ((10132,13),(10134,105)):
            rows=[r for r in campus if r['id'].startswith(f'{i}:')]
            assert len(rows)==count
            changes=[]
            for r in rows:
                assert r['en']==english[r['id']]
                changes.append((r['offset'],r['jp'].encode('cp932'),r['en'].encode('cp932')))
            data=rebuild(slot(i),changes,True)
            pages={m[1]:m[2] for m in re.finditer(
                rb'(?ms)^(\d{3}):\r?\n(.*?)(?=^\d{3}:|\Z)',data)}
            if i==10132:
                assert b'<%125A and %125B>' in pages[b'005']
                assert b'<%125A seems convinced %125B>' in pages[b'006']
                assert b'<is dating them.>' in pages[b'006']
            else:
                assert b'<You sniffed %127A...>' in pages[b'002']
                assert b'<You put %127A in the case.>' in pages[b'004']
            if args.preview:
                x=pristine[i]
                packed=payload(x,data)
                x.length=len(data)
                assert unpack(packed,x)==data
            else:assert member(i)==data
        bank=member(10180)
    def program(data,index):
        _,a,b=next(t for t in sections(data,10180) if t[0]==index)
        return parse(data[a:b])
    detective=program(bank,149)
    assert detective[2].value==b'CS_125_001'
    results=[]
    for n,t in enumerate(detective):
        if t.value!=b'talk':continue
        assert [detective[n+i].value for i in (-12,-10,-6,-4)]==[
            b'set_txtchg',b'%125A',b'set_txtchg',b'%125B']
        results.append(tuple(detective[n+i].value for i in (-7,-1,2)))
    assert results==[(b'select1',b'select2',b'001_003'),(b'select1',b'select2',b'001_005'),
                     (b'select1',b'name1',b'001_005'),(b'select1',b'name1',b'001_006'),
                     (b'select2',b'name2',b'001_005'),(b'select2',b'name2',b'001_006')]
    names=[c['short'] for c in load(WORK/'glossary/characters.json')['characters']]
    lines=[s for k,s in english.items() if k.startswith('10132:') and '%125' in s]
    assert len(names)==22 and len(lines)==6
    def fit(text):
        assert len(text.strip('<>'))<=46 and measured(text,*metrics)[1]<=526,text
    for a,b in product(names,repeat=2):
        for line in lines:fit(line.replace('%125A',a).replace('%125B',b))
    socks=program(bank,150)
    old=program(slot(10180),150)
    items={x['jp'].encode('cp932'):x['en'].encode() for x in load(WORK/'glossary/items.json')['items']}
    labels={i:items[old[i].value] for i in SOCK_KEYS}
    assert [t.value for t in socks[74:96]]==[labels[i] for i in sorted(labels)]
    for start in (219,743):
        for index in range(22):
            p=start+15*index
            assert socks[p].source==73 and socks[p+2].value==str(index).encode()
    for n,code in ((593,b'001_002'),(1085,b'001_004')):
        assert [socks[n+i].value for i in (0,2,5,6,8)]==[
            b'set_txtchg',b'%127A',b'socks',b'talk',code]
        p=max(i for i in range(n) if socks[i].value==b'select_str')
        assert socks[p-2].value==b'socks'
        assert not any(socks[q].opcode==155 and socks[q].flags==4 and
                       socks[q+1].value==b'socks' for q in range(p,n))
    assert socks[1094].opcode==46 and socks[1273].value==b'del_item'
    for p,i in zip(range(1097,1273,8),sorted(labels),strict=True):
        assert socks[p].opcode==47 and socks[p+7].opcode==49
        assert (socks[p+1].value,socks[p+5].value,socks[p+6].value)==(
            labels[i],b'socks',old[i].value)
    exchanges=[s for k,s in english.items() if k.startswith('10134:') and '%127A' in s]
    assert len(exchanges)==2
    for line,label in product(exchanges,labels.values()):fit(line.replace('%127A',label.decode()))
    print('Verified 118 rows, six detective paths, 484 name pairs and 44 sock substitutions')


if __name__=='__main__':main()
