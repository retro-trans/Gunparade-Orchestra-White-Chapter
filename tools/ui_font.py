"""Lay out English glyphs in SCPS-15104's existing indexed UI font cells."""
from functools import lru_cache
from math import hypot
import struct
from font import font,slot
from gpo import TR,WORK,load,dump,argparse

LABELS=TR/'graphics'/'labels.en.json'
BUTTONS=(1688,9271,9305,11132,11232)
@lru_cache(None)
def alphabet():
    sheet,advances=font(9129)
    glyphs={}
    for j,advance in enumerate(advances):
        p=64+j//16*24*96+j%16*6
        glyphs[chr(j+32)]=[[((sheet[p+96*y+x//2]>>(4*(x%2)))&15) for x in range(advance)] for y in range(24)]
    return glyphs

@lru_cache(None)
def typeset(label,w,h,scale=.86):
    # Match the source baseline. Area filtering preserves stems below 1px.
    g=alphabet()
    lines=[sum((g[c][y] for c in label),[]) for y in range(24)]
    columns=[x for line in lines for x,a in enumerate(line) if a]
    lo,hi=min(columns),max(columns)+1
    lines=[line[lo:hi] for line in lines]
    while not any(lines[0]):lines.pop(0)
    while not any(lines[-1]):lines.pop()
    sw,sh=hi-lo,len(lines)
    dh=min(h,round(sh*scale))
    dw=min(w,round(sw*min(max(1.0,scale),dh/sh*1.08)))
    assert dw>=sw*.38,(label,dw,sw)
    def spans(n,d):
        return [[(j,min((i+1)*n,(j+1)*d)-max(i*n,j*d)) for j in range(i*n//d,((i+1)*n+d-1)//d)] for i in range(d)]
    xs,ys=spans(sw,dw),spans(sh,dh)
    bitmap=[[min(1,sum(lines[j][i]*a*b for i,a in xx for j,b in yy)/(sw*sh*12)) for xx in xs] for yy in ys]
    return bitmap,dw,dh

class Atlas:
    def __init__(self,i,*,embedded=None):
        self.i=i
        self.src=d=slot(i) if embedded is None else embedded
        assert d[:5]==b'TIM2\x04' and d[5] in (0,1) and d[6:8]==b'\1\0'
        p=128 if d[5] else 16
        total,cs,n,head,count,_,mips,ct,fmt,w,h=struct.unpack_from('<IIIHH4BHH',d,p)
        assert p+total==len(d) and fmt in (4,5) and ct==3 and mips==1
        assert count==(16 if fmt==4 else 256) and n>=w*h*(.5 if fmt==4 else 1)
        self.w,self.h=w,h
        self.start=p+head
        self.end=self.start+n
        raw=d[self.start:self.end]
        self.half=fmt==4
        self.pixels=bytearray(v for x in raw for v in (x&15,x>>4)) if self.half else bytearray(raw)
        def physical(k):return (k&231)|((k&8)<<1)|((k&16)>>1) if count==256 else k
        self.colors=[tuple(d[self.end+4*physical(k):self.end+4*physical(k)+4]) for k in range(count)]
        self.regions=[]
        self.changed=set()
        self.cache={}
    def encode(self):
        px=self.pixels
        raw=bytes(a+b*16 for a,b in zip(px[::2],px[1::2])) if self.half else bytes(px)
        out=self.src[:self.start]+raw+self.src[self.end:]
        assert len(out)==len(self.src) and out!=self.src
        return out
    def nearest(self,color):
        if color not in self.cache:
            self.cache[color]=min(range(len(self.colors)),key=lambda j:sum((a-b)**2 for a,b in zip(self.colors[j],color)))
        return self.cache[color]
    def put(self,label,x,y,w,h,bg,style='blue',center=False,limit=None):
        assert 0<=x<x+w<=self.w and 0<=y<y+h<=self.h,(self.i,label)
        border=style=='title'
        left=4 if border else 1
        width=(limit or w)-2*left
        bitmap,dw,dh=typeset(label,width,h-(6 if border else 3)) if label else ([],0,0)
        dx=(w-dw)//2 if center or border else left
        dy=(h-dh)//2
        self.regions.append(dict(text=label,rect=[x,y,w,h],ink=[x+dx,y+dy,dw,dh]))
        def alpha(u,v):
            return bitmap[v][u] if 0<=u<dw and 0<=v<dh else 0
        def ink(k,t,glow):
            if style=='info':
                return 14 if t>=.68 else 11 if t>=.32 else 7 if glow>=.32 else k
            if style=='genju':
                # Match PARTS2's two solid inks and keep block 2 within 10 KiB.
                return 157 if t>=.45 else 30 if glow>=.45 else k
            if style in ('results','board'):
                # Restrict coverage levels for the 10 KiB results sheet.
                t=round(t*3)/3
                glow=round(glow)
            t=round(t*6)/6
            glow=round(glow*3)/3
            if style=='dim':return 2+round(12*t)
            if style in ('white','command','finish','hospital','dead','fault'):face=(255,255,255,128);edge=(0,0,0,128)
            elif style=='inactive':face=(118,118,118,127);edge=(0,0,0,128)
            elif style=='mount':face=self.colors[(223,254,181)[x//88]];edge=(0,0,0,128)
            elif style=='rank':face=(202,227,255,128);edge=(0,0,0,128)
            elif style=='place':face=(190,186,239,128);edge=(0,0,0,128)
            elif style=='chapter':
                face={11255:(240,241,244,128),11256:(172,248,121,128),11257:(148,223,255,128)}[self.i]
                edge=(12,13,20,128)
                if self.i==11257 and y>=284:
                    # Last block has only two sectors. Keep two levels of blue.
                    if t<.25:return 23 if glow>=.5 else k
                    return self.nearest(face if t>.75 else (74,111,127,128))
            else:face=(225,254,255,128);edge=(52,153,254,128)
            base=self.colors[k]
            if not base[3]:base=(*edge[:3],0)
            target=tuple(round(f*t+(e*glow+b*(1-glow))*(1-t)) for f,e,b in zip(face,edge,base))
            return self.nearest(target)
        for v in range(h):
            for u in range(w):
                k=(v+y)*self.w+x+u
                assert k not in self.changed
                self.changed.add(k)
                fill=bg
                if style=='fault':fill=bg if v<7 else min(124+v,140)
                if style=='hospital':
                    cx,cy=(x+u)%60,y+v
                    fill=122 if cy<49 and abs(cx-29.5)<cy*.56 else 0
                if style=='dead':
                    cx,cy=abs((x+u)%60-29.5),abs(y+v-27)
                    fill=122 if abs(cx-1.17*cy)<9 and cx+cy<48 else 0
                if style=='finish':fill=self.pixels[(y+v)*self.w+16]
                if style=='command':
                    # Reuse the original color ramp above the lettering.
                    fill=self.pixels[(y-1)*self.w+x+u]
                if border:
                    dist=hypot(max(0,abs(u-(w-1)/2)-(w-h)/2),v-(h-1)/2)
                    if dist<h/2:fill=15 if dist>=h/2-1 else 9 if dist>=h/2-2 else 1
                a,b=u-dx,v-dy
                t=alpha(a,b)
                glow=max(alpha(a-1,b),alpha(a+1,b),alpha(a,b-1),alpha(a,b+1))
                if style=='genju':
                    glow=max(glow,alpha(a-1,b-1),alpha(a+1,b-1),alpha(a-1,b+1),alpha(a+1,b+1))
                self.pixels[k]=ink(fill,t,glow) if t or glow else fill

def generate(labels):
    atlas={}
    def get(i):
        if i not in atlas:atlas[i]=Atlas(i)
        return atlas[i]
    def grid(i,key,n,w,h,cols,bg,style='blue',limits=()):
        strings=labels[key]
        assert len(strings)==n
        for j,s in enumerate(strings):
            if s:get(i).put(s,j%cols*w,j//cols*h,w,h,bg,style,limit=limits[j] if limits else None)
    for i,n in zip(BUTTONS,[28,36,36,24,26],strict=True):
        a=get(i)
        for j,s in enumerate(labels['buttons'][:n]):
            if j==20 and i in (11132,11232):s=labels['unit']
            if j==23 and i==11132:continue
            if not s:continue
            span=182 if j==20 and i in (11132,11232) else 91
            cap=[36,36,36,39][j] if j<4 else 41 if j in (15,19,24,25,26,28,30,31,32,33,34,35) else 85
            a.put(s,j%2*91,j//2*19,span,19,15,limit=cap)
    for i in (9312,2198):
        for j in range(6):get(i).put(labels['rank'],0,j*18,27,18,0,'rank')
    for j,(s,w) in enumerate(zip(labels['headings'],[70,47,96,47,47,62,74],strict=True)):
        get(9317).put(s,0,j*21,w,21,0,'title')
    get(9323).put(labels['defeated'],38,3,152,26,14)
    grid(9327,'fields',13,48,16,1,15,limits=[44,28,28,34,42,46,46,46,40,40,38,38,38])
    # STATUS.DBX places the first two numbers only 58px after the label.
    grid(9328,'stats',13,74,20,1,15,limits=[54,54]+[74]*11)
    grid(9329,'repairs',2,92,20,1,0)
    for j,s in enumerate(labels['skills']):
        get(9332).put(s,j%4*42,j//4*22,42,22,0,center=True)
        x=[42,190,340,488][j%4]
        y=[34,84,134,184,240][j//4]+(8 if j>=18 else 0)
        get(9331).put(s,x,y,42,22,2,'dim',True)
    for ids,key,x,w,bg in [
        ((9306,11135),'funds',38,67,15),((2186,9308,11149),'influence',39,68,15),
        ((2187,11150),'cost',39,104,15),((11136,),'stock',40,45,15),
        ((11137,),'price',38,46,15),((11139,),'held',40,66,13),
        ((11140,),'end',39,85,13),((11141,),'stamina',39,46,15),((11142,),'energy',39,46,14)]:
        for i in ids:get(i).put(labels[key],x,4,w,24,bg)
    for s,x,y in zip(labels['hud'],[75,10,75],[5,81,81],strict=True):
        get(11145).put(s,x,y,33,19,34,center=True)
    grid(11186,'day',7,36,21,3,0,'white')
    for i,key,d,bg in [(11185,'date',49,15),(11188,'time',49,15),(11140,'time',167,13)]:
        a=get(i)
        a.put(labels[key],d,4,22,22,bg,'white',True)
        a.put('',d+61,4,22,22,bg,'white')
    return atlas

def validate(a,data):
    """Check each original palette and header and every pixel outside label cells."""
    if hasattr(a, 'check'):
        return a.check(data)
    assert len(a.src)==len(data) and a.src[:a.start]==data[:a.start] and a.src[a.end:]==data[a.end:]
    mask=bytearray(len(data))
    for region in a.regions:
        x,y,w,h=region['rect']
        for row in range(y,y+h):
            for k in range(row*a.w+x,row*a.w+x+w):
                if a.half:mask[a.start+k//2]|=15<<(4*(k%2))
                else:mask[a.start+k]=255
    assert not any((c^d)&~m for c,d,m in zip(a.src,data,mask,strict=True))
    assert data==a.encode()

def outcome(a,labels):
    # Five 261x81 cells share an indexed palette. Keep the retail grade colors.
    assert b'/RSLCALL\r\n\tcellSize\t261, 81' in slot(1306)
    silver=a.nearest((224,224,224,128))
    ramps=[(250,205,183),(250,99,75),(250,171,128),(218,146,53),(silver,138,117)]
    for j,(text,colors) in enumerate(zip(labels,ramps,strict=True)):
        mask,w,h=typeset(text,247,42 if len(text)>10 else 58,2.9)
        x,y=(261-w)//2,(81-h)//2
        top=j*81
        a.regions.append(dict(text=text,rect=[0,top,261,81],ink=[x,top+y,w,h]))
        for v in range(81):
            p=(top+v)*a.w
            a.pixels[p:p+261]=bytes([254])*261
        for layer in (2,1,0):
            for v,row in enumerate(mask):
                for u,t in enumerate(row):
                    if t<.43:continue
                    p=(top+y+v)*a.w+x+u
                    if layer:
                        offset=3 if layer==2 else 0
                        for dv in range(-2,3):
                            q=p+(dv+offset)*a.w+offset
                            r=1 if abs(dv)==2 else 2
                            a.pixels[q-r:q+r+1]=bytes([0])*(2*r+1)
                    else:
                        f=v/(h-1)*2
                        n=min(int(f),1)
                        weight=round((f-n)*8)/8
                        rgb=tuple(round(l+(r-l)*weight) for l,r in zip(a.colors[colors[n]],a.colors[colors[n+1]]))
                        a.pixels[p]=a.nearest(rgb)

def unit_labels(atlas,labels):
    db=slot(9274)
    for tex,w,h in [('00_1',38,24),('01_0',50,14),('01_2',96,22),('01_4',92,20),('01_6',88,24)]:
        assert f'/UDL{tex}\r\n\tcellSize\t{w}, {h}'.encode() in db
    assert b'/UDL01_4\r\n\tcellSize\t92, 20' in slot(0)
    a=atlas[9281]=Atlas(9281)
    for j,s in enumerate(labels['roles']):
        for y,style in [(2,'white'),(26,'inactive')]:
            a.put(s,j*38+2,y,34,19,14,style,center=True)
    a=atlas[9283]=Atlas(9283)
    for j,s in enumerate(labels['unitHeader']):
        a.put(s,j%4*50,j//4*14,100 if j==4 else 50,14,15)
    a=atlas[9284]=Atlas(9284)
    for j,s in enumerate(labels['unitTabs']):
        a.put(s,j*96+7,3,82,16,0,center=True)
    a=atlas[9287]=Atlas(9287)
    for j,s in enumerate(labels['mount']):
        a.put(s,j*88+3,3,80 if j==2 else 44,18,255,'mount',center=True)
    # The original heading uses two cells placed consecutively at x=25 and 117.
    assert all(f'pos\t{x}, 174\r\n\tcell\t{cell}'.encode() in db for x,cell in [(25,40),(117,41)])
    for i,bg in [(9286,0),(11191,15)]:
        a=atlas[i]=Atlas(i)
        for j,s in enumerate(labels['unitDetails']):
            if j==41:continue
            if i==11191 and j==31:s=labels['unitVariant'][0]
            a.put(s,j%5*92,j//5*20,184 if j==40 else 92,20,bg,'results')

def briefing_labels(atlas,labels):
    a=atlas[11113]=Atlas(11113)
    assert (a.w,a.h)==(640,448)
    for j,s in enumerate(labels['notice']):
        a.put(s,76,190+24*j,488,24,0,'white',center=True)
    a=atlas[1703]=Atlas(1703)
    assert b'/COMF01\r\n#\tcellSize\t50, 89' in slot(1297)
    for j,s in enumerate(labels['unitStats']):a.put(s,0,j*18,50,18,0,'results')
    assert b'/BF_BFT\r\n\tcellSize\t135, 41' in slot(1314)
    a=atlas[1634]=Atlas(1634)
    # The original glow extends past the sampled cell into its padding.
    a.put(labels['briefTitle'][0],0,0,a.w,a.h,14,'blue',center=True,limit=132)
    a=atlas[1707]=Atlas(1707)
    assert b'/DTTM\r\n\tcellSize\t16, 16' in slot(1324)
    for j,s in enumerate(labels['monthDay']):
        a.put(s,16*j,0,16,16,0,'white' if j<2 else 'blue',center=True)
    a=atlas[11124]=Atlas(11124)
    assert b'/BB_NM\r\n\tcellSize\t24,24' in slot(11195)
    for j,s in enumerate(labels['calendar']):a.put(s,24*j,48,24,24,15,center=True)
    a=atlas[2453]=Atlas(2453)
    assert b'/TAG_M\r\n\tcellSize\t74, 40' in slot(1324)
    for s,(x,y,w,h,bg) in zip(labels['mapTabs'],[(2,17,35,20,193),(77,4,51,20,89),(151,4,51,20,135)],strict=True):
        a.put(s,x,y,w,h,bg,'white',center=True)

def chapter_labels(atlas,labels):
    for j,(title,subtitle) in enumerate(zip(labels['chapterTitles'],labels['chapterSubtitles'],strict=True)):
        assert f'TITLE/TT_RG{j+1}'.encode() in slot(11246)
        i=11255+j
        a=atlas[i]=Atlas(i)
        bg=0 if j==2 else 254
        assert a.colors[bg][3]==0
        # The vertical title sits in negative space between the two wings.
        # Clear the old lettering without touching the wing or the wordmark.
        first,second=title.split()
        a.put('',165,0,94,32,bg)
        a.put(first,165,32,94,24,bg,'chapter',center=True)
        a.put(second,165,56,94,24,bg,'chapter',center=True)
        a.put('',180,80,70,35,bg)
        if j==2:a.put('',180,115,32,13,bg)
        a.put(subtitle,153 if j!=2 else 161,281 if j!=2 else 284,
              278 if j!=2 else 300,20,bg,'chapter',center=True)
        assert not any(128<=p//a.w<281 for p in a.changed)

def report_labels(atlas,labels):
    db=slot(1306)
    assert b'/HFF10\r\n\tcellSize\t60, 54' in db
    assert b'/RE_04\r\n\tcellSize\t365, 187' in db
    a=atlas[2199]=Atlas(2199)
    assert a.colors[122]==(255,0,0,102) and a.colors[0][3]==0
    for j,s in enumerate(labels['hospital'][:3]):
        first,last=s.split()
        a.put(first,60*j+2,8,56,22,0,'hospital',center=True)
        a.put(last,60*j+2,30,56,22,0,'hospital',center=True)
    a.put(labels['hospital'][3],185,17,50,23,0,'dead',center=True)
    a=atlas[2266]=Atlas(2266)
    # Keep all original scores, multipliers, line separators and the panel border.
    rects=[(12,6,294,21,91,'white'),(12,39,146,20,39,'blue'),
           (30,61,174,22,39,'white'),(30,83,174,22,39,'white'),
           (30,105,174,21,39,'white'),(12,137,147,21,91,'blue'),
           (165,137,58,21,91,'white'),(12,159,194,21,91,'blue')]
    for s,(x,y,w,h,bg,style) in zip(labels['defenseReport'],rects,strict=True):
        a.put(s,x,y,w,h,bg,style)
    for start,top,bottom in [(312,0,30),(210,40,126),(224,137,181)]:
        assert not any(p%a.w>=start and top<=p//a.w<bottom for p in a.changed)

def staged(atlas):
    labels=load(TR/'graphics'/'extra.en.json')
    source=load(WORK/'ui'/'extra-terms.json')
    import re
    assert labels.keys()==source.keys()
    for key,values in labels.items():
        assert len(values)==len(source[key])
        for j,s in enumerate(values):
            if key=='unitDetails' and j==41:
                assert s is None and source[key][j] is None
            else:assert s.isascii() and s.isprintable() and s.strip()
    for i,db,tex,key,w,h,columns,bg,style,n in [
        (1635,1297,'BF_BLT0','supplyLabels',86,18,1,15,'blue',8),
        (1647,1314,'BF_SK0','start',116,29,1,14,'blue',1),
        (1702,1314,'COMF','parts',84,18,1,0,'blue',8),
        (2446,1297,'STF1','status',44,22,7,11,'white',7),
        (2447,1297,'STICN1','objectives',66,17,1,11,'white',9),
        (2455,1297,'trouble','fault',36,19,1,241,'fault',1),
        (2188,1314,'F_OST','briefing',74,19,1,15,'blue',15),
        (2294,1314,'SCALE_F','scale',50,18,3,11,'white',3),
        (2288,1297,'SB_OPR','missions',180,35,2,14,'white',14),
        (2289,1297,'SB_PLACE1','aomori',108,16,2,15,'place',21),
        (2290,1300,'SB_PLACE1_2','hiroshima',108,16,2,15,'place',12),
        (2291,1297,'SB_PLACE2','terrain',135,26,2,15,'place',8),
        (2292,1300,'SB_PLACE2_2','terrain2',135,26,2,15,'place',8),
        (11157,15,'HLIST','hangar',112,24,1,15,'blue',1),
        (11123,11195,'BB_CT01','categories',50,19,1,15,'blue',2),
        (11194,11195,'BB_CT02','board',200,25,1,15,'board',13),
        (11205,11207,'BB_CT03','board2',200,25,1,15,'board',13),
        (11217,11218,'BB_CT04','board3',200,25,1,15,'board',13)]:
        assert re.search(fr'/{tex}\s+cellSize\s+{w},\s*{h}\b'.encode(),slot(db))
        assert i not in atlas and len(labels[key])==n
        a=atlas[i]=Atlas(i)
        assert a.colors[bg][3]==0
        for j,s in enumerate(labels[key]):
            a.put(s,j%columns*w,j//columns*h,w,h,bg,style,center=style!='board')
    unit_labels(atlas,labels)
    briefing_labels(atlas,labels)
    report_labels(atlas,labels)
    chapter_labels(atlas,labels)
    atlas[2271]=Atlas(2271)
    outcome(atlas[2271],labels['outcome'])
    assert b'/ST_SKL02\r\n\tcellSize\t42, 22' in slot(4)
    assert b'/SM_WD\r\n\tcellSize\t126,87' in slot(24)
    a=atlas[11181]=Atlas(11181)
    for j,s in enumerate(labels['vote']):a.put(s,13,13+j*30,70,30,1)
    assert b'/TT_CT1\r\n' in slot(11246)
    a=atlas[11254]=Atlas(11254)
    # TITLE.DBX stacks independent sprites, including Hero and (Player).
    assert len(labels['story'])==len(source['story'])==11
    title=slot(11246)
    for j,s in enumerate(labels['story']):
        x,y,w=j%4*98,j//4*18,98
        if j==6:x,w=198,90
        assert f'texrect {x}, {y}, {w}, 18'.encode() in title
        a.put(s,x,y,w,18,15,center=True,limit=w-8)
    for x,y,w in [(392,0,8),(196,18,2),(288,18,6),(392,18,8),(294,36,106)]:
        a.put('',x,y,w,18,15)
    assert b'/SB_FINISH\r\n\tcellSize\t176, 40' in slot(1297)
    a=atlas[2286]=Atlas(2286)
    a.put(labels['finish'][0],17,0,142,40,14,'finish',center=True)
    commands=labels['commands']
    assert len(commands)==len(source['commands'])==11
    for member in (1297,1300):
        assert b'TIM2/MOJI\r\n\tcellSize\t34, 18' in slot(member)
        assert b'TIM2/MOJI01\r\n\tcellSize\t44, 26' in slot(member)
    plain=atlas[2250]=Atlas(2250)
    buttons=atlas[2251]=Atlas(2251)
    for j,s in enumerate(commands):
        assert s.isascii() and s.isprintable() and s.strip()
        for y,style in [(0,'white'),(18,'inactive')]:
            plain.put(s,j*34,y,34,18,13,style,center=True)
        buttons.put(s,j%5*44+4,j//5*26+4,36,18,None,'command',center=True)
    for i,member,token,key,w,h,bg,style,n in [
        (2272,1306,b'TIM2/RSLFONT0','results',127,19,15,'results',16),
        (2252,1297,b'TIM2/MOJI02','priority',70,24,11,'white',4),
        (9292,16,b'free2d/human/C2_FONT','pair',57,21,15,'rank',2),
        (9293,16,b'free2d/human/C_FONT','feelings',47,21,15,'blue',3)]:
        assert i not in atlas
        assert token+b'\r\n\tcellSize\t'+f'{w}, {h}'.encode() in slot(member)
        assert len(labels[key])==len(source[key])==n
        a=atlas[i]=Atlas(i)
        assert a.colors[bg][3]==0
        for j,s in enumerate(labels[key]):
            assert s.isascii() and s.isprintable() and s.strip()
            a.put(s,0,j*h,w,h,bg,style,center=key!='results')
    return atlas

def ally_budget():
    a=Atlas(1629)
    for i in (1314,1317):
        assert b'TIM2/BF_AVB01\r\n\tcellSize\t164, 19' in slot(i)
    assert (a.w,a.h)==(168,24) and a.colors[0][3]==0
    label,=load(TR/'graphics/ally-budget.en.json')
    a.put(label,0,0,164,19,0,'info',center=True)
    return a

def title_info():
    a=Atlas(11237)
    assert b'title/INFO_B\r\n\tcellSize\t176, 20' in slot(11246)
    assert (a.w,a.h)==(176,120) and a.colors[15][3]==0
    labels=load(TR/'graphics/title-info.en.json')
    assert len(labels)==len(load(WORK/'ui/title-info-terms.json'))==6
    for j,s in enumerate(labels):
        a.put(s,0,j*20,176,20,15,'info',center=True)
    return a

def war_bar():
    assert b'/COL_BAR\r\n\tcellSize\t102, 286' in slot(1324)
    a=Atlas(1698)
    labels=load(TR/'graphics/battle-records.en.json')
    # Each band has a vertical strip of clean gradient above its old ink.
    for p,y in zip(range(0x285398,0x285370,-8),(41,112,153,185,235),strict=True):
        a.put(labels[f'ee:{p:06x}'],35,y,66,20,0,'command',center=True)
    return a

def assets(preview=False, *, details=True, loadout=True, schedule=True, hud=True, info=True, shop=True):
    labels=load(LABELS)
    assert len(labels['buttons'])==36 and len(labels['skills'])==20
    assert all(v and v.isascii() and v.isprintable() for item in labels.values()
               for v in (item if isinstance(item,list) else [item]) if v is not None)
    atlas=generate(labels)
    assert len(atlas)==31 and sum(len(a.regions) for a in atlas.values())==256
    for region in atlas[9328].regions[:2]:
        assert region['ink'][0]+region['ink'][2]<=54
    if preview:
        staged(atlas)
        from training_banner import generate as training_results
        atlas[11189]=training_results()
        assert len(atlas)==77 and sum(len(a.regions) for a in atlas.values())==672
        assert sum(bool(r['text']) for a in atlas.values() for r in a.regions)==656
        atlas[1698]=war_bar()
        if details:
            from result_details import generate as result_captions
            atlas[2273]=result_captions()
        if loadout:
            from loadout_labels import generate as panel_labels
            atlas.update(panel_labels())
            from mood_labels import generate as mood_labels
            atlas[11165]=mood_labels()
        if schedule:
            from schedule_labels import generate as timetable, mission_summary
            atlas[331]=timetable()
            atlas[1625]=mission_summary()
        if hud:
            from battle_hud import generate as hud_labels
            atlas[1531]=hud_labels()
        if info:
            atlas[11237]=title_info()
            atlas[1629]=ally_budget()
        if shop:
            from yavanet import Shop, ID
            atlas[ID]=Shop()
    return atlas

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true',help='include staged graphics in the offline check')
    parser.add_argument('--write',action='store_true',help='index the original rectangles and output glyph bounds')
    parser.add_argument('--verify',action='store_true',help='read the current build back from disc')
    args=parser.parse_args()
    from build import OUT,DATA,archive,unpack,readat,original,payload
    if args.preview and args.verify:parser.error('Staged graphics are not on the current ISO')
    if args.verify:
        from build import VERSION
        installed=load(WORK/'ui'/f'build-{VERSION}.json')['files']
        sheets={int(i) for i,entry in installed.items()
                if entry['file'].upper().endswith('.TM2') and int(i) not in (9128,9129)}
        atlas=assets(True,details=2273 in sheets,loadout=11173 in sheets,schedule=331 in sheets,hud=1531 in sheets,info=11237 in sheets,shop=11193 in sheets)
        assert sheets==atlas.keys(),(sheets-atlas.keys(),atlas.keys()-sheets)
    else:
        atlas=assets(args.preview)
    with (OUT if args.verify else original()).open('rb') as f:
        files=archive(f)
        for i,a in sorted(atlas.items()):
            x=files[i]
            raw=readat(f,DATA+x.offset,x.stored) if args.verify else payload(x,a.encode())
            validate(a,unpack(raw,x))
            print(i,x.name,len(a.regions),a.regions[0])
    print('Verified',len(atlas),'sheets,',sum(len(a.regions) for a in atlas.values()),'regions')
    if args.write:
        name='graphic-preview.json' if args.preview else 'graphic-labels.json'
        dump(WORK/'ui'/name,{str(k):a.regions for k,a in sorted(atlas.items())})

if __name__=='__main__':main()
