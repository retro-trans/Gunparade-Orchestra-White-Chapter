"""Compile exterior window and storefront type into indexed shopping street tiles."""
import struct
from cafeteria_signs import address, tiny
from gpo import WORK,TR,load
from font import slot

def members(rails=True):
    spec=load(WORK/'ui/burger-store.json')
    labels=load(TR/'graphics/burger-store.en.json')
    return {i:compile_store(slot(i),spec,labels,i in spec['open'],rails)
            for i in spec['open']+spec['closed']}

def compile_store(data,spec,labels,opened,rails=True):
    magic,w,h,n=struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==spec['size'] and len(data)==64+n*5120
    buf=bytearray(data)
    cache={}
    def color(base,k):
        pos=base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
        return data[pos:pos+4]
    def sample(x,y):
        p,base=address(x,y,w)
        return color(base,data[p])
    def paint(p,base,rgb):
        alpha=color(base,data[p])[3]
        token=base,rgb,alpha
        if token not in cache:
            def distance(k):
                c=color(base,k)
                return sum((r-s)**2 for r,s in zip(c,rgb)) if c[3]==alpha else 10**6
            cache[token]=min(range(256),key=distance)
        buf[p]=cache[token]
    for key in (['seats','shop'] if opened else ['seats']):
        x,y,width,height=spec[key]
        shop=key=='shop'
        rows=tiny(labels[key])
        scale=1 if shop else 2
        dx=(width-len(rows[0]))//2
        dy=(height-5*scale)//2
        assert min(dx,dy)>=0
        ink=(246,255,227) if shop else (243,216,31)
        for i in range(width):
            top=y-(round(i*spec['rise']/(width-1)) if shop else 0)
            a,b=sample(x+i,top-1),sample(x+i,top+height)
            for j in range(height):
                p,base=address(x+i,top+j,w)
                rgb=tuple((u*(height-j)+v*(j+1))//(height+1) for u,v in zip(a[:3],b[:3]))
                if dx<=i<dx+len(rows[0]) and dy<=j<dy+5*scale and rows[(j-dy)//scale][i-dx]:
                    rgb=ink
                paint(p,base,rgb)
    if not rails:return bytes(buf)
    for x,y,start,width,top in spec['rails']:
        # The two boards have different perspective and share a tilted baseline.
        def line(u):
            return y+round(u*spec['slope'])
        paper=[sample(x+u,line(u)+top+2) for u in (start+3,start+width-4)]
        face=tuple((a+b)//2 for a,b in zip(*paper))
        rows=[tiny(t) for t in labels['rail']]
        assert len(rows)==2 and all(len(r[0])<=width for r in rows)
        for u in range(start,start+width):
            for v in range(11):
                p,base=address(x+u,line(u)+top+v,w)
                row=rows[int(v>=6)]
                col=u-start-(width-len(row[0]))//2
                rgb=face[:3]
                if v!=5 and 0<=col<len(row[0]) and row[v%6][col]:
                    tone=(.78,.39,.37) if v<5 else (.32,.54,.64)
                    rgb=tuple(round(a*b) for a,b in zip(face,tone))
                paint(p,base,rgb)
    return bytes(buf)
