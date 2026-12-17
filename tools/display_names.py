"""SCPS-15104 display-only English labels. Source in display_names.s."""
import collections,struct,re
from gpo import SRC,TR,WORK,load
from addresses import EE_FILE_BIAS
from free_ui import BASE
from traits import table

CODE=0x37ad80
NAMES=0x37b07c
PAIRS=0x37b490
INDEX=0x37b590
LABELS=0x37b610
LIMIT=0x37c770
LUNCHES=(145,146,147,149,153)
TEXT_CALLS={0x1d18e8:(0x107860,0x37af58),0x1730b8:(0x186ee0,0x37af94)}
SPEAKER=0x1c46f0
ITEM=0x4552c4
PROFILE=(0x4544e4,0x454660,0x45470c,0x454774,0x454900)
# Preassembled for the standard-library-only build. Verify with check_display.py.
PROGRAM=bytes.fromhex(
    '66eb0d0800000000b6eb0d0800000000abeb0d08000000000000a88c0400088de901092d2e002011'
    '37000a3c90b44a35c24808004048090021484901000129950700083121482a010700001180012925'
    '00002b91feff601501002925ffff0825fbff001500000000a0ffbd275000bfaf1000ab273000ac27'
    '00002d91010029258000ae2d0700c01540700d0021704e0100ffcd9101ffcf9100008fa1f8ff0010'
    '01008c2500006da10700a01101006b253000ae27f0ff8e1100000000ffff8d91efff0010ffff8c25'
    '60ed040c1000a5275000bf8f211000000800e0036000bd276c280708000000003700093c7cb02935'
    '00002a910b0040112110000001002b2521482a012160000100006d9100008e91f7ffae1501006b25'
    'fbffa01501008c25211060010800e0030000000070ffbd272000bfff0600a010000000009aeb0d0c'
    '2140a000020040100000000021284000be110708000000000000c99001002931020020110100c824'
    '0800c88c2178e0039aeb0d0c000000001500401021f8e001c0ffbd273000bfaf2000a4af2400a5af'
    '2800a7af2128400060ed040c1000a4272000a48f2400a58f2800a78fb438080c1000a6271000a427'
    '2421040cffff05243000bf8f000000000800e0034000bd27b43808080000000021c0000121c82001'
    '2178e0039aeb0d0c2140e000214000030600401021f8e001ffff2a9103004011feff2b9121384b00'
    '2140ea00181e040821482003e0ffbd271000bfaf1400a4af1800a5aff3eb0d0c0400a4241800a48f'
    'f3eb0d0c100084241000bf8f1400a48f1800a58fb81b06082000bd270400888c2800001100000000'
    '0800848c0000888c0100083123000011000000000800888c3700093c7cb0293500002a911d004011'
    '01002b2521482a01ffff2a91190040112160000100006d9100008e910500a01101006b25f4ffae15'
    '01008c25f9ff00100000000020000d24efffae150000000001008e912d000f24ebffee1500000000'
    '02008e91e8ffae1500000000233088012138600121280000fdff2825181e0408214800000800e003'
    '00000000')

def load_ids():
    return load(TR/'status-names.en.json')|load(TR/'speaker-roles.en.json')

def labels(rows,translations,metrics):
    gloss=load(WORK/'glossary/items.json')['items']
    assert len(gloss)==489
    items=[]
    names={}
    ids=load_ids()
    assert len(ids)==504
    for j,r in enumerate(gloss):
        k=r['id']
        assert r['item']==f'i{j:03d}' and r['jp']==rows[k]['jp']
        assert ids[k]==r['en'] and 0<len(ids[k])<=30
        assert sum(metrics[1][ord(c)-32] for c in ids[k])==r['width24']<=320
        items.append(ids[k])
    assert len(set(items))==489
    for k,v in translations.items():
        r=rows[k]
        if k.startswith('11247:') and 0x455<=r['offset']<=0xbc0 and '\\n' not in r['jp']:
            assert names.setdefault(r['jp'],v)==v
    assert len(names)==22
    for k,v in ids.items():
        if k.startswith('free:'):
            assert 0xbb2f8<=rows[k]['offset']<=0xbb360
            assert len(v)<=6 and sum(metrics[0][ord(c)-32] for c in v)<=62
            names[rows[k]['jp']]=v
    ranks=load(WORK/'glossary/terms.json')['ranks']
    assert len(ranks)==7
    names.update(ranks)
    assert len(names)==41
    roles=load(WORK/'glossary/terms.json')['speakerRoles']
    for k,v in load(TR/'speaker-roles.en.json').items():
        assert k.startswith('09653:') and roles[rows[k]['jp']]==v
    names.update(roles)
    assert len(names)==42
    for k,v in names.items():
        assert v.isascii() and v.isprintable() and k
        w=sum(metrics[0][ord(c)-32] for c in v)
        assert len(v)<=20 and w<=9*len(v)+6 and w<=(106 if k in ranks else 208),(k,v,w)
    return items,names

