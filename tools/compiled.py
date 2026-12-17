"""Read and relocate strings in White Chapter's compiled GpoIM script banks.

Training orders and lunch menus change token counts. The high half of byte 3 carries
bits 16..19 of string references, as observed in the 69,224-byte program.
Only explicitly selected literal strings are translated. Reference users
may include machine comparisons, so inspect the context before translating.
"""
from dataclasses import dataclass,replace
import struct
from font import slot

BANKS={10177:152,10178:152,10180:152,10181:152,10183:5}

# CS_028_001 uses two subject labels as game keys as well as lesson names.
# The first pair in each tuple identifies the original reference and its
# defining token. Retain the key bytes at the game-logic use sites.
def key_uses(bank,index,tokens,edited):
    keep=set()
    if (bank,index)==(10180,77) and 733 in edited:
        # The cafeteria option is also the destination in ten movement calls.
        sites = [815,870,947,1046,1161,3606,3643,3693,3756,3826]
        assert [j for j,t in enumerate(tokens) if t.source==733]==[733]+sites
        assert tokens[727].value==b'select4'
        for j in sites:
            assert tokens[j-2].value==b'move' and tokens[j].flags==0x81
            keep.add(j)
    if (bank,index)==(10180,30):
        # CS070 reuses the visible destinations as virtual_place identifiers.
        for source,j in ((54,60),(37,72)):
            if source not in edited:continue
            assert tokens[j-1].value==b'virtual_place'
            assert (tokens[j].source,tokens[j].opcode,tokens[j].flags)==(source,0x5c,0x81)
            keep.add(j)
    if bank==10180 and index in (125,127,134):
        # Venue choices also supply dialogue and select_str comparisons.
        # Only backdrop lookups need the original resource names.
        sites={
            125:{919:1412,930:1473,941:1534,952:1595,963:1715,974:1776,985:1656,996:1911},
            127:{733:1083,744:1265,755:1447,766:1629,777:1811,788:1993},
            134:{1254:1752,1265:1895,1276:2038,1287:2181,1298:2467,1309:2758,1320:2324,1331:2901}
        }[index]
        for source,j in sites.items():
            if source not in edited:continue
            assert tokens[j-2].value==b'set_bg'
            assert (tokens[j].source,tokens[j].opcode,tokens[j].flags)==(source,0x5a,0x81)
            keep.add(j)
    if (bank,index)==(10180,104) and 62 in edited:
        # The karaoke menu title is also the backdrop and place identifier.
        assert tokens[116].value==b'set_bg' and tokens[153].value==b'place'
        for j in (118,154):
            assert (tokens[j].source,tokens[j].opcode,tokens[j].flags)==(62,0x5a,0x81)
            keep.add(j)
    if (bank,index)==(10180,103):
        for source,sites in {25:(72,108),31:(88,),37:(104,132),43:(128,156),49:(152,)}.items():
            if source not in edited:continue
            for j in sites:
                assert tokens[j].source==source and tokens[j].flags==0x81 and tokens[j].opcode==0x5a
                assert tokens[j-1].value in (b'succeed_item',b'middle_item')
                keep.add(j)
    if bank==10180 and index in (107,108):
        sites_by_label={
            107:{9:(55,),385:(430,552,680),391:(442,692),397:(454,704),
                 409:(478,600,623,728),519:(576,)},
            108:{9:(67,),384:(429,554,685),390:(441,697),396:(453,709),
                 408:(477,602,628,733),521:(578,)}
        }
        for source,sites in sites_by_label[index].items():
            if source not in edited:continue
            for j in sites:
                assert tokens[j].source==source and tokens[j].flags==0x81 and tokens[j].opcode==0x5a
                if j in (55,67,623,628):
                    assert tokens[j-2].value==(b'set_bg' if source==9 else b'move')
                else:assert tokens[j-1].value==b'move_name'
                keep.add(j)
    # Reuse the English label for select_str comparisons. Preserve the
    # Japanese value when the same literal invokes a screen or awards an item.
    if bank==10180 and index in (88,89):
        source,j,caller,distance={88:(46,607,b'free_req',2),89:(688,885,b'ItemName',1)}[index]
        if source in edited:
            t=tokens[j]
            assert t.source==source and t.flags==0x81 and t.opcode==0x5a
            assert tokens[j-distance].value==caller
            keep.add(j)
    if (bank,index)==(10180,91):
        # Keep assignments and comparisons against the internal skillName,
        # plus direct character parameter queries. The remaining references
        # are menu options or comparisons against select_str.
        for source,sites in {
            403:(625,644,11285,11866),405:(1220,1239,11288,11863),
            407:(7636,7655,11273),409:(8807,8826,11276),
            421:(3595,3614,11869),477:(1815,1834,11805),
            479:(4178,4197,11808),481:(10552,10571,11811),
            483:(4751,4770,11814),548:(5898,5917),
            550:(6472,6491),2966:(2993,3012)
        }.items():
            if source not in edited:continue
            for j in sites:
                t=tokens[j]
                assert t.source==source and t.flags==0x81 and t.opcode==0x5a
                assert tokens[j-1].value==b'skillName' or (
                    tokens[j-2].value==b'param' and tokens[j-1].opcode==22)
                keep.add(j)
    if (bank,index)==(10180,124):
        for source,sites,caller,distance in (
                (20,(1327,1339,2563,2575),b'skillName',1),
                (24,(1095,1104,1113,2127),b'set_cau',2)):
            if source not in edited:continue
            for j in sites:
                t=tokens[j]
                assert t.source==source and t.flags==0x81 and t.opcode==0x5a
                assert tokens[j-distance].value==caller
                keep.add(j)
    return keep

