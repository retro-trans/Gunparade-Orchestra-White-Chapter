"""Compile paired capitals into the two vertical Hotateya signboards."""
import struct
from cafeteria_signs import address, FONT
from gpo import WORK,TR,load
from font import slot

def members():
    spec=load(WORK/'ui/hotateya.json')
    name=load(TR/'graphics/hotateya.en.json')['diner']
    assert name in load(TR/'locations.en.json').values() and len(name)==8
    return {m:compile_boards(slot(m),spec,name.upper()) for m in spec['members']}

def compile_boards(data,spec,name):
    magic,w,h,n=struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==spec['size'] and len(data)==64+n*5120
    glyphs=dict(FONT,H='55755',Y='55222')
    buf=bytearray(data)
    palettes={}
    def palette(base):
        if base not in palettes:
            def color(k):
                pos=base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
                return data[pos:pos+4]
            palettes[base]=[color(k) for k in range(256)]
        return palettes[base]
    for b in spec['boards']:
        width,height=b['width'],b['height']
        for j in range(height):
            x=b['x']+round(j*b['shift']/(height-1))
            y=b['y']+j
            def sample(xx):
                p,base=address(xx,y,w)
                return palette(base)[data[p]]
            left,right=sample(x-1),sample(x+width)
            line,gy=divmod(j*4,height)
            gy=gy*10//height-1
            for i in range(width):
                gx=(i-(width-14)//2)//2
                ink=False
                if 0<=gx<7 and gx!=3 and 0<=gy<7:
                    char=name[line*2+gx//4]
                    ink=int(glyphs[char][gy*5//7]) & (4>>(gx%4))
                rgb=[(l*(width-i)+r*(i+1))//(width+1) for l,r in zip(left,right)]
                if ink:
                    rgb[:3]=[round(v*f) for v,f in zip(rgb,(.14,.23,.42))]
                p,base=address(x+i,y,w)
                colors=palette(base)
                alpha=colors[data[p]][3]
                buf[p]=min((k for k,c in enumerate(colors) if c[3]==alpha),
                           key=lambda k:sum((a-b)**2 for a,b in zip(colors[k][:3],rgb)))
    return bytes(buf)
