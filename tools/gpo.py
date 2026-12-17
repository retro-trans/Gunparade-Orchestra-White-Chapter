"""SCPS-15104 disc and GPOPACK1. Run with --write to extract locally."""
from pathlib import Path
import struct, json, hashlib, argparse
from dataclasses import dataclass,asdict
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
SRC=WORK/'source'
TR=WORK/'translation/en'
TABLE=32581*2048
DATA=1028632*2048
EXE=297*2048
MAIN={'SCPS_151.04':(EXE,3215872),'OVL_FREE.BIN':(31786*2048,802560),'OVL_BTL.BIN':(32178*2048,823936)}
def original():
    paths=list(ROOT.glob('*.iso'))
    if len(paths)!=1 or paths[0].stat().st_size!=2468544512:raise ValueError("Expected one original SCPS-15104 ISO at project root")
    return paths[0]
def readat(f,p,n):
    f.seek(p)
    d=f.read(n)
    if len(d)!=n:raise EOFError(p)
    return d
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    tmp.replace(p)
def load(p):
    return json.loads(p.read_text(encoding='utf8'))
@dataclass
class File:
    id:int
    name:str
    offset:int
    length:int
    stored:int
    blocks:int
    toc:int
    @property
    def path(self):
        return SRC/'files'/f'{self.id:05}_{self.name}'
def index(t):
    if t[:8]!=b'GPOPACK1':raise ValueError('Bad archive')
    size,_,names,_,lookup,_,_,_,_,_,_,_,keys,_,entries,total=struct.unpack_from('<16I',t,8)
    assert len(t)==size and entries+total==len(t)
    def name(k):
        a=names+struct.unpack_from('<I',t,lookup+8*(k-1))[0]
        return t[a:t.index(0,a)].decode('ascii')
    for i in range(total//20):
        p=entries+20*i
        key,_,blocks,o,n,c=struct.unpack_from('<IHHIII',t,p)
        x,y=struct.unpack_from('<HH',t,keys+2*key)
        yield File(i,name(x)+'.'+name(y),o,n,c,blocks,p)
def unpack(raw,entry):
    if not entry.blocks:return raw[:entry.length]
    p=0
    result=bytearray()
    for j in range(entry.blocks):
        h,m=struct.unpack_from('<iI',raw,p)
        end=p+abs(h)
        if h>0:
            result.extend(raw[p+8:p+8+m])
        else:
            size,v=struct.unpack_from('<II',raw,p+8)
            assert m==size and 16+v<=-h
            p+=16
            stop=p+v
            out=bytearray()
            while p<stop:
                mask=raw[p]
                p+=1
                for k in range(8):
                    if mask&(1<<k):
                        out.append(raw[p])
                        p+=1
                    else:
                        a,z=struct.unpack_from('<HB',raw,p)
                        p+=3
                        a=(a+259)&65535
                        z+=4
                        if a>=len(out):
                            a-=65536
                            assert a>=-259
                            zeros=min(-a,z)
                            out.extend(bytes(zeros))
                            a+=zeros
                            z-=zeros
                        if z:
                            part=out[a:a+z]
                            if len(part)<z:part=(part*(1+z//len(part)))[:z]
                            out.extend(part)
                    if p>=stop:break
            assert p==stop and len(out)==m,(entry.id,j,len(out),m)
            result+=out
        p=end
    assert p==entry.stored and len(result)==entry.length,(entry.id,p,len(result))
    return bytes(result)
def archive(f):
    return list(index(readat(f,TABLE,474256)))
def extract(path,write=False):
    with path.open('rb') as f:
        entries=archive(f)
        assert entries[-1].offset+entries[-1].stored==280365056
        if write:
            (SRC/'files').mkdir(parents=True,exist_ok=True)
            for name,(p,n) in MAIN.items():(SRC/name).write_bytes(readat(f,p,n))
        catalog=[]
        for x in entries:
            d=unpack(readat(f,DATA+x.offset,x.stored),x)
            if x.id in [0,9132,10080,10951]:print(x,d[:32].hex())
            if write:x.path.write_bytes(d)
            catalog.append(dict(**asdict(x),sha256=hashlib.sha256(d).hexdigest()))
        if write:dump(SRC/'catalog.json',catalog)
        print(len(entries),'files,',sum(x.length for x in entries),'bytes')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    extract(original(),p.parse_args().write)
