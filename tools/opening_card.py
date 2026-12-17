"""Localize the indexed War Log chapter card in D01-K1.TUFF."""
import struct
from PIL import Image, ImageFilter
from font import slot
from gpo import TR, load
from ui_font import typeset

def render():
    data=bytearray(slot(11073))
    kind,_,start,size,_=struct.unpack_from('<5I',data,556+8*20)
    assert (kind,start,size)==(21,620776,152112)
    assert struct.unpack_from('<5I',data,start+16)==(472,320,12,13,256)
    pixels=start+44
    palette=pixels+472*320+4
    colors=list(struct.iter_unpack('4B',data[palette:palette+1024]))
    # Linear CLUT. Use the existing white alpha ramp for the lettering.
    ramp=[min(range(256),key=lambda i:sum((255-c)**2 for c in colors[i][:3])
              + (2*colors[i][3]-a)**2) for a in range(256)]
    assert colors[ramp[0]][3]==0
    def put(x,y,a):
        data[pixels+y*472+x]=ramp[a]
    def label(text,cx,cy,width,height):
        bitmap,w,h=typeset(text,width,height,1.05)
        mask=Image.new('L',(w+12,h+12))
        for y,row in enumerate(bitmap):
            for x,v in enumerate(row):
                mask.putpixel((x+6,y+6),round(v*255))
        glow=mask.filter(ImageFilter.GaussianBlur(1.7))
        for y in range(h+12):
            for x in range(w+12):
                a=min(255,mask.getpixel((x,y))+glow.getpixel((x,y)))
                if a:put(cx-w//2+x-6,cy-h//2+y-6,a)
    for left,top,right,bottom in [(205,0,252,120),(157,284,350,311),
                                  (161,281,197,284),(300,281,345,284)]:
        for y in range(top,bottom):
            for x in range(left,right):put(x,y,0)
    names=load(TR/'graphics/extra.en.json')
    first,second=names['chapterTitles'][0].split()
    label(first,228,39,84,21)
    label(second,228,67,84,21)
    label(names['chapterSubtitles'][0],307,297,292,18)
    return bytes(data)
