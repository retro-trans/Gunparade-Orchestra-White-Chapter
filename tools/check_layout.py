"""Read-only checks of caption layout, UI references and reviewed coverage."""
from build import *

def check_training(metrics,translations):
    from compiled import parse,sections
    src=slot(10180)
    with OUT.open('rb') as f:
        x=archive(f)[10180]
        dst=unpack(readat(f,DATA+x.offset,x.stored),x)
    def programs(bank):
        return {n:[t.value.decode('cp932') if t.value else '' for t in parse(bank[a:b])]
                for n,a,b in sections(bank,10180) if n in (90,91,92,100,101)}
    before,after=programs(src),programs(dst)
    widest=menus=cases=0
    for n in (90,91,92):
        a,b=before[n],after[n]
        choices=[]
        times=()
        for j,v in enumerate(a):
            if v=='select5':
                choices.extend(j+k for k in (7,9,11,13,15))
                assert len({b[k] for k in choices})==len(choices)
                assert all(b[k] and b[k].isascii() for k in choices)
                menus+=1
            if v=='time_list' and not times:
                times=[b[j+k] for k in (6,16,26,36)]
                assert len(set(times))==4
            if v=='select_str' and choices and a[j+1] and not a[j+1].isascii():
                assert [k for k in choices if a[k]==a[j+1]]==[k for k in choices if b[k]==b[j+1]]
            if v!='yes_str' or a[j+7]!='way_str':continue
            assert len(choices)==10 and len(times)==4 and b[j+11]=='select_str'
            for k in choices:
                for duration in times:
                    s=b[j+6]+b[k]+b[j+8]+b[j+9]+duration+b[j+12]
                    widest=max(widest,measured(s,*metrics)[1])
                    cases+=1
            choices=[]
            times=()
        assert not choices
    assert menus==54 and cases==1080 and widest<=526,(menus,cases,widest)
    print(menus,'training menus,',cases,'confirmations, max pixels',widest)
    for n,member in ((100,'10036:'),(101,'10037:')):
        template,=[s for k,s in translations.items() if k.startswith(member) and '%146A' in s]
        for i in (9,10,11,12,13,15,16,17,18,21,22,23,24):
            assert measured(template.replace('%146A',after[n][i]),*metrics)[1]<=526

def main():
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    translations={key:text for folder in (TR,TR/'scripts')
                  for f in folder.glob('*.en.json') for key,text in disc_export(f).items()}
    assert set(translations)==set(meta['widths'])|set(meta['deferred'])
    check_training(meta['metrics'],translations)
    assert not set(meta['widths']).intersection(meta['deferred'])
    for table in meta['metrics']:
        assert table[ord('i')-32]<table[ord('W')-32]
        assert all(0<x<=12 and x%2==0 for x in table)
    w=meta['metrics'][1]
    captions=load(TR/'opening.en.json')
    sizes=[]
    for key,text in captions.items():
        formatted=wrap_caption(text,w)
        assert formatted.replace('/n',' ')==text.replace('/n',' ')
        assert formatted.count('▽')==text.count('▽')
        lines=formatted.rstrip('▽').split('/n')
        assert len(lines)<=10,key
        for line in lines:
            pixels=sum(w[ord(c)-32] for c in line)
            assert pixels<=452 and len(line)<=46,(key,line)
            sizes.append((pixels,len(line),len(lines)))
        if key=='11076:0007f0':
            assert "The 'shell' was/n" in formatted
            print(key,ascii(formatted))
    screens=load(WORK/'ui/screens.json')
    regions=load(WORK/'ui/graphic-labels.json')
    terms=load(WORK/'ui/graphic-terms.json')
    english=load(ui_font.LABELS)
    assert terms.keys()-{'suffixes'}==english.keys()
    for k,v in english.items():
        if isinstance(v,list):
            assert [s is None for s in terms[k]]==[s is None for s in v]
        else:assert isinstance(terms[k],str) and terms[k]
    for i,asset in ui_font.assets().items():
        assert regions[str(i)]==asset.regions
    for s in screens['screens']:
        path=WORK/'ui'/s['file']
        assert path.read_bytes()==(WORK/'ui/runs'/s['state']/'screen.png').read_bytes()
        assert list(struct.unpack_from('>II',path.read_bytes(),16))==screens['frame']
        for area in s['areas']:
            ids=area.get('ids',[area['id']] if 'id' in area else [])
            graphics=area.get('graphics',[])
            assert (ids or graphics) and set(ids)<=translations.keys()
            for member,index,caption in graphics:
                assert 0<=index<len(regions[str(member)])
                assert regions[str(member)][index]['text']==caption and caption
            x,y,a,b=area['rect']
            assert 0<=x<x+a<=640 and 0<=y<y+b<=480
    print(len(captions),'captions. Max pixels, characters, lines:',*map(max,zip(*sizes)))
    print(len(screens['screens']),'matching screenshots and IDs')
if __name__=='__main__':main()
