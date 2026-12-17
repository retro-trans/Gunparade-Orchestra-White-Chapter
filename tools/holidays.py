"""Display-only names, locations and item choices in the three holiday events."""
import re
from gpo import WORK,load

EVENTS={10910:4,10912:2,10914:5}
PLACES={'校舎裏':'behind the school','会議室':'to the meeting room','体育館裏':'behind the gym'}

def roster(s):
    names={c['jp']:c['short'] for c in load(WORK/'glossary/characters.json')['characters']}
    keys=re.findall(r'"([^"]+)"',s.split('\tcharacter_list\n',1)[1].split(';',1)[0])
    labels=[names[k.replace('\u3000','')] for k in keys]
    assert len(keys)==len(names)==len(set(labels))==22
    assert all(re.fullmatch('[A-Za-z]+',x) for x in labels)
    return keys,labels

def choices(s):
    menu=re.findall(r'(?m)^\s*"([^"\n]+)",\s*choco_0(\d),\s*choco_0(\d)',s)
    assert [(a,b) for _,a,b in menu]==[(i,i) for i in '1234']
    values=[v for v,_,_ in menu]
    assert len(set(values))==4
    return values

def adapt(i,src,translated):
    # Retain the original roster and all lookup arguments. The parallel table
    # is indexed by the existing event roster, which has Penguin before Sora.
    s=translated.decode('cp932')
    assert s.encode('cp932')==translated and 'en_' not in s
    keys,labels=roster(s)
    assert keys==roster(src.decode('cp932'))[0]
    s=re.sub(r'(?m)^([ \t]*#)[^\n]*',r'\1',s)
    table='\ten_list\n'+',\n'.join('\t\t"'+v+'"' for v in labels)+';\n'
    assert s.count('\texecute {')==1
    s=s.replace('\texecute {',table+'\texecute {')
    def lookup(m):
        # Fall back to the original value for any imported or guest name.
        prefix,tag,arg=m.groups()
        return (prefix+'en_word = '+arg+';\n'
                '\t\ten_idx = 0;\n'
                '\t\twhile( en_idx <= 21 ) {\n'
                '\t\t\tif( en_word == character_list[en_idx] ) {\n'
                '\t\t\t\ten_word = en_list[en_idx];\n'
                '\t\t\t}\n'
                '\t\t\ten_idx = en_idx + 1;\n'
                '\t\t}\n'
                '\t\tset_txtchg("'+tag+'", en_word);')
    s,n=re.subn(r'(?m)^([ \t]*)set_txtchg\(\s*"(%00[567][ABD])",\s*(target|chara|\$chr\["主人公"\]\.name)\s*\);',lookup,s)
    assert n==EVENTS[i],(i,n)
    if i==10912:
        assert s.count('pray_target = target +')==1
        assert s.index('set_txtchg("%006A", en_word);')<s.index('pray_target = target +')<s.rindex('en_word = chara;')
        s=s.replace('pray_target = target +','pray_target = en_word +')
    if i==10914:
        for jp,en in PLACES.items():
            stmt='event_place = "'+jp+'";'
            assert s.count(stmt)==2
            s=s.replace(stmt,stmt+'\n\t\t\ten_place = "'+en+'";')
        assert s.count('set_txtchg("%007C",event_place);')==2
        s=s.replace('set_txtchg("%007C",event_place);','set_txtchg("%007C",en_place);')
        # Both gift outcomes use the choice string, not its ordinal. Restore
        # the original inventory key before the game runs pass_item.
        pair=list(zip(choices(s),choices(src.decode('cp932')),strict=True))
        assert all(en.isascii() and not jp.isascii() for en,jp in pair)
        stmt='choco_name = $select_str;'
        assert s.count(stmt)==2
        s=s.replace(stmt,stmt+''.join('\n\t\t\tif( choco_name == "'+en+'" ) {\n\t\t\t\tchoco_name = "'+jp+'";\n\t\t\t}' for en,jp in pair))
    data=s.encode('cp932')
    assert len(data)<=len(src) and max(map(len,data.splitlines()))<=max(100,max(map(len,src.splitlines())))
    return data
