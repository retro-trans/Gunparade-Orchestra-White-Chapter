"""Check the medal help table, cursor positions and captured English descriptions."""
import re
from zipfile import ZipFile
from PIL import Image
from build import WORK,TR,OUT,archive,readat,DATA,unpack,load,dump

def main():
    with OUT.open('rb') as f:
        e=archive(f)[9310]
        d=unpack(readat(f,DATA+e.offset,e.stored),e)
    section=d.split(b'StsHelp\tdec {',1)[1].split(b'}',1)[0]
    rows=re.findall(rb'\bd(\d\d)\s+"([^"]+)"\s*,\s*"([^"]*)"',section)
    assert len(rows)==17
    export=load(TR/'status-help.en.json')
    ids=sorted(k for k in export if '09310:001472'<=k<='09310:0019c0')
    assert len(ids)==34
    ui=WORK/'ui'
    pages=[]
    for i,(idx,name,body) in enumerate(rows):
        title,desc=ids[2*i:2*i+2]
        assert int(idx)==i and name.decode()==export[title]
        lines=body.split(br'\n')
        assert b' '.join(lines).decode()==export[desc].replace('\\n',' ')
        n=i+1 if i<9 else 26-i
        path,=(ui/'runs').glob(f'v0172_medal{n:02d}_*/screen.png')
        with ZipFile(WORK/'emulator/states'/(path.parent.name+'.p2s')) as z:
            assert z.read('Screenshot.png')==path.read_bytes()
            assert b''.join(lines) in z.read('eeMemory.bin'),name
        x,y=(55+66*i,131) if i<9 else (60+74*(i-9),268)
        panel=310 if x<300 else 11
        with Image.open(path) as img:
            assert img.size==(640,480)
            for u,v in [(x,y),(panel+90,135)]:
                r,g,b=img.getpixel((u,v))[:3]
                assert r>140 and g>110 and r>b+55,(i,u,v,r,g,b)
        pages.append(dict(name=name.decode(),title=title,body=desc,cursor=[x,y],
                          panel_xywh=[panel,133,310,291],screen=path.relative_to(ui).as_posix(),lines=len(lines)))
    dump(ui/'medals-0.1.72.json',pages)
    print('Verified',len(pages),'medal panels')

if __name__=='__main__':
    main()
