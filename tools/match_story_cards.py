from build import OUT, WORK, TR, DATA, archive, unpack, readat, load, VERSION
from story_cards import records
import numpy as np, cv2
def templates(i):
 with OUT.open('rb') as f:
  e=archive(f)[i];data=unpack(readat(f,DATA+e.offset,e.stored),e)
 for j,p,w,h,n in records(data):
  if str(j) not in load(TR/'graphics/story-cards.en.json')[str(i)]:continue
  end=p+w*h//2
  a=np.frombuffer(data[p:end],np.uint8)
  lut=np.frombuffer(data[end+4:end+68],np.uint8).reshape(16,4)
  yield j,lut[np.stack((a%16,a//16),1).reshape(h,w),0]
def screen(path):return cv2.imdecode(np.fromfile(path,np.uint8),0)

from preview_story_cards import GROUPS
import argparse, json, html

def best(t,frames):
    # PCSX2 expands the PS2's 448 rows to 480. Search the centered strip.
    t=cv2.resize(t,None,fx=1,fy=480/448)
    h,w=t.shape
    # Wide transparent margins contain moving stars, unrelated to the glyphs.
    cols=np.where(t.max(axis=0)>150)[0]
    trim=max(0,min(int(cols[0]),w-1-int(cols[-1]))-4)
    if trim:
        t=t[:,trim:-trim]
        w=t.shape[1]
    left=max(0,(640-w)//2-48)
    # Find likely frames at reduced resolution, then check the full texture.
    small=cv2.resize(t,(w//4,h//2),interpolation=cv2.INTER_AREA)
    ranked=[]
    for k,(_,_,thumb) in enumerate(frames):
        r=cv2.matchTemplate(thumb[:,left//4:160-left//4],small,cv2.TM_CCOEFF_NORMED)
        ranked.append((cv2.minMaxLoc(r)[1],k))
    def locate(k,pattern):
        name,im,_=frames[k]
        margin=max(0,(640-pattern.shape[1])//2-48)
        roi=im[:,margin:640-margin]
        r=cv2.matchTemplate(roi,pattern,cv2.TM_CCOEFF_NORMED)
        _,score,_,(x,y)=cv2.minMaxLoc(r)
        # Normalized correlation alone also accepts near-black fades.
        width=pattern.shape[1]
        candidate=roi[y:y+h,x:x+width]
        quality=score*min(1,float(candidate[pattern>175].mean())/205)
        return quality,candidate,dict(capture=name,rect=[margin+x,y,width,h],score=round(score,4))
    top=sorted(ranked,reverse=True)[:12]
    best_score,crop,hit=max((locate(k,t) for _,k in top),key=lambda item:item[0])
    if best_score<.72:
        best_score,crop,hit=max((locate(k,t) for k in range(len(frames))),key=lambda item:item[0])
    # Some sequences stretch a texture to a slightly different display width.
    if best_score<.68:
        pattern=t
        for width in range(max(32,w-32),min(640,w+32)+1,4):
            test=cv2.resize(t,(width,h))
            score,c,found=max((locate(k,test) for _,k in top[:3]),key=lambda item:item[0])
            if score>best_score:
                best_score,crop,hit,pattern=score,c,found,test
        t=pattern
        w=t.shape[1]
    # Test each occupied strip independently, including the last letters.
    ratios=[]
    for y in range(0,h,22):
        for x in range(0,w,24):
            sl=np.s_[y:y+22,x:x+24]
            ink=t[sl]>175
            if ink.sum()>=8:
                ratios.append(float(np.mean(crop[sl][ink]))/255)
    hit['minInk']=round(min(ratios),3)
    return hit

def report(dest):
    labels=load(TR/'graphics/story-cards.en.json')
    expected={f'{i}/{j}':s for i,lines in labels.items() for j,s in lines.items()}
    all_hits={}
    for group,slots in GROUPS.items():
        batch=load(dest/f'matches-{group}.json')
        assert set(batch)=={f'{i+1}/{j}' for i in slots for j in labels[str(i+1)]}
        all_hits.update(batch)
    assert len(all_hits)==207 and set(all_hits)==set(expected)
    captures={}
    for key,hit in all_hits.items():
        x,y,w,h=hit['rect']
        assert 0<=x<x+w<=640 and 0<=y<y+h<=480
        assert hit['score']>=.72 and hit['minInk']>=.55,(key,hit)
        frame=hit['capture']
        assert (WORK/'ui/runs'/frame/'screen.png').is_file()
        keys=captures.setdefault(frame,[])
        assert all(k.split('/')[0]==key.split('/')[0] for k in keys)
        keys.append(key)
    page=['<!doctype html><meta charset="utf-8"><title>Story captions</title>',
          '<style>body{background:#18212d;color:#eee;font:16px system-ui;margin:2em}article{display:flex;align-items:center;flex-wrap:wrap;border-top:1px solid #567;padding:1em 0}section{max-width:600px;margin:1em}b{color:#7ee3ce}</style>',
          f'<h1>White Chapter {VERSION} / Story captions</h1>',
          f'<p>{len(all_hits)} cards in {len(captures)} PCSX2 frames. Each label gives the archive member and texture number.</p>']
    for name,keys in sorted(captures.items(),key=lambda item:item[0].split('_',2)[2]):
        page.append(f'<article><img loading="lazy" width="640" height="480" alt="{name}" src="../runs/{name}/screen.png"><section>')
        for key in sorted(keys,key=lambda k:all_hits[k]['rect'][1]):
            page.append(f'<p><b>{key}</b><br>'+html.escape(expected[key]).replace('\n','<br>')+'</p>')
        page.append('</section></article>')
    (dest/'review.html').write_text('\n'.join(page),encoding='utf8')
    print(len(all_hits),'cards in',len(captures),'distinct captures')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group',choices=[*GROUPS,'report'])
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--starts',nargs='+',type=int,help='First capture number of each scene, in playback order')
    args=parser.parse_args()
    dest=WORK/'ui'/('story-'+VERSION.split('.')[-1])
    if args.group=='report':
        if not args.write:parser.error('report requires --write')
        return report(dest)
    tag='tale' if args.group=='short' else 'fable'+args.group
    prefix='v'+VERSION.replace('.','')+'_'+tag
    paths=sorted((WORK/'ui/runs').glob(prefix+'[0-9]*_*/screen.png'))
    assert paths
    def number(name):
        return int(name[len(prefix):].split('_')[0])
    if args.starts:
        assert len(args.starts)==len(GROUPS[args.group])
        assert args.starts==sorted(set(args.starts))
    frames=[]
    for p in paths:
        im=screen(p)
        frames.append((p.parent.name,im,cv2.resize(im,(160,240),interpolation=cv2.INTER_AREA)))
    result={}
    print(len(frames),'frames')
    for index,i in enumerate(GROUPS[args.group]):
        pool=frames
        if args.starts:
            stop=(args.starts+[float('inf')])[index+1]
            pool=[f for f in frames if args.starts[index]<=number(f[0])<stop]
            assert pool
        for j,t in templates(i+1):
            hit=best(t,pool)
            result[f'{i+1}/{j}']=hit
            if hit['score']<.88 or hit['minInk']<.55:
                print(i+1,j,hit['score'],hit['minInk'],hit['capture'].split('_')[1])
    print(len(result),'cards')
    if args.write:
        dest.mkdir(exist_ok=True)
        (dest/f'matches-{args.group}.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
