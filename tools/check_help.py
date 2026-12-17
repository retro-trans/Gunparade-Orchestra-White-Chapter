"""Read status or hangar title/description objects in an offline SCPS-15104 state."""
import argparse,re,struct,zipfile
from collections import defaultdict
from pathlib import Path
from build import OUT,DATA,WORK,VERSION,archive,readat,unpack,load,hashlib

def readstring(ram,p):
    header,n,a=struct.unpack_from('<III',ram,p)
    if not header&1:
        n=(header&255)>>1
        if n>14:return
        a=p+1
    elif not (0<a<len(ram) and 0<n<=512 and n<(header>>1)):return
    if a+n>=len(ram) or ram[a+n]:return
    return ram[a:a+n]
def pairs(ram):
    result=defaultdict(list)
    for m in re.finditer(rb'\x31\x00\x00\x00',ram):
        p=m.end()
        if p%16 or p+32>=len(ram):continue
        name=readstring(ram,p)
        if name and name.isascii():
            body=readstring(ram,p+16)
            if body is not None:result[(name,body)].append(p)
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('state',type=Path)
    ap.add_argument('--hangar',action='store_true')
    args=ap.parse_args()
    with zipfile.ZipFile(args.state) as z:
        ram=z.read('eeMemory.bin')
    assert len(ram)==0x2000000
    found=pairs(ram)
    i,n=(9273,33) if args.hangar else (9310,71)
    with OUT.open('rb') as f:
        x=archive(f)[i]
        data=unpack(readat(f,DATA+x.offset,x.stored),x)
    info=load(WORK/'ui'/f'build-{VERSION}.json')['files'][str(i)]
    assert hashlib.sha256(data).hexdigest()==info['sha256']
    expected=re.findall(rb'(?m)^[ \t]*\w\d\d\s+"([^"]*)"\s*,\s*"([^"]*)";',data)
    assert len(expected)==n and len(set(expected))==n
    missing=[]
    for j,pair in enumerate(expected):
        hits=found[pair]
        if not hits:missing.append(pair[0])
        elif j in (0,n-1):print(pair[0].decode(),hex(hits[0]),len(pair[1]),'body bytes')
    print(VERSION,x.name,n-len(missing),'of',n,'distinct title/description pairs')
    if missing:raise SystemExit('Missing '+repr(missing[:5]))

if __name__=='__main__':main()
