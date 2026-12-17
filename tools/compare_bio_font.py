"""Compare the biography screenshot at its original resolution with the installed bitmap."""
from build import *
import numpy as np, cv2
from PIL import Image
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('shot',type=Path)
shot=parser.parse_args().shot
im=np.array(Image.open(shot).convert('RGB'))
assert im.shape==(587,933,3)
bios=load(TR/'bios.en.json')
texts=[bios['11022:'+key] for key in ('002c22','002c41','002c66')]
def sim(i):
 with OUT.open('rb') as f:
  e=archive(f)[i];sheet=unpack(readat(f,DATA+e.offset,e.stored),e)
 widths=load(WORK/'ui'/f'build-{VERSION}.json')['metrics'][i-9128]
 w,h=struct.unpack_from('<HH',sheet,36);cw,ch=w//16,h//6
 b=np.frombuffer(sheet[64:64+w*h//2],np.uint8)
 grid=np.stack([b%16,b//16],1).reshape(h,w)*17
 a=np.zeros((84,440),np.uint8)
 for y,s in enumerate(texts):
  x=0
  for c in s:
   n=ord(c)-32;v=n//16*ch;u=n%16*cw
   a[y*28:y*28+ch,x:x+cw]=grid[v:v+ch,u:u+cw]
   x+=widths[n]
  print(i,x,x*827/640)
 return a
sim(9128)
a=sim(9129)
ref=np.clip((im[417:531,108:688].min(axis=2).astype(float)-93)*255/162,0,255).astype(np.float32)
def render(a,x=115,y=423,s=827/640,t=827/640):
 return cv2.warpAffine(a.astype(np.float32),np.array([[s,0,x-108],[0,t,y-417]]),(580,114))
def score(p):
 return cv2.matchTemplate(ref,p,cv2.TM_CCOEFF_NORMED)[0,0]
p=[115.,423.,827/640,827/640]
for step in [1,.25,.05]:
 for j,d in enumerate([1,1,.003,.01]):
  def trial(v):
   q=p.copy();q[j]=v
   return score(render(a,*q))
  p[j]=max([p[j]+k*d*step for k in range(-4,5)],key=trial)
print(p,score(render(a,*p)))
from PIL import ImageDraw,ImageFont
out=WORK/'ui/font-comparison'
out.mkdir(exist_ok=True)
def panel(mask):
 fg=render(mask,*p)/255
 bg=np.full_like(fg,66)
 sh=cv2.warpAffine(fg,np.float32([[1,0,1.7],[0,1,2.4]]),(580,114))
 return Image.fromarray(np.uint8(np.clip(bg*(1-sh)*(1-fg)+255*fg,0,255))).convert('RGB')
def spaced():
 b=np.zeros_like(a)
 widths=load(WORK/'ui'/f'build-{VERSION}.json')['metrics'][1]
 for n,t in enumerate(texts):
  x=0;z=0
  for c in t:
   w=widths[ord(c)-32];s=slice(n*28,n*28+24)
   tile=a[s,x:x+w];x+=w
   if c==' ':z+=6;continue
   ink=np.where(tile>60)[1];g=tile[:,ink.min():ink.max()+1]
   b[s,z:z+g.shape[1]]=g
   z+=g.shape[1]+2
  assert z*1.30+8<580
 return b
def optical():
 # Estimate the space between facing contours in each row of the x-height.
 # A soft minimum gives the closest strokes more weight than empty corners.
 def edge(tile):
  return np.maximum(0,1-np.cumsum(tile[8:21]/255.,axis=1)).sum(axis=1)
 def gap(left,right):
  distances=edge(left[:,::-1])+edge(right)
  return -1.5*np.log(np.mean(np.exp(-distances/1.5)))
 b=np.zeros_like(a)
 widths=load(WORK/'ui'/f'build-{VERSION}.json')['metrics'][1]
 for n,t in enumerate(texts):
  x=z=0
  prev=None
  rows=slice(n*28,n*28+24)
  for c in t:
   w=widths[ord(c)-32]
   tile=a[rows,x:x+w]
   x+=w
   if prev is not None and prev.isalpha() and c.isalpha():
    d=gap(last,tile)
    shift=int(np.clip(round(3.25-d),-3,2))
    # Fine tune the short crossbar of t.
    shift=-1 if prev+c=='ot' else shift
    # Prevent any strokes from touching, including ascenders.
    while shift<0 and np.any((b[rows,z+shift-1:z]>65)&(tile[:,:1-shift]>65)):
     shift+=1
    z+=shift
    if n==1:print(prev+c,round(d,2),shift,round(d+shift,2))
   dest=b[rows,z:z+w]
   np.maximum(dest,tile,out=dest)
   prev,last=c,tile
   z+=w
  print('optical width',z)
 return b
kerned=optical()
report=Image.new('RGB',(612,676),'#15191e')
draw=ImageDraw.Draw(report)
label=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',15)
for i,(title,pic) in enumerate([('01   Your screenshot',Image.open(shot).crop((108,417,688,531))),('02   Game bitmap   /   current spacing',panel(a)),('03   Same bitmap   /   two-pixel gaps, experimental',panel(spaced())),('04   Same bitmap   /   optical pair spacing, preview',panel(kerned))]):
 y=10+i*166
 draw.text((16,y),title,font=label,fill='#dcf0fb')
 report.paste(pic,(16,y+28))
report.save(out/'comparison.png')
panel(a).save(out/'current.png')


zoom=Image.new('RGB',(498,3*146),'#15191e')
draw=ImageDraw.Draw(zoom)
for i,(title,mask) in enumerate([('Current',a),('Two-pixel experiment',spaced()),('Optical pair spacing',kerned)]):
 draw.text((14,146*i+3),title,font=label,fill='#dcf0fb')
 zoom.paste(panel(mask).crop((50,39,216,76)).resize((498,111),Image.Resampling.NEAREST),(0,146*i+28))
zoom.save(out/'grandmother.png')
