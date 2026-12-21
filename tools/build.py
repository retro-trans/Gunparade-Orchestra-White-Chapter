"""Make a local ISO. --write requires a successful dry run and a clean source."""
import shutil,re,sys
from collections import defaultdict
from font import *
from strings import split
from compiled import BANKS,rebuild_bank,verify_bank,chat_topics
import result_labels,free_ui,holidays,myth,command_labels
import result_screen
import unit_screen
import shops,battle_ui,ui_font
import traits
import display_names
import late_text
VERSION='0.8.6'
OUT=WORK/'output'/f'GPO-White-v{VERSION}.iso'
def disc_export(path):
    values=load(path)
    if tuple(map(int,VERSION.split('.')))<(0,1,83) and path.name=='staff-roll.en.json':
        values['11020:000d41']='Opening Theme "The Paradise I Dreamed Of"'
        values['11020:0019a0']='"This product uses DynaFont.'
        values['11020:0019c9']='DynaFont is a registered trademark of Dynalab Inc."'
    if tuple(map(int,VERSION.split('.')))<(0,1,82) and path.name=='staff-roll.en.json':
        values.pop('11020:001094',None)
    if tuple(map(int,VERSION.split('.')))<(0,1,52) and path.name=='staff-roll.en.json':
        for k in ('11020:00171c','11020:001770'):
            values.pop(k,None)
    if VERSION=='0.1.47' and path.name=='staff-roll.en.json':
        # Two credit readings were established after the 0.1.47 disc was built.
        for k in ('11020:0006d7','11020:0016e4'):
            values.pop(k,None)
    return values
def controls(s):
    return re.findall(r'%QUES|%[0-9]{3}[A-Za-z]|%[-+0-9.]*[a-zA-Z%]|[<>▽▼△▲○□×∈∋♪]|\\n|/n|\n',s)
def source_controls(key,s):
    # Separate the NPC pair from the rating so long names fit.
    if key in {'10208:0106db','10208:010e9f'}:
        assert s.encode('cp932')==bytes.fromhex('82d682cc')
        return [r'\n']
    # DBG item instructions need a second line at the English font width.
    if key in {'10208:007326','10208:007505','10208:007e32','10208:007e99','10208:008194'}:
        assert not controls(s)
        return [r'\n']
    # CS079 program 46 binds 364A and 364B before the two animal variants.
    if key in {'10086:0003ee','10086:00042f'}:
        assert s.encode('cp932')==bytes.fromhex('3c253336344182cd8141253336354282c98bbb95b182b582c482a282e981423e')
        return ['<','%364A','%364B','>']
    # SC2 4AF copied the CS042 speaker token. Event 011 uses 001B.
    if key in {'09692:000710','09692:000742'}:
        assert s.encode('cp932')==bytes.fromhex('3c253034324182cd253030314182c982b782e88af182c182bd81423e')
        return ['<','%001B','%001A','>']
    # SC1 classroom. The six challenge lines were copied from CS090.
    # Their scenes assign 001B to the challenger, 001A to the player.
    if key in {'09507:000e64','09507:000ea9','09509:002101','09509:002146',
               '09513:00045c','09513:0004a1'}:
        assert s.encode('cp932')==bytes.fromhex('3c253039304182cd253039304282f088d08a6482b582bd81423e')
        return ['<','%001B','%001A','>']
    # 031 is the friend's reply to the player, and 002 is voiced by cast3.
    if key=='09516:00323d':
        assert s.encode('cp932')==bytes.fromhex('82d382f18141253030314282e082cb8142')
        return ['%001A']
    if key in {'09522:0004ce','09522:00051b'}:
        assert s.encode('cp932')==bytes.fromhex('3c253030314282cd253030314182f097e382dc82b582c482a282e982e682a482be81423e')
        return ['<','%001C','%001A','>']
    # CS061. The ex has left before the current partner reacts in program 129.
    # Only these six animal narrations use B where the speaking actor is C.
    for sites,raw,code in (
        (('0099af','0099f1'),'3c253338334282cd81418b9682b782c68cbe82c182c482a282e982e682a482be81423e','383'),
        (('00b05e','00b0ab'),'3c253338334282cd8141253338334182c68ad682ed82e882a082a282bd82ad82c882a282e682a482be81423e','383'),
        (('00e838','00e879'),'3c253338344282cd8141253338344182f082c982e782dd82c282af82bd81423e','384')):
        if key.startswith('10068:') and key[6:] in sites:
            assert s.encode('cp932')==bytes.fromhex(raw)
            return controls(s.replace('%'+code+'B','%'+code+'C'))
    # Programs 69 and 20 supply the chosen category and third person.
    # Two retail strings omit A and one CS107 reply uses CS106's slot.
    repairs={
        # CS011. Program 38 gives the listener's name in %060B.
        '10018:0029b6':('3036304282c182c4814196b3905f8c6f82b782ac82e982e68142','%060B'),
        # CS033. Program 58 assigns the topic to 903A. 905A belongs to CS034.
        '10040:000a1e':('253930354182cc8e9682c882f182be82af82c781638142','%903A'),
        # CS064 gift recommendations. Program 36 sets 391, never 390.
        '10071:000c65':('253339304182aa8d4482ab82c895a882cd','%391A'),
        '10071:000c79':('253339304282e782b582a282af82c781638141','%391B'),
        '10071:000e7a':('253339304182aa8d4482ab82c895a882cd','%391A'),
        '10071:000e8e':('253339304282be82e68142','%391B'),
        # The rough speaker's gift line omits A. Both program 72 paths set it.
        '10115:000dba':('2532303582be8142','%205A'),
        '10076:0015df':('88ab82a282af82c781412533373582f0','%375A'),
        '10114:000e80':('2532303482c6986282aa82b582bd82a282f182be82af82c78142','%204A'),
        '10114:002060':('966c82c6253230334182cc8ad68c5782aa','%204A'),
    }
    if key in repairs:
        raw,marker=repairs[key]
        assert s.encode('cp932')==bytes.fromhex(raw)
        return [marker]
    # Araki's CS042 line lacks the percent sign before the topic variable.
    # Restrict the repair to this exact retail line. Program 37 sets %914A.
    if key=='10049:000c45':
        assert s.encode('cp932')==bytes.fromhex('3931344182cc8e9682c582bf82e582c182c681638142')
        return ['%914A']
    return controls(s)

def hint_width(s,small,large):
    # Hint tokens overlap with character placeholders in unrelated events.
    s=re.sub(r'%(?:003A|004A|005A|008B|015A)',chr(0x3000)*4,s)
    s=re.sub(r'%(?:002A|007[AB]|008A|014A)',chr(0x3000)*7,s)
    s=re.sub(r'%(?:006A|009A|010A|013A|021A)',chr(0x3000)*9,s)
    s=re.sub(r'%01[6789]A',chr(0x3000)*12,s)
    return measured(s.replace('%QUES',chr(0x3000)*6),small,large)
def measured(s,small,large):
    # A and B in the first encounter scripts are runtime cast names.
    # Budget seven full-width glyphs for each regular White cast name.
    # Honorary names and imported characters require separate checks.
    s=re.sub(r'%(?:001[ABF]|010G|020A|15[02]A|136A|139B|141B|157B|325B|326D|327A|328[AB]|329A|434A|A)',chr(0x3000)*7,s)
    s=re.sub(r'%001[DE]',chr(0x3000)*4,s)
    s=re.sub(r'%(?:005[AB]|006A|007[ABD])',chr(0x3000)*7,s)
    s=s.replace('%007C',chr(0x3000)*9)
    s=re.sub(r'%(?:004A|125[AB]|145A|148A|158B|305[AB])',chr(0x3000)*7,s)
    s=re.sub(r'%(?:13[12]A|14[126]A|321A|92[236]A|305C|127A)',chr(0x3000)*12,s)
    s=s.replace('%118A',chr(0x3000)*9)
    s=re.sub(r'%(?:157A|325A|326A)',chr(0x3000)*9,s)
    s=re.sub(r'%(?:144A|327B)',chr(0x3000)*8,s)
    s=re.sub(r'%326[BC]',chr(0x3000)*2,s)
    lines=s.replace('\\n','\n').replace('/n','\n').split('\n')
    return [max(sum(w[ord(c)-32] if ' '<=c<='~' else h for c in line
        if c not in '<>') for line in lines) for w,h in ((small,18),(large,24))]
