"""Check whole decoded disc members against an offline PCSX2 EE snapshot."""
import zipfile
from build import OUT,VERSION,WORK,archive,readat,unpack,DATA,load,hashlib,argparse,Path

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('state',type=Path)
    parser.add_argument('ids',type=int,nargs='+')
    args=parser.parse_args()
    with zipfile.ZipFile(args.state) as z:
        if z.getinfo('eeMemory.bin').file_size!=0x2000000:raise ValueError('Unexpected RAM size')
        ram=z.read('eeMemory.bin')
    members=load(WORK/'ui'/f'build-{VERSION}.json')['files']
    failed=[]
    with OUT.open('rb') as f:
        files=archive(f)
        for i in args.ids:
            info=members[str(i)]
            x=files[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            if hashlib.sha256(data).hexdigest()!=info['sha256']:
                raise ValueError(f'Stale ISO or manifest for {i}')
            p=ram.find(data)
            if p==-1:failed.append(i)
            print(VERSION,i,x.name,len(data),'bytes',hex(p) if p!=-1 else 'no exact match')
    if failed:raise SystemExit('Not found intact: '+str(failed))
if __name__=='__main__':main()
