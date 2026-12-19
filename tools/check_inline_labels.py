"""Exercise renderer input with real padded stat labels and mixed messages."""
from build import *
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS64
from unicorn.mips_const import *
from addresses import EE_FILE_BIAS as BIAS
import requisition_menu as rm
cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS64)
cpu.mem_map(0,0x900000)
with OUT.open('rb') as disc:
    elf=readat(disc,EXE,MAIN['SCPS_151.04'][1])
cpu.mem_write(0x100000,elf[256:0x311000])
def check(text,expected):
    raw=text.encode('cp932')
    cpu.mem_write(0x700000,raw+b'\0')
    for reg,val in [(UC_MIPS_REG_SP,0x800000),(UC_MIPS_REG_A0,0x700000),(UC_MIPS_REG_S7,len(raw))]:
        cpu.reg_write(reg,val)
    cpu.emu_start(0x39e2a8,0x212ec8,count=150000)
    assert cpu.reg_read(UC_MIPS_REG_PC)==0x212ec8
    p=int.from_bytes(cpu.mem_read(0x8000a0,4),'little')
    out=bytes(cpu.mem_read(p,cpu.reg_read(UC_MIPS_REG_S7))).decode('cp932')
    assert out==expected,(text,out,expected)
    assert cpu.mem_read(0x700000,len(raw)+1)==raw+b'\0'
rows={r['id']:r for r in load(SRC/'rows.json')}
for k,v in load(TR/'graphics/result-stats.en.json').items():
    jp=rows[k]['jp']
    pad='　'*max(0,6-len(jp))
    check(jp+pad,v+pad)
for k,v in load(WORK/'glossary/terms.json')['ranks'].items():
    check('Pay received.\n'+k+'→','Pay received.\n'+v+'→')
for c in load(WORK/'glossary/character-display.json')['characters']:
    f=c['fields']['name']
    jp=rows[f['source']]['jp']
    check(jp+' likes music.',f['en']+' likes music.')
for i in range(rm.COUNT):
    a,b=struct.unpack_from('<HH',elf,rm.INDEX+4*i)
    src=rm.string(elf,rm.BASE+a-BIAS).decode('cp932')
    en=rm.string(elf,rm.BASE+b-BIAS).decode('ascii')
    check(src,en)
for p in rm.ammo(elf):
    target=rm.run_lookup(elf,p+BIAS)-BIAS
    label=rm.string(elf,target).decode('ascii')
    assert 0<len(label)<=8,label
assert rm.string(elf,0x2a5410)==b'Imp.'
for s in ['Plain English','x'*448,'Unknown: 未登録','　','']:
    check(s,s)
print('Padded stats, ranks, embedded names, equipment and fallbacks passed')

# Check both Genju arrays, all terrain descriptors and the quoted restock form.
labels=load(TR/'graphics/battle-records.en.json')
assert {k for k in rows if k.startswith(('01609:','01610:'))}<=labels.keys()
for k,v in labels.items():
    if k=='ee:292a88':
        assert rm.string(elf,0x292a88)==v.encode()
        check(rows[k]['jp'],'Mori')
    else:check(rows[k]['jp'],v)
for k in ('ee:2a6fb0','ee:2a7020','ee:2a7090'):
    jp=rows[k]['jp']
    en=next(x['en'] for x in load(WORK/'glossary/items.json')['items'] if x['jp']==jp)
    check("'"+jp+"' restocked.","'"+en+"' restocked.")
cast=load(WORK/'glossary/character-display.json')['characters']
for prefix in ('01590:','01591:'):
    roster=[r for k,r in rows.items() if k.startswith(prefix)]
    for r,c in zip(roster,cast,strict=True):
        f=c['fields']
        expected=next(f[k]['en'] for k in ('name','familyName','shortName')
                      if rows[f[k]['source']]['jp']==r['jp'])
        check(r['jp'],expected)
print('Battle labels, full and short rosters and three Type 95 restock messages passed')

# Confirm the gradient, untouched padding and all five captions in the ISO.
# Every nonempty enemy record after the player vehicle range should
# resolve, even where the DBX and executable use different spellings.
expected={rows[k]['jp']:v for k,v in labels.items()}
for p in range(0x2a8b40,0x2a9860,112):
    src=rm.string(elf,p).decode('cp932')
    if src:check(src,expected[src])
import kerning
reference=bytearray((SRC/'SCPS_151.04').read_bytes())
for addr,part in kerning.install(reference).items():
    assert elf[addr-BIAS:addr-BIAS+len(part)]==part
from ui_font import war_bar
bar=war_bar()
with OUT.open('rb') as f:
    entry=archive(f)[1698]
    actual=unpack(readat(f,DATA+entry.offset,entry.stored),entry)
assert actual==bar.encode()
assert [r['text'] for r in bar.regions]==['Winning','Ahead','Even','Behind','Losing']
assert all(a==b or i-bar.start in bar.changed for i,(a,b) in enumerate(zip(actual,bar.src,strict=True)))
print('War Update color bar and five captions verified')

# The promotion handler joins the full roster name to this suffix.
assert rm.u32(elf,0x166928-BIAS)==0x0c056e34
suffix=rm.string(elf,0x284060).decode('ascii')
assert suffix==' gets a promotion.'
for c in cast:
    f=c['fields']['name']
    check(rows[f['source']]['jp']+suffix,f['en']+suffix)
actors=load(TR/'graphics/actors.en.json')
original_ee=(SRC/'SCPS_151.04').read_bytes()
assert len(actors)==43
for j in range(43):
    p=0x273520+j*76
    k=f'ee:{p:06x}'
    assert rm.string(elf,p)==rm.string(original_ee,p)
    assert elf[p+30:p+76]==original_ee[p+30:p+76]
    check(rows[k]['jp'],actors[k])
print('Verified 69 promotion messages and 43 actor names with original keys and metadata')
