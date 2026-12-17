"""Verify each extra help capture in its disposable Skills grid slot."""
from zipfile import ZipFile
from PIL import Image
from extra_help_preview import records,STATES
from build import WORK,dump

def main():
    rows,tags,keys=records()
    ui=WORK/'ui'
    pages=[]
    for j,i in enumerate([0,1,2,3,7,6,5,4,8,9,10,11,13,12],1):
        path,=(ui/'runs').glob(f'v0172_extra{j:02d}_*/screen.png')
        title,body=rows[tags[i]]
        with ZipFile(STATES/(path.parent.name+'.p2s')) as z:
            assert path.read_bytes()==z.read('Screenshot.png')
            assert body.replace(br'\n',b'') in z.read('eeMemory.bin'),title
        y=[151,204,258,312][i//4]
        x=[28,176,326,474][i%4]
        panel=310 if i%4<2 else 11
        with Image.open(path) as im:
            for pos in ((x,y),(panel+90,135)):
                r,g,b=im.getpixel(pos)[:3]
                assert r>140 and g>110 and r>b+55,(pos,title)
        pages.append(dict(title=title.decode(),id=keys[i*2+1],slot=i,
                          panel_xywh=[panel,133,310,291],screen=path.relative_to(ui).as_posix()))
    dump(ui/'extra-help-0.1.72.json',dict(preview_only=True,pages=pages))
    print(len(pages),'disposable previews checked')

if __name__=='__main__':
    main()
