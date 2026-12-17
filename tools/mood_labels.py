"""Render English mood indicators using LK_M's existing indexed colors."""
from ui_font import Atlas, typeset, load, TR, WORK, slot, validate

def generate():
    assert b'/LK_M\r\n\tcellSize\t60,60' in slot(11)
    labels=load(TR/'graphics/moods.en.json')
    assert len(labels)==len(load(WORK/'ui/mood-terms.json'))==8
    a=Atlas(11165)
    assert (a.w,a.h)==(120,240)
    for j,label in enumerate(labels):
        x,y=j%2*60,j//2*60
        mask,w,h=typeset(label,46,17,1.05)
        dx,dy=(60-w)//2,(60-h)//2
        a.regions.append(dict(text=label,rect=[x,y,60,60],ink=[x+dx,y+dy,w,h]))
        def pixel(u,v):return a.pixels[(v+y)*a.w+x+u]
        top,bottom=[a.colors[pixel(14,v)] for v in (14,44)]
        edge=tuple(round(c*.55) for c in bottom[:3])+(128,)
        def coverage(u,v):
            return mask[v-dy][u-dx] if dx<=u<dx+w and dy<=v<dy+h else 0
        for v in range(60):
            f=(v-14)/30
            fill=tuple(min(255,max(0,round(b+(e-b)*f))) for b,e in zip(top,bottom))
            for u in range(60):
                if (u-29.5)**2+(v-29.5)**2>26.5**2:continue
                t=coverage(u,v)
                outline=max(coverage(u+i,v+k) for i in (-1,0,1) for k in (-1,0,1))
                rgb=tuple(round(255*t+(1-t)*(outline*d+(1-outline)*c)) for c,d in zip(fill,edge))
                a.pixels[(y+v)*a.w+x+u]=a.nearest(rgb[:3]+(128,))
    return a

if __name__=='__main__':
    from build import original,archive,payload,unpack,dump
    with original().open('rb') as f:
        x=archive(f)[11165]
    a=generate()
    validate(a,unpack(payload(x,a.encode()),x))
    dump(WORK/'ui/mood-preview.json',a.regions)
    print(x.name,x.stored,'bytes verified')