def wrap_caption(s,w):
    """Balance each authored line within the measured caption area."""
    if '%' in s:raise ValueError('History captions consume % and the next character. Spell out percent.')
    lines=[]
    for line in s.split('/n'):
        words=line.split(' ')
        best={len(words):(0,[])}
        for i in range(len(words)-1,-1,-1):
            choices=[]
            for j in range(i+1,len(words)+1):
                part=' '.join(words[i:j])
                width=sum(w[ord(c)-32] for c in part if c!='▽')
                # K3 split the 48-character line after character 46 even at 452 px.
                if width>452 or len(part.rstrip('▽'))>46:break
                cost,tail=best[j]
                choices.append((cost+452**2+(452-width)**2,[part]+tail))
            if not choices:raise ValueError('Unbreakable caption word '+words[i])
            best[i]=min(choices)
        lines.extend(best[0][1])
    # The history screen advances after ten visible rows. Keep source
    # breaks for translation checks, but rebalance crowded pages here.
    if len(lines)>10 and '/n' in s:
        return wrap_caption(s.replace('/n',' '),w)
    assert len(lines)<=10 and ' '.join(lines)==s.replace('/n',' ')
    return '/n'.join(lines)
# Only redirect the speaker argument of a static cast assignment. The
# original cast variable remains available for portraits, movement and flags.
SCENE_ROLES={9389:{0x2d3},9417:{0x63b},9471:{0x938},9483:{0x8ae,0xd21,0x10bc},
             9485:{0x2d8},9487:{0x2d8},9585:{0x311,0x324},9594:{0x288,0x29b},
             9600:{0x292},9660:{0x5e6},9685:{0x339,0x34e},9687:{0x3b8},
             9688:{0x2ba},9983:{0x72a}}

def skill_displays(member,data,changes):
    if member!=10713:return changes
    edits=[]
    for p,old,new in changes:
        if p in (0x382c,0x5983):
            assert data[:p].endswith(b'skillName = "') and data[p:p+len(old)]==old
            end=data.find(b'skillName = "',p)
            body=data[p:end if end!=-1 else len(data)]
            call=b'set_txtchg( "%326A", skillName );'
            assert body.count(call)==1 and b', skillName, level_up );' in body
            assert new in (b'Marksmanship',b'Speech')
            edits.append((p+body.index(call)+call.index(b'skillName'),b'skillName',b'"'+new+b'"'))
        else:edits.append((p,old,new))
    return edits


def scene_speakers(member,data,changes):
    if member not in SCENE_ROLES:return changes
    expanded=[]
    for p,old,new in changes:
        if p not in SCENE_ROLES[member]:
            expanded.append((p,old,new))
            continue
        assert data[p-1:p+len(old)+1]==b'"'+old+b'"'
        assert re.fullmatch(rb"[A-Za-z -]{1,20}",new)
        a,b=next((a,b) for a,b in split(data) if a<=p<b)
        body=re.sub(rb'#[^\r\n]*',lambda m:b' '*len(m[0]),data[a:b])
        var=re.search(rb'(cast\d+)\s*=\s*"$',body[:p-a])[1]
        assert len(re.findall(rb'\b'+var+rb'\s*=(?!=)',body))==1
        pattern=rb'\btalk_sc\(\s*"\d+"\s*,\s*"\d+"\s*,\s*('+var+rb')\s*\);'
        calls=list(re.finditer(pattern,body))
        assert calls and all(a+m.start()>p for m in calls)
        expanded.extend((a+m.start(1),var,b'"'+new+b'"') for m in calls)
    return expanded


def rebuild(d,changes,nested):
    def rewrite(a,b):
        out=bytearray()
        for p,jp,en in sorted(changes):
            if not a<=p<b:continue
            assert d[p:p+len(jp)]==jp and p+len(jp)<=b
            out+=d[a:p]+en
            a=p+len(jp)
        return out+d[a:b]
    if not nested:return bytes(rewrite(0,len(d)))
    sections=split(d)
    assert sections
    buf=bytearray(d[:sections[0][0]])
    for j,(a,b) in enumerate(sections):
        struct.pack_into('<I',buf,4+4*j,len(buf))
        buf+=rewrite(a,b)
    return bytes(buf)
def actor_comments(src,member):
    # Preserve comment markers and CRLF. Only strip annotations immediately
    # above numeric actor records in the affected sections.
    parts=split(src)
    count,start,lines,size={10027:(23,10,1184,12506),10029:(5,0,321,3321),10039:(5,0,534,5485),
                            10088:(5,0,474,4872)}[member]
    assert len(parts)==count
    edits=[]
    for a,b in parts[start:]:
        for m in re.finditer(rb'(?m)^/\*([^\r\n]+)(?=\r\n\d+,\r\n)',src[a:b]):
            edits.append((a+m.start(1),m[1],b''))
    assert (len(edits),sum(len(s) for _,s,_ in edits))==(lines,size)
    return edits
def reaction_annotation(i,j,sections):
    # Keep the first blocks of the two long outings close to their original
    # boundaries. Only remove these later annotations to cover text growth.
    if i==10143:return j==5
    if i==10145:return j in (4,6)
    return j in sections or i in (10071,10099,10118,10120,10138,10148)

# One catalog entry stays one translation. Generate additional display lines at build time.
GIFT_BREAKS={
    '10070:0003e0':(' %390A',),'10070:000448':(' %390A',),
    '10097:000e9a':(' for %185K',),
    '10097:00102a':(' %185K',),'10097:001075':(' %185K',),
    '10097:0010b1':(' for %185K',),'10097:001151':(' Fight me!',),
    '10097:0011c0':(' %185K',),'10097:001264':(' and fight me!',),
    '10097:001a91':(' your %185K',),'10097:001b8a':(' put up %185K',),
    '10097:0020cd':(' %185L',),'10097:002118':(' %185L',),
    '10097:002165':(' %185L',),'10097:002d42':(' %185K',),
    '10115:001046':(' %205A',),'10115:001085':(' %205A',),'10115:0018d5':(' %205A',),
    '10116:0010ba':(' for your',),
    '10116:00110a':(' %206A',' for your'),'10116:001160':(' %206A',' for your'),
    '10116:001293':(' for your',),'10116:0013e4':(' for your',),'10116:00142a':(' for your',),
    '10116:0014b2':(' for your',),'10116:0014fa':(' for your',),'10116:001605':(' for your',),
    '10116:00164d':(' for your',),'10116:001a01':(' for your',),
    '10118:000fdd':(' your %405A',),'10118:001024':(' your %405A',),'10118:002e25':(' to %406B',)
}
# Additional waits after a call for attention or the terms of an offer.
GIFT_PAGES={'10097:001ba8','10097:002d2b',
            '10116:0010f9','10116:00114f','10116:001293',
            '10116:0013d9','10116:0015fc','10116:0019ec'}
GIFT_BREAKS.update({'10071:'+k:(' %391B',) for k in """
    00005f 000091 0000c3 000112 00014f 00018f 0001cb 0001fd 00024a 00028b
    0002c7 000325 00036a 0003ce 000432 000478 0004bc 000507 000547 000628
    000673 0006ad 000715 0007af 000806 00086d 0008be 000902 00093e 00098f
    000a06 000a6b 000aba 000b00 000b42 000db4 001293 0012ef 001332 0013b5
    """.split()})
