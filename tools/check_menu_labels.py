"""Exercise the installed PS2 label lookup on local-only synthetic objects."""
from build import *
import menu_labels as ml
import unicorn as uc
from unicorn.mips_const import *
cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
cpu.mem_map(0,0x900000)
with OUT.open('rb') as f:
    elf=readat(f,EXE,MAIN['SCPS_151.04'][1])
cpu.mem_write(0x100000,elf[256:0x311000])
def word(p,*v):cpu.mem_write(p,struct.pack('<%dI'%len(v),*v))
def obj(a,s):
    if len(s)<11:cpu.mem_write(a,bytes([len(s)*2])+s+b'\0')
    else:
        word(a,65,len(s),a+32)
        cpu.mem_write(a+32,s+b'\0')
items=load(WORK/'glossary/items.json')['items']
word(0x410f28,0x600000)
word(0x600600,0x601000)
word(0x601004,489,0x602000)
for i,item in enumerate(items):
    p=0x610000+i*128
    word(0x602000+4*i,p)
    word(p+4,i)
    obj(p+8,item['jp'].encode('cp932'))
rows={r['id']:r for r in load(SRC/'rows.json')}
names=ml.labels(rows)
for c in load(WORK/'glossary/character-display.json')['characters']:
    f=c['fields']['name']
    names[rows[f['source']]['jp']]=f['en']
rd=cpu.reg_read
def execute(pc,end,args):
    for j,v in enumerate(args):cpu.reg_write(UC_MIPS_REG_A0+j,v)
    cpu.reg_write(UC_MIPS_REG_SP,0x800000)
    cpu.reg_write(UC_MIPS_REG_RA,0x810000)
    cpu.emu_start(pc,end,count=60000)
    assert rd(UC_MIPS_REG_PC)==end,(hex(rd(UC_MIPS_REG_PC)),hex(end))
def test(k,v):
    s=k.encode('cp932')
    obj(0x700000,s)
    execute(0x39b9b0,0x13b580,[0x710000,0x700000])
    actual=bytes(cpu.mem_read(rd(UC_MIPS_REG_A1),48)).split(b'\0')[0]
    assert actual==v.encode(),(k,v,actual)
for k,v in names.items():test(k,v)
for item in items:test(item['jp'],item['en'])
print(len(names),'labels and',len(items),'items passed')
for k,v in ml.labels(rows).items():
    s=k.encode('cp932')
    cpu.mem_write(0x700000,s+b'\0')
    execute(0x39b670,0x107860,[0x710000,0,0,0x700000,0x700000+len(s),3])
    a,b=rd(UC_MIPS_REG_A3),rd(UC_MIPS_REG_T0)
    assert b-a==len(v) and bytes(cpu.mem_read(a,b-a))==v.encode(),(k,v)
print('Verified insertion ranges')

# Check all exact terms from both stat arrays, including duplicate labels.
terms={r['jp'] for k,r in rows.items() if 'ee:281738'<=k<'ee:281ad8' or 'ee:289738'<=k<'ee:289950'}
assert len(terms)==80 and not terms-names.keys()
assert len(items)==489
for raw in (b'', b'Already English', b'20 test', b'G test', b'x'*31):
    obj(0x700000,raw)
    execute(0x39b9b0,0x1085d0,[0x710000,0x700000])
    assert rd(UC_MIPS_REG_A1)==0x700000
print('Both stat arrays and unknown-label fallback verified')