# Section-specific first menu label, switch selector and first meal case.
LUNCH={(10178,8):(907,978,986),(10178,77):(2223,2290,2301),
       (10180,8):(945,1012,1020),(10180,77):(1786,1853,1861)}

def lunch_sites(ts,layout):
    menu,p,first=layout
    cases=range(first,first+60,12)
    labels=range(menu,menu+55,11)
    assert ts[p].value==b'select_str' and ts[p-3].opcode==46
    assert all(ts[j].flags==129 and ts[j].opcode==90 for j in (*labels,*cases))
    assert {ts[j].source for j in labels}=={ts[j].source for j in cases}
    assert len({ts[j].source for j in labels})==5
    return {j:ts[j].source for j in (*labels,*cases)}

def lunch_program(ts,layout,copies):
    # Move the existing fallback assignment immediately before the switch.
    # Each successful case overrides it with the inventory key before break.
    _,p,first=layout
    q=next(j for j in range(p+1,len(ts)) if ts[j].value==b'select_str')
    assert ts[q+1].value==b'del_item' and ts[q-2].value in (b'item_name',b'bentou_name')
    assert ts[q].source==p and ts[p].source==p
    cases=range(first,first+60,12)
    seq=[]
    for j,t in enumerate(ts):
        if j==p-3:
            seq.extend(ts[q-4:q])
            seq.append(ts[p])
        if q-4<=j<=q:continue
        if j==p:t=ts[q]
        if j-1 in cases:
            assert t.opcode==8 and t.argument==3
            t=replace(t,argument=4)
        if j-10 in cases:
            assert t.opcode==49
            seq.extend(ts[q-4:q-2])
            seq.append(replace(ts[q-2],flags=128))
            seq.append(replace(ts[j-10],flags=129,source=copies[j-10]))
        seq.append(t)
    indices={}
    out=[]
    for i,t in enumerate(seq):
        if t.flags&128:
            out.append(replace(t,source=indices[t.source]))
        else:
            indices.setdefault(t.source,i)
            out.append(replace(t,source=i))
    return encode(out,{})

def verify_lunch(old,new,layout,copies,edits):
    # Check the parsed statement tree against the original after undoing
    # just the added assignments and restoring the fallback's position.
    menu,p,first=layout
    q=next(j for j in range(p+1,len(old)) if old[j].value==b'select_str')
    assert len(new)==len(old)+20
    def tree(ts,changes):
        def node(i):
            t=ts[i]
            kids=[]
            j=i+1
            for _ in range(t.argument):
                child,j=node(j)
                kids.append(child)
            return [t.opcode,t.flags&127,changes.get(i,t.value),kids],j
        root,end=node(0)
        assert end==len(ts)
        return root
    def walk(n):
        yield n
        for c in n[3]:yield from walk(c)
    base=tree(old,edits)
    actual=tree(new,{})
    flat=list(walk(actual))
    fallback=flat[p-3]
    switch=flat[p+2]
    parent,=[n for n in flat if any(c is switch for c in n[3])]
    statements=parent[3]
    start=next(i for i,c in enumerate(statements) if c is switch)
    assert statements[start-1] is fallback and statements[start+2][2]==b'del_item'
    statements.pop(start-1)
    statements.insert(start+1,fallback)
    names={flat[j][2]:old[copies[j]].value for j in range(menu,menu+55,11)}
    assert len(names)==5
    for case in switch[3][1:]:
        name,body=case[3]
        if name[2] not in names:continue
        assert body[3][-1][0]==49
        assignment=body[3].pop(-2)
        assert assignment[0]==20 and assignment[3][0][:3]==[155,4,b'']
        dest,key=assignment[3][0][3]
        assert dest==fallback[3][0][3][0] and key==[90,1,names.pop(name[2]),[]]
    assert not names and actual==base


SPEAKER_KEYS={(10178,8):(1073,1803),(10178,9):(236,),(10178,77):(2389,4225),
              (10180,8):(1107,1824),(10180,9):(256,),(10180,77):(1955,3874),
              (10180,79):(174,),(10180,97):(9,),(10180,98):(17,),
              (10180,100):(51,),(10180,101):(42,),(10180,124):(239,),
              (10180,130):(24,),(10180,133):(258,444,556,828)}

def talk_speakers(tokens):
    """Locate literal speaker arguments even when the first argument is indexed."""
    for j,t in enumerate(tokens):
        if t.opcode!=105 or t.value!=b'talk' or t.argument!=2:continue
        p=j+1
        assert tokens[p].opcode==22
        remaining=1
        while remaining:
            remaining+=tokens[p].argument-1
            p+=1
        assert tokens[p].opcode==22 and tokens[p].argument==1
        if tokens[p+1].opcode==90:
            yield p+1,tokens[p+1].source

