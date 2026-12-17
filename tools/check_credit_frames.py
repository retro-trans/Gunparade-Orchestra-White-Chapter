"""Track the installed credit roll in continuous muted PCSX2 preview frames."""
import argparse
from datetime import datetime
import numpy as np
from PIL import Image
from build import DATA,OUT,WORK,VERSION,archive,load,dump,readat,unpack


def boxes(path):
    im=np.asarray(Image.open(path).convert('L'))
    assert im.shape==(480,640)
    visible=(im.max(axis=1)>105).astype(int)
    result=[]
    edges=np.where(np.diff(np.r_[0,visible,0]))[0]
    for top,bottom in edges.reshape(-1,2):
        if bottom-top<2 or top<3 or bottom>477:continue
        xs=np.where(im[top:bottom].max(axis=0)>105)[0]
        result.append(list(map(int,[xs.min(),top,xs.max()+1,bottom])))
    return result


def follow(frames):
    tracks=[]
    previous=None
    for n,path in enumerate(frames):
        stamp=datetime.strptime(path.parent.name[-22:],'%Y%m%d_%H%M%S_%f')
        estimate=round((stamp-previous).total_seconds()*120*480/448) if previous else 0
        previous=stamp
        current=boxes(path)
        if any(b-t>24 for l,t,r,b in current):break
        # Estimate the common vertical scroll from overlapping rows.
        # The final copyright holds still for several frames.
        recent=[q for q in tracks[-24:] if q[-1][0]==n]
        diffs=[q[-1][2]-y for q in recent for x,y,z,_ in current
               if abs(q[-1][1]-x)<=3 and abs(q[-1][3]-z)<=3]
        dy=max(range(480),key=lambda d:(sum(abs(k-d)<=2 for k in diffs),-abs(d-estimate)))
        for l,t,r,b in current:
            prior=[q for q in recent if abs(q[-1][2]-t-dy)<=4
                   and abs(q[-1][1]-l)<=4 and abs(q[-1][3]-r)<=(8 if dy<=4 else 4)]
            assert len(prior)<=1
            if prior:prior[0].append((n+1,l,t,r,b))
            else:tracks.append([(n+1,l,t,r,b)])
    return tracks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--tag',default='rollb')
    args=parser.parse_args()
    assert args.tag.isalnum()
    with OUT.open('rb') as f:
        e=archive(f)[11020]
        data=unpack(readat(f,DATA+e.offset,e.stored),e)
    lines=[(i,s) for i,s in enumerate(data.decode('cp932').split('\r\n')) if s.strip()]
    ui=WORK/'ui'
    prefix='v'+VERSION.replace('.','')+'_'+args.tag
    frames=sorted((ui/'runs').glob(prefix+'[0-9]*_*/screen.png'),key=lambda p:p.parent.name.split('_')[2:])
    tracks=follow(frames)
    assert len(tracks)==len(lines)==325,(len(tracks),len(lines))
    widths=load(ui/f'build-{VERSION}.json')['metrics'][0]
    report=[]
    for q,(line,s) in zip(tracks,lines,strict=True):
        frame,l,t,r,b=min(q,key=lambda v:(abs(v[2]+v[4]-480)//8,v[0]))
        assert 0<l<r<640 and 3<=t<b<=477 and 10<=b-t<=24,(line,l,t,r,b)
        if s.isascii():
            expected=sum(widths[ord(c)-32] for c in s)
            assert abs(r-l-expected)<=8,(line,r-l,expected)
        path=frames[frame-1]
        report.append(dict(line=line,box=[l,t,r,b],observations=len(q),
                           screen=path.relative_to(ui).as_posix()))
    print(len(report),'visible lines. Horizontal limits',
          min(row['box'][0] for row in report),max(row['box'][2] for row in report))
    if args.write:
        dest=ui/('credits-'+VERSION)
        dest.mkdir(exist_ok=True)
        dump(dest/'frames.json',dict(version=VERSION,tag=args.tag,lines=report))
        for start in range(0,len(report),50):
            page=report[start:start+50]
            sheet=Image.new('RGB',(640,26*len(page)))
            for j,row in enumerate(page):
                l,t,r,b=row['box']
                with Image.open(ui/row['screen']) as im:
                    sheet.paste(im.crop((0,t,640,b)),(0,26*j+(26-b+t)//2))
            sheet.save(dest/f'rows-{start+1:03}.png')


if __name__=='__main__':
    main()
