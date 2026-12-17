"""Check storefront masks, alpha, archive fit and optionally installed bytes."""
import argparse
from build import OUT,DATA,archive,slot,payload,unpack,readat,SRC
from burger_store import members,address,tiny
from read_background import decode

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    opened={1093,1098,1103,1108,1113}
    data=members()
    previous=members(rails=False)
    assert set(data)==opened|{1121,1129,1133,1137,1141,1145}
    with OUT.open('rb') as f:
        table=archive(f)
        for i,d in data.items():
            old=slot(i)
            assert len(old)==len(d)
            changed={k for k,(a,b) in enumerate(zip(old,d)) if a!=b}
            regions=[[(x,y) for x in range(619,638) for y in range(153,174)]]
            if i in opened:
                regions.append([(613+x,221+y-round(x/8)) for x in range(25) for y in range(8)])
            rail_pixels=set()
            gray=decode(d).convert('L')
            for x,y,width in ((452,362,39),(532,381,45)):
                origin=443 if x==452 else 521
                regions.append([(u,y+v+round((u-origin)*.24))
                                for u in range(x,x+width) for v in range(11)])
                rail_pixels.update(address(u,v,1024)[0] for u,v in regions[-1])
                for k,text in enumerate(('PEDESTRIAN','ZONE')):
                    rows=tiny(text)
                    dx=(width-len(rows[0]))//2
                    levels=[[],[]]
                    for r,row in enumerate(rows):
                        for c,ink in enumerate(row):
                            u=x+dx+c
                            levels[ink].append(gray.getpixel((u,y+6*k+r+round((u-origin)*.24))))
                    light,dark=[sum(v)/len(v) for v in levels]
                    assert light-dark>=20,(i,x,text,light,dark)
            diff={p for p,(a,b) in enumerate(zip(previous[i],d,strict=True)) if a!=b}
            assert diff and diff<=rail_pixels,i
            for region in regions:
                count=0
                for x,y in region:
                    p,base=address(x,y,1024)
                    if p in changed:
                        def alpha(k):
                            return old[base+4*((k&231)|((k&8)<<1)|((k&16)>>1))+3]
                        assert alpha(old[p])==alpha(d[p])
                        changed.remove(p)
                        count+=1
                assert count>45,(i,count)
            assert not changed,i
            entry=table[i]
            raw=payload(entry,d)
            assert len(raw)<=entry.stored and unpack(raw,entry)==d
            if args.preview:
                decode(d).save(SRC/f'store-{i}.png')
            else:
                assert unpack(readat(f,DATA+entry.offset,entry.stored),entry)==d
            print(i,len(regions),entry.stored)
if __name__=='__main__':
    main()
