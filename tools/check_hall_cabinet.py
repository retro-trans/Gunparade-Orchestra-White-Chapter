"""Verify changed bounds and archive round trips for the five hall variants."""
import argparse
from build import OUT,DATA,archive,slot,payload,unpack,readat,SRC
from hall_cabinet import members,address
from read_background import decode

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    edits=members()
    assert set(edits)=={571,575,579,583,587}
    with OUT.open('rb') as f:
        table=archive(f)
        for i,d in edits.items():
            old=slot(i)
            changed={p for p,(u,v) in enumerate(zip(old,d,strict=True)) if u!=v}
            count=len(changed)
            for y in range(254,268):
                for x in range(31,91):
                    p,base=address(x,y,704)
                    def alpha(v):
                        return old[base+4*((v&231)|((v&8)<<1)|((v&16)>>1))+3]
                    assert alpha(old[p])==alpha(d[p])
                    changed.discard(p)
            assert not changed and count>200
            entry=table[i]
            packed=payload(entry,d)
            assert len(packed)<=entry.stored and unpack(packed,entry)==d
            if args.preview:
                decode(d).save(SRC/f'hall-{i}.png')
            else:
                assert unpack(readat(f,DATA+entry.offset,entry.stored),entry)==d
            print(i,count,entry.stored)

if __name__=='__main__':
    main()
