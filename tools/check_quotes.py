"""Check both installed ASCII sheets against the previous proportional font."""
import struct
from build import OUT,WORK,VERSION,DATA,archive,unpack,readat,font,load

def main():
    metrics=load(WORK/'ui'/f'build-{VERSION}.json')['metrics']
    with OUT.open('rb') as disc:
        entries=archive(disc)
        for i,widths in zip((9128,9129),metrics,strict=True):
            e=entries[i]
            data=unpack(readat(disc,DATA+e.offset,e.stored),e)
            old,original=font(i)
            assert widths==original and len(old)==len(data)
            w,h=struct.unpack_from('<HH',old,36)
            cw,ch=w//16,h//6
            allowed=set()
            for n,count in ((2,2),(7,1)):
                shape=[]
                for y in range(ch):
                    p=64+(y*w+n*cw)//2
                    allowed.update(range(p,p+cw//2))
                    row=[(data[p+x//2]>>(4*(x%2)))&15 for x in range(cw)]
                    assert not any(row[widths[n]-1:])
                    if any(row):shape.append(row)
                assert len(shape)==(6 if ch==18 else 7)
                assert all(row[:3]==row[:3][::-1] and row[1]>0 for row in shape)
                for row in shape:
                    if count==2:
                        offset=4 if ch==18 else 5
                        assert row[:3]==row[offset:offset+3]
                        assert not any(row[3:offset]+row[offset+3:])
                    else:assert not any(row[3:])
            changes={p for p,(a,b) in enumerate(zip(old,data)) if a!=b}
            assert changes and changes<=allowed
            print(e.name,len(changes),'changed bytes, all advances preserved')

if __name__=='__main__':
    main()
