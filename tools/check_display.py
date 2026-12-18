"""Check the display adapter in isolation, on disc or in an offline game state."""
import argparse,struct,zipfile,re
from pathlib import Path
from build import OUT,VERSION,EXE,MAIN,TR,SRC,DATA,archive,readat,unpack,load,slot,font
import display_names as dn
from check_inventory import read

def exercise(block,items,names,*,extended=None,items_only=False,menu=None,insert_names=None):
    import keystone as ks
    import unicorn as uc
    from unicorn.mips_const import (UC_MIPS_REG_SP as SP,UC_MIPS_REG_RA as RA,
        UC_MIPS_REG_A0 as A0,UC_MIPS_REG_A1 as A1,UC_MIPS_REG_A2 as A2,
        UC_MIPS_REG_A3 as A3,UC_MIPS_REG_PC as PC,UC_MIPS_REG_V0 as V0)
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS64+ks.KS_MODE_LITTLE_ENDIAN)
    src=Path(__file__).with_name('display_names.s').read_text()
    src='\n'.join(line.split('#')[0] for line in src.splitlines())
    assert bytes(asm.asm(src,dn.CODE)[0])==dn.PROGRAM
    if block.startswith(dn.TITLE_PROGRAM):
        tail=Path(__file__).with_name('cast_header.s').read_text()
        tail='\n'.join(line.split('#')[0] for line in tail.splitlines())
        header=bytes(asm.asm(tail,dn.TITLE_HEADER)[0])
        prefix=src.split('lw $8,4($a0)\nbeq $8,$zero,skip_title')[0].replace('0xb07c','0xb070')
        prefix=prefix.replace('0xb490','0xb4f0').replace('srl $9,$8,3','srl $9,$8,5')
        prefix=prefix.replace('andi $8,$8,7','andi $8,$8,31').replace('addiu $9,$9,384','addiu $9,$9,288')
        assert bytes(asm.asm(prefix,dn.CODE)[0])+header==dn.TITLE_PROGRAM
    cpu=uc.Uc(uc.UC_ARCH_MIPS,uc.UC_MODE_MIPS64+uc.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x600000)
    if menu:cpu.mem_write(0x39b8d0,menu)
    cpu.mem_write(dn.CODE,block)
    if extended:
        import cast_aliases as ca
        cpu.mem_write(ca.TAIL,extended)
    rd,wr=cpu.reg_read,cpu.reg_write
    stack,ret=0x510000,0x410000
    def start():
        for reg,val in zip((SP,RA,A0,A1,A2,A3),(stack,ret,0x31000,0x32000,0x33000,7)):
            wr(reg,val)
    def run(pc,end):
        cpu.emu_start(pc,end,count=30000)
        assert rd(PC)==end,(hex(pc),hex(rd(PC)),hex(end))
    def cstring(a):
        return bytes(cpu.mem_read(a,48)).split(b'\0')[0]
    # Stop at host game calls. Check the ABI and inputs, then simulate the return.
    for i,s in enumerate(items+['','']):
        start()
        cpu.mem_write(rd(A1),struct.pack('<I',0x34000))
        cpu.mem_write(0x34004,struct.pack('<I',i if i!=490 else 0xffffffff))
        if not s:
            run(dn.CODE,0x1ca1b0)
            assert rd(SP)==stack and rd(A1)==0x32000
            continue
        run(dn.CODE,0x13b580)
        assert rd(A0)==0x31000 and cstring(rd(A1))==s.encode(),(i,s,cstring(rd(A1)))
        run(rd(RA),ret)
        assert rd(SP)==stack and rd(V0)==0
    print('MIPS verified',len(items),'item labels and two out-of-range cases')
    if items_only:return
    for jp,en in [*names.items(),('Unknown',None),('Unknown Overflow',None),('',None)]:
        text=jp.encode('cp932')
        for heap in ([False,True] if len(text)<=10 else [True]):
            start()
            addr=rd(A2)
            cpu.mem_write(0x35000,text+b'\0')
            raw=struct.pack('<III',33,len(text),0x35000) if heap else (bytes([2*len(text)])+text).ljust(12,b'\0')
            cpu.mem_write(addr,raw)
            if en:
                run(dn.CODE+8,0x13b580)
                assert cstring(rd(A1))==en.encode() and rd(A0)==stack-48
                run(rd(RA),0x20e2d0)
                assert (rd(A0),rd(A1),rd(A2),rd(A3))==(0x31000,0x32000,stack-48,7)
                run(rd(RA),0x108490)
                assert rd(A0)==stack-48
                run(rd(RA),ret)
            else:
                run(dn.CODE+8,0x20e2d0)
                assert rd(RA)==ret and rd(A2)==addr
            assert cpu.mem_read(addr,12)==raw and rd(SP)==stack
        start()
        cpu.mem_write(rd(A1),text+b'\0')
        run(dn.CODE+16,dn.SPEAKER+8)
        assert rd(SP)==stack-144 and struct.unpack('<Q',cpu.mem_read(stack-112,8))[0]==ret
        assert cstring(rd(A1))==(en.encode() if en else text)
    print('MIPS verified',len(names),'aliases, speaker sizing inputs and unmatched label fallback')
    from unicorn.mips_const import UC_MIPS_REG_T0 as T0,UC_MIPS_REG_T1 as T1
    short=dn.short_forms(names)
    meals=dn.lunch_labels(items)
    for jp,en in [*names.items(),*meals.items(),*((s+'X',None) for s in meals),
                  ('Unknown',None),('鈴木　真央X',None),('',None)]:
        raw=jp.encode('cp932')
        start()
        cpu.mem_write(0x34000,raw+b'\0')
        wr(A3,0x34000)
        wr(T0,0x34000+len(raw))
        wr(T1,123)
        run(dn.TEXT_CALLS[0x1d18e8][1],0x107860)
        assert (rd(A0),rd(A1),rd(A2),rd(T1),rd(RA),rd(SP))==(0x31000,0x32000,0x33000,123,ret,stack)
        expected=meals[jp].encode() if jp in meals else short[en].encode() if en in short else raw
        if insert_names and jp in insert_names:expected=insert_names[jp].encode()
        assert cpu.mem_read(rd(A3),rd(T0)-rd(A3))==expected,(jp,expected,bytes(cpu.mem_read(rd(A3),rd(T0)-rd(A3))))
        assert cstring(0x34000)==raw
        for sep in (b' - ',b' + ',b' -',b' '):
            start()
            record=rd(A1)
            cpu.mem_write(record,struct.pack('<7I',22,7,7,0x36000,1,1,0x37000))
            for j,tail in enumerate((b'First Impression',b'What do you think?')):
                obj=0x36000+0x1000*j
                value=raw+sep+tail
                cpu.mem_write(obj,struct.pack('<III',65,len(value),obj+128))
                cpu.mem_write(obj+128,value+b'\0')
            pc=dn.TEXT_CALLS[0x1730b8][1]
            if en in short and sep==b' - ':
                for obj in (0x36000,0x37000):
                    run(pc,0x107860)
                    assert (rd(A0),rd(A1),rd(A2))==(obj,0,len(raw))
                    assert cpu.mem_read(rd(A3),rd(T0)-rd(A3))==en.encode()
                    pc=rd(RA)
                    for r in (A0,A1,A2,A3,V0,T0,T1):wr(r,0x50000)
            run(pc,0x186ee0)
            assert (rd(A0),rd(A1),rd(RA),rd(SP))==(0x31000,record,ret,stack)
    print('MIPS verified dialogue ranges, five lunch aliases and both menu fields, including near matches')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cpu',action='store_true',help='test MIPS with Keystone and Unicorn')
    ap.add_argument('--preview',action='store_true',help='test against pristine members before building')
    ap.add_argument('--title',action='store_true',help='include staged cast display calls in preview')
    ap.add_argument('--write',action='store_true',help='save the installed alias audit after CPU tests')
    ap.add_argument('--state',type=Path,help='check an offline PCSX2 Free mode capture')
    ap.add_argument('--expect',action='append',default=[],help='require a resident name or profile text sprite')
    ap.add_argument('--encounter',help='verify the First Impression prompt, menu copies and original keys')
    ap.add_argument('--items',type=int,nargs='+',help='require consecutive item ID labels paired with their descriptions')
    args=ap.parse_args()
    if args.write and (args.preview or not args.cpu):ap.error('--write requires --cpu on the installed disc')
    if not args.preview:args.title=True
    if (args.expect or args.items or args.encounter) and not args.state:ap.error('Expected values require --state')
    if args.items and (args.preview or any(i<0 or i>=489 for i in args.items)):
        ap.error('Use the built disc and item IDs 0 through 488')
    rows={r['id']:r for r in load(SRC/'rows.json')}
    w=font(9128)[1],font(9129)[1]
    items,names=dn.labels(rows,load(TR/'cast.en.json'),w)
    orig=(SRC/'SCPS_151.04').read_bytes()
    title_data=slot(11247)
    if args.title:
        import cast_aliases as ca
        import item_insert
        from build import WORK,disc_export
        translations={k:v for folder in (TR,TR/'scripts') for f in folder.glob('*.en.json')
                      for k,v in disc_export(f).items()}
        names=dn.title_names(rows,translations,names)
        keys=[f'11247:{m.start(1):06x}' for m in re.finditer(
            rb'(?m)^[ \t]*c\d+\s+-?\d+,?[ \t]+"([^"]+)"',title_data)]
        keys.extend(f'ee:{p:06x}' for p in (0x287d48,0x287d60,0x287d78,0x287d90,0x287fd8))
        names,extra=ca.primary(names,ca.aliases(rows,translations,names,keys))
    if args.preview:
        elf=bytearray(orig)
        if args.title:
            import result_labels
            assert ca.LIMIT==result_labels.HEAD
            result_labels.install(elf,{k:translations[k] for k in
                result_labels.KEYS+result_labels.EXTRA+result_labels.EVENT})
            result_area=bytes(elf[ca.LIMIT-ca.BIAS:dn.CODE-ca.BIAS])
        ovl=dn.install(elf,(SRC/'OVL_FREE.BIN').read_bytes(),items,names,title=args.title)
        inventory=slot(10199)
    else:
        with OUT.open('rb') as f:
            elf=readat(f,EXE,len(orig))
            ovl=readat(f,*MAIN['OVL_FREE.BIN'])
            files=archive(f)
            def member(i):
                x=files[i]
                return unpack(readat(f,DATA+x.offset,x.stored),x)
            inventory=member(10199)
            title_data=member(11247)
        assert sorted(keys)==sorted(load(WORK/'ui'/f'build-{VERSION}.json')['deferred'])
    # Verify the extensions before undoing their two call changes in a
    # temporary copy for the original adapter checks. Execute unmodified bytes.
    base=bytearray(elf)
    menu=insert_names=None
    if not args.preview and tuple(map(int,VERSION.split("."))) >= (0,8,1):
        p=0x37ae68-ca.BIAS
        assert base[p:p+8]==dn.jump(0x39b8e4,False)+bytes(4)
        base[p:p+8]=bytes.fromhex("3700093c70b02935")
        import menu_labels
        insert_names=menu_labels.labels(rows)
        menu=bytes(elf[0x39b8d0-ca.BIAS:0x39e500-ca.BIAS])
    if not args.preview:
        ca.verify(elf,extra)
        item_insert.apply(base,reverse=True)
        struct.pack_into('<I',base,ca.MISS-ca.BIAS,0x11400000|ca.branch(ca.MISS,ca.RET))
    dn.verify(base,ovl,inventory,items,names,title=args.title)
    extended=None
    if args.title:
        if args.preview:
            ca.install(elf,extra)
            assert elf[ca.LIMIT-ca.BIAS:dn.CODE-ca.BIAS]==result_area
        names.update(extra)
        report=dn.check_title_keys(slot(11247),title_data,orig,elf,rows,translations,names,keys)
        assert len(report)==136
        widths=[sum(metrics[ord(c)-32] for c in entry['english']) for entry in report.values()
                for metrics in w]
        print('Cast and executable keys',len(report),'widest alias',max(widths),'px')
        extended=bytes(elf[ca.TAIL-ca.BIAS:ca.LIMIT-ca.BIAS])
    block=bytes(elf[dn.CODE-dn.EE_FILE_BIAS:dn.LIMIT-dn.EE_FILE_BIAS])
    print(VERSION,'first and last item',items[0],items[-1])
    if args.cpu:exercise(block,items,names,extended=extended,menu=menu,insert_names=insert_names)
    if args.state:
        with zipfile.ZipFile(args.state) as z:ram=z.read('eeMemory.bin')
        assert ram[dn.CODE:dn.LIMIT]==block
        for pc in dn.TEXT_CALLS:
            off=pc-dn.EE_FILE_BIAS
            assert ram[pc:pc+4]==elf[off:off+4]
        if extended:
            assert ram[ca.TAIL:ca.LIMIT]==extended
            for pc in dn.TITLE_SITES:assert ram[pc:pc+4]==dn.jump(dn.CODE+8)
            if not args.preview:
                for pc,_,new in item_insert.changes():assert ram[pc:pc+len(new)]==new
        for pc,(_,expected) in dn.sites().items():assert ram[pc:pc+4]==expected
        assert ram[dn.SPEAKER:dn.SPEAKER+8]==dn.jump(dn.CODE+16,False)+bytes(4)
        # Text sprites have a 12-byte string at +0x50 and vtable at +0x74.
        hits=[]
        for m in re.finditer(re.escape(struct.pack('<I',0x3b6590)),ram):
            if m.start()<36 or m.start()%4:continue
            s=read(ram,m.start()-36)
            if s and s.isascii() and s.decode() in names.values():
                hits.append((hex(m.start()-36),s.decode()))
        print('Verified resident hooks. Matching text sprites',hits[:12])
        missing=set(args.expect)-{s for p,s in hits}
        assert not missing,('Missing resident sprites',missing)
        if args.encounter:
            name=args.encounter
            short=dn.short_forms(names)[name]
            original,=[jp for jp,en in names.items() if en==name]
            def resident(s):
                raw=s.encode('cp932')
                for m in re.finditer(re.escape(raw+b'\0'),ram):
                    for ref in re.finditer(re.escape(struct.pack('<I',m.start())),ram):
                        p=ref.start()-8
                        if p>=0 and p%4==0 and read(ram,p)==raw:return hex(p)
                raise ValueError('Missing string object for '+ascii(s))
            print('Prompt',resident('First impression of '+short+'?'))
            for suffix in (' - First Impression',' - What do you think?'):
                print('Menu',name+suffix,resident(name+suffix),'original',resident(original+suffix))
        if args.items:
            entries=dn.table(inventory,b'i')
            expected=[s for i in args.items for s in (items[i].encode(),entries[i][1])]
            # Scan for a string object containing the first label, then check all pairs.
            starts=[]
            for m in re.finditer(re.escape(expected[0]+b'\0'),ram):
                starts.append(m.start()-1)
                starts.extend(t.start()-8 for t in re.finditer(re.escape(struct.pack('<I',m.start())),ram))
            matches=[p for p in starts if p>=0 and p%4==0 and p+12*len(expected)<=len(ram)
                     and all(read(ram,p+12*j)==s for j,s in enumerate(expected))]
            assert matches,('Missing contiguous item labels and descriptions',args.items)
            print('Verified item pairs',args.items,'at',list(map(hex,matches)))
    if args.write:
        from build import dump
        from collections import Counter
        dump(WORK.parent/'docs/display-aliases.json',dict(
            version=VERSION, preserved_keys=len(report),
            groups=dict(Counter(v['group'] for v in report.values())),
            unique_keys=len({rows[k]['jp'] for k in report}),
            widest_pixels=max(widths), entries=report))

if __name__=='__main__':main()