GIFT_PAGES.update('10071:'+k for k in """
    0000fd 000142 00027a 0002be 0004ad 0004f6 000619 000666 00079e 000976
    0009d9 000a5a 000aa9 000b35 000d9d 001272 0012d0 001343 0013a0
    """.split())
GIFT_ITEMS=re.compile(r'%(?:090C|185[KL]|191A|200[AB]|205A|206[AB]|391B|405A|406C)')

def gift_lines(k,s):
    if k in GIFT_PAGES:
        assert '▽' not in s and not s.startswith('<')
        s+='▽'
    if k not in GIFT_BREAKS:return [s]
    narration=s.startswith('<')
    assert narration==s.endswith('>')
    core=s[1:-1] if narration else s
    for phrase in GIFT_BREAKS[k]:
        assert core.count(phrase)==1
        core=core.replace(phrase,'\n'+phrase[1:])
    return [('<'+line+'>' if narration else line) for line in core.split('\n')]

def reaction_expanded(s):
    # CS062-064 and CS067. The B field in CS064 names a random item.
    s=re.sub(r'%(?:389[AB]|390[ABC]|391[AC]|011A|081[AB])',chr(0x3000)*7,s)
    # CS088 and CS092-096. Use the widest English preference and rating.
    s=re.sub(r'%(?:183A|18[789][AB]|19[02][AB]|094[ADE])',chr(0x3000)*7,s)
    s=s.replace('%094B','worthless-looking things').replace('%094C','their best friend ever')
    # CS089 and CS090. The first wager may be an item or a character.
    s=re.sub(r'%(?:18[45]A|090[ABDE]|091A)',chr(0x3000)*7,s)
    # CS110, CS113 to CS115. Program 13 gives one of five lunches.
    s=s.replace('%114B','Something Like Lunch')
    s=re.sub(r'%(?:20[79]A|114[AC]|115[AB]|92[24]A|020A)',chr(0x3000)*7,s)
    s=GIFT_ITEMS.sub(chr(0x3000)*15,s)
    s=re.sub(r'%(?:205B|206C|191[BC]|405B|406[AB])',chr(0x3000)*7,s)
    s=s.replace('%375A','medical supplies').replace('%202A','Military Affairs studies')
    s=re.sub(r'%(?:19[89]A|09[23]A)','8'*10,s)
    s=re.sub(r'%(?:11[123]A|926A|083A|097A|458B|208[AB]|093B)',chr(0x3000)*7,s)
    # In CS116, A/B together denote the teacher and the skill. Otherwise
    # A names the skill and B through D are level numbers.
    if '%326A' in s and '%326B' in s:
        s=s.replace('%326A',chr(0x3000)*7).replace('%326B','Administration')
    s=re.sub(r'%326[BCD]','99',s.replace('%326A','Administration'))
    s=re.sub(r'%(?:020[BC]|16[34][AB]|186[AB]|19[345]A|092B|20[34][AB])',chr(0x3000)*7,s)
    s=s.replace('%019C','the back of the gym')
    s=re.sub(r'%(?:019[AB]|042[AB]|043[AB]|004A|453[AB]|452A|203A|02[145]A|023[AB]|035[AB]|039[AB]|040[AB]|910B)',chr(0x3000)*7,s)
    s=re.sub(r'(?<=\d)%(?!\d{3}[A-Za-z])','％',s)
    # CS042 small talk, CS044 meeting dates and CS042/043/100 actor names.
    s=s.replace('%914A','the opposite sex')
    s=s.replace('%003A','12').replace('%003B','31').replace('%003C','Wed')
    s=re.sub(r'%(?:914B|91[235][AB]|91[016]A|197A|010A|020A|10[47]A|10[56][AB]|089[AB])',chr(0x3000)*7,s)
    # Widest destination in the S316A list, including the restaurant.
    s=s.replace('%316A','Fancy Restaurant').replace('%310A','Fancy Restaurant')
    # A missed outing can substitute either a name or the group.
    s=s.replace('%311A',chr(0x3000)*8)
    # The same tokens can be names, genre labels or numbers in other scenes.
    if '%138C' in s and '%138D' in s:
        s=re.sub(r'%138[CD]',chr(0x3000)*2,s)
    if 'sing ' in s:
        s=re.sub(r'%13[678]A',chr(0x3000)*14,s)
    return re.sub(r'%(?:022A|03[346]A|03[78][AB]|055[AB]|085A|09[589]A|100A|39[23]A|103A|117A|138[A-H]|137B|14[01]B|045A|310[B-D]|311A|316B|A)',chr(0x3000)*7,s)

def reaction_notes(rows,english,small,large):
    # These are full script sections, including their alternate responses.
    targets=defaultdict(set)
    widest=0
    for k,s in english.items():
        i=int(k[:5])
        targets[i].add(rows[k]['section'])
        assert rows[k]['kind']=='dialogue' and 10012<=i<=10163
        for line in gift_lines(k,s):
            expanded=reaction_expanded(line)
            # Reserve 15 full-width glyphs for pixels and 30 ASCII characters
            # for the string limit. A trade gets a separate line per item.
            items=len(GIFT_ITEMS.findall(line))
            assert items<=1 and '%' not in expanded and len(expanded)+15*items<=46,(k,line)
            widest=max(widest,measured(expanded,small,large)[1])
    assert widest<=526
    assert {k for k,r in rows.items() if k[:5].isdigit() and
            r['section'] in targets.get(int(k[:5]),())}==set(english)
    assert (len(english),len(targets),sum(map(len,targets.values())))==(52193,75,316)
    edits=defaultdict(list)
    for i,sections in targets.items():
        d=slot(i)
        for j,(a,b) in enumerate(split(d)):
            if not reaction_annotation(i,j,sections):continue
            for m in re.finditer(rb'(?m)^/\*([^\r\n]+)(?=\r\n\d+,\r\n)',d[a:b]):
                edits[i].append((a+m.start(1),m[1],b''))
    assert sum(map(len,edits.values()))==21774
    assert sum(len(s) for v in edits.values() for p,s,t in v)==223746
    print('Verified reaction sections',len(english),'rows, maximum pixels',widest)
    return edits

def everyday_widths(bank,translations,widths,small,large):
    topics=chat_topics(bank)
    items=re.findall(r'(?m)^\s*i\d+\s+[^"\r\n]+"([^"]+)"',slot(10199).decode('cp932'))
    assert len(items)==489 and max(map(len,items))==15
    for k,s in translations.items():
        if k[:5] not in {'10008','10010','10011','10013','10015','10017','10021','10022','10042'}:continue
        s=s.replace('%075A',chr(0x3000)*15)
        s=re.sub(r'%(?:001[AB]|004A|007A|008C|009B|01[014678]A|030[AB]|047A|053A|073A|908[BC])',chr(0x3000)*7,s)
        samples=[re.sub(r'%(?:008[AB]|009[AC]|908A|903A)',topic,s) for topic in topics]
        assert not any('%' in text for text in samples),k
        widths[k]=[max(col) for col in zip(*(measured(text,small,large) for text in samples))]
        assert widths[k][1]<=526,(k,widths[k])

