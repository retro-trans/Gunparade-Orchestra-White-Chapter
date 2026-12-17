"""Timetable text within the retail grid, preserving all printed times."""
from ui_font import Atlas, load, TR, WORK, validate

def generate():
    a=Atlas(331)
    assert (a.w,a.h)==(480,320)
    labels=load(TR/'graphics/schedule.en.json')
    source=load(WORK/'ui/schedule-terms.json')
    terms={}
    for key in labels:
        for jp,en in zip(source[key],labels[key],strict=True):
            for original,translation in (zip(jp,en,strict=True) if isinstance(jp,list) else [(jp,en)]):
                assert terms.setdefault(original,translation)==translation
    assert terms[None] is None
    cols=[125,184,244,303,363,422]
    for x,s in zip(cols,labels['days'],strict=True):
        a.put(s,x,4,55,22,2,center=True)
    for i,row in enumerate(labels['classes']):
        y=30+i*62
        a.put(labels['periods'][i],8,y+2,109,22,3,center=True)
        if i<4:a.put(labels['breaks'][i],8,y+42,109,17,2,center=True)
        for j,(x,s) in enumerate(zip(cols,row,strict=True)):
            if s:
                a.put(s,x,y+1,55,37,j%2,'white',center=True)
    return a

def mission_summary():
    a=Atlas(1625)
    assert (a.w,a.h)==(256,256)
    labels=load(TR/'graphics/mission-summary.en.json')
    assert len(labels)==len(load(WORK/'ui/mission-summary-terms.json'))==9
    for j,(text,width) in enumerate(zip(labels,[90,66,114,114,170,98,90,90,90],strict=True)):
        y=j*26
        assert all(not any(a.pixels[v*256+width:(v+1)*256]) for v in range(y,y+26))
        a.put(text,0,y,width,26,0)
    return a

if __name__=='__main__':
    from build import original, archive, payload, unpack, dump
    with original().open('rb') as f:entries=archive(f)
    for a,key in [(generate(),'schedule'),(mission_summary(),'mission-summary')]:
        x=entries[a.i]
        validate(a,unpack(payload(x,a.encode()),x))
        dump(WORK/'ui'/f'{key}-preview.json',a.regions)
        print(x.name,len(a.regions),x.stored)