def display_copies(bank,index,tokens,edited):
    # Actor lookup keys also supply the last argument of talk().
    speakers=set(SPEAKER_KEYS.get((bank,index),())) & set(edited)
    if speakers:
        copies=display_copies(bank,index,tokens,set(edited)-speakers)
        for origin in speakers:
            calls=[j for j,key in talk_speakers(tokens) if key==origin]
            assert calls and all(tokens[j].flags==129 for j in calls)
            assert not set(calls)&copies.keys()
            copies.update(dict.fromkeys(calls,origin))
        return copies
    substitutions={
        (10178,79):{685:(1238,1316)},
        (10180,79):{129:(779,857)},
        (10180,90):{45:(1455,),54:(848,),1492:(2035,),2085:(2628,),2665:(3208,)},
    }
    if (bank,index) in substitutions:
        copies={}
        for origin,sites in substitutions[bank,index].items():
            if origin not in edited:continue
            if index==79:
                # The invitation also uses Yoshida's name for the speaking role.
                names=[j for j,key in talk_speakers(tokens) if key==origin]
                assert len(names)==2 and all(tokens[j].flags==129 for j in names)
                copies.update(dict.fromkeys(names,origin))
            for j in sites:
                assert tokens[j-4].value==b'set_txtchg'
                assert tokens[j-2].value==(b'%020A' if index==79 else b'%157A')
                assert (tokens[j].source,tokens[j].flags)==(origin,0x81)
                copies[j]=origin
        return copies
    if (bank,index) in LUNCH:
        meals=lunch_sites(tokens,LUNCH[bank,index])
        if set(meals.values()).intersection(edited):
            assert set(meals.values())<=set(edited)
            return meals|display_copies(bank,index,tokens,set(edited)-set(meals.values()))
    # These diagnostics reuse game keys. Only print arguments get a copy.
    diagnostics={
        (10177,51):{377:(411,553)}, (10177,52):{110:(144,286)},
        (10177,88):{87:(130,),93:(140,)},
        (10178,51):{433:(460,587)}, (10178,52):{62:(89,216),59:(503,)},
        (10180,51):{211:(238,365),208:(748,)},
        (10180,52):{94:(121,248),91:(558,)},
    }
    if (bank,index) in diagnostics:
        copies={}
        for origin,sites in diagnostics[bank,index].items():
            if origin not in edited:continue
            for j in sites:
                assert tokens[j-2].value==b'print' and tokens[j-1].opcode==22
                assert (tokens[j].source,tokens[j].flags)==(origin,0x81)
                copies[j]=origin
        return copies
    if bank==10178 and index==11 and 47 in edited:
        assert [j for j,t in enumerate(tokens) if t.source==47]==[47,54]
        assert tokens[45].value==b'set_bg' and tokens[52].value==b'time_list2'
        assert (tokens[54].opcode,tokens[54].flags)==(0x5a,0x81)
        return {54:47}
    if bank==10180 and index in (11,123):
        # Keep the original backdrop and cause. Only menu uses need English.
        origin,sites,ops = {
            11:(140,[147],[b'time_list2']),
            123:(35,[158,246,643],[b'select2',b'select3',b'select2'])
        }[index]
        if origin not in edited:return {}
        uses = [j for j,t in enumerate(tokens) if t.source==origin]
        assert uses==[origin]+sites+([1071] if index==123 else [])
        if index==123:
            assert tokens[34].value==b'cau' and tokens[1069].value==b'del_cau'
        else:
            assert tokens[138].value==b'set_bg'
        for j,op in zip(sites,ops,strict=True):
            assert tokens[j-2].value==op
            assert (tokens[j].opcode,tokens[j].flags)==(0x5a,0x81)
        return dict.fromkeys(sites,origin)
    if (bank,index)==(10180,128) and 80 in edited:
        # CS054 stores the jealousy event title as an actor flag first.
        assert tokens[78].value==b'flag' and tokens[131].value==b'title'
        assert tokens[147].value==b'select2'
        assert [j for j,t in enumerate(tokens) if t.source==80]==[80,133,149]
        assert all((tokens[j].opcode,tokens[j].flags)==(0x5a,0x81) for j in (133,149))
        return {133:80,149:80}
    if (bank,index)==(10180,125) and 24 in edited:
        # The date title shares the scheduler's internal appointment key.
        assert tokens[22].value==b'cau_param' and tokens[269].value==b'title'
        assert [j for j,t in enumerate(tokens) if t.source==24]==[24,150,271,2529]
        assert (tokens[271].opcode,tokens[271].flags)==(0x5a,0x81)
        return {271:24}
    if (bank,index)==(10178,77) and 1024 in edited:
        # The first literal belongs to get_locator. Only these substitutions
        # display the destination. Keep all movement keys in their source form.
        assert tokens[1022].value==b'get_locator'
        for j in (1183,1225):
            assert tokens[j-4].value==b'set_txtchg' and tokens[j-2].value==b'%032A'
            assert (tokens[j].source,tokens[j].flags)==(1024,0x81)
        return {1183:1024,1225:1024}
    # Here the defining token is an internal movement key. Insert the
    # translation only in the three visible destination menus.
    if bank!=10180 or index not in (107,108):return {}
    source,sites={107:(342,(403,525,653)),108:(341,(402,527,658))}[index]
    if source not in edited:return {}
    assert tokens[source-2].value==b'move'
    for j in sites:
        t=tokens[j]
        assert (t.opcode,t.flags,t.source,t.argument)==(0x5a,0x81,source,0)
        assert tokens[j-1].opcode==22
    return {j:source for j in sites}

@dataclass(frozen=True)
class Token:
    opcode:int
    flags:int
    argument:int
    source:int    # ordinal of literal token, or self for an inline value
    offset:int    # position of four-byte token header within this section
    value:bytes

def sections(data,bank):
    n=BANKS[bank]
    table=struct.unpack_from(f'<{n}I',data)
    offsets=sorted(set(table)-{0})
    assert offsets[0]==4*n and offsets[-1]<len(data)
    assert len(offsets)==sum(x!=0 for x in table)
    for a,b in zip(offsets,offsets[1:]+[len(data)]):
        yield table.index(a),a,b

def parse(buf,*,condition=False):
    count=struct.unpack_from('<I',buf)[0]
    assert 0<count<=len(buf)//5
    offsets={}
    tokens=[]
    pos=4
    for i in range(count):
        op,flags,arg=struct.unpack_from('<BBH',buf,pos)
        if flags&128:
            ref=struct.unpack_from('<H',buf,pos+4)[0]|((arg>>12)<<16)
            j=offsets[ref]
            val=tokens[j].value
            arg&=0xfff
            end=pos+6
        else:
            end=buf.index(0,pos+4)+1
            offsets[pos+4]=j=i
            val=buf[pos+4:end-1]
        tokens.append(Token(op,flags,arg,j,pos,val))
        pos=end
    assert pos==len(buf)
    if condition:
        assert [t.value for t in tokens[1:3]]==[b'GpoScript',b'Condition']
    else:
        assert any(t.value==b'GpoIM' for t in tokens)
    return tokens

