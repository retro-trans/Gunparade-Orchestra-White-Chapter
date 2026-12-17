"""Copy just the verified result renderer to an offline 0.1.10 menu state."""
import zipfile
from build import *
from result_labels import START,END,TABLE,KEYS

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--write',action='store_true')
    write=args.parse_args().write
    old=WORK/'emulator/states/v0110_physics_20261215_211954_794461.p2s'
    dest=SRC/'results-test.p2s'
    assert VERSION=='0.1.11'
    before=(SRC/'SCPS_151.04').read_bytes()
    with OUT.open('rb') as f:
        elf=readat(f,EXE,len(before))
    p=START-EE_FILE_BIAS
    change=elf[p:p+END-START]
    assert change!=before[p:p+len(change)]
    labels=load(TR/'result-labels.en.json')
    for j,k in enumerate(KEYS):
        off=TABLE-START+16*j
        pos=struct.unpack_from('<H',change,off)[0]+0x380000-EE_FILE_BIAS
        assert pos==int(k.split(':')[1],16)
        assert before[pos:pos+16]==elf[pos:pos+16]
        assert change[off+2:off+16]==labels[k].encode().ljust(12)+bytes(2)
    with zipfile.ZipFile(old) as z:
        ram=z.read('eeMemory.bin')
        assert len(ram)==0x2000000 and ram[START:END]==before[p:p+len(change)]
        new=ram[:START]+change+ram[END:]
        print(old.name,'->',dest.name,hex(START),hex(END),len(change),'bytes',labels['ee:281770'])
        if not write:return
        with zipfile.ZipFile(dest,'x') as dst:
            for name in z.namelist():
                dst.writestr(name,new if name=='eeMemory.bin' else z.read(name))
        with zipfile.ZipFile(dest) as dst:
            assert z.namelist()==dst.namelist()
            for name in z.namelist():
                assert dst.read(name)==(new if name=='eeMemory.bin' else z.read(name))
if __name__=='__main__':main()
