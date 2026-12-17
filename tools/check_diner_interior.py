"""Check the diner poster and four visible menu fragments."""
import argparse
from build import OUT,DATA,archive,slot,payload,unpack,readat,SRC
from diner_interior import members,address
from read_background import decode

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    edits=members()
    assert set(edits)=={1197}
    old,d=slot(1197),edits[1197]
    changed={p for p,(u,v) in enumerate(zip(old,d,strict=True)) if u!=v}
    counts=[]
    for x,w,h in [(342,18,23),(448,11,24),(524,14,24),(580,12,22),(720,47,115)]:
        count=0
        for j in range(h):
            for k in range(w):
                p,base=address(x+k-(j//10 if x==720 else 0),j,768)
                if p in changed:
                    def alpha(v):
                        return old[base+4*((v&231)|((v&8)<<1)|((v&16)>>1))+3]
                    assert alpha(old[p])==alpha(d[p])
                    changed.remove(p)
                    count+=1
        assert count>w*h//3
        counts.append(count)
    assert not changed
    with OUT.open('rb') as f:
        entry=archive(f)[1197]
        packed=payload(entry,d)
        assert len(packed)<=entry.stored and unpack(packed,entry)==d
        if args.preview:
            decode(d).save(SRC/'diner-1197.png')
        else:
            assert unpack(readat(f,DATA+entry.offset,entry.stored),entry)==d
        print(1197,counts,entry.stored)

if __name__=='__main__':
    main()
