"""Verify the three indoor seat marks in each shop background."""
import argparse
from build import OUT,DATA,archive,slot,payload,unpack,readat,SRC
from burger_pennants import members,address
from read_background import decode

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    edits=members()
    assert set(edits)=={1170,1175,1180,1185,1190}
    with OUT.open('rb') as f:
        table=archive(f)
        for i,d in edits.items():
            old=slot(i)
            changed={p for p,(u,v) in enumerate(zip(old,d,strict=True)) if u!=v}
            counts=[]
            for x,y,w,h in [(517,53,5,5),(672,72,6,8),(790,87,8,9)]:
                count=0
                levels=[]
                for j in range(h):
                    for k in range(w):
                        p,base=address(x+k,y+j,896)
                        def color(v):
                            q=base+4*((v&231)|((v&8)<<1)|((v&16)>>1))
                            return old[q:q+4]
                        assert color(old[p])[3]==color(d[p])[3]
                        levels.append(color(d[p])[0])
                        if p in changed:
                            changed.remove(p)
                            count+=1
                assert count>w*h//3 and max(levels)-min(levels)>15,(i,x,count,levels)
                counts.append(count)
            assert not changed
            e=table[i]
            packed=payload(e,d)
            assert len(packed)<=e.stored and unpack(packed,e)==d
            if args.preview:
                decode(d).save(SRC/f'flags-{i}.png')
            else:
                assert unpack(readat(f,DATA+e.offset,e.stored),e)==d
            print(i,counts,e.stored)
if __name__=='__main__':
    main()
