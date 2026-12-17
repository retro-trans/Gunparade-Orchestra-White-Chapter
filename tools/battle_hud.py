"""Typeset PARTS2 labels inside their original sprite bounds."""
from ui_font import Atlas,validate,load,TR,WORK

def generate():
    a=Atlas(1531)
    assert (a.w,a.h)==(256,512) and a.colors[243][3]==0
    labels=load(TR/'graphics/battle-hud.en.json')
    terms=load(WORK/'ui/battle-hud-terms.json')
    cells={
        'status':(0,0,[64,64,64,48,48,64,64,64,64,64,64,65,65,65,32,32]),
        'orders':(0,287,[33,33]),
        'fault':(67,252,[36]),
        'upper':(67,104,[47,62,62,62,62,50,51,59,62]),
        'single':(0,257,[48]),
        'left':(0,374,[61,49,62,50,55,62,40,62]),
        'right':(64,374,[62,62,37,53,62,60,61,49])}
    assert labels.keys()==terms.keys()==cells.keys()
    for group,(x,y,widths) in cells.items():
        style='white' if group in ('status','orders','fault') else 'genju'
        for j,(s,w,term) in enumerate(zip(labels[group],widths,terms[group],strict=True)):
            assert term and s and s.isascii()
            a.put(s,x,y+16*j,w,15 if group=='single' else 16,243,style,center=True)
    return a

if __name__=='__main__':
    from build import original,archive,payload,unpack,dump
    a=generate()
    with original().open('rb') as f:x=archive(f)[a.i]
    validate(a,unpack(payload(x,a.encode()),x))
    dump(WORK/'ui/battle-hud-preview.json',a.regions)
    print(x.name,len(a.regions),x.stored)
