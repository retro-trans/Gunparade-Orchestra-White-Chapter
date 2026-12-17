"""English DBG.AQA selections with source-language keys for game operations."""
import re

def verify(data,changes):
    fields={p:(old,new) for p,old,new in changes}
    if 0xc8ec not in fields:return
    arrays=((b'dbgSkills',0xc8ec,20),(b'dbgStats',0xd06e,10),
            (b'dbgHP',0xd1cc,2),(b'dbgEN',0xd2a3,2),(b'dbgEval',0xda48,4),
            (b'dbgCauses',0x12517,14),(b'dbgMedals',0x127cf,4),(b'dbgCast',0x195aa,3))
    choices=[re.findall(rb'"([^"]*)"',s) for s in re.findall(rb'\bselect\s*\((.*?)\);',data,re.S)]
    for name,p,n in arrays:
        old,new=zip(*[fields[k] for k in sorted(fields) if k>=p][:n])
        line,=re.findall(rb'(?m)^\s*'+name+rb' ([^;]+);',data)
        assert tuple(re.findall(rb'"([^"]*)"',line))==old
        assert sum(tuple(c[-n:])==new for c in choices)==(6 if name==b'dbgEval' else 1)
        assert len(set(new))==n
    assert data.count(b'if( $select != -1 ){ dbgIdx = $select; eva_name = dbgEval[dbgIdx]; }')==6
    for name in (b'dbgSkills',b'dbgStats',b'dbgHP',b'dbgEN',b'dbgCauses',b'dbgMedals',b'dbgCast'):
        for site in re.finditer(name+rb'\[dbgIdx\]',data):
            prefix=data[:site.start()]
            guard=prefix.rfind(b'if( $select == -1 )')
            assert guard>prefix.rfind(b'select(') and b'goto ' in prefix[guard:]
            assert prefix.rfind(b'dbgIdx = $select;')>guard
    assert data.count(b' + dbgRating + ')==6
    assert b'str = dbgParam +' in data
    assert not re.search(rb'"[ \t]*\r\n\s*"(?:Energy|Stamina)"',data)


def rewrite(src,changes):
    from build import rebuild
    fields={p:(old,new) for p,old,new in changes}
    if 0xc8ec not in fields:return rebuild(src,changes,False)
    extra=[]
    def patch(p,old,new):
        assert src[p:p+len(old)]==old,(hex(p),old)
        extra.append((p,old,new))
    def quoted(p):
        v=fields[p][0]
        assert src[p-1:p+len(v)+1]==b'"'+v+b'"'
        return b'"'+v+b'"'
    def occurrences(pattern,start=0,end=None):
        return [m.start() for m in re.compile(re.escape(pattern)).finditer(src,start,end or len(src))]
    # The existing item_List declaration and item_List[item] show the syntax.
    tables=[]
    def table(name,start,end,count):
        entries=[quoted(p) for p in sorted(fields) if start<=p<=end]
        assert len(entries)==count
        tables.append(name+b' '+b','.join(entries)+b';\r\n')
    table(b'dbgSkills',0xc8ec,0xc9d0,20)
    table(b'dbgStats',0xd06e,0xd0ee,10)
    table(b'dbgHP',0xd1cc,0xd1d3,2)
    table(b'dbgEN',0xd2a3,0xd2aa,2)
    table(b'dbgEval',0xda48,0xda5d,4)
    table(b'dbgCauses',0x12517,0x125d5,14)
    table(b'dbgMedals',0x127cf,0x12814,4)
    table(b'dbgCast',0x195aa,0x195d0,3)
    patch(src.index(b'execute {'),b'',b''.join(tables))
    for name,idxs,arrays in (
        (b'skill',[0xca14],[b'dbgSkills']),
        (b'param_name',[0xd14b,0xd21b,0xd2f2],[b'dbgStats',b'dbgHP',b'dbgEN']),
        (b'inga',[0x1269e,0x12864,0x12989],[b'dbgCauses',b'dbgMedals',b'dbgCauses'])):
        for p,arr in zip(idxs,arrays,strict=True):
            start=src.index(name,p,p+20)
            show=b'dbgParam = $select_str; ' if name==b'param_name' else b''
            patch(start,name+b' = $select_str;',show+b'dbgIdx = $select; '+name+b' = '+arr+b'[dbgIdx];')
    # Preserve visible labels independently of subsequent price/direction prompts.
    for p in occurrences(b'eva_name = $select_str;'):
        patch(p,b'eva_name = $select_str;',b'dbgRating = $select_str; if( $select != -1 ){ dbgIdx = $select; eva_name = dbgEval[dbgIdx]; }')
    for p in occurrences(b' + eva_name + '):
        patch(p,b' + eva_name + ',b' + dbgRating + ')
    patch(src.index(b'str = param_name +'),b'str = param_name +',b'str = dbgParam +')
    for p in (0xd06e,0xd1cc,0xd2a3):
        end=src.rfind(b'"',0,p-1)+1
        assert src[end:p-1].isspace()
        patch(end,b'',b',')
    # The first cause option means every character. Other choices are names.
    p=src.index(b'cause_select($select_str);')
    patch(p,b'cause_select($select_str);',b'if( $select == 0 ){ cause_select('+quoted(0x6515)+b'); } else { cause_select($select_str); }')
    for p in (0xd90e,0xea5c):
        start=src.index(b'act = $select_str;',p,p+30)
        patch(start,b'act = $select_str;',b'act = $select_str; if( act == "'+fields[0xd727][1]+b'" ){ act = '+quoted(0xd727)+b'; }')
    # Only the two comparisons use this variable. Character operations keep their keys.
    patch(0x1961f,b'$select_str',b'dbgCast[dbgIdx]')
    patch(0x1965d,b'$select_str',b'dbgCast[dbgIdx]')
    patch(src.rfind(b'if(',0x195ed,0x1961f),b'',b'dbgIdx = $select; ')
    # The socks shortcut is the twelfth choice after eleven character names.
    patch(0xa004,b'$select_str == '+quoted(0x92a8),b'$select == 11')
    result=rebuild(src,changes+extra,False)
    assert result.count(b'dbgEval[dbgIdx]')==6 and result.count(b' + dbgRating + ')==6
    assert all(line.split(b'#',1)[0].count(b'"')%2==0 for line in result.splitlines() if b'#' in line)
    return re.sub(rb'#[^\r\n]*',b'#',result)