def chat_topics(data):
    # CS001 and CS035 use the same words for dialogue, menu choices,
    # preferences and comparisons. Resolve every token after relocation.
    topics=None
    for i,a,b in sections(data,10180):
        if i not in (0,1):continue
        t=parse(data[a:b])
        v=[u.value for u in t]
        j=v.index(b'topic_data')+1
        names=v[j:j+20]
        assert len(set(names))==20 and all(x and x.isascii() for x in names)
        if topics is None:topics=names
        assert names==topics
        menus=[n for n,s in enumerate(v) if s==b'select3']
        assert len(menus)==2
        for n,stride in zip(menus,(8,12)):
            assert [v[n+8+stride*k] for k in range(20)]==names
            assert v[n+2]==b'Chat' and v[n+4].count(b'\\n')==1
        for var in ((b'%008B',b'%009A') if i==0 else (b'%009A',)):
            assert [v[k+2] for k,s in enumerate(v) if s==var]==names
        print('Chat menu and topic substitutions',i,len(names))
    assert topics
    return [s.decode('ascii') for s in topics]

def encode(tokens,edits,keep=()):
    out=bytearray(struct.pack('<I',len(tokens)))
    offsets={}
    for i,t in enumerate(tokens):
        if i in keep or (i in edits and t.flags&128):
            assert t.flags==0x81 and t.argument==0
            out+=struct.pack('<BBH',t.opcode,1,0)+edits.get(i,t.value)+b'\0'
        elif t.flags&128:
            ref=offsets[t.source]
            assert ref<0x100000 and t.argument<=0xfff
            arg=t.argument|((ref>>16)<<12)
            out+=struct.pack('<BBHH',t.opcode,t.flags,arg,ref&0xffff)
        else:
            offsets[i]=len(out)+4
            value=edits.get(i,t.value)
            assert b'\0' not in value
            out+=struct.pack('<BBH',t.opcode,t.flags,t.argument)+value+b'\0'
    return bytes(out)

def school_names(bank,index,tokens,edited):
    """Keep original identity lookups. Use given names only in roster lists."""
    if (bank,index)!=(10180,109) or 49 not in edited:return ()
    positions=range(396,453,8)
    for j,letter in zip(positions,b'BCDEFGHI',strict=True):
        t=tokens[j]
        assert (t.opcode,t.flags,t.argument,t.source,t.value)==(121,128,0,25,b'name')
        assert tokens[j-7].value==b'set_txtchg' and tokens[j-5].value==b'%018'+bytes([letter])
        assert tokens[j-2].value==b'chr'
    return positions

def partner_keys(bank,index,tokens,edited):
    """Give each translated numeric choice one shared original lookup key."""
    if bank not in (10178,10180) or index not in (4,7):return {}
    first=(97 if index==4 else 106)+(80 if bank==10180 else 0)
    sources=set(range(first,first+(10 if index==4 else 36),2))
    if not sources.intersection(edited):return {}
    assert tokens[first-6].value==b'select2'
    assert not any(t.value==b'select_str' for t in tokens)
    result={}
    initial={}
    for n,t in enumerate(tokens):
        if n==t.source or t.source not in sources or t.source not in edited:continue
        assert (t.opcode,t.flags,t.argument)==(0x5a,0x81,0)
        if index==7:
            assert tokens[n-1].value in (b'skillName',b'skillpara')
        elif tokens[n-1].value!=b'paramName':
            assert tokens[n-1].opcode==22
            assert tokens[n-2].value in (b'act',b'pas',b'talk_str') or tokens[n-2].source==first
        result[n]=initial.setdefault(t.source,n)
    if sources.issubset(edited):
        assert len(result)==(30 if index==4 else 93+int(bank==10180))
    return result

ORDER_SKILLS=tuple(range(53,88,2))
ORDER_STATS=tuple(range(151,168,2))
ORDER_MENU=set(ORDER_SKILLS+ORDER_STATS)

def order_program(old,edits):
    """Use the existing switch/case form to translate indices back to game keys."""
    assert ORDER_MENU<=edits.keys() and len(old)==439
    assert [old[i].value for i in (40,103,115,116,117,119,127,357)]==[
        b'select',b'select_str',b'cs',b'105',b'kunren',b'select_str',b'select_str',b'select_str']
    result=[]
    index={}
    def copy(j,**changes):
        t=old[j]
        pos=len(result)
        index.setdefault(j,pos)
        src=index[t.source] if t.flags&128 else pos
        result.append(replace(t,source=src,value=edits.get(t.source,t.value),**changes))
    def literal(j,val):
        result.append(replace(old[j],source=len(result),flags=old[j].flags&127,value=val))
    for j,t in enumerate(old):
        if j==112:
            # One statement replaces one assignment. The parent arity stays fixed.
            copy(37,argument=19)
            for n in (38,39,40):copy(n)
            for i,key in enumerate(ORDER_SKILLS):
                copy(41)
                literal(42,str(i).encode())
                copy(43)
                for n in range(112,118):copy(n)
                literal(key,old[key].value)
                copy(46)
        elif 112<=j<120 or j in (127,357):
            continue
        elif j in (126,356):
            # Read the saved key, not the English selection, for the cap check.
            for n in range(412,416):copy(n)
        elif t.source in ORDER_STATS and j!=t.source:
            assert old[j-1].value==b'kunren'
            literal(t.source,t.value)
        else:
            copy(j)
    return encode(result,{})

