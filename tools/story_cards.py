"""Typeset TUFF story captions in place using each texture's own palette."""
import struct
from PIL import Image,ImageFilter
from font import slot
from gpo import TR,load,SRC
from ui_font import typeset

def records(data):
    table=struct.unpack_from('<I',data,48)[0]
    count=struct.unpack_from('<I',data,table)[0]
    for j in range(count):
        _,_,start,size,_=struct.unpack_from('<5I',data,table+4+j*20)
        w,h,_,kind,n=struct.unpack_from('<5I',data,start+16)
        assert kind==13 and n in (16,256)
        assert size==48+w*h//(2 if n==16 else 1)+4*n
        yield j,start+44,w,h,n

def render(member,labels,preview=False):
    data=bytearray(slot(member))
    found=set()
    images=[]
    for j,p,w,h,n in records(data):
        if str(j) not in labels:continue
        found.add(str(j))
        end=p+w*h//2
        assert n==16
        palette=list(struct.iter_unpack('4B',data[end+4:end+68]))
        clear=min(range(n),key=lambda k:palette[k][3])
        outline=palette[clear][3]==0
        assert max(c[0] for c in palette)>230
        lines=labels[str(j)].splitlines()
        row=h/len(lines)
        mask=Image.new('L',(w,h))
        for y,line in enumerate(lines):
            pixels,dw,dh=typeset(line,w-8,min(22,int(row)-4),1.1)
            top=round((y+.5)*row-dh/2)
            for v,scan in enumerate(pixels):
                for u,a in enumerate(scan):
                    mask.putpixel(((w-dw)//2+u,top+v),round(255*a))
        opaque=[k for k,c in enumerate(palette) if c[3]==128]
        black,gray,white=[min(opaque,key=lambda k:abs(palette[k][0]-v)) for v in (0,128,255)]
        levels=(black,gray,white)
        ramp=[min(levels,key=lambda k:abs(palette[k][0]-a)) for a in range(256)]
        idx=mask.point(ramp)
        if outline:
            edge=mask.filter(ImageFilter.MaxFilter(5)).point(lambda a:black if a>=64 else clear)
            idx=Image.composite(idx,edge,mask.point(lambda a:255 if a>=64 else 0))
        raw=idx.tobytes()
        data[p:end]=bytes(a|(b<<4) for a,b in zip(raw[::2],raw[1::2]))
        if preview:
            idx.putpalette(bytes(c for r,g,b,a in palette for c in (r,g,b,min(255,a*2))),'RGBA')
            images.append(idx.convert('RGBA'))
    assert found==labels.keys()
    if preview:
        sheet=Image.new('RGB',(640,sum(im.height+6 for im in images)),'#555555')
        y=0
        for im in images:
            sheet.paste(im,((640-im.width)//2,y),im)
            y+=im.height+6
        sheet.save(SRC/f'bg-story{member}.png')
    return bytes(data)

def generate(preview=False):
    return {int(i):render(int(i),labels,preview) for i,labels in
            load(TR/'graphics/story-cards.en.json').items()}

if __name__=='__main__':
    from build import original,archive,payload,unpack
    with original().open('rb') as f:
        entries=archive(f)
        for i,data in generate(True).items():
            assert unpack(payload(entries[i],data),entries[i])==data
            print(i,'round trip OK')
