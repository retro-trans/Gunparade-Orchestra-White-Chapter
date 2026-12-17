"""Verify the skill help table and match each replay to its highlighted grid cell."""
import re
from zipfile import ZipFile
from PIL import Image
from build import WORK,TR,OUT,archive,readat,DATA,unpack,load,dump

def main():
    with OUT.open('rb') as f:
        e=archive(f)[9310]
        d=unpack(readat(f,DATA+e.offset,e.stored),e)
    section=d.split(b'StsHelp\tskill {',1)[1].split(b'}',1)[0]
    rows=re.findall(rb'\bs(\d\d)\s+"([^"]+)"\s*,\s*"([^"]*)"',section)
    labels=load(TR/'graphics/labels.en.json')['skills']
    assert len(rows)==len(labels)==20
    export=load(TR/'status-help.en.json')
    ids=list(export)
    start=ids.index('09310:000dcc')
    ui=WORK/'ui'
    pages=[]
    for i,(idx,name,body) in enumerate(rows):
        title,desc=ids[start+2*i:start+2*i+2]
        assert int(idx)==i and name.decode()==export[title]
        lines=body.split(br'\n')
        assert b' '.join(lines).decode()==export[desc].replace('\\n',' ')
        row,col=divmod(i,4)
        n=4*row+(4-col if row%2 else col+1)
        path,=(ui/'runs').glob(f'v0172_skill{n:02d}_*/screen.png')
        with ZipFile(WORK/'emulator/states'/(path.parent.name+'.p2s')) as z:
            assert z.read('Screenshot.png')==path.read_bytes()
            assert b''.join(lines) in z.read('eeMemory.bin'),name
        x=[23,171,321,469][col]
        y=[151,204,258,312,372 if col<2 else 381][row]
        panel=310 if col<2 else 11
        with Image.open(path) as img:
            assert img.size==(640,480)
            for u,v in [(x+5,y),(panel+90,135)]:
                r,g,b=img.getpixel((u,v))[:3]
                assert r>140 and g>110 and r>b+55,(i,u,v,r,g,b)
        pages.append(dict(short=labels[i],name=name.decode(),title=title,body=desc,
                          cursor=[x,y],panel_xywh=[panel,133,310,291],
                          screen=path.relative_to(ui).as_posix(),lines=len(lines)))
    dump(ui/'skills-0.1.72.json',pages)
    print('Verified',len(pages),'skill panels')

if __name__=='__main__':
    main()
