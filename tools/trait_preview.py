"""Disposable status help layout previews from the captured 0.1.72 trait menu."""
from zipfile import ZipFile
from struct import unpack_from
from build import WORK,SRC,TR,load
from debug import STATES,own

def main():
    if own(): raise RuntimeError('Stop the project emulator first')
    src,=STATES.glob('v0172_traitstart_*.p2s')
    keys=[0x1b47f80,0x1b48080,0x1b481c0,0x1b48320,0x1b48470,0x1b48570,0x1b48670,0x1b487b0,0x1b48a30]
    labels=load(TR/'status-help.en.json')
    pairs=[labels[k] for k in sorted(labels) if '09310:0007c2'<=k<='09310:000d6c']
    assert len(pairs)==18
    with ZipFile(src) as z:
        ram=z.read('eeMemory.bin')
        for i,p in enumerate(keys):
            assert ram[p+1:p+4]==(f'a{i:02}' if i<3 else f's{i-3:02}').encode()
            base=unpack_from('<I',ram,p+20)[0]
            for j in range(2):
                a=base+j*16
                start=unpack_from('<I',ram,a+8)[0] if ram[a]&1 else a+1
                text=ram[start:ram.index(0,start)].decode('ascii')
                assert text.replace(chr(92)+'n',' ')==pairs[i*2+j].replace(chr(92)+'n',' ')
        for group in (1,2):
            buf=bytearray(ram)
            for j in range(3):
                a,b=keys[j]+20,keys[3*group+j]+20
                buf[a:a+4],buf[b:b+4]=ram[b:b+4],ram[a:a+4]
            dst=SRC/f'trait-preview-{group}.p2s'
            with ZipFile(dst,'x') as out:
                for name in z.namelist():
                    out.writestr(name,buf if name=='eeMemory.bin' else z.read(name))
            with ZipFile(dst) as out:
                assert all(out.read(k)==(buf if k=='eeMemory.bin' else z.read(k)) for k in z.namelist())
            print(dst)
if __name__=='__main__':
    main()
