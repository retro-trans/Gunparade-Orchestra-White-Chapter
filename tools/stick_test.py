"""Make a disposable PCSX2 state with left-stick input on the debug controller."""
import argparse
import struct
import zipfile
from pathlib import Path
from debug import CONTROL, PAD, PAD_SITE, SRC, STATES, VERSION, jump, own

# On SCPS-15104 the debug hook leaves t0 pointing at 0x1a0000.
# The pad routine has just copied the physical axes. Use the upper half of
# CONTROL when nonzero, then copy the same twelve pressure bytes in groups
# of four instead of six. Never write code into the running emulator.
SITE=0x2ead0c
ORIGINAL=bytes.fromhex(
    '2148aa0021408a000800279106004a250c004629060007a109002791070007a1'
    '0a002791080007a10b002791090007a10c0027910a0007a10d002791f0ffc0140b0007a1')
TEST=struct.pack('<17I',
    0x95091c12,0x11200002,0,0xa4890004,
    0x00aa4821,0x008a4021,0x91270008,0x254a0004,0x2946000c,0xa1070006,
    0x91270009,0xa1070007,0x9127000a,0xa1070008,0x9127000b,0x14c0fff4,0xa1070009)
AXES={'ls_up':(0,-1),'ls_down':(0,1),'ls_left':(-1,0),'ls_right':(1,0)}

def stick_mask(names):
    x,y=map(sum,zip(*(AXES[n] for n in names)))
    if abs(x)>1 or abs(y)>1 or not (x or y):raise ValueError(names)
    return ((127+x*126)<<16)|((127+y*126)<<24)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('state',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    src=a.state.resolve(strict=True)
    if src.parent!=STATES.resolve() or not src.name.startswith('v'+VERSION.replace('.','')+'_'):
        raise ValueError('Select a matching state from this project')
    dst=SRC/('stick-'+src.name)
    if own():raise RuntimeError('Stop project PCSX2 first')
    with zipfile.ZipFile(src) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert ram[PAD_SITE:PAD_SITE+4]==struct.pack('<I',jump(PAD))
        assert ram[PAD:PAD+8]==bytes.fromhex('1a00083c101c0995')
        assert ram[CONTROL:CONTROL+4]==bytes(4)
        assert ram[SITE:SITE+len(TEST)]==ORIGINAL
        ram[SITE:SITE+len(TEST)]=TEST
        print(src.name,'->',dst,'EE',hex(SITE),len(TEST),'bytes',TEST[:16].hex())
        if not a.write:return
        with zipfile.ZipFile(dst,'x') as out:
            for name in z.namelist():
                out.writestr(name,ram if name=='eeMemory.bin' else z.read(name))
        with zipfile.ZipFile(dst) as out:
            assert out.namelist()==z.namelist()
            for name in z.namelist():
                assert out.read(name)==(ram if name=='eeMemory.bin' else z.read(name))
        print('Verified isolated stick test')

if __name__=='__main__':main()