def pack(labels):
    vals=[s.encode('ascii')+b'\0' for s in labels]
    pairs=[]
    for code in range(255,127,-1):
        c=collections.Counter(a[p:p+2] for a in vals for p in range(len(a)-2))
        pair=c.most_common(1)[0][0]
        pairs.append(pair)
        vals=[s.replace(pair,bytes([code])) for s in vals]
    return vals,b''.join(reversed(pairs))

def short_forms(names):
    gloss={c['en']:c['short'] for c in load(WORK/'glossary/characters.json')['characters']}
    gloss['Penguin']=gloss.pop('Hard-Boiled Penguin')
    assert len(gloss)==22 and set(list(names.values())[:22])==set(gloss)
    assert all(v in k and v and len(v)<=11 for k,v in gloss.items())
    return gloss

def lunch_labels(items):
    # Program 13 uses the same strings for get_item and the receipt.
    # Match these exact values in the display copy only.
    gloss=load(WORK/'glossary/items.json')['items']
    return {gloss[i]['jp']:items[i] for i in LUNCHES}

TITLE_SITES={0x1abd70:0x80,0x1abf80:0xa0,0x1ad3a8:0x40,0x1ad5a8:0xa0}
TITLE_NAMES=NAMES-12
TITLE_PAIRS=PAIRS+96
TITLE_HEADER=0x37afcc
# cast_header.s fills three branch delay slots to make room for Auto.
TITLE_PROGRAM=PROGRAM[:TITLE_HEADER-CODE].replace(bytes.fromhex('7cb02935'),bytes.fromhex('70b02935'))+bytes.fromhex(
    '0400888c25000011000000000800848c0000888c01000831200000113700093c0800888c70b02935'
    '00002a911b00401101002b2521482a01ffff2a91170040112160000100006d9100008e910500a011'
    '01006b25f4ffae1501008c25f9ff00100000000020000d24efffae152d000f2401008e91ecffee15'
    '0000000002008e91e9ffae15233088012138600121280000fdff2825181e0408214800000800e00300000000')

# Change the pair table base, index shift and mask, and label displacement.
for old,new in [('90b44a35','f0b44a35'),('c2480800','42490800'),
                ('07000831','1f000831'),('80012925','20012925')]:
    assert TITLE_PROGRAM.count(bytes.fromhex(old))==1
    TITLE_PROGRAM=TITLE_PROGRAM.replace(bytes.fromhex(old),bytes.fromhex(new))

def title_names(rows,translations,names):
    auto=rows['ee:287fd8']['jp']
    assert translations['ee:287fd8']=='Auto' and auto not in names
    result=names|{auto:'Auto'}
    cast={k for k,r in rows.items() if k.startswith('11247:') and 0x41c<=r['offset']<=0xbc0
          and '\\n' not in r['jp'] and r['jp'] in result}
    assert len(cast)==23 and all(result[rows[k]['jp']]==translations[k] for k in cast)
    return result

