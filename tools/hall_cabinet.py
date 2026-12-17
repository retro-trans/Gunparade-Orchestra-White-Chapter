"""Compile the entrance hall cabinet label with scene-specific enamel colors."""
import struct
from cafeteria_signs import address
from gpo import WORK,TR,load
from font import slot
from ui_font import typeset

def members():
    spec=load(WORK/'ui/hall-cabinet.json')
    label=load(TR/'graphics/hall-cabinet.en.json')['cabinet']
    rows=typeset(label,56,10)[0]
    return {i:compile_label(slot(i),spec,rows) for i in spec['members']}

def compile_label(data,spec,rows):
    magic,w,h,n=struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==spec['size'] and len(data)==64+n*5120
    x,y,width,height=spec['xywh']
    dx,dy=(width-len(rows[0]))//2,(height-len(rows))//2
    assert dx>=0 and dy>=0
    out=bytearray(data)
    def color(base,k):
        p=base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
        return data[p:p+4]
    def sample(u,v):
        p,b=address(u,v,w)
        return color(b,data[p])
    ink=min((sample(i,j) for i in range(39,82) for j in range(256,266)),key=lambda c:c[1])
    for i in range(width):
        a,b=sample(x+i,y-1),sample(x+i,y+height)
        for j in range(height):
            p,base=address(x+i,y+j,w)
            alpha=color(base,data[p])[3]
            v=0
            if dx<=i<dx+len(rows[0]) and dy<=j<dy+len(rows):
                v=min(1,rows[j-dy][i-dx]*1.45)
            rgb=[round((1-v)*(l*(height-j)+r*(j+1))/(height+1)+v*t)
                 for l,r,t in zip(a[:3],b[:3],ink)]
            def distance(k):
                c=color(base,k)
                return sum((u-z)**2 for u,z in zip(c,rgb)) if c[3]==alpha else 10**6
            out[p]=min(range(256),key=distance)
    return bytes(out)
