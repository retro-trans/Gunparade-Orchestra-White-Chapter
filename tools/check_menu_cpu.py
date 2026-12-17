"""Exercise the queued item and requisition menu calls without building a disc."""
import struct
import unicorn as uc
from unicorn import mips_const as m
from build import SRC, TR, load
from addresses import EE_FILE_BIAS as BIAS
from free_ui import u32, string, fixed_slot
import scene_parameters as scene
import display_names as dn
import requisition_menu as menu

def check():
    src=(SRC/'SCPS_151.04').read_bytes()
    out=bytearray(src)
    texts={}
    for directory in (TR,TR/'scripts'):
        for path in directory.glob('*.en.json'):
            texts.update(load(path))
    for k,t in texts.items():
        if not k.startswith('ee:'):continue
        p=int(k[3:],16)
        if 0x2a4310<=p<0x2a4428 or p==scene.TITLE:
            field=fixed_slot(src,p,t.encode('ascii'))
            out[p:p+len(field)]=field
    menu.install(src,out,texts)
    menu.verify(src,out,texts)
    rows={r['id']:r for r in load(SRC/'rows.json')}
    from build import font
    items,names=dn.labels(rows,load(TR/'cast.en.json'),(font(9128)[1],font(9129)[1]))
    dn.install(out,(SRC/'OVL_FREE.BIN').read_bytes(),items,names)
    scene.install(out)
    scene.verify(out)
    cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x600000)
    cpu.mem_write(BIAS,bytes(out))
    rd,wr=cpu.reg_read,cpu.reg_write
    sp,ra,a0,a1,pc=m.UC_MIPS_REG_SP,m.UC_MIPS_REG_RA,m.UC_MIPS_REG_A0,m.UC_MIPS_REG_A1,m.UC_MIPS_REG_PC
    stack,handle,target=0x510000,0x32000,0x31000
    def run(site,end,source):
        wr(sp,stack)
        wr(a0,target)
        wr(a1,source)
        wr(m.UC_MIPS_REG_S0,handle)
        wr(m.UC_MIPS_REG_S2,handle)
        cpu.emu_start(site+BIAS,end,count=8000)
        assert rd(pc)==end,(hex(site),hex(rd(pc)))
    def label():
        return bytes(cpu.mem_read(rd(a1),48)).split(b'\0')[0].decode('ascii')
    for i,name in enumerate(items):
        cpu.mem_write(handle,struct.pack('<I',0x34000))
        cpu.mem_write(0x34004,struct.pack('<I',i))
        run(scene.ITEM,0x13b580,handle)
        assert rd(a0)==stack+0x50 and label()==name
        cpu.emu_start(rd(ra),scene.ITEM+BIAS+8,count=20)
        assert rd(pc)==scene.ITEM+BIAS+8 and rd(sp)==stack
    tested=0
    for category,(start,count) in enumerate(menu.KINDS,1):
        for j in range(-1,count+1):
            cpu.mem_write(handle,struct.pack('<II',category,j&0xffffffff))
            src_p=u32(src,start+28*j+4)-BIAS if 0<=j<count else -1
            valid=src_p>=0 and bool(string(src,src_p))
            for site in menu.ID_CALLS:
                run(site,0x13b580 if valid else 0x1cb2a0,0)
                assert rd(ra)==site+BIAS+8 and rd(sp)==stack and rd(a0)==target
                if valid:assert label()==texts[menu.key(src_p)]
                else:assert rd(a1)==handle
                tested+=1
            if valid:
                run(menu.CALL,0x13b580,u32(out,start+28*j+4))
                assert rd(a0)==stack+0x80 and label()==texts[menu.key(src_p)]
    for p,caption,_ in menu.FOOD:
        run(menu.CALL,0x13b580,p+BIAS)
        assert label()==texts[menu.key(caption)]
    print('Verified',len(items),'inventory calls and',tested,'order history calls plus both food labels')

if __name__=='__main__':
    check()
