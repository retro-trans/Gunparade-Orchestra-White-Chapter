"""Exercise the two Relationships name copies in an isolated MIPS CPU."""
import unicorn as uc
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1,
    UC_MIPS_REG_PC as PC, UC_MIPS_REG_RA as RA)
from build import OUT, EXE, MAIN, SRC, readat, load
import relation_names as rn

def exercise(ee,overlay,names):
    cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x600000)
    cpu.mem_write(rn.EE_FILE_BIAS,bytes(ee))
    cpu.mem_write(rn.BASE,bytes(overlay))
    src,dst,ret=0x81000,0x82000,0x83000
    def test(key,label,header=0):
        source=bytes([len(key)*2])+key+b'\0'
        source=source.ljust(12,b'X')
        cpu.mem_write(src,source)
        cpu.mem_write(dst-1,b'!'+bytes([header])+bytes(11)+b'!')
        for reg,value in [(A0,dst),(A1,src),(RA,ret)]:
            cpu.reg_write(reg,value)
        stop=ret if label else 0x45b680
        cpu.emu_start(rn.ENTRY,stop,count=1500)
        assert cpu.reg_read(PC)==stop,(key,label)
        assert cpu.mem_read(src,12)==source
        assert cpu.mem_read(dst-1,1)==cpu.mem_read(dst+12,1)==b'!'
        if label:
            expected=bytes([2*len(label)])+label.encode()+b'\0'
            assert cpu.mem_read(dst,len(expected))==expected,label
        else:
            assert cpu.reg_read(A0)==dst and cpu.reg_read(A1)==src
            assert cpu.mem_read(dst,12)==bytes([header])+bytes(11)
    for jp,en in names.items():test(jp,en)
    test(b'',None)
    test(b'Guest',None)
    test(b'\0\0',None)
    test(next(iter(names)),None,1)
    print('Verified',len(names),'label copies and four fallback paths')

if __name__=='__main__':
    import argparse,zipfile
    parser=argparse.ArgumentParser()
    parser.add_argument('--state',help='verify the loaded code and names in a Relationships save state')
    parser.add_argument('--preview',action='store_true',help='install in memory for an offline CPU test')
    args=parser.parse_args()
    assert rn.code()==rn.PROGRAM
    rows={r['id']:r for r in load(SRC/'rows.json')}
    with OUT.open('rb') as f:
        ee=bytearray(readat(f,EXE,MAIN['SCPS_151.04'][1]))
        overlay=bytearray(readat(f,*MAIN['OVL_FREE.BIN']))
    if args.preview:
        assert not args.state
        names=rn.install(ee,overlay,rows)
    else:
        parts,names=rn.parts(ee,rows)
        if args.state:
            with zipfile.ZipFile(args.state) as z:
                ram=z.read('eeMemory.bin')
            assert len(ram)==0x2000000
            ee=ram[rn.EE_FILE_BIAS:rn.EE_FILE_BIAS+len(ee)]
            overlay=ram[rn.BASE:rn.BASE+len(overlay)]
        for p,data in parts.items():
            buf,base=(overlay,rn.BASE) if p>=rn.BASE else (ee,rn.EE_FILE_BIAS)
            assert buf[p-base:p-base+len(data)]==data
        for p in rn.SITES:
            assert rn.struct.unpack_from('<I',overlay,p-rn.BASE)[0]==0x0c000000|rn.ENTRY//4
    exercise(ee,overlay,names)
