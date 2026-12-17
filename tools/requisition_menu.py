"""SCPS-15104 requisition list. File offsets unless otherwise stated."""
import struct
from addresses import EE_FILE_BIAS as BIAS
from free_ui import string, u32

# Indexed key, stride, valid indices, menu records, local string pool.
TABLES = (
    (0x2a1080,56,172,0x275910,0x2a3660,0x2a3fd8),
    (0x2a6060,112,127,0x277040,0x2a9860,0x2aa480),
    (0x2a4a80,32,10,0x276dd0,0x2a4be0,0x2a4e48),
)
CALL=0x6c110
CODE=0x2a3660
INDEX=0x2a9860
BASE=0x3a0000
COUNT=126
BY_ID=CODE+104
ID_CALLS=(0x6d894,0x6db54)
KINDS=((0x277040,127),(0x277040,127),(0x275910,172),(0x275910,172),
       (0x276dd0,10),(0x276c20,8))
FOOD=((0x284540,0x289a90,0x289a90),(0x284578,0x289aa8,0x289aa0))
CLASS_POOL=0x2aa3a0
SUPPLY_POOL=0x2a4e20
CLASS_FIELDS=(*range(0x2a46a0,0x2a46d8,8),0x2a4960,0x2a4968,0x2a4978)
CLASS_TABLES=((0x276d30,0x1b4428),(0x276db0,0x1b7550))

def key(p):
    return f'ee:{p:06x}'

def routine():
    # a0 = string destination, a1 = original key. Tail call the original
    # constructor with either the display alias or the unmodified input.
    ops=[
        # Food uses two keys outside the 0x3a0000 table. Reuse the labels
        # from the order history without changing the comparisons.
        0x3c080038,0x25094440,
        0x11250006,0x3c080039,
        0x25290038,0x15250005,0,
        0x0804ed60,0x250599a0,
        0x0804ed60,0x25059990,
        0x3c08003a,                         # lui t0,0x3a
        0x35090000|(INDEX+BIAS-BASE),       # ori t1,t0,index
        0x00a85023,                         # subu t2,a1,t0
        0x952b0000,                         # loop: lhu t3,0(t1)
        0x11600007,0,                       # beqz t3,original
        0x116a0003,0,                       # beq t3,t2,found
        0x1000fffa,0x25290004,              # b loop / addiu t1,t1,4
        0x952b0002,                         # found: lhu t3,2(t1)
        0x010b2821,                         # addu a1,t0,t3
        0x0804ed60,0,                       # original: j 0x13b580
    ]
    return struct.pack('<25I',*ops)+bytes(4)

def id_routine():
    # Order history passes a category and ID instead of a name. Preserve
    # both arguments until a nonempty name is found. Use the original
    # routine for unlisted categories, empty entries and invalid IDs.
    ops=[
        0x8ca80000,0x8ca90004,             # lw t0,0(a1) / lw t1,4(a1)
        0x2508ffff,0x2d0a0006,             # categories 1..6
        0x11400011,0x000840c0,             # beqz t2,old / sll t0,t0,3
        0x3c0a003a,0x01485021,             # t2 = base + category offset
        0x8d4b0000,0x8d4a0004,             # pointer and count
        0x012a502b,0x1140000a,             # sltu t2,t1,t2 / beqz t2,old
        0x000950c0,0x01495023,0x000a5080,  # ID * 28
        0x016a5821,0x8d6a0004,             # record name
        0x11400004,0,                      # null pointer
        0x914b0000,0x15600003,0,           # bnez t3,display
        0x08072ca8,0,                      # old: j original
        0x08000000|((CODE+BIAS)>>2),0x01402821,
    ]
    data=BY_ID+4*len(ops)+BIAS-BASE
    ops[8]+=data
    ops[9]+=data
    return struct.pack('<26I',*ops)+b''.join(struct.pack('<II',p+BIAS,n) for p,n in KINDS)

def entries(src,table):
    base,stride,n,start,lo,hi=table
    for j in range(n+1):
        for field in (4,16,20):
            site=start+28*j+field
            p=u32(src,site)-BIAS
            if lo<=p<hi:
                yield site,p,base+stride*j if field==4 and j<n else None