def class_widths(bank,translations,widths,small,large):
    from compiled import parse,sections
    _,a,b=next(section for section in sections(bank,10180) if section[0]==124)
    seq=parse(bank[a:b])
    def literal(j):return seq[j].value.decode('cp932')
    days=[]
    subjects={literal(479)}
    for j,name in enumerate('mon tue wed thu fri sat'.split()):
        n=4+j*6
        assert literal(n)=='table_'+name
        day=[literal(n+k) for k in range(1,6)]
        subjects.update(s for s in day if s.strip())
        for health in (False,True):
            days.append(literal(2277).join(literal(479) if health and s=='PE' else s for s in day[:4]))
    assert len(subjects)==16 and all(s.isascii() for s in subjects)
    assert literal(679)==translations['10180:0aa693']
    for k,s in translations.items():
        if k=='10180:0aa693':samples=[subject+s for subject in subjects]
        elif k.startswith('10035:'):
            if '%028A' in s:samples=[s.replace('%028A',day) for day in days]
            else:samples=[s.replace('%140D',str(n)).replace('%140E',subject).replace('%140B',subject)
                          for n in range(1,6) for subject in subjects]
        else:continue
        widths[k]=[max(col) for col in zip(*(measured(t,small,large) for t in samples))]
        assert widths[k][1]<=526,(k,widths[k])
    print('Class timetables',len(days),'subjects',len(subjects),'longest summary',widths['10035:0009fa'])
def sequence(d,changes):
    # UFF strings are indexed by ordinal. Move the type and object sections,
    # fixing the four absolute object addresses, leaving event data intact.
    a,n,b,m,c,size,end,_=struct.unpack_from('<8Q',d,16)
    assert d[:8]==b'UFF File' and a+n==b and b+m==c and end==len(d)==c+size
    entries=struct.unpack_from('<I',d,c)[0]
    assert entries==4
    strings=d[a+4:b].rstrip(b'\0').split(b'\0')
    assert len(strings)==struct.unpack_from('<I',d,a)[0]
    offsets={}
    p=a+4
    for j,s in enumerate(strings):
        offsets[p]=j
        p+=len(s)+1
    for p,jp,en in changes:
        assert strings[offsets[p]]==jp and b'\0' not in en
        strings[offsets[p]]=en
    out=bytearray(d[:a+4]+b'\0'.join(strings)+b'\0')
    out.extend(bytes((-len(out))%4))
    delta=len(out)-b
    out.extend(d[b:])
    for p in (24,32,48,64):
        struct.pack_into('<Q',out,p,struct.unpack_from('<Q',d,p)[0]+delta)
    for j in range(entries):
        p=c+12+j*20
        addr,length=struct.unpack_from('<II',d,p)
        assert c+84<=addr<=addr+length<=end
        struct.pack_into('<I',out,p+delta,addr+delta)
        assert out[addr+delta:addr+delta+length]==d[addr:addr+length]
    return bytes(out)
def preview_payload(x,buf):
    """Redistribute whole sectors inside existing archive extents."""
    layouts={
        1301:('GAME2D_2.PK',(13,10,8,9,10,10,9,13,12,4,5,4,2,13,11),
                           (13,10,8,9,10,10,9,13,12,4,5,4,2,14,10)),
        1315:('GMS2D.PK',(14,11,7,10,10,9,10),(13,11,7,10,11,9,10)),
        4281:('TESTMSG.DBX',(7,6,5,8,8,9,8,9,2),(7,6,5,8,8,8,8,8,4)),
        10137:('CS130TXT.BIN',(14,15,6),(14,14,7)),
    }
    if x.id not in layouts:return payload(x,buf)
    name,old,new=layouts[x.id]
    assert x.name==name and len(old)==len(new)==x.blocks
    assert sum(old)==sum(new)==x.stored//2048
    with original().open('rb') as f:raw=readat(f,DATA+x.offset,x.stored)
    decoded=unpack(raw,x) if x.id in (1301,1315) else None
    out=bytearray()
    for j,(before,after) in enumerate(zip(old,new,strict=True)):
        h,m=struct.unpack_from('<iI',raw,2048*sum(old[:j]))
        assert h==-2048*before and m==min(65536,x.length-65536*j)
        block=buf[65536*j:65536*(j+1)]
        assert len(block)==65536 or (j==x.blocks-1 and block)
        n=2048*after
        if decoded is not None and before==after and block==decoded[65536*j:65536*(j+1)]:
            start=2048*sum(old[:j])
            out.extend(raw[start:start+n])
            continue
        packed=compress(block)
        if len(packed)+16>n:packed=compress_best(block)
        if len(packed)+16>n:raise ValueError((name,j,len(packed)+16,n))
        header=struct.pack('<iIII',-n,len(block),len(block),len(packed))
        out.extend((header+packed).ljust(n,b'\0'))
    assert len(out)==x.stored and len(buf)<=65536*x.blocks
    return bytes(out)

def payload(x,buf):
    if x.name.endswith('.TUFF') and x.blocks:
        # Raw blocks have an eight-byte header and can decode to 65528
        # bytes. Maintain the exact source boundaries even after a raw run.
        assert len(buf)==x.length
        with original().open('rb') as f:raw=readat(f,DATA+x.offset,x.stored)
        decoded=unpack(raw,x)
        out=bytearray(raw)
        p=q=0
        for j in range(x.blocks):
            h,m=struct.unpack_from('<iI',raw,p)
            block=buf[q:q+m]
            assert len(block)==m and h and abs(h)%2048==0
            if block!=decoded[q:q+m]:
                if h>0:
                    assert m+8<=h
                    out[p+8:p+8+m]=block
                else:
                    packed=compress(block)
                    if len(packed)+16>-h:packed=compress_best(block)
                    if len(packed)+16>-h:raise ValueError((x.name,j,len(packed)+16,-h))
                    struct.pack_into('<I',out,p+12,len(packed))
                    out[p+16:p-h]=packed.ljust(-h-16,b'\0')
            p+=abs(h)
            q+=m
        assert p==x.stored and q==len(buf)
        return bytes(out)
    if not x.blocks:
        if len(buf)>x.stored:raise ValueError(x.name)
        return buf.ljust(x.stored,b'\0')
    out=bytearray()
    assert (len(buf)+65535)//65536==x.blocks
    if x.blocks>1:
        with original().open('rb') as f:before=readat(f,DATA+x.offset,x.stored)
        decoded=unpack(before,x)
    for j in range(x.blocks):
        block=buf[65536*j:65536*(j+1)]
        n=x.stored
        if x.blocks>1:
            p=len(out)
            h,m=struct.unpack_from('<iI',before,p)
            n=abs(h)
            assert n and p+n<=x.stored
            assert j==x.blocks-1 or m==65536
            if block==decoded[65536*j:65536*(j+1)]:
                out+=before[p:p+n]
                continue
        packed=compress(block)
        if len(packed)+16>n and x.id in (1298,1318):
            packed=compress_best(block,chain_limit=128)
        if len(packed)+16>n:
            packed=compress_best(block)
        if len(packed)+16>n and x.name=='CSPCAQA.BIN' and j==12 and x.blocks==13:
            # Only the final header moves. Both spans stay sector-aligned.
            assert x.stored==184320 and n==12288 and len(out)==x.stored-n
            assert struct.unpack_from('<iI',out,len(out)-14336)==(-14336,65536)
            prev=compress_best(buf[11*65536:12*65536])
            if len(prev)+16>12288:raise ValueError(('CSPCAQA block 11',len(prev)+16))
            header=struct.pack('<iIII',-12288,65536,65536,len(prev))
            out[-14336:]=(header+prev).ljust(12288,b'\0')
            n+=2048
        if n<len(packed)+16:raise ValueError((x.name,len(packed)+16,n))
        header=struct.pack('<iIII',-n,len(block),len(block),len(packed))
        out.extend((header+packed).ljust(n,b'\0'))
    assert len(out)==x.stored
    return bytes(out)
