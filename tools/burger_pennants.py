"""Localize the seat counter on the three indoor pennants using a chair glyph."""
from cafeteria_signs import address
from gpo import WORK,TR,load
from font import slot
import struct

def members():
    spec=load(WORK/'ui/burger-pennants.json')
    glyph=load(TR/'graphics/burger-pennants.en.json')['symbol']
    assert len(glyph)==5 and all(len(line)==5 for line in glyph)
    return {i:compile_flags(slot(i),spec,glyph) for i in spec['members']}

def compile_flags(data,spec,glyph):
    magic,w,h,n=struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==spec['size'] and len(data)==64+n*5120
    out=bytearray(data)
    for x,y,width,height in spec['bounds']:
        base=address(x,y,w)[1]
        def color(k):
            p=base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
            return data[p:p+4]
        def sample(u,v):
            p,b=address(u,v,w)
            assert b==base
            return color(data[p])
        # Sample the adjacent zero through the same window tint.
        ink=max((sample(a,b) for a in range(x-5,x) for b in range(y,y+height)),
                key=lambda c:2*c[0]+c[1]-c[2])
        for i in range(width):
            top,bottom=sample(x+i,y-1),sample(x+i,y+height)
            for j in range(height):
                p,b=address(x+i,y+j,w)
                assert b==base
                alpha=color(data[p])[3]
                rgb=ink if glyph[round(4*j/(height-1))][round(4*i/(width-1))]=='1' else [
                    (v*(height-j)+z*(j+1))//(height+1) for v,z in zip(top,bottom)]
                def score(k):
                    c=color(k)
                    return sum((u-v)**2 for u,v in zip(c[:3],rgb)) if c[3]==alpha else 10**6
                out[p]=min(range(256),key=score)
    return bytes(out)