def verify_orders(old,new,edits):
    # Compare complete expression trees, resolving references independently
    # of how the new strings were packed.
    def tree(ts,changes):
        it=iter(ts)
        def node():
            t=next(it)
            return (t.opcode,t.flags&127,changes.get(t.source,t.value),
                    tuple(node() for _ in range(t.argument)))
        root=node()
        assert next(it,None) is None
        return root
    def walk(t):
        yield t
        for child in t[3]:yield from walk(child)
    def at(root,j):
        return list(walk(root))[j]
    base=tree(old,edits)
    actual=tree(new,{})
    original=tree(old,{})
    assert len(new)==439+4+18*11-8+4
    switch=at(actual,112)
    assert switch[:3]==at(original,37)[:3] and len(switch[3])==19
    assert switch[3][0]==at(original,38)
    for i,case in enumerate(switch[3][1:]):
        assert case[:3]==at(original,41)[:3]
        number,body=case[3]
        assert number==(26,91,str(i).encode(),())
        assert body[:3]==at(original,43)[:3]
        assignment,stop=body[3]
        assert stop==at(original,46)
        assert assignment[:3]==at(original,112)[:3]
        op=assignment[3][0]
        assert len(assignment[3])==1 and op[:3]==at(original,113)[:3]
        assert op[3]==(at(original,114),at(original,ORDER_SKILLS[i]))
    replacements={112:switch,126:at(original,412),356:at(original,412)}
    for i,j in enumerate((196,216,236,256,276,296,316,336,349)):
        assert old[j].source==ORDER_STATS[i]
        replacements[j]=at(original,j)
    positions={id(t):j for j,t in enumerate(walk(base))}
    def expected(t):
        j=positions[id(t)]
        if j in replacements:return replacements[j]
        return (*t[:3],tuple(expected(c) for c in t[3]))
    assert actual==expected(base)
    # Follow each numeric selection through the saved order and cap lookup.
    delta=len(new)-len(old)
    for start,menu,lookup in ((112,ORDER_SKILLS,126+delta-4),(178+delta-2,ORDER_STATS,356+delta-2)):
        for choice,label in enumerate(menu):
            branch=at(actual,start)
            if branch[0]==46:
                matches=[body for _,_,_,(n,body) in branch[3][1:] if int(n[2])==choice]
                assert len(matches)==1
                assignment=matches[0][3][0]
            else:
                while branch[0]==42:
                    test,yes,no=branch[3]
                    eq=test[3][0]
                    assert eq[:2]==(155,6) and eq[3][0]==at(original,38)[3][0]
                    block=yes if choice==int(eq[3][1][2]) else no
                    branch=block[3][-1]
                assignment=branch
            dest,value=assignment[3][0][3]
            assert dest==at(actual,lookup)==at(original,412)
            assert value[2]==old[label].value


CRAFTS={144:(b'%922A',(34,33,35)),145:(b'%923A',(31,300,30)),147:(b'%926A',(77,301,78))}

def craft_labels(index,ts):
    from gpo import load,WORK
    items=load(WORK/'glossary/items.json')['items']
    marker,ids=CRAFTS[index]
    shift=27 if index==145 else 0
    labels={}
    for p,i in zip((38,61,78),ids,strict=True):
        p+=shift
        assert ts[p-4].opcode==8 and ts[p-4].argument==4
        assert ts[p-1].value==b'item_name' and ts[p].value==items[i]['jp'].encode('cp932')
        labels[p]=items[i]['en'].encode('ascii')
    assert ts[111+shift].value==b'get_item' and ts[114+shift].value==b'item_name'
    assert ts[119+shift].value==b'set_txtchg' and ts[121+shift].value==marker
    assert ts[124+shift].value==b'item_name'
    assert not any(t.value==b'craft_en' for t in ts)
    return labels,124+shift

def craft_program(index,ts):
    # Preserve item_name for get_item. Each outcome assigns a parallel caption.
    labels,display=craft_labels(index,ts)
    result=[]
    positions={}
    first=min(labels)+3
    for n,t in enumerate(ts):
        positions[n]=len(result)
        t=replace(t,source=positions[t.source])
        if n+4 in labels:t=replace(t,argument=5)
        if n==display:t=replace(t,source=first,value=b'craft_en')
        result.append(t)
        if n in labels:
            result.extend(ts[n-3:n-1])
            result.append(Token(119,0 if n==min(labels) else 128,0,first,0,b'craft_en'))
            result.append(Token(90,1,0,len(result),0,labels[n]))
    return encode(result,{})

def restore_craft(index,old,new):
    labels,display=craft_labels(index,old)
    assert len(new)==len(old)+12
    restored=[]
    positions={}
    p=0
    for n in range(len(old)):
        t=new[p]
        positions[p]=n
        if n==display:
            assert (t.opcode,t.flags,t.source,t.value)==(119,128,min(labels)+3,b'craft_en')
            t=replace(t,source=old[n].source,value=b'item_name')
        else:t=replace(t,source=positions[t.source])
        if n+4 in labels:
            assert (t.opcode,t.argument)==(8,5)
            t=replace(t,argument=4)
        restored.append(t)
        p+=1
        if n in labels:
            assert t.value==old[n].value
            assert [(x.opcode,x.flags,x.argument,x.value) for x in new[p:p+4]]==[
                (20,0,1,b''),(155,4,2,b''),(119,0 if n==min(labels) else 128,0,b'craft_en'),
                (90,1,0,labels[n])]
            assert new[p+2].source==min(labels)+3
            p+=4
    assert new[display+2].value==b'item_name' and new[display-1].value==b'get_item'
    return restored

REWARDS=tuple(range(777,898,12))
REWARD_KEYS=set(REWARDS)-{885}

