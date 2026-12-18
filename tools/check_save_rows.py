"""Check save/load name formatting, map list and renderer returns on disc."""
from build import *
from addresses import EE_FILE_BIAS
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS64,UC_MODE_LITTLE_ENDIAN
from unicorn.mips_const import *
cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS64|UC_MODE_LITTLE_ENDIAN)
cpu.ctl_set_cpu_model(UC_CPU_MIPS64_MIPS64R2_GENERIC)
cpu.mem_map(0,0x800000)
with OUT.open('rb') as f:
    elf=readat(f,EXE,MAIN['SCPS_151.04'][1])
    ovl=readat(f,*MAIN['OVL_FREE.BIN'])
assert ovl[0xc2940:0xc2945]==b'Home\0'
assert elf[0x2973c0:0x2973ca]==b'    Events'
cpu.mem_write(0x100000,elf[256:0x311000])
def word(pc):
    return struct.unpack_from('<I',elf,pc-EE_FILE_BIAS)[0]
# Empty, clipped and normal exits must share destruction and register reload.
for pc in (0x212f64,0x212fb8,0x2130a8):
    assert pc+4+4*(word(pc)&65535)==0x21310c
assert word(0x21310c)==jump(0x212ee8)
assert word(0x212eec)==jump(0x108490)|0x04000000
assert word(0x212efc)==0x7bb70070 and word(0x212ef8)==jump(0x213114)
rows={r['id']:r for r in load(SRC/'rows.json')}
names=[c['fields']['name'] for c in load(WORK/'glossary/character-display.json')['characters']]
pairs=[(rows[v['source']]['jp'].encode('cp932'),v['en'].encode()) for v in names]
pairs.append((b'Player',b'Player'))
for pc in (0x2515f0,0x251c24):
    for source,expected in pairs:
        cpu.reg_write(UC_MIPS_REG_S0,0x500000)
        cpu.reg_write(UC_MIPS_REG_A0,0x510000)
        cpu.reg_write(UC_MIPS_REG_A1,0x397248)
        cpu.mem_write(0x5001fc,source+b'\0')
        cpu.emu_start(pc,0x134510,count=20000)
        assert cpu.reg_read(UC_MIPS_REG_PC)==0x134510
        assert cpu.reg_read(UC_MIPS_REG_RA)==pc+8
        assert cpu.reg_read(UC_MIPS_REG_A0)==0x510000 and cpu.reg_read(UC_MIPS_REG_A1)==0x397248
        value=bytes(cpu.mem_read(cpu.reg_read(UC_MIPS_REG_A2),40)).split(b'\0')[0]
        assert value==expected,(source,value,expected)
        assert cpu.mem_read(0x5001fc,len(source)+1)==source+b'\0'
print('Verified both save formatters, 69 names and fallback, Home, rank spacing and renderer exits')
