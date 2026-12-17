"""Result-screen string tables in SCPS-15104. File offsets throughout."""
import struct
from addresses import EE_FILE_BIAS as BIAS
from free_ui import string,u32,fixed_slot

HEADERS=(0x2ab1d0,0x2ab380)
ROSTER=(0x2ab360,0x2ab370)
OUTCOMES=(0x2ab430,0x2ab438,0x2ab440,0x2ab450,0x2ab458)
LEVELS=tuple(range(0x2ab460,0x2ab4a8,8))
MISSIONS=(0x2ab4a8,0x2ab4a8,0x2ab4b0,0x2ab4b0,0x2ab4c0,0x2ab4c8,0x2ab4d8,
          0x2ab4e8,0x2ab4f0,0x2ab4f8,0x2ab500,0x2ab508,0x2ab518,0x2ab528,
          0x2ab538,0x2ab540,0x2ab548)
START,END=MISSIONS[0],0x2ab558
TABLE=0x277ef0
FIELDS={0x2ab5e0:('Results:',7,0),0x2ab600:('Damage:',3,1),0x2ab650:('Targets:',6,0),
        0x2ab6a0:('Moved:',9,0),0x2ab6d0:('Bases:',5,1),0x2ab700:('Breaches:',4,0),
        0x2ab720:('Retreat:',7,0),0x2ab750:('Rescued:',5,0),0x2ab780:('Time left:',1,1)}

def panel(src,p,s):
    # The number sprites use fixed coordinates. Retain the original wide
    # spaces, percentage, slash and clock separator after the label.
    title,spaces,wide=FIELDS[p]
    assert s==title
    raw=string(src,p)
    tail=raw[10:]
    expected={0x2ab750:'　／　',0x2ab780:'　　：　　'}.get(p,'　　　％')
    assert raw[8:10]=='：'.encode('cp932') and tail==expected.encode('cp932')
    head=(s+' '*spaces+'　'*wide).encode('cp932')
    return head+tail

OFFSETS=set(HEADERS+ROSTER+OUTCOMES+LEVELS+MISSIONS)|set(FIELDS)

def key(p):
    return f'ee:{p:06x}'

def install(elf,labels):
    for p in FIELDS:
        field=fixed_slot(elf,p,panel(elf,p,labels[key(p)]))
        elf[p:p+len(field)]=field
    for p in HEADERS+ROSTER+OUTCOMES+LEVELS:
        data=fixed_slot(elf,p,labels[key(p)].encode('ascii'))
        elf[p:p+len(data)]=data
    pool=bytearray()
    pointers={}
    for i,p in enumerate(MISSIONS):
        pos=TABLE+4*i
        assert u32(elf,pos)==BIAS+p
        if p not in pointers:
            pointers[p]=BIAS+START+len(pool)
            s=labels[key(p)].encode('ascii')
            assert s and b'\0' not in s
            pool.extend(s.ljust((len(s)//4+1)*4,b'\0'))
        struct.pack_into('<I',elf,pos,pointers[p])
    assert len(pool)<=END-START
    elf[START:END]=pool.ljust(END-START,b'\0')

def verify(src,elf,labels):
    assert len(src)==len(elf)
    clean=bytearray(elf)
    for p in HEADERS:
        field=fixed_slot(src,p,labels[key(p)].encode('ascii'))
        assert elf[p:p+len(field)]==field
        clean[p:p+len(field)]=src[p:p+len(field)]
    for p in FIELDS:
        field=fixed_slot(src,p,panel(src,p,labels[key(p)]))
        assert elf[p:p+len(field)]==field
        clean[p:p+len(field)]=src[p:p+len(field)]
    assert [labels[key(p)] for p in LEVELS]==[f'Level {i}' for i in range(1,10)]
    for base,indices in ((0x310c00,ROSTER),(0x277ea0,OUTCOMES),(0x277ec0,LEVELS),(TABLE,MISSIONS)):
        for i,p in enumerate(indices):
            pos=base+4*i
            assert u32(src,pos)==BIAS+p
            actual=u32(elf,pos)-BIAS
            assert string(elf,actual)==labels[key(p)].encode('ascii')
            if base==TABLE:
                assert START<=actual<END and actual%4==0
                clean[pos:pos+4]=src[pos:pos+4]
            else:
                assert actual==p
                field=fixed_slot(src,p,labels[key(p)].encode('ascii'))
                assert elf[p:p+len(field)]==field
                clean[p:p+len(field)]=src[p:p+len(field)]
    cursor=START
    seen={}
    for i,p in enumerate(MISSIONS):
        q=u32(elf,TABLE+4*i)-BIAS
        if p in seen:
            assert q==seen[p]
            continue
        assert q==cursor
        seen[p]=q
        end=q+len(string(elf,q))
        cursor=(end+4)&~3
        assert cursor<=END and not any(elf[end:cursor])
    assert not any(elf[cursor:END])
    clean[START:END]=src[START:END]
    return bytes(clean)

def audit(rows,values,metrics):
    from gpo import SRC
    from build import measured
    src=(SRC/'SCPS_151.04').read_bytes()
    assert values.keys()=={key(p) for p in OFFSETS}
    for p in OFFSETS:
        assert string(src,p)==rows[key(p)]['jp'].encode('cp932')
        s=values[key(p)]
        if p in FIELDS:
            rendered=panel(src,p,s).decode('cp932')
            for before,after in zip(measured(rows[key(p)]['jp'],*metrics),measured(rendered,*metrics)):
                assert before<=after<=before+4,(p,before,after)
            continue
        assert len(s)<=(12 if p>=START else 9 if p in ROSTER else 8)
        assert measured(s,*metrics)[1]<=(144 if p>=START else 96)
    gp=u32(src,0x31106c)
    for j,p in enumerate(ROSTER):
        op=u32(src,0x1c9aa4+j*8)
        assert op>>16==0xc781-j and gp+(op&65535)-65536==BIAS+0x310c00+4*j
    assert [values[key(p)] for p in ROSTER]==['[Vacant]','[Missing]']
    for p,site,call in zip(HEADERS,(0x1c6494,0x1ca538),(0x1c6490,0x1ca5a8),strict=True):
        assert u32(src,site)==0x24a50000+((BIAS+p)&65535)
        assert u32(src,call)==0x0c04ed60
        assert all(a<=b for a,b in zip(measured(values[key(p)],*metrics),measured(rows[key(p)]['jp'],*metrics)))
    # The result panel copies 17 pointers and indexes them by mission ID.
    assert u32(src,0x1cca94)==0x24030011 and u32(src,0x1ccabc)==0x24a57df0
    assert u32(src,0x1ccb00)==0x2a010011 and u32(src,0x1ccb8c)==0x24020006
    sites=[4*j for j,(v,) in enumerate(struct.iter_unpack('<I',src)) if START<=v-BIAS<END]
    assert sites==list(range(TABLE,TABLE+4*17,4))
    dst=bytearray(src)
    install(dst,values)
    assert verify(src,dst,values)==src
    for p in (TABLE+4,TABLE+12,START,END-1,0x2ab5e0,0x2ab750,0x2ab780):
        bad=dst.copy()
        bad[p]^=1
        try:verify(src,bad,values)
        except (AssertionError,ValueError):pass
        else:raise AssertionError(('corrupt result label',p))
    print('Result screen',len(values),'labels, two headings, 33 table references and nine numeric fields')