def check_title_keys(source,rebuilt,original,elf,rows,translations,names,deferred):
    """Compare raw cast keys independently of relocated biography strings."""
    # Scipio's c17 record has a tab in place of the usual comma.
    pattern=re.compile(rb'(?m)^([ \t]*c\d+\s+-?\d+,?[ \t]+)"([^"]+)"')
    matches=list(pattern.finditer(source))
    assert len(matches)==131 and pattern.findall(source)==pattern.findall(rebuilt)
    assert [m.start(2) for m in matches if b',' not in m[1]]==[0x13c3]
    keys={f'11247:{m.start(2):06x}' for m in matches}
    for offset in (0x287d48,0x287d60,0x287d78,0x287d90,0x287fd8):
        k=f'ee:{offset:06x}'
        keys.add(k)
        raw=rows[k]['jp'].encode('cp932')+b'\0'
        assert elf[offset:offset+len(raw)]==raw
    assert keys==set(deferred)
    for start,end in ((0x186254,0x186280),(0x186448,0x18645c),(0x1ae720,0x1ae810)):
        a,b=start-EE_FILE_BIAS,end-EE_FILE_BIAS
        assert elf[a:b]==original[a:b]
    sections=[m.start() for m in re.finditer(rb'TitleMess\s+cast_\d+',source)]
    assert len(sections)==3
    report={}
    for k in sorted(keys):
        r=rows[k]
        group='ee' if k.startswith('ee:') else 'cast_0'+str(sum(p<r['offset'] for p in sections))
        alias=names.get(r['jp'])==translations[k]
        report[k]=dict(group=group,english=translations[k],alias=alias)
    for group,count in [('cast_01',23),('cast_02',43),('cast_03',65),('ee',5)]:
        entries=[v for v in report.values() if v['group']==group]
        assert len(entries)==count and all(v['alias'] for v in entries)
    return report

def payload(items,names,*,title=False):
    vals,pairs=pack(items)
    stride=32 if title else 8
    idx=b''.join(struct.pack('<H',sum(map(len,vals[:i]))) for i in range(0,len(vals),stride))
    pool=bytearray()
    shorts=short_forms(names)
    meals=lunch_labels(items)
    assert not meals.keys()&names.keys() and len(meals)==5
    for jp,en in (names|meals).items():
        record=jp.encode('cp932')+b'\0'+en.encode('ascii')+b'\0'
        if en in shorts:
            label=shorts[en]
            record+=bytes([en.index(label),len(label)])
        elif jp in meals:
            # After the non-cast records so the cast-only menu scan has
            # already stopped. The dialogue alias covers the full label.
            record+=bytes([0,len(en)])
        pool.append(len(record)+1)
        pool.extend(record)
    pool.append(0)
    def pad(a,n):
        assert len(a)<=n,(len(a),n)
        return a.ljust(n,b'\0')
    print('Display table',len(pool),'alias bytes,',sum(map(len,vals)),'item bytes')
    base,program=(TITLE_NAMES,TITLE_PROGRAM) if title else (NAMES,PROGRAM)
    pair_base=TITLE_PAIRS if title else PAIRS
    return (pad(program,base-CODE)+pad(pool,pair_base-base)+pairs+
            pad(idx,LABELS-pair_base-256)+pad(b''.join(vals),LIMIT-LABELS))

def check_space(elf):
    # 512 x 64 texels, 4 bpp. Both sets of rectangles end above row 38.
    base,dx,dy,ptr,first,count=struct.unpack_from('<IHHIHH',elf,0x37cee8-EE_FILE_BIAS)
    assert (base,dx,dy,ptr,first,count)==(0x378770,512,64,0x37cb30,33,94)
    assert base+dx*dy//2==LIMIT and CODE>=base+38*dx//2
    for i in range(count):
        x,y,w,h,_,_,c=struct.unpack_from('<HHBBBBH',elf,ptr-EE_FILE_BIAS+10*i)
        assert c==first+i and x+w<=dx and y+h<=37
    for i in range(96):
        x,y,w,h,_=struct.unpack_from('<5H',elf,LIMIT-EE_FILE_BIAS+10*i)
        assert x+w<=dx and y+h<=37,(i,x,y,w,h)
    assert not any(elf[CODE-EE_FILE_BIAS:LIMIT-EE_FILE_BIAS])

def jump(a,link=True):
    return struct.pack('<I',(0x0c000000 if link else 0x08000000)|(a>>2))

def sites():
    return {ITEM:(jump(0x1ca1b0),jump(CODE)),
            **{p:(jump(0x20e2d0),jump(CODE+8)) for p in PROFILE}}

