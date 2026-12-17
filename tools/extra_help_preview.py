"""Preview the remaining 0.1.72 status help rows in an isolated copied state."""
import re
from zipfile import ZipFile
from struct import unpack_from
from build import SRC,TR,load,OUT,archive,readat,DATA,unpack
from debug import STATES,own

def records():
    with OUT.open('rb') as f:
        e=archive(f)[9310]
        data=unpack(readat(f,DATA+e.offset,e.stored),e)
    rows={}
    for section in (b'main',b'item',b'skill'):
        block=data.split(b'StsHelp\t'+section+b' {',1)[1].split(b'}',1)[0]
        for tag,title,body in re.findall(rb'(\w\d\d)\s+"([^"]+)"\s*,\s*"([^"]*)"',block):
            rows[tag]=(title,body)
    source=[f'i{i:02}'.encode() for i in range(12)]+[b'h11',b'h12']
    labels=load(TR/'status-help.en.json')
    keys=sorted(k for k in labels if '09310:001a05'<=k<='09310:001d01' or '09310:0005d0'<=k<='09310:000600')
    keys=keys[4:]+keys[:4]
    assert len(keys)==28
    for j,tag in enumerate(source):
        for k,text in enumerate(rows[tag]):
            assert text.replace(br'\n',b' ').decode()==labels[keys[j*2+k]].replace('\\n',' ')
    return rows,source,keys

def main():
    if own(): raise RuntimeError('Stop project PCSX2 first')
    src,=STATES.glob('v0172_skillstart_*.p2s')
    rows,source,_=records()
    with ZipFile(src) as z:
        ram=z.read('eeMemory.bin')
        def locate(tag):
            hits=[]
            for m in re.finditer(b'\x06'+tag+b'\0',ram):
                pos=m.start()+20
                base=unpack_from('<I',ram,pos)[0]
                if not 0<base<len(ram)-32:continue
                for j,text in enumerate(rows[tag]):
                    a=base+j*16
                    start=unpack_from('<I',ram,a+8)[0] if ram[a]&1 else a+1
                    if ram[start:start+len(text)+1]!=text+b'\0':break
                else:hits.append(pos)
            assert len(hits)==1,(tag,hits)
            return hits[0]
        buf=bytearray(ram)
        for j,tag in enumerate(source):
            a,b=locate(tag),locate(f's{j:02}'.encode())
            buf[a:a+4],buf[b:b+4]=ram[b:b+4],ram[a:a+4]
        dst=SRC/'v0172-extra-help.p2s'
        with ZipFile(dst,'x') as out:
            for name in z.namelist():
                out.writestr(name,buf if name=='eeMemory.bin' else z.read(name))
        with ZipFile(dst) as out:
            assert all(out.read(k)==(buf if k=='eeMemory.bin' else z.read(k)) for k in z.namelist())
        print(dst)
if __name__=='__main__':
    main()
