"""Exercise the three extra name keys on a disposable picker. Never confirm."""
import argparse
import struct
from zipfile import ZipFile
import cast_aliases as ca
import display_names as dn
from build import WORK,OUT,MAIN,SRC,VERSION,readat,load
from check_inventory import read
from debug import own

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    state=next((WORK/'emulator/states').glob('v0162_cast01_*.p2s'))
    target=SRC/f'extra-names-{VERSION}.p2s'
    audit=load(WORK.parent/'docs/display-aliases.json')
    assert audit['version']==VERSION
    with OUT.open('rb') as disc:
        elf=readat(disc,*MAIN['SCPS_151.04'])
    with ZipFile(state) as src:
        ram=bytearray(src.read('eeMemory.bin'))
        for a,b in ((ca.TAIL,ca.LIMIT),(dn.CODE,dn.LIMIT)):
            assert ram[a:b]==elf[a-ca.BIAS:b-ca.BIAS]
        for n,(offset,donor) in enumerate(((0x287d60,0x18e9de0),(0x287d90,0x18e9ed0),
                                           (0x287fd8,0x18e1c40)),1):
            text=elf[offset:offset+40].split(b'\0')[0]
            key=f'ee:{offset:06x}'
            assert text and ram[offset+ca.BIAS:offset+ca.BIAS+len(text)]==text
            dest=0x18ea200+n*12
            assert read(ram,dest)
            if n<3:
                # Reuse a later roster's allocation and transfer ownership.
                assert len(read(ram,donor))>len(text)>10
                ptr=struct.unpack_from('<I',ram,donor+8)[0]
                ram[ptr:ptr+len(text)+1]=text+b'\0'
                struct.pack_into('<I',ram,donor+4,len(text))
            assert read(ram,donor)==text
            ram[donor:donor+12],ram[dest:dest+12]=ram[dest:dest+12],ram[donor:donor+12]
            assert read(ram,dest)==text
            print(n,key,audit['entries'][key]['english'])
        if args.write:
            assert not own()
            with ZipFile(target,'x') as out:
                for item in src.infolist():
                    out.writestr(item,ram if item.filename=='eeMemory.bin' else src.read(item))

if __name__=='__main__':
    main()
