"""Check destination selection without calling the game's string constructors."""
import struct
import unicorn as uc
import guide_names as gn
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1,
    UC_MIPS_REG_S2 as S2, UC_MIPS_REG_PC as PC)
from build import OUT, EXE, MAIN, SRC, readat, load, TR, VERSION

def main():
    assert gn.assemble()==gn.PROGRAM
    original=(SRC/'OVL_FREE.BIN').read_bytes()
    with OUT.open('rb') as f:
        ee=bytearray(readat(f,EXE,MAIN['SCPS_151.04'][1]))
        ov=bytearray(readat(f,*MAIN['OVL_FREE.BIN']))
    if ov[gn.SITE-gn.BASE:gn.SITE-gn.BASE+4]==original[gn.SITE-gn.BASE:gn.SITE-gn.BASE+4]:
        assert VERSION=='0.1.48', 'Expected installed map hooks'
        gn.install(ee,ov,original)
        print('Testing offline preview')
    for p,b in gn.changes(original).items():
        buf,base=(ov,gn.BASE) if p>=gn.BASE else (ee,gn.EE_FILE_BIAS)
        assert buf[p-base:p-base+len(b)]==b
    cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x600000)
    cpu.mem_write(gn.EE_FILE_BIAS,bytes(ee))
    cpu.mem_write(gn.BASE,bytes(ov))
    src,dst,mode,heap=0x60000,0x61000,0x62000,0x63000
    names,_=gn.labels(original)
    labels=load(TR/'locations.en.json')
    for j,key in enumerate(names):
        offset=gn.MAP+36*j+32
        jp=struct.unpack_from('<I',original,offset)[0]-gn.BASE
        en=struct.unpack_from('<I',ov,offset)[0]
        assert bytes(cpu.mem_read(en,32)).split(b'\0')[0].decode()==labels[f'free:{jp:06x}']
        for command in (b'inform',b'select',b'view'):
            for large in ([True,False] if len(key)<=10 else [True]):
                s=struct.pack('<III',33,len(key),heap) if large else bytes([len(key)*2])+key+b'\0'
                cpu.mem_write(heap,key+b'\0')
                cpu.mem_write(src,s)
                cpu.mem_write(mode,bytes([len(command)*2])+command+b'\0')
                for reg,val in ((A0,dst),(A1,src),(S2,mode)):cpu.reg_write(reg,val)
                matched=command==b'inform'
                target=0x45adc0 if matched else 0x45ba80
                cpu.emu_start(gn.HEAD,target,count=600)
                assert cpu.reg_read(PC)==target and cpu.reg_read(A0)==dst
                assert cpu.reg_read(A1)==(en if matched else src)
                assert cpu.mem_read(src,len(s))==s
    print('Verified 27 destinations and both other map modes')

if __name__=='__main__':main()
