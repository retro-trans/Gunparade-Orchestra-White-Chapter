"""Load two item labels on the Status page of a disposable Ami test state.

Only open the menu. Do not use items, change equipment or save during previews.
This replaces the two record references, not the derived inventory fields.
"""
import argparse,struct,zipfile,re
from pathlib import Path
from debug import SRC,TR,WORK,STATES,VERSION,own,load,CONTROL,PAD_SITE,PAD,jump
from build import font
from check_inventory import read
import display_names as dn

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('state',type=Path)
    ap.add_argument('items',type=int,nargs=2)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    assert VERSION=='0.1.27' and all(0<=j<489 for j in args.items)
    src=args.state.resolve(strict=True)
    assert src.parent==STATES.resolve() and src.name.startswith(('v0126_ueda2_','v0127_'))
    target=SRC/('inventory-%03d-%03d-'%tuple(args.items)+src.name)
    gloss=load(WORK/'glossary/items.json')['items']
    with zipfile.ZipFile(src) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert len(ram)==0x2000000
        assert ram[PAD_SITE:PAD_SITE+4]==struct.pack('<I',jump(PAD))
        assert ram[CONTROL:CONTROL+4]==bytes(4)
        if src.name.startswith('v0126_'):
            # The only runtime changes in .27 are the display adapter and its call sites.
            rows={r['id']:r for r in load(SRC/'rows.json')}
            labels=dn.labels(rows,load(TR/'cast.en.json'),[font(i)[1] for i in (9128,9129)])
            elf=ram[dn.EE_FILE_BIAS:0x410e00]
            ovl=dn.install(elf,ram[dn.BASE:0x517200],*labels)
            for a,b in ((dn.CODE,dn.LIMIT),(dn.SPEAKER,dn.SPEAKER+8)):
                ram[a:b]=elf[a-dn.EE_FILE_BIAS:b-dn.EE_FILE_BIAS]
            for pc in dn.sites():ram[pc:pc+4]=ovl[pc-dn.BASE:pc-dn.BASE+4]
        assert ram[dn.CODE:dn.CODE+len(dn.PROGRAM)]==dn.PROGRAM
        def word(p):return struct.unpack_from('<I',ram,p)[0]
        def key(i):return gloss[i]['jp'].encode('cp932')
        # Record definitions are in a single 489-entry pointer vector.
        tables=[]
        for m in re.finditer(re.escape(key(270)+b'\0'),ram):
            p=m.start()-9
            if p%16 or word(p+4)!=270:continue
            for ref in re.finditer(re.escape(struct.pack('<I',p)),ram):
                base=ref.start()-4*270
                if base%4 or word(base)>=len(ram)-256:continue
                if all(0<word(base+4*i)<len(ram)-256 and
                       read(ram,word(base+4*i)+8)==key(i) for i in range(489)):tables.append(base)
        base,=tables
        candidates=[]
        for m in re.finditer(re.escape(struct.pack('<I',word(base+4*270))),ram):
            p=m.start()
            if p%4 or word(p+28)!=word(base+4*55):continue
            for ref in re.finditer(re.escape(struct.pack('<I',p)),ram):
                holder=ref.start()-12
                if holder%4 or word(holder+8)!=2:continue
                owner=word(holder)
                if 0<owner<len(ram)-0x5000 and word(owner+0x4a5c)==holder:
                    candidates.append(p)
        p,=candidates
        for q,i in enumerate(args.items):
            print(hex(p+28*q),gloss[i]['item'],gloss[i]['en'],gloss[i]['width24'],'px')
            struct.pack_into('<I',ram,p+28*q,word(base+4*i))
        print('Preview',src.name,'->',target.name)
        if not args.write:return
        if own():raise RuntimeError('Close the project emulator first')
        with zipfile.ZipFile(target,'x') as out:
            for name in z.namelist():out.writestr(name,ram if name=='eeMemory.bin' else z.read(name))
        with zipfile.ZipFile(target) as out:
            assert out.namelist()==z.namelist()
            for name in z.namelist():
                assert out.read(name)==(ram if name=='eeMemory.bin' else z.read(name))
        print('Verified isolated inventory preview')
if __name__=='__main__':main()
