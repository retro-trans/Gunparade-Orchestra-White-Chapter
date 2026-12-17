"""Verify all 15 picture-story members on the installed disc."""
import struct
from build import OUT, TR, WORK, DATA, original, archive, readat, unpack, load
from story_cards import records, render

# Independently inventoried caption intervals, inclusive, in archive order.
RANGES=[(2,8),(8,25),(5,27),(2,20),(2,26),(4,30),(4,12),(2,22),
        (2,9),(2,14),(2,15),(2,12),(0,1),(2,5),(0,5)]

def main():
    labels=load(TR/'graphics/story-cards.en.json')
    assert set(map(int,labels))==set(range(11081,11110,2))
    count=0
    with original().open('rb') as src, OUT.open('rb') as dst:
        old,new=archive(src),archive(dst)
        for i,(first,last) in zip(range(11081,11110,2),RANGES,strict=True):
            entry=old[i]
            assert new[i]==entry
            a,b=[readat(f,DATA+entry.offset,entry.stored) for f in (src,dst)]
            p=0
            for _ in range(entry.blocks):
                assert a[p:p+8]==b[p:p+8]
                p+=abs(struct.unpack_from('<i',a,p)[0])
            assert not entry.blocks or p==entry.stored
            source=unpack(a,entry)
            result=unpack(b,entry)
            lines=labels[str(i)]
            assert set(map(int,lines))==set(range(first,last+1))
            assert result==render(i,lines)
            restored=bytearray(result)
            for j,p,w,h,n in records(source):
                if first<=j<=last:
                    assert n==16 and all(s.strip() for s in lines[str(j)].splitlines())
                    end=p+w*h//2
                    assert result[p:end]!=source[p:end]
                    assert len(set(result[p:end]))>3
                    restored[p:end]=source[p:end]
                    count+=1
            assert restored==source
    assert count==207
    print(count,'story captions verified. Art, palettes and block boundaries preserved.')

if __name__=='__main__':
    main()
