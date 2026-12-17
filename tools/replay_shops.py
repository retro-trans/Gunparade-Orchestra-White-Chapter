"""Prepare an isolated 0.1.19 cafeteria state for 0.1.20 menu layout checks."""
import zipfile
from build import *
def replay(write):
    assert VERSION=='0.1.20'
    source,=(WORK/'emulator/states').glob('v0119_menu_*.p2s')
    dest=SRC/'test-shops-0120.p2s'
    with zipfile.ZipFile(source) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        original_elf=(SRC/'SCPS_151.04').read_bytes()
        with OUT.open('rb') as f:
            table=readat(f,TABLE,474256)
            elf=readat(f,EXE,len(original_elf))
            entries=archive(f)
        # Reconstruct the previous file lengths using its retained manifest.
        previous=bytearray(table)
        meta=load(WORK/'ui/build-0.1.19.json')['files']
        with original().open('rb') as f:old=archive(f)
        for i in [10753,*range(10756,10783)]:
            struct.pack_into('<I',previous,entries[i].toc+12,meta[str(i)]['length'] if str(i) in meta else old[i].length)
        assert ram.count(previous)==1
        ptr=ram.index(previous)
        ram[ptr:ptr+len(table)]=table
        print('Cached archive table',hex(ptr))
        for a,b in [(0x26cb80,0x26cbe0),(0x26cd00,0x26cd80),(0x26d560,0x26d588),(0x284598,0x284890),(0x28c5d0,0x28ca90)]:
            pos=EE_FILE_BIAS+a
            assert ram.startswith(original_elf[a:b],pos),hex(a)
            ram[pos:pos+b-a]=elf[a:b]
            print('Menu range',hex(pos),b-a,'bytes',elf[a:a+10])
        print(source.name,'->',dest.name)
        if not write:return
        with zipfile.ZipFile(dest,'x') as out:
            for part in z.infolist():
                out.writestr(part.filename,ram if part.filename=='eeMemory.bin' else z.read(part))
    shops.check_state(dest)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    replay(p.parse_args().write)