def reward_program(ts,labels):
    # Virtual Pet shares its inventory key with a menu option. The normal
    # key_uses pass has already isolated the Japanese argument at 885.
    assert set(labels)==REWARD_KEYS
    assert ts[910].value==ts[949].value==b'ItemName'
    assert not any(t.value==b'reward_en' for t in ts)
    result=[]
    indices={}
    for j,t in enumerate(ts):
        indices[j]=len(result)
        if j+8 in REWARDS:
            assert t.opcode==8 and t.argument==3
            t=replace(t,argument=4)
        if j==910:
            t=replace(t,source=first,value=b'reward_en')
        else:t=replace(t,source=indices[t.source])
        result.append(t)
        if j in REWARDS:
            result.extend(ts[j-3:j-1])
            if j==777:first=len(result)
            result.append(Token(119,0 if j==777 else 128,0,first,0,b'reward_en'))
            label=labels[j] if j!=885 else b'Virtual Pet'
            result.append(Token(90,1,0,len(result),0,label))
    return encode(result,{})

def verify_rewards(old,new,labels):
    # Validate all branches, then undo only the display assignments for
    # the normal token-by-token comparison of the rest of this program.
    assert len(new)==len(old)+44 and set(labels)==REWARD_KEYS
    assert new[949].value==b'set_txtchg' and new[951].value==b'%321A'
    assert new[954].value==b'reward_en' and new[954].source==780
    assert new[990].value==b'get_item' and new[993].value==b'ItemName'
    stripped=[]
    positions={}
    for j in range(len(old)):
        p=len(positions)
        t=new[p]
        positions[p]=j
        if j+8 in REWARDS:
            assert (t.opcode,t.argument)==(8,4)
            t=replace(t,argument=3)
        if j in REWARDS:
            assert t.value==old[j].value and new[p-1].value==b'ItemName'
            assert new[p+5].opcode==49
            name=labels[j] if j!=885 else b'Virtual Pet'
            assert [(u.opcode,u.flags,u.argument,u.value) for u in new[p+1:p+5]]==[
                (20,0,1,b''),(155,4,2,b''),(119,0 if j==777 else 128,0,b'reward_en'),(90,1,0,name)]
            assert new[p+3].source==780
            positions.update(dict.fromkeys(range(p+1,p+5),-1))
        if j==910:
            assert (t.opcode,t.flags,t.argument)==(119,128,0)
            t=replace(t,source=776,value=b'ItemName')
        else:
            assert positions[t.source]>=0
            t=replace(t,source=positions[t.source])
        stripped.append(t)
    return stripped


SOCK_KEYS=set(range(5,27))
SOCK_MENUS={start+15*i for start in (196,720) for i in range(22)}

def sock_program(ts,edits):
    # Keep socks_list for flag and possession checks. The two select3 calls
    # read a parallel English array with identical availability arguments.
    assert SOCK_KEYS<=edits.keys() and ts[4].value==b'socks_list'
    assert len(set(edits[i] for i in SOCK_KEYS))==22
    assert ts[3].argument==3 and ts[75].argument==136
    assert ts[1071].value==b'del_item' and ts[1087].value==b'socks'
    seq=[]
    def emit(op,flags,n,ref=-1,value=b''):
        seq.append(Token(op,flags,n,ref,0,value))
    for i,t in enumerate(ts):
        if i==73:
            emit(100,0,22,-2,b'socks_en')
            for j in sorted(SOCK_KEYS):emit(90,1,0,-10-j,edits[j])
        if i in (3,75):t=replace(t,argument=t.argument+1)
        if i in SOCK_MENUS:
            assert t.source==4 and t.argument==1
            t=replace(t,source=-2)
        if i==1071:
            # switch(socks) by displayed string, independent of hidden rows.
            emit(46,64,23)
            emit(20,0,1)
            emit(119,128,0,535)
            for j in sorted(SOCK_KEYS):
                emit(47,66,2)
                emit(90,129,0,-10-j)
                emit(8,0,2)
                emit(20,0,1)
                emit(155,4,2)
                emit(119,128,0,535)
                emit(90,129,0,j)
                emit(49,70,0)
        if i in edits and i not in SOCK_KEYS:
            assert t.flags==1
            t=replace(t,value=edits[i])
        seq.append(t)
    index={}
    out=[]
    for i,t in enumerate(seq):
        if not t.flags&128:index[t.source]=i
        out.append(replace(t,source=index[t.source]))
    return encode(out,{})

def verify_socks(old,new,edits):
    def tree(tokens):
        it=iter(tokens)
        def read():
            t=next(it)
            return (t.opcode,t.flags&127,t.value,tuple(read() for _ in range(t.argument)))
        root=read()
        assert next(it,None) is None
        return root
    expected=tree([replace(t,value=edits[t.source]) if t.source in edits and t.source not in SOCK_KEYS else t for t in old])
    actual=tree(new)
    assert len(new)==len(old)+23+3+22*8
    assert new[73].value==b'socks_en' and new[73].argument==22
    for start in (196,720):
        for i in range(22):
            j=start+23+15*i
            assert new[j].source==73 and new[j+2].value==str(i).encode()
    # Independently validate each switch arm against the original IDs.
    body=actual[3][0][3][-1][3][0][3][0]
    assert body[0]==8
    a=list(body[3])
    pos=next(i for i,node in enumerate(a) if node[2]==b'del_item' and i and a[i-1][0]==46)
    switch=a[pos-1]
    assert switch[:3]==(46,64,b'') and len(switch[3])==23
    var=(119,0,b'socks',())
    assert switch[3][0]==(20,0,b'',(var,))
    for j,case in enumerate(switch[3][1:],5):
        assert new[74+j-5].value==edits[j]
        assert case[:3]==(47,66,b'')
        label,block=case[3]
        assert label==(90,1,edits[j],())
        assign=(155,4,b'',(var,(90,1,old[j].value,())))
        assert block==(8,0,b'',((20,0,b'',(assign,)),(49,70,b'',())))
    # Remove the added declaration and switch and restore the array references.
    restored=[replace(t,argument=t.argument-1) if i in (3,98) else
              replace(t,value=b'socks_list') if i-23 in SOCK_MENUS else t
              for i,t in enumerate(new) if not (73<=i<96 or 1094<=i<1273)]
    assert tree(restored)==expected


