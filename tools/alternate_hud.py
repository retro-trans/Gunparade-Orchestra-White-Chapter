"""Map the 44 shared PARTS2 labels to the older TEXP1 palette."""
from packed_ui import records
from ui_font import Atlas,validate,slot,WORK,dump
from battle_hud import generate as primary

def generate():
    data=bytearray(slot(1534))
    items=list(records(bytes(data)))
    assert len(items)==5
    _,p,src=items[2]
    a=Atlas(2,embedded=src)
    b=primary()
    assert (a.w,a.h)==(b.w,b.h) and not a.half
    for r in b.regions:
        x,y,w,h=r['rect']
        keys=[v*a.w+u for v in range(y,y+h) for u in range(x,x+w)]
        if (x,y)==(67,252):
            # The earlier sheet has no fault indicator.
            assert all(a.colors[a.pixels[k]][3]==0 for k in keys)
            continue
        assert any(a.colors[a.pixels[k]][3] for k in keys)
        for k in keys:
            a.pixels[k]=a.nearest(b.colors[b.pixels[k]])
        a.regions.append(r)
    assert len(a.regions)==44
    encoded=a.encode()
    validate(a,encoded)
    data[p:p+len(src)]=encoded
    return bytes(data),a

if __name__=='__main__':
    from build import archive,original,unpack,payload
    data,a=generate()
    with original().open('rb') as f:x=archive(f)[1534]
    assert unpack(payload(x,data),x)==data
    dump(WORK/'ui/alternate-hud-preview.json',a.regions)
    print(x.name,len(a.regions),x.stored)
