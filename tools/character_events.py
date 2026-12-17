"""Relationship viewer, event and role identifiers in SCPS-15104."""
from addresses import EE_FILE_BIAS as BIAS
from free_ui import fixed_slot,string,u32

FIELDS={0x2844c8:(0x6b788,0x6b83c),0x284c00:(0x70a74,),0x284c58:(0x73ba0,),
        0x284c68:(0x73c28,),0x284c78:(0x73c6c,),0x284c88:(0x73cb0,),
        0x28a960:(0xe27a8,),0x28a970:(0xe28fc,),0x28a988:(0xe2cac,),
        0x28a9c8:(0xe2fc8,),0x28adf8:(0xe992c,0xe9acc),0x28afb0:(0xec7e0,)}
USES={
    'quest':{0xc058cf0,0xc058de4,0xc058e20,0xc058f00},
    'skill':{0xc041de8,0xc051ab4,0xc051bf4,0xc051e3c,0xc051e94,0xc054e4c},
    'event':{0xc04eda4,0xc0520d8,0xc0520f8,0xc052510,0xc052650,0xc05268c,
             0xc05270c,0xc05274c,0xc0527b0,0xc0540e8,0xc054178,0xc058de4,0xc058e20},
    'role':{0xc04eda4,0xc04ee14,0xc051a88,0xc059f50,0xc05a0c0,0xc05b350,0xc05b42c,0xc05ca40},
    'location':{0xc04eda4,0xc05a998,0xc05ab20,0xc05c790},
    'cast':{0xc04eda4,0xc059fe0,0xc05a02c,0xc05f10c},
    'flag':{0xc0520d8,0xc0520f8},'selector':{0xc04eda4,0xc0550c0},
    'padding':{0xc04ee14,0xc056e34,0xc056f24},'suffix':{0xc058cf0}}
def actor_index(rows):
    from build import SRC,TR,load
    src=(SRC/'SCPS_151.04').read_bytes()
    data=load(TR/'reference/actor-index.en.json')
    assert len(data)==43
    # strcmp against the start of each record, advancing 76 bytes on mismatch.
    for site,op in [(0x136840,0x3c120037),(0x136844,0x26523420),
                    (0x13684c,0x0c04eda4),(0x136850,0x0240282d),
                    (0x13688c,0x2652004c)]:
        assert u32(src,site)==op
    operators=rows['09664:0000c2']['jp'].split(',')
    assert len(operators)==6
    for j in range(43):
        p=0x273520+76*j
        key=f'ee:{p:06x}'
        row=data[key]
        assert row['index']==j and row['en'].isascii() and row['en'].strip()
        assert string(src,p)==rows[key]['jp'].encode('cp932')
        if 1<=j<=6:assert operators[j-1]==rows[key]['jp']
    return set(data)

def audit(rows,groups,metrics):
    from build import SRC,WORK,TR,load,measured
    src=(SRC/'SCPS_151.04').read_bytes()
    w=lambda i:u32(src,i)
    key=lambda i:f'ee:{i:06x}'
    labels=groups['relationship-panel.en.json']
    records=load(TR/'reference/character-events.en.json')
    assert labels.keys()=={key(i) for i in FIELDS}
    dst=bytearray(src)
    undo=[]
    for p,sites in FIELDS.items():
        assert string(src,p)==rows[key(p)]['jp'].encode('cp932')
        field=fixed_slot(src,p,labels[key(p)].encode('ascii'))
        dst[p:p+len(field)]=field
        undo.append((p,len(field)))
        assert string(dst,p)==labels[key(p)].encode('ascii')
        for i in sites:
            assert w(i)&65535==(p+BIAS)&65535
            if p>=0x284c68:
                assert w(i)>>16==0x24a5
                assert 0xc04ee14 in [w(x) for x in range(i+4,i+52,4)]
    assert w(0x6b784)==0xc04ed60 and w(0x6b838)==0xc04eda4
    assert w(0x70a70)==w(0x73b6c)==w(0x73b9c)==0xc056e34
    assert w(0x73b70)==0x24c64798 and w(0x73b88)==0xc04f3a4
    assert w(0x73cf0)==0xc053370 and w(0x73d30)==0xc053340
    join=groups['system-events.en.json'][key(0x284898)]
    assert join==' to ' and labels[key(0x2844c8)]==' and '
    names=[item['en'] for item in load(WORK/'glossary/characters.json')['characters']]
    widths=[measured(a+join+b+labels[key(0x284c58)],*metrics)[1]
            for a in names for b in names if a!=b]
    assert max(widths)<=526
    for p,n in undo:dst[p:p+n]=src[p:p+n]
    assert dst==src
    assert len(records)==130
    sites=0
    for k,r in records.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        if r['source']:assert rows[r['source']]['jp']==rows[k]['jp']
        assert r['en'].isascii() and (r['sites'] or r['pointers'])
        for pointer in r['pointers']:assert w(int(pointer,16))==p+BIAS
        for site in r['sites']:
            i=int(site,16)
            sites+=1
            op=w(i)
            reg=op>>16&31
            assert op>>26==9 and (op>>21&31)==reg and op&65535==(p+BIAS)&65535
            assert (0x3c000000+(reg<<16)+((p+BIAS+32768)>>16)) in [w(x) for x in range(i-48,i,4)]
            if 0x3ff0c<=i<=0x3ff64:
                # The branch delay slot adds a candidate to the skill array.
                assert w(i+8)==0xafa200a0 or w(i+16)==0xac4300a0
                continue
            if 0x7ecac<=i<=0x7ecc4:
                assert r['group']=='cast' and w(0x7ed40)==w(0x7ed90)==w(0x7ee00)==0xc05f10c
                continue
            ops={w(x) for x in range(i-4,i+148,4) if w(x)>>26==3}
            if r['group']=='skill' and reg==3:
                assert 0xc057d58 in ops and 0xc0746bc in ops
            elif i in (0x666c4,0x66868):
                assert p==0x284038 and 0xc05cd20 in ops
            else:assert ops&USES[r['group']],(k,site,r['group'])
    assert sites==297
    assert w(0x794fc)==0x2631cea0 and w(0x79540)==0xc058e20 and w(0x7957c)==0x2a430002
    assert w(0x80a58)==0xc051a88 and w(0x80a74)==0x2a430009
    for i in range(9):assert records[key(w(0x26d0e0+4*i)-BIAS)]['group']=='role'
    for i in range(2):assert records[key(w(0x26cfa0+8*i)-BIAS)]['group']=='selector'
    print('Character events',sites,'sites, widest relationship heading',max(widths))
    return set(records)
