"""Check the installed War Log art and the captions that used to clip."""
from build import OUT, DATA, WORK, VERSION, TR, archive, readat, unpack, slot, load, wrap_caption
import opening_card

def main():
    widths=load(WORK/'ui'/f'build-{VERSION}.json')['metrics'][1]
    captions=load(TR/'opening.en.json')
    with OUT.open('rb') as disc:
        entries=archive(disc)
        def member(i):
            e=entries[i]
            return unpack(readat(disc,DATA+e.offset,e.stored),e)
        old,new=slot(11073),member(11073)
        assert new==opening_card.render() and len(old)==len(new)
        changed=[divmod(i-620820,472) for i,(a,b) in enumerate(zip(old,new)) if a!=b]
        assert all((0<=y<120 and 180<=x<276) or
                   (281<=y<313 and 150<=x<463) for y,x in changed)
        for lo,hi in [(0,120),(281,313)]:
            assert sum(lo<=y<hi for y,x in changed)>500
        print(len(changed),'chapter and subtitle pixels changed')
        for key in ('11076:000184','11076:00028a','11076:00061a','11078:0002f0'):
            text=wrap_caption(captions[key],widths).rstrip('▽')
            lines=text.split('/n')
            assert len(lines)<=10 and '%' not in text
            assert member(int(key[:5])).count(text.encode('ascii'))==1,key
            print(key,len(lines),lines[-1])

if __name__=='__main__':
    main()
