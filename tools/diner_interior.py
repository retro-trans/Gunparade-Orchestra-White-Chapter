"""Compile the legible portions of the diner wall lettering."""
import struct
from cafeteria_signs import address,FONT
from gpo import WORK,TR,load
from font import slot
from ui_font import typeset

def members():
    spec=load(WORK/'ui/diner-interior.json')
    labels=load(TR/'graphics/diner-interior.en.json')
    assert labels['diner'] in load(TR/'locations.en.json').values()
    member=spec['member']
    data=slot(member)
    magic,w,h,n=struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==spec['size'] and len(data)==64+n*5120
    out=bytearray(data)
    palettes={}
    def palette(base):
        if base not in palettes:
            def color(k):
                p=base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
                return data[p:p+4]
            palettes[base]=[color(k) for k in range(256)]
        return palettes[base]
    def sample(x,y):
        p,b=address(x,y,w)
        return palette(b)[data[p]]
    def draw(rect,mask,ink,poster=False):
        x,y,width,height=rect
        for j in range(height):
            start=x+(3-j//10 if poster else 0)
            assert 0<start<start+width<w
            a,b=sample(start-1,y+j),sample(start+width,y+j)
            for k in range(width):
                p,base=address(start+k,y+j,w)
                colors=palette(base)
                alpha=colors[data[p]][3]
                v=mask.get((k,j),0)
                rgb=[round((1-v)*(l*(width-k)+r*(k+1))/(width+1)+v*t)
                     for l,r,t in zip(a,b,ink)]
                def distance(c):
                    return sum((u-z)**2 for u,z in zip(c,rgb)) if c[3]==alpha else 10**6
                out[p]=min(range(256),key=lambda i:distance(colors[i]))
    glyphs=dict(FONT,C='74447',Y='55222')
    for key,*rect in spec['menu']:
        label=labels[key]
        mask={}
        for i,c in enumerate(label):
            for j,line in enumerate(glyphs[c]):
                for bit in range(3):
                    if int(line)&(4>>bit):
                        for z in range(2):
                            mask[rect[2]//2+4-j*2+z,rect[3]-4*len(label)+4*i+bit]=.93
        draw(rect,mask,(126,52,24))
    name=labels['diner'].upper()
    mask={}
    for pair in range(4):
        rows=typeset(name[2*pair:2*pair+2],33,23,1.2)[0]
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                mask[(spec['poster'][2]-len(row))//2+k,4+pair*28+j]=min(1,v*1.1)
    draw(spec['poster'],mask,(65,67,149),True)
    return {member:bytes(out)}