def relations(src,changes):
    assert hashlib.sha256(src).hexdigest()=='ada2a801c92d3e0c3124c67739e79f9854d48f60eb2cf347e5f135b7b9604cb3'
    base=struct.unpack_from('<I',src,8)[0]
    assert base==0x453300
    out=bytearray(src)
    start,end,title=0xc15e8,0xc1a00,0xc1a70
    refs=[*range(0xbaaf4,0xbabc8,8),*range(0xbabd0,0xbad14,4)]
    pool=bytearray()
    target={}
    oldpos=start
    for pos,jp,en in sorted(changes):
        assert src[pos:pos+len(jp)+1]==jp+b'\0' and en.isascii() and b'\0' not in en
        if pos==title:
            assert len(en)<16 and not any(src[pos+len(jp):pos+16])
            out[pos:pos+16]=en.ljust(16,b'\0')
            continue
        assert oldpos<=pos<end and not any(src[oldpos:pos])
        oldpos=pos+len(jp)+1
        target[base+pos]=base+start+len(pool)
        pool+=en+b'\0'
        pool+=bytes(-len(pool)%4)
    assert len(target)==72 and len(changes)==73 and not any(src[oldpos:end])
    assert len(pool)<=end-start
    out[start:end]=pool.ljust(end-start,b'\0')
    ptrs={i:n[0] for i,n in enumerate(struct.iter_unpack('<I',src)) if base+start<=n[0]<base+end}
    assert set(ptrs.values())==set(target) and {i*4 for i in ptrs}==set(refs)
    for i,n in ptrs.items():struct.pack_into('<I',out,i*4,target[n])
    print('Relationships',len(refs),'references',len(pool),'of',end-start,'bytes')
    return bytes(out)
def check_journals(rows,translations,metrics):
    # The demo2 text window wraps after 46 printable characters, even
    # when the complete line fits horizontally in the proportional font.
    ids=set(re.findall(rb'(?m)^\s*demo2\("gt/gt_endding","(\d+)"',slot(10330)))
    assert len(ids)==32
    text=slot(10449)
    sections={m[1]:(m.end(),text.index(b'/*',m.end()))
              for m in re.finditer(rb'(?m)^(\d+):\r\n',text) if m[1] in ids}
    assert sections.keys()==ids
    sizes=[]
    for start,end in sections.values():
        keys=[k for k,r in rows.items() if k.startswith('10449:') and start<=r['offset']<end]
        assert keys
        for k in keys:
            s=translations[k].strip('<>▽')
            w=measured(s,*metrics)[1]
            assert '%' not in s and len(s)<=46 and w<=526,(k,s,w)
            sizes.append((len(s),w))
    print('Verified journals',len(sections),'sections',len(sizes),'lines, max characters and pixels',*map(max,zip(*sizes)))

def wrap_status(s,large):
    # DBX gives the help text a 278px inner panel. Balance each original
    # paragraph independently and keep breaks as literal AQA escape pairs.
    result=[]
    for paragraph in s.split(r'\n'):
        words=paragraph.split()
        best={len(words):(0,0,[])}
        for a in reversed(range(len(words))):
            options=[]
            for b in range(a+1,len(words)+1):
                line=' '.join(words[a:b])
                width=sum(large[ord(c)-32] for c in line)
                if width>266 or len(line)>26:break
                n,cost,rest=best[b]
                options.append((n+1,cost+(266-width)**2,[line,*rest]))
            assert options,(s,a)
            best[a]=min(options)
        result+=best[0][2]
    assert len(result)<=8 and ' '.join(result)==s.replace(r'\n',' ')
    return r'\n'.join(result)

