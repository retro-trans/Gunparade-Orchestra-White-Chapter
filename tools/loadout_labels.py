"""Draw the status labels shared by the two equipment panels."""
from ui_font import Atlas, load, TR, WORK, slot, validate

def generate():
    captions=load(TR/'graphics/loadout.en.json')
    roles=load(TR/'graphics/extra.en.json')['roles']
    assert len(captions)==len(load(WORK/'ui/loadout-terms.json'))==3
    assert len(roles)==7
    for db in [11,15]:
        for j,size in enumerate([b'74, 20',b'38, 22',b'38, 22']):
            section=slot(db).split(b'/PTF_P0'+str(j).encode())[1].split(b'}')[0]
            assert b'\r\n\tcellSize\t'+size in section
    sheets={i:Atlas(i) for i in (11173,11174,11175)}
    for j,text in enumerate(captions):
        sheets[11173].put(text,0,j*20,74,20,0,center=True)
    for i,style in [(11174,'white'),(11175,'inactive')]:
        a=sheets[i]
        for j,text in enumerate(roles):
            a.put(text,38*j+2,2,34,18,0,style,center=True)
    return sheets

if __name__=='__main__':
    from build import original, archive, payload, unpack, dump
    with original().open('rb') as disc:
        entries=archive(disc)
    sheets=generate()
    for i,a in sheets.items():
        x=entries[i]
        validate(a,unpack(payload(x,a.encode()),x))
        print(i,x.name,x.stored)
    dump(WORK/'ui/loadout-preview.json',{str(i):a.regions for i,a in sheets.items()})