def install(elf,overlay,items,names,*,title=False):
    check_space(elf)
    block=payload(items,names,title=title)
    if title:
        for pc,offset in TITLE_SITES.items():
            p=pc-EE_FILE_BIAS
            assert elf[p-4:p+8]==struct.pack('<I',0x27a60000+offset)+jump(0x20e2d0)+struct.pack('<I',0x24070007)
            elf[p:p+4]=jump(CODE+8)
    assert len(block)==LIMIT-CODE
    elf[CODE-EE_FILE_BIAS:LIMIT-EE_FILE_BIAS]=block
    p=SPEAKER-EE_FILE_BIAS
    assert elf[p:p+8]==struct.pack('<II',0x27bdff70,0xffbf0020)
    elf[p:p+8]=jump(CODE+16,False)+bytes(4)
    for pc,(orig,new) in TEXT_CALLS.items():
        p=pc-EE_FILE_BIAS
        assert elf[p:p+4]==jump(orig)
        elf[p:p+4]=jump(new)
    out=bytearray(overlay)
    for pc,(before,after) in sites().items():
        assert out[pc-BASE:pc-BASE+4]==before
        out[pc-BASE:pc-BASE+4]=after
    return bytes(out)

def verify(elf,overlay,inventory,items,names,*,title=False):
    for pc,(_,new) in TEXT_CALLS.items():
        assert elf[pc-EE_FILE_BIAS:pc-EE_FILE_BIAS+4]==jump(new)
    assert elf[SPEAKER-EE_FILE_BIAS:SPEAKER-EE_FILE_BIAS+8]==jump(CODE+16,False)+bytes(4)
    clean=bytearray(overlay)
    for pc,(before,after) in sites().items():
        assert clean[pc-BASE:pc-BASE+4]==after
        clean[pc-BASE:pc-BASE+4]=before
    data=bytes(elf[CODE-EE_FILE_BIAS:LIMIT-EE_FILE_BIAS])
    if title:
        for pc in TITLE_SITES:
            assert elf[pc-EE_FILE_BIAS:pc-EE_FILE_BIAS+4]==jump(CODE+8)
    assert data.startswith(TITLE_PROGRAM if title else PROGRAM)
    q=(TITLE_NAMES if title else NAMES)-CODE
    found={}
    shorts=short_forms(names)
    meals=lunch_labels(items)
    while data[q]:
        src,dst,end=data[q+1:q+data[q]].split(b'\0',2)
        assert src not in found
        if len(found)<22:
            offset,size=end
            assert size>0 and dst[offset:offset+size].decode()==shorts[dst.decode()]
        elif len(found)>=len(names):
            assert end==bytes([0,len(dst)]) and meals[src.decode('cp932')]==dst.decode()
        else:assert not end and dst.decode() not in shorts
        found[src]=dst
        q+=data[q]
    assert found=={k.encode('cp932'):v.encode() for k,v in (names|meals).items()}
    pair_base=TITLE_PAIRS if title else PAIRS
    stride=32 if title else 8
    assert q<pair_base-CODE and not any(data[q:pair_base-CODE])
    entries=table(inventory,b'i')
    nums=[int(s) for s in re.findall(rb'(?m)^\s*i\d+\s+-?\d+,\s*(\d+),',inventory)]
    assert nums==list(range(489))
    for j,(r,entry) in enumerate(zip(load(WORK/'glossary/items.json')['items'],entries,strict=True)):
        assert r['jp'].encode('cp932')==entry[0]
        start=LABELS-CODE+struct.unpack_from('<H',data,pair_base+256-CODE+2*(j//stride))[0]
        encoded=data[start:].split(b'\0',stride)[j%stride]
        result=bytearray()
        pending=list(reversed(encoded))
        while pending:
            token=pending.pop()
            if token<128:result.append(token)
            else:
                p=pair_base-CODE+2*(token-128)
                pair=data[p:p+2]
                assert all(0<c<128 or c>token for c in pair)
                pending.extend(pair[::-1])
            assert len(result)+len(pending)<=30
        assert result==items[j].encode(),j
    return clean