def prepare(debug, *, preview_queue=True):
    with original().open('rb') as f:
        files=archive(f)
        elf=bytearray(readat(f,EXE,MAIN['SCPS_151.04'][1]))
        assert elf==(SRC/'SCPS_151.04').read_bytes()
        assert hashlib.sha256(elf).hexdigest()==ELF_SHA
    rows={r['id']:r for r in load(SRC/'rows.json')}
    translations={}
    paths=sorted(TR.glob('*.en.json'))
    if preview_queue:
        queued=sorted((TR/'scripts').glob('*.en.json'))
        if not queued: raise ValueError('No script exports to preview')
        paths.extend(queued)
    for p in paths:
        t=disc_export(p)
        duplicates=translations.keys()&t.keys()
        if duplicates: raise ValueError(f'{p}: duplicate translation {min(duplicates)}')
        translations.update(t)
    graphics=ui_font.assets(preview_queue,details=VERSION!='0.1.45',
                            loadout=VERSION not in ('0.1.45','0.1.46'),
                            schedule=VERSION not in ('0.1.45','0.1.46','0.1.47'),
                            hud=tuple(map(int,VERSION.split('.')))>=(0,1,49),
                            info=tuple(map(int,VERSION.split('.')))>=(0,1,51))
    sheets={i:a.encode() for i,a in graphics.items()}
    if preview_queue and tuple(map(int,VERSION.split('.')))>=(0,1,50):
        from hangar_pack import generate as hangar_graphics
        from packed_ui import sync
        sync(sheets)
        sheets[10964],_=hangar_graphics()
        if tuple(map(int,VERSION.split('.')))>=(0,1,51):
            from alternate_hud import generate as alternate_graphics
            sheets[1534],_=alternate_graphics()
    neutral=tuple(map(int,VERSION.split('.')))>=(0,1,84)
    sheets[9128],small=font(9128,neutral_quotes=neutral)
    sheets[9129],large=font(9129,neutral_quotes=neutral)
    reactions=load(TR/'reactions.en.json')|load(TR/'responses.en.json')|load(TR/'outings.en.json')|load(TR/'excursions.en.json')|load(TR/'dates.en.json')
    reactions.update(load(TR/'relationships.en.json'))
    reactions.update(load(TR/'confessions.en.json'))
    reactions.update(load(TR/'requests.en.json'))
    reactions.update(load(TR/'partners.en.json'))
    reactions.update(load(TR/'gifts.en.json'))
    reactions.update(load(TR/'reconciliation.en.json'))
    reactions.update(load(TR/'challenges.en.json'))
    reactions.update(load(TR/'check-ins.en.json'))
    reactions.update(load(TR/'rumors.en.json'))
    notes_by_member=reaction_notes(rows,reactions,small,large)
    code(elf,small,large,debug)
    import kerning
    kerning.install(elf)
    display=display_names.load_ids()
    item_names,profile_names=display_names.labels(rows,translations,(small,large))
    plans=defaultdict(list)
    overlay=[]
    free_changes=[]
    battle_changes=[]
    aliases={}
    shop_edits={}
    trait_edits={}
    measurements={}
    deferred=[]
    check_journals({k:r for k,r in rows.items() if k.startswith('10449:')},translations,(small,large))
    import requisition_menu
    use_menu='ee:2a3660' in translations
    prepared=set()
    checked_fields={}
    if preview_queue:
        import script_pass as scripts
        scripts.check_substitutions(rows,translations)
        shipped={k for p in TR.glob('*.en.json') for k in load(p)}
        preview_waits=set(scripts.staged_waits())|scripts.PLAIN_WAITS|scripts.WAITS
        assert preview_waits<=translations.keys()-shipped
        extra_members={int(k[:5]) for k in translations.keys()-shipped
                       if '10012'<=k[:5]<='10163' and rows[k]['kind']=='dialogue'}
        for member in extra_members & (set(notes_by_member)|{10040,10041,10043,10068,10072,10078}):
            data=slot(member)
            # Preserve section boundaries, comment markers and numeric IDs.
            edits=[(a+m.start(1),m[1],b'') for a,b in split(data)
                   for m in re.finditer(rb'(?m)^/\*([^\r\n]+)(?=\r\n\d+,\r\n)',data[a:b])]
            assert set(notes_by_member.get(member,()))<=set(edits)
            notes_by_member[member]=edits
        look=load(TR/'scripts/look-and-labels.en.json')
        menus=load(TR/'scripts/scene-menus.en.json')
        scripts.look_fields(rows,look,(small,large))
        scripts.scene_menus(rows,{'scene-menus.en.json':menus},shipped,(small,large))
        checked_fields=look|menus
        def group(name):
            values=load(TR/'scripts'/(name+'.en.json'))
            assert all(translations[k]==v for k,v in values.items())
            prepared.update(values)
            return values
        scripts.addresses(rows,group('addresses'),output=sheets)
        scripts.paired_battle_labels(rows,group('battle-labels'),(small,large),output=sheets)
        scripts.battle_strings(rows,group('battle-roster'),(small,large),scripts.ROSTER_COUNTS,output=sheets)
    for key,en in translations.items():
        r=rows[key]
        jp=r['jp']
        if key in prepared:
            measurements[key]=measured(en,small,large)
            continue
        assert controls(en)==source_controls(key,jp),(key,en)
        if r['kind']=='caption':en=wrap_caption(en,large)
        if key.startswith(('09273:','09310:')):
            en=wrap_status(en,large)
        assert en and all(ord(c)<127 or c in '▽▼△▲○□×∈∋♪★→↑↓※●■⊂⊃①②⊆⊇◆' for c in en)
        if key.startswith(('10159:','10160:','10161:','10180:')) or re.search('[●■⊂⊃①②⊆⊇◆]',en):
            buttons=r'[●■⊂⊃①②▲→⊆⊇◆∈∋▽]'
            assert re.findall(buttons,en)==re.findall(buttons,jp),key
        for glyph in '★→↑↓※':
            if glyph in en:assert jp.count(glyph)==en.count(glyph),key
        # Cast names double as character keys at EE 0x186264/0x18644c.
        if (key.startswith('11247:') and not '\\n' in jp and r['offset']>=0x41c and jp not in ('自動でキャラクターを決定します。',)) or key in ('ee:287d48','ee:287d60','ee:287d78','ee:287d90','ee:287fd8'):
            deferred.append(key)
            continue
        p=r['offset']
        # An ASCII percent starts an engine command in animated text. Use the
        # original CP932 percent glyph for percentages in those scripts.
        if (r['kind']=='dialogue' or key.startswith(('btl:','10178:','10180:'))) and '％' in jp:
            en=re.sub(r'(?<=\d)%(?!\d{3}[A-Za-z])','％',en)
            spelled_out={'09714:00017e':"It's tough. A one-in-five chance at best.",
                         '10208:0132e5':'Set completion to what percentage?'}
            if preview_queue and key in spelled_out:
                assert en==spelled_out[key] and jp.count('％')==1,key
            else:
                assert en.count('％')==jp.count('％'),key
        if key=='09274:0040eb':
            assert en=='deg'
            en='°'
        measurements[key]=measured(en,small,large)
        if key in reactions:
            lines=gift_lines(key,en)
            measurements[key]=measured('\n'.join(map(reaction_expanded,lines)),small,large)
            en='\r\n\t'.join(lines)
        if key in display:continue
        if key.startswith('10186:'):
            assert measurements[key][0]<=218 and len(en)<=30,(key,en)
        if key.startswith('10199:'):
            assert measurements[key][1]<=526,(key,en)
            assert max(map(len,en.split('\\n')))<=46 and en.count('★')==jp.count('★'),key
        if key.startswith(('10160:','10161:')):
            assert measurements[key][1]<=526,(key,measurements[key])
        if key.startswith('10159:'):
            assert '10180:092e81' in translations
            expanded=re.sub(r'%018[B-I]',chr(0x3000)*4,en.replace('%018A',chr(0x3000)*7))
            assert '%' not in expanded,key
            measurements[key]=measured(expanded,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if ('10210'<=key[:5]<='10214' or key[:5] in {'10268','10269'} or '10308'<=key[:5]<='10325' or
                ('10354'<=key[:5]<='10907' and r['file'].endswith('.TXT'))):
            # Reserve the full item width even for Iwasaki's disabled variant.
            expanded=en.replace('%001A',chr(0x3000)*15) if key.startswith('10505:') else en
            if key.startswith('10449:'):
                expanded=en.replace('%001A',chr(0x3000)*7)
                assert '%' not in expanded
            measurements[key]=measured(expanded,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5] in {'10029','10030'}:
            expanded=re.sub(r'%(?:085|022|117|020)?A',chr(0x3000)*7,en)
            expanded=expanded.replace('%023Z','Entertainment District')
            assert '%' not in expanded,key
            measurements[key]=measured(expanded,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5] in {'10039','10088','10139','10141'}:
            # 002_002 names a restaurant. Unused 003_007/008 have meal and actor fields.
            expanded=re.sub(r'%032[AB]',chr(0x3000)*(12 if key=='10039:00294d' else 8),en)
            expanded=re.sub(r'%(?:108|132|134|180|085|022)?A',chr(0x3000)*7,expanded)
            expanded=expanded.replace('%134B','Japanese')
            assert '%' not in expanded,key
            measurements[key]=measured(expanded,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5].isdigit() and int(key[:5]) in late_text.MEMBERS:
            en=late_text.render(key,jp,en)
            measurements[key]=measured(late_text.preview(en),small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5].isdigit() and int(key[:5]) in myth.DEMOS:
            measurements[key]=measured(myth.expanded(en),small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
            en=myth.render(jp,en)
        if '09880'<=key[:5]<='10007' and '%001T' in en:
            measurements[key]=measured(en.replace('%001T','8888'),small,large)
        if key.startswith('09931:'):
            measurements[key]=measured(en.replace('%001B',chr(0x3000)*12),small,large)
        if key[:5] in {'09921','09925','09929','09937'}:
            # The challenge variant swaps the quest and the contact to C/D.
            s=re.sub(r'%001[CD]',chr(0x3000)*7,en)
            measurements[key]=measured(s,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5] in {'09940','09942','09944','09946','09954','09957','09959',
                       '09961','09963','09965','09967','09969','09980','09982'}:
            s=en.replace('%001C',chr(0x3000)*6).replace('%001D',chr(0x3000)*9)
            measurements[key]=measured(s.replace('%001T','8888'),small,large)
        if '09880'<=key[:5]<='10007':
            assert measurements[key][1]<=526,(key,measurements[key])
        if '10923'<=key[:5]<='10943':
            measurements[key]=hint_width(en,small,large)
            assert measurements[key][1]<=526,(key,measurements[key])
        if key.startswith('10944:'):
            assert measurements[key][1]<=144
        if key[:5] in {'10909','10911','10913','10915','10917','10919','10921','10946'}:
            assert measurements[key][1]<=526,(key,measurements[key])
        if ('10125'<=key[:5]<='10136' or '10149'<=key[:5]<='10156' or
                key[:5] in {'10158','10164','10165','10168','10169','10173'}):
            assert measurements[key][1]<=526,(key,measurements[key])
        if key[:5] in {'10025','10026','10027','10028','10036','10037','10045',
                       '10053','10054','10055','10056','10057','10058','10059','10060'}:
            assert measurements[key][1]<=526,(key,measurements[key])
        if preview_queue and key in preview_waits:
            en=scripts.add_wait(en)
            measurements[key]=measured(en,small,large)
        old,new=jp.encode('cp932'),en.encode('cp932')
        assert chr(DBX_SPACE) not in en,key
        if key.startswith('10944:'):
            new=myth.engine_title(en).encode('ascii')
        if r['file']=='BG.DBX' or r['file'].endswith('_SIGN.DBX') or key=='09274:0015a4':
            assert r['kind'] in ('field.label','field.text') and new.isascii()
            new=new.replace(b' ',bytes([DBX_SPACE]))
            assert new.split()==[new]
        if key in result_labels.KEYS+result_labels.EXTRA+result_labels.EVENT:
            assert elf[p:p+len(old)+1]==old+b'\0'
            aliases[key]=en
            measurements[key]=measured(en.ljust(12),small,large)
            assert measurements[key][1]<=144
        elif key.startswith('btl:'):
            assert measurements[key][1]<=320,(key,measurements[key])
            battle_changes.append((p,old,new))
        elif key.startswith('free:'):
            if 0xc15e8<=p<=0xc1a70:
                assert measurements[key][0]<=154
                overlay.append((p,old,new))
            else:
                assert measurements[key][1]<=526
                free_changes.append((p,old,new))
        elif key.startswith('ee:'):
            assert elf[p:p+len(old)+1]==old+b'\0'
            if use_menu and requisition_menu.pooled(p):continue
            if key in ('ee:28aa58','ee:2844a8'):continue
            if p==0x273190:
                import save_names
                save_names.install(elf,en)
                continue
            if p in unit_screen.OFFSETS:continue
            if p in result_screen.OFFSETS:
                if p in result_screen.FIELDS:
                    rendered=result_screen.panel(elf,p,en).decode('cp932')
                    measurements[key]=measured(rendered,small,large)
                continue
            if traits.BASE+traits.START<=p<traits.BASE+traits.END:
                trait_edits[p]=new
                continue
            if shops.pooled(p):
                assert measurements[key][1] <= (526 if 0x2846c0<=p<0x284890 else 234)
                shop_edits[p]=(old,new)
                continue
            n=max(len(old),len(new))+1
            assert not any(elf[p+len(old):p+n]),(key,en)
            elf[p:p+n]=new.ljust(n,b'\0')
        else:
            i=int(key.split(':')[0])
            if i in command_labels.TABLES:
                assert r['kind']=='binary' and measurements[key][1]<=234,(key,measurements[key])
            elif i in BANKS:assert r['kind']=='binary'
            elif key in checked_fields:
                assert new.replace(bytes([DBX_SPACE]),b' ')==checked_fields[key].encode('ascii'),key
            else:assert r['kind'] in ('quoted','dialogue','field.text','caption') or (i==283 and r['kind']=='field.label'),(key,r['kind'])
            plans[i].append((p,old,new))
    for i,changes in plans.items():
        assert i not in sheets,('overlapping archive edits',i)
        x=files[i]
        src=slot(i)
        if i in command_labels.TABLES:
            sheets[i]=command_labels.rebuild(i,src,changes)
            continue
        if i in BANKS:
            import charm_labels
            charms=charm_labels.labels(rows,translations) if i==10180 and '10065:00007e' in translations else None
            sheets[i]=rebuild_bank(src,i,changes,charms)
            verify_bank(src,sheets[i],i,changes,charms)
            continue
        nested=x.name.endswith('.BIN')
        if i in (10159,10161):
            # Remove annotations in the built copy, keeping every separator,
            # line ending, comment marker and numeric speaker/section ID.
            notes=[(m.start(1),m[1],b'') for m in re.finditer(rb'(?m)^/\*([^\r\n]+)',src)
                   if m[1].strip(b'*+-')]
            assert (len(notes),sum(len(t) for _,t,_ in notes))=={10159:(152,1686),10161:(137,1594)}[i]
            changes=changes+notes
        if i==9974:
            # Keep every line, comment marker, voice ID and section boundary.
            notes=[(m.start(1),m[1],b'') for m in re.finditer(rb'(?m)^/\*([^\r\n]+)',src)]
            assert len(notes)==39 and sum(len(t) for _,t,_ in notes)==1162
            changes=changes+notes
        if preview_queue and i in (10220,10234,10240,10262,10462,10724,10831,9418):
            # Only strip comment bodies. Keep line count, markers and all IDs.
            # The single-section scene also needs its decorative rules removed.
            notes=[(m.start(1),m[1],b'') for m in re.finditer(rb'(?m)^/\*([^\r\n]+)',src)
                   if i==9418 or (m.start() and m[1].strip(b'*-+ '))]
            assert len(notes)=={10462:14,10724:30,10831:12,9418:50}.get(i,38)
            changes+=notes
        if i==10449:
            # Retain the file identifier and all dividers. Only remove prose
            # in comments, keeping both the comment prefix and its newline.
            notes=[(m.start(1),m[1],b'') for m in re.finditer(rb'(?m)^/\*([^\r\n]+)',src)
                   if m.start() and m[1].strip(b'-')]
            assert len(notes)==183 and sum(len(t) for _,t,_ in notes)==4745
            changes=changes+notes
        if i in (10027,10029,10039,10088):changes=changes+actor_comments(src,i)
        if i in notes_by_member:changes=changes+notes_by_member[i]
        if x.name.endswith('.AQA'):
            for pos,old,new in changes:
                assert src[pos-1]==src[pos+len(old)]==34 and b'"' not in new
        if i in (9273,9310):
            # Only commented-out examples, never the active trait entries.
            notes=[(m.start(1),m[1],b'') for m in re.finditer(rb'(?m)^#([ \t]*[ams]\d\d[ \t]+[^\r\n]+)',src)]
            assert (len(changes),len(notes),sum(len(t) for _,t,_ in notes))=={9273:(66,8,532),9310:(141,20,1219)}[i]
            changes+=notes
        if nested:
            sections=split(src)
            if not sections:raise ValueError(('Unknown offset table',x.name))
            for pos,old,new in sorted(changes):
                assert any(a<=pos and pos+len(old)<=b for a,b in sections)
                if not x.name.endswith('TXT.BIN'):
                    assert src[pos-1]==src[pos+len(old)]==34 and b'"' not in new
        changes=scene_speakers(i,src,changes)
        changes=skill_displays(i,src,changes)
        if i==10208:
            import debug_choices
            sheets[i]=debug_choices.rewrite(src,changes)
            debug_choices.verify(sheets[i],changes)
        else:
            sheets[i]=sequence(src,changes) if x.name.endswith('.SUFF') else rebuild(src,changes,nested)
        if i==11020 and tuple(map(int,VERSION.split('.')))>=(0,1,83):
            # This standalone English credit has no Japanese extraction ID.
            label=b'\r\nAlphonte Music ,Inc.\r\n'
            assert sheets[i].count(label)==1
            sheets[i]=sheets[i].replace(label,b'\r\nAlphonte Music, Inc.\r\n')
        if i in notes_by_member:assert len(sheets[i])<=len(src),(i,len(sheets[i])-len(src))
        if i in (9273,9310):assert len(sheets[i])<=len(src)
        if i in myth.ENDINGS:
            sheets[i]=myth.link_endings(i,sheets[i])
        if i in holidays.EVENTS:
            sheets[i]=holidays.adapt(i,src,sheets[i])
        if i==11024 and preview_queue and tuple(map(int,VERSION.split('.')))>=(0,1,51):
            sheets[i]=late_text.folder_caption(sheets[i],small,large,VERSION)
        if nested:
            rebuilt=split(sheets[i])
            assert len(rebuilt)==len(sections)
            for (a,b),(u,v) in zip(sections,rebuilt):
                assert sheets[i][v-1]==src[b-1]
    if 10035 in plans:class_widths(sheets[10180],translations,measurements,small,large)
    if 10008 in plans:everyday_widths(sheets[10180],translations,measurements,small,large)
    if aliases:result_labels.install(elf,aliases)
    if any(unit_screen.key(p) in translations for p in unit_screen.OFFSETS):
        before=bytes(elf)
        unit_screen.install(elf,translations)
        assert unit_screen.verify(before,elf,translations)==before
    if any(result_screen.key(p) in translations for p in result_screen.OFFSETS):
        before=bytes(elf)
        result_screen.install(elf,translations)
        assert result_screen.verify(before,elf,translations)==before
    if shop_edits:
        shops.install(elf,shop_edits)
        shops.verify((SRC/'SCPS_151.04').read_bytes(),elf,translations)
        for action in range(0x28c750,0x28c770,8):
            for choice in (0x28ca80,0x28ca88):
                text=translations[f'ee:{action:06x}']+translations[f'ee:{choice:06x}']
                assert measured(text,small,large)[1]<=122,text
    if 'ee:28aa58' in translations:
        import activity_prompts
        activity_prompts.install(elf,translations)
        activity_prompts.verify((SRC/'SCPS_151.04').read_bytes(),elf,translations)
    if use_menu:
        base_ee=(SRC/'SCPS_151.04').read_bytes()
        before=bytes(elf)
        requisition_menu.install(base_ee,elf,translations)
        assert requisition_menu.verify(base_ee,elf,translations)==before
    traits.relocate(elf,trait_edits)
    traits.verify((SRC/'SCPS_151.04').read_bytes(),elf,slot(10186),sheets[10186],slot(10199),sheets[10199])
    patches={EXE:bytes(elf)}
    import movie_title
    patches.update(movie_title.patches())
    if battle_changes:
        a,n=MAIN['OVL_BTL.BIN']
        with original().open('rb') as f:buf=readat(f,a,n)
        patches[a]=battle_ui.rebuild(buf,battle_changes)
    if overlay or free_changes:
        a,n=MAIN['OVL_FREE.BIN']
        with original().open('rb') as f:buf=readat(f,a,n)
        if overlay:buf=relations(buf,overlay)
        if free_changes:buf=free_ui.rebuild_ui(buf,free_changes)
        if preview_queue:
            profile_names=display_names.title_names(rows,translations,profile_names)
            import cast_aliases
            extra=cast_aliases.aliases(rows,translations,profile_names,deferred)
            profile_names,extra=cast_aliases.primary(profile_names,extra)
        buf=display_names.install(elf,buf,item_names,profile_names,title=preview_queue)
        if 'ee:285bd0' in translations:
            import scene_parameters
            scene_parameters.install(elf)
            scene_parameters.verify(elf,title=preview_queue)
        display_names.verify(elf,buf,sheets[10199],item_names,profile_names,title=preview_queue)
        if preview_queue:
            cast_aliases.install(elf,extra)
            profile_names.update(extra)
            if VERSION!='0.1.45':
                import relation_names
                buf=bytearray(buf)
                relation_names.install(elf,buf,rows)
                if tuple(map(int,VERSION.split('.'))) >= (0,1,49):
                    import guide_names
                    guide_names.install(elf,buf,(SRC/'OVL_FREE.BIN').read_bytes())
                buf=bytes(buf)
            if tuple(map(int,VERSION.split('.'))) >= (0,1,57):
                import item_insert
                item_insert.apply(elf)
                if tuple(map(int,VERSION.split("."))) >= (0,8,1):
                    import menu_labels
                    menu_labels.install(elf,rows)
        patches[EXE]=bytes(elf)
        patches[a]=buf
    if preview_queue:
        cast_report=display_names.check_title_keys(slot(11247),sheets[11247],
            (SRC/'SCPS_151.04').read_bytes(),elf,rows,translations,profile_names,deferred)
    import cafeteria_signs, hotateya, burger_store
    signs=cafeteria_signs.members()
    diner=hotateya.members()
    assert not signs.keys() & diner.keys()
    signs.update(diner)
    storefront=burger_store.members(rails=tuple(map(int,VERSION.split('.')))>=(0,1,81))
    assert not signs.keys() & storefront.keys()
    signs.update(storefront)
    import burger_pennants
    pennants=burger_pennants.members()
    assert not signs.keys() & pennants.keys()
    signs.update(pennants)
    import diner_interior
    interior=diner_interior.members()
    assert not signs.keys() & interior.keys()
    signs.update(interior)
    import hall_cabinet
    hall=hall_cabinet.members()
    assert not signs.keys() & hall.keys()
    signs.update(hall)
    import class_timetable
    headings=class_timetable.members()
    assert not signs.keys() & headings.keys()
    signs.update(headings)
    import opening_card
    assert 11073 not in signs
    signs[11073]=opening_card.render()
    if tuple(map(int,VERSION.split('.'))) >= (0,1,80):
        import story_cards
        cards=story_cards.generate()
        assert not signs.keys() & cards.keys()
        signs.update(cards)
    assert not signs.keys() & sheets.keys()
    sheets.update(signs)
    info={}
    failures=[]
    for i,d in sheets.items():
        x=files[i]
        try:
            raw=preview_payload(x,d) if preview_queue else payload(x,d)
        except ValueError as exc:
            if not preview_queue:raise
            failures.append((i,str(exc)))
            continue
        patches[DATA+x.offset]=raw
        patches[TABLE+x.toc+12]=struct.pack('<I',len(d))
        x.length=len(d)
        assert unpack(raw,x)==d
        info[i]=dict(file=x.name,length=len(d),stored=x.stored,sha256=hashlib.sha256(d).hexdigest())
        print(i,x.name,'first block',struct.unpack_from('<I',raw,12)[0]+16 if x.blocks else len(d),'of',x.stored,'decoded',len(d))
    if failures:
        dump(SRC/'queue-packing-errors.json',failures)
        raise ValueError(f'{len(failures)} packing errors, see work/source/queue-packing-errors.json')
    if preview_queue:
        assert set(measurements).isdisjoint(deferred)
        assert set(measurements)|set(deferred)==translations.keys()
        for k in preview_waits:
            text=scripts.add_wait(translations[k]).encode('cp932')
            assert text in sheets[int(k[:5])],k
        dump(SRC/'queue-packing-errors.json',[])
        dump(SRC/'queue-preview.json',dict(files=info,waits=sorted(preview_waits),
             deferred=sorted(deferred),cast=cast_report,rows=len(measurements),debug=debug))
    for k in list(translations)[:3]+list(translations)[-3:]:print(k,ascii(translations[k]),measurements[k])
    print('total',len(translations),'widest script rows',sorted(((w,k) for k,w in measurements.items() if k.startswith('10949')),reverse=True)[:5])
    print('applied',len(measurements),'deferred keys',len(deferred))
    return patches,dict(version=VERSION,debug=debug,files=info,rows=len(measurements),deferred=deferred,
                        display_only=list(display),widths=measurements,metrics=[small,large])
def verify(path,patches,meta):
    with path.open('rb') as f:
        for a,d in patches.items():assert readat(f,a,len(d))==d
        entries=archive(f)
        for i,info in meta['files'].items():
            x=entries[i]
            assert hashlib.sha256(unpack(readat(f,DATA+x.offset,x.stored),x)).hexdigest()==info['sha256']
    print('verified executable patches and all modified archive members')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--debug',action='store_true')
    p.add_argument('--write',action='store_true')
    p.add_argument('--verify',action='store_true')
    p.add_argument('--staged',action='store_true',help='use a fresh byte copy at work/source/staging.iso')
    p.add_argument('--preview-queue',action='store_true',help='dry-run with staged script exports')
    args=p.parse_args()
    if args.preview_queue and (args.write or args.verify or args.staged):
        p.error('--preview-queue is dry-run only')
    patches,meta=prepare(args.debug)
    if args.verify:return verify(OUT,patches,meta)
    if not args.write:return
    tmp=SRC/'staging.iso'
    if not args.staged:
        if tmp.exists():raise FileExistsError(tmp)
        shutil.copyfile(original(),tmp)
    assert tmp.stat().st_size==original().stat().st_size and not tmp.samefile(original())
    with tmp.open('r+b') as f:
        for a,d in patches.items():
            f.seek(a)
            f.write(d)
    verify(tmp,patches,meta)
    tmp.replace(OUT)
    dump(WORK/'ui'/f'build-{VERSION}.json',meta)
    print(OUT)
ELF_SHA='ff35c5754a6cc5f7735548561bf56d3fcf95717e4a7e6d0e81f521dc9218fb84'
if __name__=='__main__':main()
