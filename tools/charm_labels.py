"""English substitutions for the charm, curse and bouquet programs."""
from dataclasses import replace
from compiled import Token,encode

ITEMS={141:'00a736 00a814 00a8f0 00a9c5',142:'00647d 00654e 006621 0066f2',
       143:'00aa9c 00ab81 00ac64 00ad47 00ae2a'}
STATS={141:{54:'Love',65:'Friendship',70:'Trust',202:'Charm'},
       142:{37:'Stamina',48:'Morale',59:'Energy',64:'Charm'}}

def labels(rows,translations):
    result={}
    for ix,ids in ITEMS.items():
        keys=['10199:'+s for s in ids.split()]
        result[ix]=[(rows[k]['jp'].encode('cp932'),translations[k].encode('ascii')) for k in keys]
    return result

def sites(ix,ts,items):
    mapping={27 if ix==141 else 19:items}
    if ix in STATS:
        mapping[400 if ix==141 else 219]=[(ts[j].value,en.encode()) for j,en in STATS[ix].items()]
    return mapping

def rewrite(ix,ts,items):
    # Set a temporary to the original as fallback, then replace it only
    # for a known key. Keep each original set_txtchg call in place.
    mapping=sites(ix,ts,items)
    assert ts[6].opcode==8 and not any(t.value==b'charm_en' for t in ts)
    out=[]
    index={}
    def emit(op,flags,n,value=b'',source=None):
        out.append(Token(op,flags,n,len(out) if source is None else source,0,value))
    first=None
    for j,t in enumerate(ts):
        if j+5 in mapping:
            assert t.value==b'set_txtchg' and ts[j+5].value in (b'item',b'pName')
            var=index[ts[j+5].source]
            pairs=mapping[j+5]
            assert len(set(a for a,b in pairs))==len(pairs)
            emit(20,0,1)
            emit(155,4,2)
            if first is None:
                first=len(out)
                emit(119,0,0,b'charm_en')
            else:emit(119,128,0,source=first)
            emit(119,128,0,source=var)
            emit(46,64,1+len(pairs))
            emit(20,0,1)
            emit(119,128,0,source=var)
            for key,label in pairs:
                emit(47,66,2)
                emit(90,1,0,key)
                emit(8,0,2)
                emit(20,0,1)
                emit(155,4,2)
                emit(119,128,0,source=first)
                emit(90,1,0,label)
                emit(49,70,0)
        index[j]=len(out)
        if j==6:t=replace(t,argument=t.argument+2*len(mapping))
        out.append(replace(t,source=first if j in mapping else index[t.source]))
    return encode(out,{})

def restore(ix,old,new,items):
    mapping=sites(ix,old,items)
    # Check the inserted statement trees, then remove them for verify_bank.
    pos=0
    def read():
        nonlocal pos
        t=new[pos]
        pos+=1
        return t.opcode,t.flags&127,t.value,tuple(read() for _ in range(t.argument))
    target=(119,0,b'charm_en',())
    def assignment(value):return (20,0,b'',((155,4,b'',(target,value)),))
    result=[]
    original={}
    for j,t in enumerate(old):
        if j+5 in mapping:
            var=(119,0,old[j+5].value,())
            assert read()==assignment(var)
            op,flags,value,children=read()
            assert (op,flags,value)==(46,64,b'') and children[0]==(20,0,b'',(var,))
            for (key,label),case in zip(mapping[j+5],children[1:],strict=True):
                block=(8,0,b'',(assignment((90,1,label,())),(49,70,b'',())))
                assert case==(47,66,b'',((90,1,key,()),block))
        original[pos]=j
        u=new[pos]
        pos+=1
        if j==6:
            assert u.argument==t.argument+2*len(mapping)
            u=replace(u,argument=t.argument)
        if j in mapping:
            assert u.value==b'charm_en' and u.flags==128
            u=replace(u,source=t.source,value=t.value)
        else:u=replace(u,source=original[u.source])
        result.append(u)
    assert pos==len(new)
    return result
