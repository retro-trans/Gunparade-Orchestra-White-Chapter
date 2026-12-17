"""Check Hotateya edits and compression before disc integration."""
from build import OUT,DATA,archive,slot,payload,unpack,readat
from hotateya import members,address

def main():
    with OUT.open('rb') as disc:
        entries=archive(disc)
    edits=members()
    assert set(edits)=={1066,1070,1074,1078,1082,1089}
    for i,d in edits.items():
        old=slot(i)
        assert len(d)==len(old)
        changed={p for p,(a,b) in enumerate(zip(old,d)) if a!=b}
        counts=[]
        for x,y,w,h,shift in [(177,694,16,41,2),(252,684,19,47,5)]:
            count=0
            for j in range(h):
                for col in range(w):
                    p,base=address(x+col+round(j*shift/(h-1)),y+j,576)
                    if p in changed:
                        def alpha(k):
                            return old[base+4*((k&231)|((k&8)<<1)|((k&16)>>1))+3]
                        assert alpha(old[p])==alpha(d[p])
                        changed.remove(p)
                        count+=1
            assert count>100
            counts.append(count)
        assert not changed
        entry=entries[i]
        with OUT.open('rb') as disc:
            installed=readat(disc,DATA+entry.offset,entry.stored)
        assert unpack(installed,entry)==d
        raw=payload(entry,d)
        assert len(raw)<=entry.stored and unpack(raw,entry)==d
        print(i,counts,len(raw),entry.stored)
if __name__=='__main__':
    main()