def ammo(src):
    return [u32(src,0x276c00+j*4)-BIAS for j in range(8)]

def alias_keys(src):
    return {key(p) for t in TABLES for _,p,k in entries(src,t) if k and string(src,p)}|{key(p) for p in ammo(src)}

def pooled(p):
    return (any(lo<=p<hi for *_,lo,hi in TABLES) or 0x2a42a0<=p<0x2a4310
            or p in (0x289a90,0x289aa8) or p in CLASS_FIELDS)

def class_tables(src,out,translations):
    # The original tables also construct proficiency keys. Redirect only
    # the confirmation text and the skill caption to the translated copies.
    pos=CLASS_POOL+56
    for n,(old,pc) in enumerate(CLASS_TABLES):
        new=CLASS_POOL+n*28
        assert u32(src,pc)==0x3c020037 and u32(src,pc+8)==0x24420000+((old+BIAS)&65535)
        struct.pack_into('<I',out,pc,0x3c02003b)
        struct.pack_into('<I',out,pc+8,0x24420000+((new+BIAS)&65535))
        for j in range(7):
            p=u32(src,old+4*j)-BIAS
            if p==0x2a4970:
                assert not string(src,p)
                target=p
            else:
                assert p in CLASS_FIELDS
                name=translations[key(p)].encode('ascii')+b'\0'
                assert pos+len(name)<=TABLES[1][-1]
                out[pos:pos+len(name)]=name
                target=pos
                pos=(pos+len(name)+3)&~3
            struct.pack_into('<I',out,new+j*4,target+BIAS)

def install(src,out,translations):
    assert u32(src,CALL)==u32(out,CALL)==0x0c04ed60
    assert u32(src,CALL-4)==0x8e050004 and u32(src,CALL+4)==0x27a40080
    aliases={}
    assert src[0x289a90:0x289ab0]==out[0x289a90:0x289ab0]
    for p,label,target in FOOD:
        assert string(src,p)==string(src,label)
        name=translations[key(label)].encode('ascii')
        assert len(name)<16
        out[target:target+16]=name.ljust(16,b'\0')
    assert u32(out,0xcb6ec)==0x24a599a8
    struct.pack_into('<I',out,0xcb6ec,0x24a599a0)
    for site in ID_CALLS:
        assert u32(out,site)==0x0c072ca8
        struct.pack_into('<I',out,site,0x0c000000|((BY_ID+BIAS)>>2))
    for table in TABLES:
        lo,hi=table[-2:]
        assert out[lo:hi]==src[lo:hi]
        known={p for _,p,_ in entries(src,table)}
        assert all(i in known for i in range(lo,hi) if src[i] and not src[i-1])
        buf=bytearray()
        if lo==CODE:buf.extend(routine()+id_routine())
        if lo==INDEX:buf.extend(bytes(4*(COUNT+1)))
        def put(text):
            pos=lo+len(buf)
            buf.extend(text+b'\0')
            buf.extend(bytes(-len(buf)%4))
            return pos
        if lo==CODE:
            for p in ammo(src):aliases[p]=put(translations[key(p)].encode('ascii'))
        moved={}
        for site,p,primary in entries(src,table):
            original=string(src,p)
            if p not in moved:
                text=translations[key(p)].encode('cp932') if key(p) in translations else original
                dest=put(text)
                if primary and original:
                    assert string(src,primary)==original and primary not in aliases
                    aliases[primary]=dest
                    dest=primary
                moved[p]=dest
            assert u32(out,site)==p+BIAS
            struct.pack_into('<I',out,site,moved[p]+BIAS)
        assert len(buf)<=hi-lo,(hex(lo),len(buf),hi-lo)
        if lo==INDEX:assert lo+len(buf)<=CLASS_POOL
        if lo==0x2a4be0:assert lo+len(buf)<=SUPPLY_POOL
        out[lo:hi]=buf.ljust(hi-lo,b'\0')
    # The stock update takes a numeric ID. Only the subsequent name vector
    # uses this copy of the eight supply labels.
    for j,p in enumerate(ammo(src)):
        struct.pack_into('<I',out,SUPPLY_POOL+4*j,aliases[p]+BIAS)
    assert u32(out,0x6f000)==0x3c100037 and u32(out,0x6f020)==0x2610ce10
    struct.pack_into('<I',out,0x6f000,0x3c10003a)
    struct.pack_into('<I',out,0x6f020,0x26100000+((SUPPLY_POOL+BIAS)&65535))
    class_tables(src,out,translations)
    assert len(aliases)==COUNT
    for j,(p,dest) in enumerate(sorted(aliases.items())):
        struct.pack_into('<HH',out,INDEX+4*j,p+BIAS-BASE,dest+BIAS-BASE)
    struct.pack_into('<I',out,CALL,0x0c000000|((CODE+BIAS)>>2))

