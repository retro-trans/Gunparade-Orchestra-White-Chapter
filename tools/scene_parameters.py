"""Check the item selection window, scene keys and non-script font data."""
import struct
import display_names as dn
from addresses import EE_FILE_BIAS as BIAS
from free_ui import u32,string

ITEM=0x871f0
TITLE=0x285bd0
ATLAS=(0x2788d0,0x278ecc,0x2792ec,0x2793fc,0x2794f8,
       0x2795ec,0x279674,0x279750,0x279780,0x279b84)

def install(elf):
    assert elf[ITEM:ITEM+4]==dn.jump(0x1ca1b0)
    elf[ITEM:ITEM+4]=dn.jump(dn.CODE)

def verify(elf,*,title=False):
    assert string(elf,TITLE)==b'Items'
    assert elf[ITEM:ITEM+4]==dn.jump(dn.CODE)
    program=dn.TITLE_PROGRAM if title else dn.PROGRAM
    assert elf[dn.CODE-BIAS:dn.CODE-BIAS+len(program)]==program
    # Original inventory handle in a1 and destination in a0.
    assert u32(elf,ITEM-4)==0x0040282d and u32(elf,ITEM+4)==0x27a40050
    assert u32(elf,0x87218)==0x0c04ee14
    for call in (0xff7e0,0xff8b0):assert u32(elf,call)==0xc061c14
    for call in (0xff838,0xff918):assert u32(elf,call)==0xc082bac

def audit(rows,values,translations):
    from build import SRC,TR,load
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda i:u32(src,i)
    key=lambda p:f'ee:{p:06x}'
    assert values=={key(TITLE):translations['ee:28c998']}
    elf=bytearray(src)
    install(elf)
    elf[TITLE:TITLE+8]=values[key(TITLE)].encode('ascii').ljust(8,b'\0')
    dn.check_space(src)
    elf[dn.CODE-BIAS:dn.CODE-BIAS+len(dn.PROGRAM)]=dn.PROGRAM
    verify(elf)
    # The extractor interpreted packed pairs of 4-bit texels as CP932.
    atlas=w(0x27cfe8)-BIAS
    assert atlas==0x278870 and w(0x27cfec)==0x00400200
    rects=[]
    for first,count,fmt in [(0x27cc30,94,'<HHBBBBH'),(0x27c870,96,'<5H')]:
        rects.extend(struct.unpack_from(fmt,src,first+10*i)[:4] for i in range(count))
    for p in ATLAS:
        y,x=divmod(2*(p-atlas),512)
        assert any(a<=x+2 and x<a+width and b<=y<b+height for a,b,width,height in rects)
        assert src.startswith(rows[key(p)]['jp'].encode('cp932')+b'\0',p)
    kept={key(p) for p in ATLAS}
    # Fullwidth decimal formatting is also used in generated lookup names.
    # The caller at 0x150508 reads two bytes for each digit.
    for j in range(10):
        p=0x287520+8*j
        assert w(0x26d160+4*j)==p+BIAS
        assert string(src,p)==bytes((0x82,0x4f+j))
        kept.add(key(p))
    assert w(0xa32d8)==0xc440d060 and w(0xa3348)==0xc440d084
    assert w(0xa3394)==0x24a57470 and w(0xa3570)==0x24a57478
    assert w(0xa3540)==0xc068c6c and w(0x150508)==0xc068d00
    assert [w(i) for i in (0x150530,0x15054c,0x15056c,0x150588)]==[
        0x80430000,0x80440001,0x80430002,0x80440003]
    assert string(src,0x287570)==b'\x81\x40' and string(src,0x287578)==b'\x81\x7c'
    # The punctuation and small kana form the line-break exclusion list.
    assert w(0x3108e0)==BIAS+0x288410
    chars=string(src,0x288410).decode('cp932')
    assert len(chars)==41 and chars==rows[key(0x288410)]['jp']
    kept.update(map(key,(0x287570,0x287578,0x288410)))
    records=load(TR/'reference/scene-parameters.en.json')
    assert len(records)==21 and sum(len(v['sites']) for v in records.values())==39
    for k,entry in records.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932') and entry['en'].isascii()
        for site in entry['sites']:
            x=int(site,16)
            reg=w(x)>>21&31
            assert w(x)>>26==9 and w(x)&65535==(p+BIAS)&65535
            assert 0x3c000000+(reg<<16)+((p+BIAS+32768)>>16) in [w(j) for j in range(x-48,x,4)]
    # Locations coincide with scene files. Actor names pass through the
    # roster lookup and voice cues use the same call as the voice script.
    assert string(src,0x2824d8)==b'in_1a09a_14a' and string(src,0x282500)==b'in_1b01a_1b19a'
    assert w(0x51530)==0xc05c8b4 and w(0x515e8)==0xc05a998
    assert w(0x14cb5c)==0xc08d9b4 and w(0x1dc9d0)==0xc13d608
    assert w(0x89a7c)==w(0xe76ac)==w(0xe76fc)==0xc05da44
    assert w(0x783bc)==0xc05e278 and w(0x78b10)==0xc05be9c
    assert w(0x861d8)==0xc058140 and w(0xce890)==0xc073a3c
    assert w(0xe9c50)==0xc068d00 and w(0xe9cf0)==0xc05f210
    assert w(0x7c95c)==0xc1175c0
    assert load(TR/'speaker-roles.en.json')['09653:0009e1']==records['ee:283fb8']['en']
    assert rows['09653:0009e1']['jp']==rows['ee:283fb8']['jp']
    return kept|records.keys()
