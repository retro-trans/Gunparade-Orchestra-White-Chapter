"""Execute item substitutions against a captured PS2 inventory in Unicorn."""
import argparse
import struct
import zipfile
from pathlib import Path
import unicorn as uc
from unicorn.mips_const import (UC_MIPS_REG_SP as SP, UC_MIPS_REG_RA as RA,
    UC_MIPS_REG_A0 as A0, UC_MIPS_REG_A1 as A1, UC_MIPS_REG_A2 as A2,
    UC_MIPS_REG_A3 as A3, UC_MIPS_REG_PC as PC, UC_MIPS_REG_V0 as V0,
    UC_MIPS_REG_T0 as T0, UC_MIPS_REG_T1 as T1)
from build import OUT, EXE, MAIN, WORK, readat, load
from check_inventory import read
import item_insert as ii
import display_names as dn


def check(state,preview):
    assert ii.assemble()==ii.PROGRAM
    items=load(WORK/'glossary/items.json')['items']
    with zipfile.ZipFile(state) as z:ram=z.read('eeMemory.bin')
    def word(p):return struct.unpack_from('<I',ram,p)[0]
    table=word(word(0x410f28)+0x600)
    assert word(table+4)==len(items)==489
    base=word(table+8)
    records=[word(base+4*i) for i in range(489)]
    for i,(p,r) in enumerate(zip(records,items)):
        assert word(p+4)==i and read(ram,p+8)==r['jp'].encode('cp932'),i
    with OUT.open('rb') as f:elf=bytearray(readat(f,EXE,MAIN['SCPS_151.04'][1]))
    if preview:ii.apply(elf)
    else:
        clean=elf.copy()
        ii.apply(clean,reverse=True)
    cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x2000000)
    cpu.mem_write(0,ram)
    for p,old,new in ii.changes():
        if p!=ii.SITE:assert ram[p:p+len(new)] in (old,new),hex(p)
        cpu.mem_write(p,new)
    cpu.mem_write(dn.CODE,bytes(elf[dn.CODE-ii.BIAS:dn.LIMIT-ii.BIAS]))
    reg,put=cpu.reg_read,cpu.reg_write
    sp,ret,src,heap=0x1f10000,0x1f20000,0x1f30000,0x1f40000
    def run(pc,end):
        cpu.emu_start(pc,end,count=30000)
        assert reg(PC)==end,(hex(reg(PC)),hex(end))
    def test(key,label=None):
        cpu.mem_write(src,key+b'!\0')
        args=(0x20000,5,3,src,src+len(key),11)
        regs=(A0,A1,A2,A3,T0,T1)
        for r,v in zip(regs+(SP,RA),args+(sp,ret)):put(r,v)
        if label is None:
            run(ii.ENTRY,ii.ORIGINAL)
            assert tuple(map(reg,regs+(SP,RA)))==args+(sp,ret)
            return
        # Simulate the game's string constructor, replacement and destructor.
        run(ii.ENTRY,0x13b580)
        dst=reg(A0)
        assert dst==sp-64
        assert bytes(cpu.mem_read(reg(A1),31)).split(b'\0')[0]==label
        obj=(bytes([len(label)*2])+label).ljust(12,b'\0')
        if len(label)>10:
            obj=struct.pack('<III',65,len(label),heap)
            cpu.mem_write(heap,label+b'\0')
        cpu.mem_write(dst,obj)
        for r in regs:put(r,0)
        run(reg(RA),0x107860)
        assert tuple(map(reg,(A0,A1,A2,T1)))==args[:3]+(11,)
        assert bytes(cpu.mem_read(reg(A3),reg(T0)-reg(A3)))==label
        put(V0,0x123400)
        run(reg(RA),0x108490)
        assert reg(A0)==dst and reg(A1)&0xffffffff==0xffffffff
        put(V0,0)
        run(reg(RA),ret)
        assert reg(SP)==sp and reg(V0)==0x123400
        assert bytes(cpu.mem_read(src,len(key)+2))==key+b'!\0'
    for r in items:
        key=r['jp'].encode('cp932')
        test(key,r['en'].encode())
        test(key+b'!')
    for key in (b'',b'Unknown',b'x'*31):test(key)
    for p in (0x410f28,word(0x410f28)+0x600,table+4,table+8,base,records[1]+4):
        cpu.mem_write(p,bytes(4))
        test(items[1]['jp'].encode('cp932'))
        cpu.mem_write(p,ram[p:p+4])
    print(state.name,hex(base),'489 keys, 489 near misses, 3 unknowns, 6 unavailable or inconsistent records')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state',type=Path,nargs='+')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    for path in args.state:check(path,args.preview)