def run_lookup(out,addr,record=None):
    """Execute the actual list adapter including branch delay slots."""
    pc=CODE if record is None else BY_ID
    regs=[0]*32
    regs[5]=addr
    delayed=None
    for _ in range(8*(COUNT+10)):
        op=u32(out,pc)
        a,b,c=op>>21&31,op>>16&31,op>>11&31
        imm=op&65535
        signed=imm-65536 if imm>=32768 else imm
        target=None
        if op==0:pass
        elif op>>26==15:regs[b]=imm<<16
        elif op>>26==13:regs[b]=regs[a]|imm
        elif op>>26==9:regs[b]=regs[a]+signed
        elif op>>26==37:regs[b]=struct.unpack_from('<H',out,regs[a]+signed-BIAS)[0]
        elif op>>26==35:
            regs[b]=record[signed//4] if a==5 else u32(out,regs[a]+signed-BIAS)
        elif op>>26==36:regs[b]=out[regs[a]+signed-BIAS]
        elif op>>26==11:regs[b]=int((regs[a]&0xffffffff)<imm)
        elif op&0xfc00003f==0x2b:regs[c]=int((regs[a]&0xffffffff)<regs[b])
        elif op&0xfc00003f==0:regs[c]=regs[b]<<(op>>6&31)
        elif op>>26==5:
            if regs[a]!=regs[b]:target=pc+4+signed*4
        elif op>>26==4:
            if regs[a]==regs[b]:target=pc+4+signed*4
        elif op>>26==2:target=((op&0x3ffffff)<<2)-BIAS
        elif op&0xfc00003f==0x23:regs[c]=(regs[a]-regs[b])&0xffffffff
        elif op&0xfc00003f==0x21:regs[c]=regs[a]+regs[b]
        else:raise AssertionError(hex(op))
        pc,delayed=(pc+4 if delayed is None else delayed),target
        if pc==0x13b580-BIAS:return regs[5]
        if pc==0xcb3a0:
            assert regs[5]==addr
            return None
    raise AssertionError('List alias lookup did not return')

def verify(src,out,translations):
    assert len(src)==len(out)
    assert (u32(out,CALL)&0x3ffffff)*4==CODE+BIAS and u32(out,CALL)>>26==3
    assert out[CODE:BY_ID]==routine()
    assert out[BY_ID:BY_ID+len(id_routine())]==id_routine()
    assert run_lookup(out,0x381234)==0x381234 and run_lookup(out,0)==0
    clean=bytearray(out)
    assert u32(out,0x6f000)==0x3c10003a and u32(out,0x6f020)==0x26104d20
    assert out[0x26cf10:0x26cf30]==src[0x26cf10:0x26cf30]
    for i in (0x6f000,0x6f020):clean[i:i+4]=src[i:i+4]
    for n,(old,pc) in enumerate(CLASS_TABLES):
        assert src[old:old+28]==out[old:old+28]
        assert u32(out,pc)==0x3c02003b and u32(out,pc+8)>>16==0x2442
        table=0x3b0000+struct.unpack_from('<h',out,pc+8)[0]-BIAS
        assert table==CLASS_POOL+n*28
        for j in range(7):
            p=u32(src,old+j*4)-BIAS
            assert string(src,p)==string(out,p)
            expected=b'' if p==0x2a4970 else translations[key(p)].encode('ascii')
            dest=u32(out,table+j*4)-BIAS
            assert dest==p if not expected else CLASS_POOL+56<=dest<TABLES[1][-1] and dest%4==0
            assert string(out,dest)==expected
        for i in (pc,pc+8):clean[i:i+4]=src[i:i+4]
    for pc in (0x1b3064,0x1b40e4,0x1b3784,0x1b4334):
        assert u32(out,pc)==u32(src,pc)
    for site in ID_CALLS:
        assert u32(out,site)==0x0c000000|((BY_ID+BIAS)>>2)
        clean[site:site+4]=src[site:site+4]
    assert u32(out,0xcb6ec)==0x24a599a0
    clean[0xcb6ec:0xcb6f0]=src[0xcb6ec:0xcb6f0]
    for p,label,target in FOOD:
        assert string(out,p)==string(src,p)
        assert run_lookup(out,p+BIAS)==target+BIAS
        assert string(out,target)==translations[key(label)].encode('ascii')
    clean[0x289a90:0x289ab0]=src[0x289a90:0x289ab0]
    for kind,(start,count) in enumerate(KINDS,1):
        for j in range(-1,count+1):
            dest=run_lookup(out,0,(kind,j))
            p=u32(src,start+j*28+4)-BIAS if 0<=j<count else -1
            if p<0 or not string(src,p):
                assert dest is None
            else:
                assert dest and string(out,dest-BIAS)==translations[key(p)].encode('ascii')
    for kind in (0,7,8,0xffffffff):assert run_lookup(out,0,(kind,0)) is None
    clean[CALL:CALL+4]=src[CALL:CALL+4]
    seen=set()
    for table in TABLES:
        base,stride,n,start,lo,hi=table
        assert src[base:base+n*stride]==out[base:base+n*stride]
        for site,p,primary in entries(src,table):
            dest=u32(out,site)-BIAS
            if primary and string(src,p):
                assert string(src,p)==string(out,dest)==string(src,primary)
                dest=run_lookup(out,dest+BIAS)-BIAS
                seen.add(key(p))
            expected=translations[key(p)].encode('cp932') if key(p) in translations else string(src,p)
            assert lo<=dest<hi and string(out,dest)==expected,key(p)
            clean[site:site+4]=src[site:site+4]
        clean[lo:hi]=src[lo:hi]
    for j,p in enumerate(ammo(src)):
        original=u32(src,0x26cf10+j*4)-BIAS
        assert string(src,original)==string(out,original)==string(src,p)
        assert u32(out,SUPPLY_POOL+4*j)==run_lookup(out,p+BIAS)
        assert u32(out,0x276c24+28*j)==p+BIAS==u32(out,0x276c00+j*4)
        assert string(src,p)==string(out,p)
        assert string(out,run_lookup(out,p+BIAS)-BIAS)==translations[key(p)].encode('ascii')
        for off in (16,20):
            site=0x276c20+j*28+off
            assert u32(src,site)==u32(out,site)
            i=u32(src,site)-BIAS
            assert string(out,i)==translations[key(i)].encode('ascii')
        seen.add(key(p))
    assert seen==alias_keys(src) and len(seen)==COUNT
    return bytes(clean)

def audit(rows,groups,translations,metrics):
    from build import SRC,TR,load,measured
    from free_ui import fixed_slot
    from unicodedata import normalize
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda p:u32(src,p)
    header=w(28)
    assert w(header)==1 and w(header+8)-w(header+4)==BIAS
    assert w(header+24)&1 and w(header+4)<=CODE<BY_ID+len(id_routine())<=w(header+4)+w(header+16)
    labels=groups['requisition-list.en.json']
    helptext=groups['requisition-help.en.json']
    index=load(TR/'reference/requisition-index.en.json')
    assert labels.keys()==alias_keys(src) and len(helptext)==16
    assert len(index)==163
    # Verify the four loops, including strcmp, bounds and byte strides.
    for pc,count,step in [(0x1a4a38,172,56),(0x1bba58,127,112),
                          (0x1ae6c8,10,32),(0x1a7448,8,4)]:
        assert w(pc)==0x0c04eda4 and w(pc+24)==0x2a220000+count
        assert w(pc+32)==0x26100000+step
    assert w(0x6ca90)==0x8c450010 and w(0x6cac0)==0x8c450014
    assert w(0x70458)==0x8e050004 and w(0x70520)==0x8e050004
    assert groups['class-change.en.json'].keys()=={key(p) for p in CLASS_FIELDS}
    assert w(0x1b4440)==0xc04d144 and w(0x1b4444)==0x24a55030
    assert w(0x1b411c)==0xc051ab4 and w(0x1b3810)==0xc051ab4
    for p in CLASS_FIELDS[:7]:
        assert measured(translations[key(0x2a5130)]%translations[key(p)],*metrics)[1]<=320
    assert w(0x6d898)==0x0240282d and w(0x6db58)==0x0200282d
    assert [w(0x289ab0+i*4)-BIAS for i in range(8)]==[
        0xcb6f8,0xcb3d8,0xcb3d8,0xcb534,0xcb534,0xcb618,0xcb6a8,0xcb6c4]
    assert w(0x6c2b4)==0x2631ca40 and w(0x6c2f4)==0x2631001c
    assert w(0x6c900)==0x0c04eda4 and w(0x6c904)==0x24a54478
    for j,(p,label,_) in enumerate(FOOD):
        assert w(0x26cb44+28*j)==p+BIAS
        assert translations[key(label)]==translations[('10199:00bdf4','10199:00beb4')[j]]
    for k,item in index.items():
        p=int(k[3:],16)
        text=string(src,p).decode('cp932')
        if k in rows:assert rows[k]['jp']==text
        else:assert p==0x2a4b20
        if item['source']:
            other=item['source']
            assert normalize('NFKC',text).strip()==normalize('NFKC',rows[other]['jp']).strip()
            if other in translations:assert item['en']==translations[other]
        if k in labels:assert labels[k]==item['en']
    for table in TABLES:
        for _,p,primary in entries(src,table):
            if primary and string(src,p):
                assert labels[key(p)]==index[key(primary)]['en']
    # All references to each pool must belong to the relocated fields.
    known={site for t in TABLES for site,_,_ in entries(src,t)}
    for j,(v,) in enumerate(struct.iter_unpack('<I',src)):
        if 0x3a0000<=v<0x3b0000 and any(lo<=v-BIAS<hi for *_,lo,hi in TABLES):
            assert j*4 in known,hex(j*4)
    out=bytearray(src)
    for k,t in helptext.items():
        p=rows[k]['offset']
        if not pooled(p):
            field=fixed_slot(src,p,t.encode('ascii'))
            out[p:p+len(field)]=field
    before=bytes(out)
    install(src,out,translations)
    assert verify(src,out,translations)==before
    widths=[(measured(t,*metrics)[1],k) for k,t in (labels|helptext).items()]
    assert max(widths)[0]<=526
    print('Requisition aliases',len(labels),'widest',max(widths))
    assert src[0x2a10dc:0x2a10e4]==struct.pack('<ff',0.4,1)
    # Invalid indices return sentinel records beyond the normal table bounds.
    assert w(0x1a49ac)==0x24423520 and string(src,0x2a3620)==bytes.fromhex('817c')*10
    assert w(0x1a750c)==0x24426c00 and w(0x276d04)==BIAS+0x2a4428
    assert w(0x1ae68c)==0x24426de8 and w(0x276eec)==BIAS+0x2a4e40
    assert string(src,0x2a4428)==string(src,0x2a4e40)==string(out,u32(out,0x276eec)-BIAS)
    assert struct.unpack_from('<4h',src,0x2a06b8)==(1000,0,2500,0)
    assert struct.unpack_from('<4h',src,0x2a0708)==(3500,-800,0,0)
    assert struct.unpack_from('<4h',src,0x2a0b88)==(2500,2500,0,0)
    fields=(0x2a06bc,0x2a0708,0x2a0b88,0x2a10dc,0x284540,0x284578,0x2a3620,0x2a4428,0x2a4e40)
    assert w(0x6f03c)==0x2a830008 and w(0x6f050)==0x26100004
    assert w(0x6f0bc)==0xc05bf48 and w(0x6f0c0)==0x0280282d
    assert w(0x6f0c4)==0x8e050000 and w(0x6f0f0)==0xc04ee14
    supply={key(w(0x26cf10+j*4)-BIAS) for j in range(8)}
    # The second name also occurs in the inventory placement keys.
    supply.remove('ee:283960')
    return ((index.keys()&rows.keys())-labels.keys())|{key(p) for p in fields}|supply