def instructor_calls(ts):
    assert ts[6].opcode==ts[58].opcode==8 and ts[58].argument==1
    assert ts[40].value==ts[61].value==b'cast1' and ts[41].value=='戦闘上官'.encode('cp932')
    assert ts[63].value==b'chr' and ts[65].value==b'name'
    assert not any(t.value==b'tutor_en' for t in ts)
    calls={j+5 for j,t in enumerate(ts) if t.value==b'talk'}
    assert len(calls)==41 and all(ts[j].source==40 and ts[j].flags==128 for j in calls)
    return calls

def instructor_rewrite(ts):
    calls=instructor_calls(ts)
    out=[]
    index={}
    for j,t in enumerate(ts):
        # Mirror the default assignment and the conditional instructor change.
        if j in (42,66):
            p=len(out)
            out.extend([Token(20,0,1,p,0,b''),Token(155,4,2,p+1,0,b'')])
            if j==42:
                out.extend([Token(119,0,0,44,0,b'tutor_en'),Token(90,1,0,45,0,b'Commanding Officer')])
            else:
                out.extend([Token(119,128,0,44,0,b''),Token(119,128,0,40,0,b'')])
        index[j]=len(out)
        if j in (6,58):t=replace(t,argument=t.argument+1)
        out.append(replace(t,source=44 if j in calls else index[t.source]))
    return encode(out,{})

def instructor_restore(old,new):
    calls=instructor_calls(old)
    assert len(new)==len(old)+8
    for p in (42,70):
        assert [(t.opcode,t.flags,t.argument) for t in new[p:p+2]]==[(20,0,1),(155,4,2)]
    assert [(t.opcode,t.flags,t.argument,t.source,t.value) for t in new[44:46]+new[72:74]]==[
        (119,0,0,44,b'tutor_en'),(90,1,0,45,b'Commanding Officer'),
        (119,128,0,44,b'tutor_en'),(119,128,0,40,b'cast1')]
    undo={}
    result=[]
    for j,t in enumerate(old):
        p=j+4*(j>=42)+4*(j>=66)
        undo[p]=j
        u=new[p]
        if j in (6,58):
            assert u.argument==t.argument+1
            u=replace(u,argument=t.argument)
        if j in calls:
            assert u.source==44 and u.value==b'tutor_en'
            u=replace(u,source=40,value=b'cast1')
        else:u=replace(u,source=undo[u.source])
        result.append(u)
    return result

def rebuild_bank(data,bank,changes,charms=None):
    # Changes use the absolute offsets from the source catalog.
    pending={p:(old,new) for p,old,new in changes}
    assert len(changes)==len(pending)
    out=bytearray(data[:BANKS[bank]*4])
    for index,a,b in sections(data,bank):
        tokens=parse(data[a:b],condition=bank==10181)
        edits={}
        for j,t in enumerate(tokens):
            p=a+t.offset+4
            if p not in pending:continue
            old,new=pending.pop(p)
            # The meeting title originates in a cause index. display_copies
            # redirects all edits of this token to its three string uses.
            opcode = 0x5c if (bank,index,j) in (
                (10180,133,258),(10180,133,828),
                (10180,123,35),(10178,52,59),(10180,51,208),(10180,52,91)) else 0x5a
            assert (t.opcode,t.flags,t.source)==(opcode,1,j),(bank,index,j,t.opcode)
            assert old==t.value and new and b'\0' not in new
            edits[j]=new
        if bank==10181:
            # Every use must be the argument to print, including backreferences.
            for j,t in enumerate(tokens):
                if t.source in edits:
                    assert j>=2 and t.opcode==0x5a and tokens[j-2].value==b'print'
                    assert not tokens[j-1].value
        struct.pack_into('<I',out,4*index,len(out))
        if (bank,index)==(10180,150) and SOCK_KEYS.intersection(edits):
            out+=sock_program(tokens,edits)
            continue
        copies=display_copies(bank,index,tokens,edits)
        edits.update({site:edits[origin] for site,origin in copies.items()})
        for origin in set(copies.values()):del edits[origin]
        for j in school_names(bank,index,tokens,edits):
            # The same property appears inline in programs 15 and 129.
            tokens[j]=replace(tokens[j],flags=0,source=j,value=b'first_name')
        for n,k in partner_keys(bank,index,tokens,edits).items():
            tokens[n]=replace(tokens[n],source=k,flags=1 if n==k else 0x81)
        rewards={}
        if (bank,index)==(10180,89) and REWARD_KEYS.intersection(edits):
            rewards={j:edits.pop(j) for j in REWARD_KEYS}
        new=encode(tokens,edits,key_uses(bank,index,tokens,edits))
        if rewards:new=reward_program(parse(new),rewards)
        if (bank,index) in LUNCH and LUNCH[bank,index][0] in copies:
            new=lunch_program(parse(new),LUNCH[bank,index],copies)
        if (bank,index)==(10180,3) and ORDER_MENU.intersection(edits):
            new=order_program(tokens,edits)
        if not edits:assert new==data[a:b]
        if charms and bank==10180 and index in CRAFTS:
            new=craft_program(index,parse(new))
        if charms and (bank,index)==(10180,111):
            new=instructor_rewrite(parse(new))
        if charms and bank==10180 and index in charms:
            import charm_labels
            new=charm_labels.rewrite(index,parse(new),charms[index])
        out+=new
    assert not pending,sorted(pending)
    return bytes(out)

