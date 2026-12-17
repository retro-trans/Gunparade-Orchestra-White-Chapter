"""Exercise result window loops with stubbed game string functions."""
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0 as A0,UC_MIPS_REG_A1 as A1,
    UC_MIPS_REG_V0 as V0,UC_MIPS_REG_SP as SP,UC_MIPS_REG_S0 as S0,
    UC_MIPS_REG_S1 as S1,UC_MIPS_REG_S2 as S2)
from gpo import SRC,TR,load
import result_labels as rl

def test(aliases):
    elf=bytearray((SRC/'SCPS_151.04').read_bytes())
    rl.install(elf,aliases)
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32)
    cpu.mem_map(0x100000,0x400000)
    cpu.mem_write(0x100000,bytes(elf[0x100000-rl.EE_FILE_BIAS:0x500000-rl.EE_FILE_BIAS]))
    sp=0x480000
    cpu.reg_write(SP,sp)
    def string(p):
        return bytes(cpu.mem_read(p,48)).split(b'\0')[0]
    def call(u,pc,size,unused):
        a,b=u.reg_read(A0),u.reg_read(A1)
        if pc==0x13b690:
            u.reg_write(V0,int(string(a)!=string(b)))
        elif pc==0x13b580:
            output[a]=string(b)
        elif pc==0x13b700:
            output[a]=string(b)
            u.mem_write(a,bytes([len(output[a])*2]))
        elif pc==0x15bc90:
            output[a]+=string(b)
            u.mem_write(a,bytes([len(output[a])*2]))
    for addr in (0x13b690,0x13b580,0x13b700,0x15bc90):
        cpu.mem_write(addr,b'\x08\x00\xe0\x03'+bytes(4))
        cpu.hook_add(UC_HOOK_CODE,call,begin=addr,end=addr)
    cases=[(string(int(k[3:],16)+rl.EE_FILE_BIAS),t.encode().ljust(12)) for k,t in aliases.items()]
    cases.extend([(b'',b''),(b'test',b'test'+b'\x81\x40'*4)])
    for i in range(len(cases)):
        output={}
        expected={}
        for j,reg in enumerate((S2,S1,S0)):
            raw,text=cases[(i+j)%len(cases)]
            addr=sp+0x400+64*j
            cpu.mem_write(addr,raw+b'\0')
            cpu.reg_write(reg,addr)
            expected[sp+0x108-j*16]=text
        cpu.emu_start(rl.START,rl.END,count=4000)
        assert output==expected,(i,output,expected)
        assert [cpu.reg_read(r) for r in (S2,S1,S0)]==[sp+0x400+64*j for j in range(3)]
    print(len(aliases),'labels,',3*len(cases),'slot checks')

if __name__=='__main__':
    base=load(TR/'result-labels.en.json')
    test(base)
    test(base|dict(zip(rl.EXTRA,('Morale','Cash'))))
    test(base|dict(zip(rl.EXTRA,('Morale','Cash')))|load(TR/'scripts/event-results.en.json'))
