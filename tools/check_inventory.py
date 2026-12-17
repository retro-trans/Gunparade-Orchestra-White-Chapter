"""Check each loaded trait and inventory record in a PCSX2 state against the disc."""
import argparse,re,struct,zipfile
import display_names as dn
from pathlib import Path
from build import OUT,DATA,EXE,WORK,VERSION,archive,readat,unpack,load,hashlib,traits
from addresses import EE_FILE_BIAS

# The AQA loader uses 12-byte strings. Up to ten bytes fit in the record.
def read(ram,p):
    header,n,a=struct.unpack_from('<III',ram,p)
    if not header&1:
        n=(header&255)>>1
        if n>10:return
        a=p+1
    # The low bit marks an allocation. The remaining bits store the byte count.
    elif not (0<a<len(ram) and 0<n<=512 and n<(header>>1)):return
    if a+n>=len(ram) or ram[a+n]:return
    return ram[a:a+n]

def loaded(ram,src,i):
    expected=traits.table(src,b'n' if i==10186 else b'i')
    fields,header=(([4,16],0x51) if i==10186 else ([8,36,48],0xe1))
    seen={}
    # The allocator flag in bit zero varies even within one live table.
    # Confirm membership through the ordered pointer vector below.
    pattern=b'['+bytes((header-1,header))+b']\0\0\0'
    for m in re.finditer(pattern,ram):
        p=m.end()
        if p%16 or p+header>len(ram):continue
        j=struct.unpack_from('<I',ram,p+(4 if i==10199 else 0))[0]
        if j>=len(expected):continue
        entry=expected[j][:len(fields)]
        if all(read(ram,p+q)==s for q,s in zip(fields,entry)):
            seen.setdefault(j,set()).add(p)
    missing=set(range(len(expected)))-seen.keys()
    print(i,len(seen),'of',len(expected),'resident, first missing',sorted(missing)[:6])
    if missing:return {}
    vectors=[]
    for first in seen[0]:
        for m in re.finditer(re.escape(struct.pack('<I',first)),ram):
            if m.start()%4 or m.start()+4*len(expected)>len(ram):continue
            vector=struct.unpack_from(f'<{len(expected)}I',ram,m.start())
            if all(p in seen[j] for j,p in enumerate(vector)):
                vectors.append(vector)
    assert len(set(vectors))==1, (i,len(vectors))
    return dict(enumerate(vectors[0]))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('state',type=Path)
    args=ap.parse_args()
    with zipfile.ZipFile(args.state) as z:
        ram=z.read('eeMemory.bin')
    assert len(ram)==0x2000000
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    with OUT.open('rb') as f:
        files=archive(f)
        for i,n in ((10186,336),(10199,489)):
            x=files[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(data).hexdigest()==meta['files'][str(i)]['sha256']
            seen=loaded(ram,data,i)
            assert len(seen)==n
            print('first and last',hex(seen[0]),hex(seen[n-1]))
        for pc in traits.SITES:
            assert ram[pc:pc+4]==readat(f,EXE+pc-EE_FILE_BIAS,4)
        p=traits.BASE+traits.START
        q=traits.BASE+traits.END
        assert ram[p+EE_FILE_BIAS:q+EE_FILE_BIAS]==readat(f,EXE+p,q-p)
        if tuple(map(int,VERSION.split('.'))) >= (0,1,55):
            assert ram[dn.CODE:dn.LIMIT]==readat(f,EXE+dn.CODE-EE_FILE_BIAS,dn.LIMIT-dn.CODE)
            print('Resident item display code and compressed table match disc')
    print(VERSION,'verified all records, EE trait constants and their references')

if __name__=='__main__':main()