def verify_bank(src,after,bank,changes,charms=None):
    expected={p:(a,b) for p,a,b in changes}
    seen=set()
    total=refs=0
    for (i,a,b),(j,c,d) in zip(sections(src,bank),sections(after,bank),strict=True):
        assert i==j
        old=parse(src[a:b],condition=bank==10181)
        new=parse(after[c:d],condition=bank==10181)
        if charms and bank==10180 and i in CRAFTS:
            new=restore_craft(i,old,new)
            total+=12
            refs+=2
        if charms and (bank,i)==(10180,111):
            new=instructor_restore(old,new)
            total+=8
            refs+=2
        if charms and bank==10180 and i in charms:
            import charm_labels
            restored=charm_labels.restore(i,old,new,charms[i])
            total+=len(new)-len(restored)
            refs+=sum(bool(t.flags&128) for t in new)-sum(bool(t.flags&128) for t in restored)
            new=restored
        edited={n for n,t in enumerate(old) if a+t.offset+4 in expected}
        rewards={}
        if (bank,i)==(10180,89) and REWARD_KEYS.intersection(edited):
            for n in REWARD_KEYS:
                p=a+old[n].offset+4
                assert expected[p][0]==old[n].value
                rewards[n]=expected[p][1]
                seen.add(p)
            new=verify_rewards(old,new,rewards)
            total+=44
            refs+=10
        if (bank,i)==(10180,150) and SOCK_KEYS.intersection(edited):
            edits={}
            for n in edited:
                p=a+old[n].offset+4
                assert old[n].value==expected[p][0]
                edits[n]=expected[p][1]
                seen.add(p)
            verify_socks(old,new,edits)
            total+=len(new)
            refs+=sum(bool(t.flags&128) for t in new)
            continue
        if (bank,i)==(10180,3) and ORDER_MENU.intersection(edited):
            edits={}
            for n in edited:
                p=a+old[n].offset+4
                assert expected[p][0]==old[n].value
                edits[n]=expected[p][1]
                seen.add(p)
            verify_orders(old,new,edits)
            total+=len(new)
            refs+=sum(bool(t.flags&128) for t in new)
            continue
        copies=display_copies(bank,i,old,edited)
        if (bank,i) in LUNCH and LUNCH[bank,i][0] in copies:
            keep=key_uses(bank,i,old,edited)
            changes_by_site={}
            for n,t in enumerate(old):
                origin=copies.get(n,t.source)
                if origin not in edited or n in keep:continue
                if origin in copies.values() and n not in copies:continue
                p=a+old[origin].offset+4
                assert expected[p][0]==t.value
                changes_by_site[n]=expected[p][1]
                seen.add(p)
            verify_lunch(old,new,LUNCH[bank,i],copies,changes_by_site)
            total+=len(new)
            refs+=sum(bool(t.flags&128) for t in new)
            continue
        keep=key_uses(bank,i,old,edited)
        names=school_names(bank,i,old,edited)
        partners=partner_keys(bank,i,old,edited)
        for ordinal,(left,right) in enumerate(zip(old,new,strict=True)):
            if ordinal in names:
                assert (right.opcode,right.flags,right.argument,right.source,right.value)==(121,0,0,ordinal,b'first_name')
                total+=1
                continue
            if ordinal in partners:
                k=partners[ordinal]
                assert (right.opcode,right.flags,right.argument,right.source,right.value)==(left.opcode,1 if k==ordinal else 0x81,0,k,left.value)
                total+=1
                refs+=int(k!=ordinal)
                continue
            if ordinal in keep:
                assert (right.opcode,right.flags,right.argument,right.source,right.value)==(left.opcode,1,0,ordinal,left.value)
                total+=1
                continue
            p=a+old[left.source].offset+4
            if ordinal in copies:
                assert (right.opcode,right.flags,right.argument,right.source)==(0x5a,1,0,ordinal)
                assert (left.value,right.value)==expected[p]
                seen.add(p)
                total+=1
                continue
            assert (left.opcode,left.flags,left.argument,left.source)==(right.opcode,right.flags,right.argument,right.source)
            if left.source in copies.values() or left.source in rewards:
                assert left.value==right.value
                total+=1
                refs+=int(bool(left.flags&128))
                continue
            if p in expected:
                assert (left.value,right.value)==expected[p]
                seen.add(p)
            else:assert left.value==right.value
            total+=1
            refs+=int(bool(left.flags&128))
    assert seen==set(expected)
    return total,refs

def main():
    for bank in BANKS:
        data=slot(bank)
        assert rebuild_bank(data,bank,[])==data
        edits=[]
        n=0
        for index,a,b in sections(data,bank):
            seq=parse(data[a:b],condition=bank==10181)
            n+=1
            # Condition programs only allow isolated print arguments.
            for j,t in enumerate(seq):
                if t.opcode==0x5a and t.flags==1 and t.value:
                    if bank==10181 and any(n<2 or seq[n-2].value!=b'print' or seq[n-1].value
                                          for n,u in enumerate(seq) if u.source==j):
                        continue
                    edits.append((a+t.offset+4,t.value,b'RELOCATION_TEST_'+t.value))
                    if (bank,index)!=(10180,124):break
        probe=rebuild_bank(data,bank,edits)
        tokens,refs=verify_bank(data,probe,bank,edits)
        print(bank,n,'sections',tokens,'tokens',refs,'references',len(edits),'in-memory tests')
if __name__=='__main__':main()
