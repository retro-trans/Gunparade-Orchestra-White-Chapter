"""Check the English script queue independently of the last playable ISO."""
from collections import Counter
import argparse
import re

from build import (WORK, TR, SRC, load, dump, slot, split, reaction_expanded,
                   measured, rebuild, rebuild_bank, verify_bank)
from compiled import sections, parse
from strip_jp import check
import late_text

QUEUE = TR / 'scripts'
# The final line in two variants is separate narration. 000d9c precedes
# a three-row block ending in a tab-only line in the original.
WAITS = {'10072:'+p for p in ('003bf0','003cb8','004d08','004dd0','000d9c')}
WAITS.update(('10043:002c7c','10043:002d44'))
NAMES = re.compile(r'%(?:40[123][AB]|031A|065[AB]|369[ABC]|38[234][ABC]|90[35]B|004A|07[12][AB]|025A|430[AB])')
TOPIC = re.compile(r'%90[35]A')


def program(data, n):
    a,b = next((a,b) for j,a,b in sections(data,10180) if j == n)
    return parse(data[a:b])


def rival_menu(rows, english, metrics):
    data = slot(10180)
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii'))
             for k,s in english.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    orig = program(data,129)
    ts = program(after,129)
    t = [x.value.decode('cp932') for x in ts]
    changed = {i for i,x in enumerate(ts) if x.value!=orig[i].value}
    assert changed == {108,124,126,128,130,132,300,311,315,326,331,342,346,357,367,369,377}
    assert len(edits)==12 and t[122]==t[365]=='select2' and t[124]==t[367]
    assert t[128:133:2]==[english[k] for k in sorted(english) if '10180:0b71cc'<=k<='10180:0b7200']
    for i in range(9,98,8):
        code = t[i]
        assert t[i-2]=='set_txtchg' and t[i+5]=='name'
        assert t[i+4]==dict(A='act',B='pas',C='pas2')[code[-1]]
    assert {t[i] for i in range(9,98,8)}=={'%'+str(n)+c for n in (369,382,383,384) for c in 'ABC'}
    # Both 003 branches and the last 004 reply use the remaining partner.
    for pos in (838,938,1129):
        assert t[pos-2]=='talk' and t[pos+2]=='pas2'
    assert t[769:772:2]==t[1114:1117:2]==['leave','pas']
    assert t[603]=='%382C' and t[607]=='pas' and t[611]=='002_003'
    choices=[]
    for j,field in ((300,'first_name'),(331,'family_name')):
        assert t[j+10]==t[j+25]==field and t[j+9]==t[j+24]=='pas'
        for name in ('Higashihara',chr(0x3000)*7):
            choices.extend([t[j]+name+t[j+11],t[j+15]+name+t[j+26]])
    assert choices[:2]==['I still love Higashihara...', "It's over with Higashihara."]
    assert choices[:4]==choices[4:]
    widest=max(measured(s,*metrics)[1] for s in choices+list(english.values()))
    assert widest<=326
    print('Rival menu',choices[:2],widest,'px',len(after)-len(data),'extra bytes')


PLAIN_WAITS={'10219:000a99','10251:0010c0','10411:000109','10717:0001c9',
             '10822:000739','10823:000106','10853:00190b'}

def add_wait(s):
    assert '▽' not in s
    return s[:-1]+'▽>' if s.endswith('>') else s+'▽'

def screen_text(key, s):
    if key in WAITS:
        assert '▽' not in s and not s.startswith('<')
        return add_wait(s)
    return s


def argument_topics(rows, english):
    data=slot(10180)
    edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii'))
           for k,s in english.items()]
    assert len(edits)==40
    after=rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    names=None
    indices=(5,6,16,17,27,28,29,39,50,51,52,53,54,55,56,57,58,67,68,69)
    for n,site,token in ((56,302,b'%905A'),(58,299,b'%903A')):
        ts=program(after,n)
        src=program(data,n)
        assert ts[site-2].value==b'set_txtchg' and ts[site].value==token
        assert ts[site+3].value==b'wadai'
        other=b'%905A' if n==58 else b'%903A'
        assert all(x.value!=other for x in ts)
        for j,t in enumerate(ts):
            if t.source in indices:
                assert j<250 and t.value.isascii() and t.value!=src[j].value
            else:assert t.value==src[j].value
        topics=[ts[k].value.decode('ascii') for k in indices]
        assert len(set(topics))==20
        if names is not None:assert names==topics
        names=topics
    return names


def dialogue(rows, queued, shipped, metrics, topics):
    members={10068:1681,10072:503,10040:335,10041:743,10043:494,10078:84}
    ids={k for k,r in rows.items() if k[:5].isdigit() and int(k[:5]) in members and r['kind']=='dialogue'}
    assert set(queued)==ids-shipped.keys() and WAITS<=queued.keys()
    assert Counter(int(k[:5]) for k in queued)==members
    for code,sites in [('383',('0099af','0099f1','00b05e','00b0ab')),('384',('00e838','00e879'))]:
        for p in sites:
            assert queued['10068:'+p].startswith('<%'+code+'C ')
    topic_rows=0
    for i in members:
        data=slot(i)
        edits=[]
        widths=[]
        for k in sorted(ids):
            if int(k[:5])!=i:continue
            r=rows[k]
            s=screen_text(k,queued.get(k) or shipped[k])
            variants=[s]
            if TOPIC.search(s):
                assert TOPIC.findall(s)==[{10040:'%903A',10041:'%905A'}[i]]
                variants=[TOPIC.sub(topic,s) for topic in topics]
                topic_rows+=1
            for v in variants:
                expanded=NAMES.sub(chr(0x3000)*7,reaction_expanded(v))
                assert '%' not in expanded and len(expanded)<=46,(k,v)
                widths.append((measured(expanded,*metrics)[1],k))
            src=r['jp'].encode('cp932')
            p=r['offset']
            assert data[p:p+len(src)]==src,k
            edits.append((p,src,s.encode('cp932')))
        assert max(widths)[0]<=526,max(widths)
        buf=rebuild(data,edits,True)
        for a,b in split(buf):
            n=0
            for line in buf[a:b].decode('cp932').split('\r\n'):
                if line=='S369A:':break
                n=n+1 if line.startswith('\t') else 0
                assert n<=3,(i,line)
                if '▽' in line:n=0
        print('Member',i,len(edits),'dialogue rows including shipped text, widest',max(widths))
    print(topic_rows,'topic lines,',topic_rows*len(topics),'expansions')
    assert topic_rows==115


def addresses(rows, english, *, output=None):
    glossary=load(WORK/'glossary/address.json')
    forms=glossary['forms']
    assert len(forms)==473 and len(english)==4967
    names=load(WORK/'glossary/terms.json')['characterDialogue']
    for form,spoken in [('俊君','俊くん'),('あっちゃん','あっちゃん'),('たかちゃん','たかちゃん'),('トラ','トラ')]:
        assert forms[form]==names[spoken]
    source=slot(10187)
    assert len(source)==74*71*20
    scratch=bytearray(source)
    empty=0
    kept=set()
    seen=set()
    for p in range(0,len(source),20):
        key=f'10187:{p:06x}'
        raw=source[p:p+20]
        jp=raw.split(b'\0')[0].decode('cp932')
        assert raw==jp.encode('cp932').ljust(20,b'\0')
        if not jp:
            assert key not in rows
            empty+=1
            continue
        assert rows[key]['jp']==jp
        if key in glossary['unchanged'] or jp=='%M':
            assert key not in english
            kept.add(key)
            continue
        assert forms[jp.strip()]==english[key]
        v=english[key].encode('ascii')
        assert 0<len(v)<20 and b'\0' not in v
        scratch[p:p+20]=v.ljust(20,b'\0')
        seen.add(key)
    assert len(scratch)==len(source) and seen==english.keys()
    assert empty==208 and len(kept)==79
    for p in range(0,len(source),20):
        key=f'10187:{p:06x}'
        if key in english:
            assert scratch[p:p+20].split(b'\0')[0].decode('ascii')==english[key]
        else:assert scratch[p:p+20]==source[p:p+20]
    print('Address slots',len(seen),'English,',len(kept),'unchanged,',empty,'empty')
    if output is not None:
        assert 10187 not in output
        output[10187]=bytes(scratch)
    return kept


def check_member(rows, values, i):
    """Verify original offsets, then relocate sections and undo every edit."""
    source = slot(i)
    edits = []
    for key, en in values.items():
        if key.startswith(f'{i:05}:'):
            row = rows[key]
            p = row['offset']
            raw = row['jp'].encode('cp932')
            assert p == int(key[6:], 16) and source[p:p+len(raw)] == raw, key
            edits.append((p, raw, en.encode('cp932')))
    assert edits
    result = rebuild(source, edits, True)
    undo = []
    delta = 0
    for p, raw, target in sorted(edits):
        undo.append((p+delta, target, raw))
        delta += len(target)-len(raw)
    assert rebuild(result, undo, True) == source, i
    return source, result


def war_log(rows, groups, shipped, metrics):
    story = groups['war-log-origins.en.json']
    labels = groups['war-log-choices.en.json']
    ids = {k for k,r in rows.items() if '09380:' <= k < '09502:' and r['kind']=='dialogue'}
    assert set(story) == ids-shipped.keys() and len(story)==2452
    places = load(WORK/'glossary/war-log.json')['destinations']
    locations = load(WORK/'glossary/terms.json')['locations']
    fields = {}
    # In these members the same variable is also a movement key. Test a
    # display-only literal in memory, preserving assignments and move calls.
    for member, name in places.items():
        i = int(member)
        data = slot(i)
        assignments = re.findall(rb'place = "([^"]+)";', data)
        assert len(assignments)==3 and {locations[x.decode('cp932')] for x in assignments}=={name}
        before = b'set_txtchg( "%001P", place );'
        after = before.replace(b'place', b'"'+name.encode('ascii')+b'"')
        edits = [(m.start(),before,after) for m in re.finditer(re.escape(before),data)]
        assert len(edits)==3
        scratch = rebuild(data,edits,True)
        for (a,b),(c,d) in zip(split(data),split(scratch),strict=True):
            assert scratch[c:d] == data[a:b].replace(before,after)
        fields[i+1] = ('%001P', name)
    menus = {9400,9402,9417,9457,9459}
    args = {9430:('item','I',3),9471:('item','I',3),9477:('para','O',2),
            9479:('para','O',2),9481:('para','O',1)}
    assert len(labels)==26 and {int(k[:5]) for k in labels}==menus|args.keys()
    menu_width = max(measured(s,*metrics)[1] for s in labels.values())
    assert menu_width<=326
    for i in sorted(menus|args.keys()):
        data, result = check_member(rows,labels,i)
        values = [labels[k] for k in sorted(labels) if int(k[:5])==i]
        if i in menus:
            assert len(values)==3 and values[0]=='What will you do?'
            options = rb'select2\("","([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\);\s*scjump\( \$select \);'
            assert re.findall(options,result)==[tuple(s.encode('ascii') for s in values)]
        else:
            var, field, n = args[i]
            assert len(set(values))==1 and len(values)==n
            token = '%001'+field
            assert result.count(f'{var} = "{values[0]}";'.encode('ascii'))==n
            assert result.count(f'set_txtchg( "{token}", {var} );'.encode('ascii'))==n
            assert len(re.findall(rb'\b'+var.encode('ascii')+rb'\b',data))==2*n
            fields[i+1] = (token, values[0])
    widest = (0,'')
    members = {int(k[:5]) for k in story}
    assert len(members)==48
    for i in sorted(members):
        check_member(rows,story,i)
    for k,s in story.items():
        i = int(k[:5])
        value = re.sub('%001[ABC]',chr(0x3000)*7,s).replace('%001T','9999')
        if i in fields:
            value = value.replace(*fields[i])
        assert '%' not in value and len(value)<=46, (k,s)
        widest = max(widest,(measured(value,*metrics)[1],k))
    assert widest[0]<=526,widest
    assert story['09458:0011b9']=="<%001B's Love rose by 30.>"
    assert story['09460:0011b9']=="<%001B's Friendship rose by 30.>"
    print('War Log',len(story),'dialogue,',len(labels),'choices and fields, widest',widest,
          'menu',menu_width,'px, display-only destinations',len(places))

def class_challenge(rows, groups, shipped, metrics):
    story = groups['war-log-class.en.json']
    labels = groups['war-log-class-menu.en.json']
    members = {9507,9509,9511,9513,9527,9529,9531,9534,9536,9538,
               9540,9543,9547,9549,9551,9553,9555,9557,9568}
    ids = {k for k,r in rows.items() if k[:5].isdigit() and int(k[:5]) in members
           and r['kind']=='dialogue'}
    assert set(story)==ids-shipped.keys() and len(story)==2451
    _,data = check_member(rows,labels,9505)
    assert len(labels)==3 and max(measured(v,*metrics)[1] for v in labels.values())<=326
    assert re.search(rb'select2\("","What will you do\?",\s*"Test their strength",'
                     rb'\s*"Let it go"\);\s*scjump\( \$select \);',data)
    seq = {}
    for i in sorted(members):
        check_member(rows,story,i)
        seq[i] = [(rows[k]['jp'],story[k]) for k in sorted(story) if int(k[:5])==i]
    for i,j,a,b,n in [(9507,9509,46,169,308),(9507,9513,48,0,304),
                      (9513,9527,27,190,64),(9513,9534,27,27,64),(9527,9534,254,91,15)]:
        assert seq[i][a:a+n]==seq[j][b:b+n]
    for base,others in [(9527,[9529,9531]),(9534,[9536,9538]),(9540,[9568]),
                        (9547,[9549,9551]),(9553,[9555,9557])]:
        assert all(seq[base]==seq[i] for i in others)
    # Unlike the later 009 replies, these animal lines belong to cast2.
    legacy = {k for k in story if '%090' in rows[k]['jp']}
    assert len(legacy)==6
    for k in legacy:
        i = int(k[:5])
        assert i in (9507,9509,9513) and b'%090' not in slot(i-1)
        assert story[k]=='<%001B threatens %001A.>'
        actor_call(i-1,'002' if i==9513 else '051',2)
    locations = load(WORK/'glossary/terms.json')['locations']
    fields = {}
    for i in (9526,9528,9530,9533,9535,9537,9546,9548,9550):
        source = slot(i)
        # One local place variable is reused for the duel choreography.
        # Read its value at the substitution site, never the later move.
        names = []
        for a,b in split(source):
            place = None
            for line in source[a:b].splitlines():
                if line.lstrip().startswith(b'#'):
                    continue
                m = re.search(rb'place = "([^"]+)";',line)
                if m:
                    place = m[1].decode('cp932')
                if b'set_txtchg( "%001P", place );' in line:
                    names.append(locations[place])
        assert len(set(names))==1 and len(names)==(3 if i<9546 else 1)
        fields[i+1] = set(names)
    for i,providers in [(9540,(9527,9529,9531)),(9568,(9547,9549,9551))]:
        assert slot(i-1).count(b'place = $cau[')==3
        fields[i] = set().union(*(fields[j] for j in providers))
        assert len(fields[i])==3
    widths = []
    for k,s in story.items():
        value = re.sub('%001[ABC]',chr(0x3000)*7,s).replace('%001T','9999')
        for name in fields.get(int(k[:5]),{None}):
            expanded = value.replace('%001P',name) if name else value
            assert '%' not in expanded and len(expanded)<=46, (k,s)
            widths.append((measured(expanded,*metrics)[1],k))
    assert max(widths)[0]<=526,max(widths)
    print('Class challenge',len(story),'dialogue, widest',max(widths),
          'corrected legacy fields in',len(legacy),'rows')

def actor_call(i, event, speaker):
    """Check bindings in the same section, before the relevant speech."""
    data = slot(i)
    call = f'talk_sc( "001","{event}", cast{speaker} );'.encode('ascii')
    sections = [data[a:b] for a,b in split(data) if call in data[a:b]]
    assert len(sections)==1, (i,event)
    prefix = sections[0].split(call,1)[0]
    for num in range(1,max(2,speaker)+1):
        field = chr(ord('A')+num-1)
        assert f'set_txtchg( "%001{field}", cast{num} );'.encode('ascii') in prefix
    assert 'cast1 = $chr["主人公"].name;'.encode('cp932') in prefix


def story_menus(rows, labels, metrics, calls):
    """Verify ordered select2 arguments and index jumps in reconstructed sections."""
    assert len(labels)==3*sum(calls.values())
    for i,n in calls.items():
        before, after = check_member(rows,labels,i)
        pattern = rb'select2\("","([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\);\s*scjump\( \$select \);'
        keys = sorted(k for k in labels if int(k[:5])==i)
        assert len(keys)==3*n
        for data,strings in [(before,[rows[k]['jp'] for k in keys]),(after,[labels[k] for k in keys])]:
            found = re.findall(pattern,data)
            assert len(found)==n and [v.decode('cp932') for args in found for v in args]==strings
    widest = max(measured(s,*metrics)[1] for s in labels.values())
    assert widest<=326
    return widest


def story_rows(rows, story, shipped, metrics, members, fields=None):
    ids = {k for k,r in rows.items() if k[:5].isdigit() and int(k[:5]) in members
           and r['kind']=='dialogue'}
    assert set(story)==ids-shipped.keys()
    seq = {}
    widths = []
    for i,n in members.items():
        check_member(rows,story,i)
        seq[i] = [(rows[k]['jp'],story[k]) for k in sorted(story) if int(k[:5])==i]
        assert len(seq[i])==n, i
    for k,s in story.items():
        value = re.sub('%001[ABC]',chr(0x3000)*7,s)
        for marker, text in (fields or {}).get(int(k[:5]),{}).items():
            value = value.replace(marker,text)
        assert '%' not in value and len(value)<=46, (k,s)
        widths.append((measured(value,*metrics)[1],k))
    assert max(widths)[0]<=526,max(widths)
    print('Story',min(members),'-',max(members),len(story),'rows, widest',max(widths))
    return seq


def recovery(rows,groups,shipped,metrics):
    story = groups['war-log-recovery.en.json']
    labels = groups['war-log-recovery-menu.en.json']
    menu_px = story_menus(rows,labels,metrics,{9514:1,9515:2,9517:1,9519:1,9523:1})
    members = {9516:363,9518:84,9520:84,9522:482,9524:320,9560:259,9562:259,
               9564:259,9566:254,9571:337,9574:31}
    locations = load(WORK/'glossary/terms.json')['locations']
    fields = {}
    for i in (9560,9562,9564):
        data = slot(i-1)
        marker = b'set_txtchg( "%001P", place );'
        a,b = next((a,b) for a,b in split(data) if marker in data[a:b])
        place, = re.findall(rb'place = "([^"]+)";',data[a:b].split(marker)[0])
        fields[i] = {'%001P':locations[place.decode('cp932')]}
    assert len({v['%001P'] for v in fields.values()})==3
    seq = story_rows(rows,story,shipped,metrics,members,fields)
    assert seq[9518]==seq[9520] and seq[9560]==seq[9562]==seq[9564]
    assert seq[9560][:246]==seq[9566][:246] and seq[9560][-4:]==seq[9566][-4:]
    assert seq[9560][10:151]==seq[9571][176:317]
    for i in (9560,9562,9564,9566):
        actor_call(i-1,'009',1)
        for j in (177,179):
            assert seq[i][j][1]=='<%001A threatens %001B.>'
    actor_call(9515,'030',1)
    actor_call(9515,'031',2)
    actor_call(9514,'002',3)
    actor_call(9514,'003',2)
    assert story['09516:00323d']=='Hmph. You too, %001A.'
    assert story['09522:0004ce']==story['09522:00051b']=='<%001C cheers %001A on.>'
    assert all('%001A' in seq[9522][n][1] and '%001B' in seq[9522][n][1] for n in (411,413))
    # The training narration says 20 for all three, the event gives 20/20/10.
    for i,expected in [(9514,[('士気',10),('友情',10),('愛情',10)]),
                       (9515,[('士気',20),('友情',30)]),
                       (9523,[('最大体力',20),('運動力',20),('士気',10)]),
                       (9570,[('愛情',50)])]:
        changes = re.findall(rb'chgParam[123]\s+"([^"]+)", (\d+),',slot(i))
        assert [(s.decode('cp932'),int(n)) for s,n in changes]==expected, i
    assert story['09524:002231']=="<%001A's Max Stamina and Athletics>"
    assert story['09524:00224f']=='<rose by 20. Morale rose by 10.>'
    assert story['09571:003132']=="<%001B's Love rose by 50.>"
    print('Recovery',len(labels),'menu entries, widest',menu_px,'px, 4 reward tables checked')

def war_log_bindings(i, data):
    """Stage only same-length display repairs, independently of the ISO."""
    if i in (9581,9589):
        src = b'set_txtchg( "%001B", cast1 );'
        new = b'set_txtchg( "%001B", cast2 );'
        offsets = {9581:[0x2ef],9589:[0x8a5,0xaeb,0xd43]}[i]
        assert [m.start() for m in re.finditer(re.escape(src),data)]==offsets
        for pos in offsets:
            a,b = next((a,b) for a,b in split(data) if a<=pos<b)
            assert b'cast2 = $chr[' in data[a:pos]
            assert b'set_txtchg( "%001A", cast1 );' in data[a:pos]
        return [(p,src,new) for p in offsets]
    if i==9624:
        # Only the objective label is wrong. The second 011 is the greeting.
        assert [m.start() for m in re.finditer(rb'(?m)^011:',data)]==[0xed,0x1b7]
        assert b'\n002:' not in data
        assert 'talk_sc( "001","002", "達成条件" );'.encode('cp932') in slot(9623)
        return [(0xed,b'011:',b'002:')]
    return []


def reputation(rows,groups,shipped,metrics):
    story = groups['war-log-reputation.en.json']
    roles = groups['war-log-deity-role.en.json']
    labels = groups['war-log-reputation-menu.en.json']
    menu_px = story_menus(rows,labels,metrics,{9607:1,9609:1,9611:1,9622:1})
    members = {9578:23,9582:10,9586:8,9588:13,9590:268,9592:280,9595:8,9597:14,
               9599:14,9601:8,9604:315,9606:46,9608:29,9610:24,9612:19,9615:12,
               9617:12,9619:12,9621:12,9624:27,9626:4,9627:14,9629:270,9631:23,
               9633:11,9635:304,9638:3,9692:271}
    fields = {i:{'%001T':'9999'} for i in (9592,9599,9606,9624,9692)}
    seq = story_rows(rows,story,shipped,metrics,members,fields)
    assert seq[9590][8:261]==seq[9629][2:255]
    en = lambda i: [s for _,s in seq[i]]
    assert en(9590)[8:261]==en(9692)[11:264]
    assert en(9590)[267]=="<%001B's Love fell by 20.>"
    assert en(9692)[270]=="<%001A's Love fell by 20.>"
    actor_call(9691,'011',2)
    actor_call(9628,'002',2)
    actor_call(9591,'002',2)
    actor_call(9634,'002',2)
    # SC2 uses A for the partner at the objective and result, B in the speech.
    program = slot(9691)
    for code in ('003','021'):
        a,b = next((a,b) for a,b in split(program) if f'talk_sc( "001","{code}"'.encode() in program[a:b])
        assert b'set_txtchg( "%001A", cast2 );' in program[a:b]
    for i in (9581,9589,9624):
        source = slot(i)
        edits = war_log_bindings(i,source)
        scratch = rebuild(source,edits,True)
        assert len(scratch)==len(source)
        assert rebuild(scratch,[(p,new,old) for p,old,new in edits],True)==source
        if i==9624:
            assert scratch.count(b'\n002:')==scratch.count(b'\n011:')==1
        else:
            assert scratch.count(b'set_txtchg( "%001B", cast2 );')==len(edits)
    glossary = load(WORK/'glossary/war-log.json')
    names = glossary['speakerRoles']
    assert len(roles)==18 and set(roles)=={k for k,r in rows.items() if r['jp'] in names}
    for k,v in roles.items():
        r = rows[k]
        assert names[r['jp']]==v and measured(v,*metrics)[1]<=208
        raw = slot(int(k[:5]))
        assert re.search(rb'cast[234] = "$',raw[:r['offset']])
        assert raw[r['offset']:].startswith(r['jp'].encode('cp932')+b'";')
    for k,english in (groups['war-log-origins.en.json']|story).items():
        assert 'washbasin' not in english.lower() and 'Washbasin Dropper' not in english
    assert glossary['terms']['妖怪タライ落とし'] in groups['war-log-origins.en.json']['09397:000ffe']
    for i,stat in [(9615,'Max Stamina'),(9617,'Dexterity'),(9619,'Charm'),(9621,'Athletics')]:
        assert seq[i][:11]==seq[9615][:11]
        assert en(i)[11]==f"<%001A's {stat} rose by 10.>"
    for i,expected in [(9589,[('愛情',-20)]),(9591,[('愛情',-10)]),
                       (9605,[('体力',-2),('体力',-1)]),(9607,[('体力',-1)]),
                       (9609,[('所持金',-200),('最大気力',5),('所持金',-200),('体力',-1),('最大体力',2)]),
                       (9611,[('所持金',-200),('魅力',5)]),(9614,[('最大体力',10)]),
                       (9616,[('器用さ',10)]),(9618,[('魅力',10)]),(9620,[('運動力',10)]),
                       (9623,[('魅力',5),('運動力',5)]),(9628,[('体力',-2)]),
                       (9630,[('魅力',10)]),(9634,[('愛情',-10)])]:
        changes = re.findall(rb'chgParam[123]\s+"([^"]+)", (-?\d+),',slot(i))
        assert [(s.decode('cp932'),int(n)) for s,n in changes]==expected,i
    assert story['09610:000551']=='<Max Stamina rose by 2.>'
    print('Reputation',len(labels),'menu entries, widest',menu_px,'px,',len(roles),'role aliases')
    print('Check in play: 09608:0005b8, 09608:0005e0 report cash and Energy absent from 09607')

def lovers_quarrel(rows,groups,shipped,metrics):
    text = groups['lovers-quarrel.en.json']
    fields = {10018:{'%'+name:chr(0x3000)*7 for name in
                     ('011A','011B','059A','060A','060B','050A','053A')}}
    seq = story_rows(rows,text,shipped,metrics,{10018:442},fields)[10018]
    ts = [t.value.decode('cp932') for t in program(slot(10180),38)]
    for j,token,person in [(9,'%059A','act'),(66,'%060A','act'),(74,'%060B','pas'),
                           (110,'%050A','act'),(137,'%053A','act')]:
        assert ts[j-2]=='set_txtchg' and ts[j]==token and ts[j+3:j+6]==['chr',person,'name']
    assert '%011B' not in ts and text['10018:001a1a']=='<%011A and %011B>'
    assert text['10018:0029b6']=="You're so insensitive, %060B."
    other = groups['war-log-reputation.en.json']
    base = [(rows[k]['jp'],other[k]) for k in sorted(other) if k.startswith('09635:')]
    for i,j,n in [(4,0,24),(34,30,75),(110,106,74),(192,342,12),(207,357,84)]:
        assert base[i:i+n]==seq[j:j+n]
    print('CS011 program 38, checked five name assignments. Review common 002 name fields in play.')


def command_events(rows,groups,shipped,metrics):
    text = groups['war-log-command.en.json']
    labels = groups['war-log-command-menu.en.json']
    members = {9643:130,9645:3,9649:5,9650:21,9666:6,9671:16,9673:9,9675:6,9677:18,9680:23,9682:20,9684:182,9686:25,9689:22,9690:21,9696:12,9698:238,9700:9,9702:18,9704:205,9706:10,9711:7,9713:9,9714:18,9716:47,9718:83,9720:191}
    full = chr(0x3000)*7
    fields = {i:{'%001T':'9999'} for i in (9680,9682,9684,9696,9704,9716)}
    fields[9686] = {'%023A':full,'%023B':full}
    fields[9716].update({'%001'+c:full for c in 'DEF'})
    fields[9718] = {'%001D':full}
    seq = story_rows(rows,text,shipped,metrics,members,fields)
    for i in (9698,9700,9702,9704,9706):
        assert seq[i][:3]==seq[9696][:3]
    assert seq[9718][3:44]==seq[9720][:41]
    assert seq[9689][2:19]==seq[9690][2:19]
    assert all('▽' in seq[9690][n][1] and '▽' not in seq[9689][n][1] for n in (1,19))
    assert seq[9689][-1][1]=="<%001A's Morale rose by 30.>"
    for i in (9717,9719):
        actor_call(i,'050',2)
        actor_call(i,'055',2)
    for c,j in zip('DEF',(4,6,7)):
        assert f'set_txtchg( "%001{c}", cast{j} );'.encode() in slot(9715)
    regular = {k:v for k,v in labels.items() if not k.startswith('09685:')}
    ceremony = sorted(labels.keys()-regular.keys())
    widest = story_menus(rows,regular,metrics,{9701:1,9717:1,9719:1})
    before,after = check_member(rows,labels,9685)
    for data,values in [(before,[rows[k]['jp'] for k in ceremony]),(after,[labels[k] for k in ceremony])]:
        found = re.findall(rb'select(2?)\("","([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\);',data)
        assert [arg[0] for arg in found]==[b'2',b'']
        assert [s.decode('cp932') for args in found for s in args[1:]]==values
        assert data.index(b'select2(')<data.index(b'if( $select == 1 )')<data.index(b'select(')
    assert all(measured(labels[k],*metrics)[1]<=326 for k in ceremony)
    for i,expected in [(9679,[-10]),(9681,[20,20,-20,-20]),(9683,[-10]),
                       (9685,[500,30]),(9688,[30]),(9701,[-30,-30,-10,-10]),
                       (9715,[50,-2000,-30,-30,-30]),(9717,[-20,-10,-10])]:
        assert [int(v) for v in re.findall(rb'chgParam[123]\s+"[^"]+", (-?\d+),',slot(i))]==expected
    assert seq[9686][-1][1]=='<Everyone in the unit gained 20 Morale.>'
    print('Command menus',len(labels),'widest',widest,'px. Check ceremony Morale message 20 vs event 30.')


def suspicion_events(rows,groups,shipped,metrics):
    text = groups['war-log-suspicion.en.json']
    labels = groups['war-log-suspicion-menu.en.json']
    members = {9724:11,9726:28,9728:13,9731:23,9735:18,9737:22,9739:120,9741:17,9743:29,9745:19,9749:4,9751:5,9753:25,9755:18,9758:138,9762:15,9764:148,9766:20,9768:15,9770:18,9772:27}
    fields = {i:{'%001T':'9999','%001D':chr(0x3000)*7} for i in members}
    seq = story_rows(rows,text,shipped,metrics,members,fields)
    menu_px = story_menus(rows,labels,metrics,{9729:1,9744:1,9756:1,9771:1})
    prior = groups['war-log-command.en.json']
    lunch = [(rows[k]['jp'],prior[k]) for k in sorted(prior) if k.startswith('09680:')]
    assert seq[9743][:18]==seq[9753][:18]==lunch[:18]
    assert seq[9766][9:18]==seq[9770][8:17]
    for i,pattern in [(9725,'A2 B1 A1 A1 B2'),(9729,'A1 A2 A1'),(9754,'A3 B2 A2 B3'),
                      (9771,'A1 B2 C3 A1 B2 C3 A1 B2 C3 A4 A2')]:
        pairs = re.findall(rb'set_txtchg\( "%001([ABC])", cast(\d) ',slot(i))
        assert [a+b for a,b in pairs]==pattern.encode().split()
    for i,expected in [(9725,[-10]),(9736,[-20]),(9738,[-20,-20]),(9740,[-20]),
                       (9742,[-20,-20]),(9744,[30,-10,-20,-20,-20]),(9752,[-10]),
                       (9761,[-20]),(9763,[-20,-20]),(9765,[-20,-20,-20]),
                       (9767,[-20,-20]),(9769,[-20,-20]),(9771,[20,-20,30,-30])]:
        assert [int(v) for v in re.findall(rb'chgParam[123]\s+"[^"]+", (-?\d+),',slot(i))]==expected
    assert '士気'.encode('cp932') in slot(9761) and 'Trust' in text['09762:00036c']
    print('Suspicion menus',len(labels),'widest',menu_px,'px. Check 09762 Trust message vs Morale event.')


def war_endings(rows,groups,shipped,metrics):
    text = groups['war-log-endings.en.json']
    labels = groups['war-log-endings-menu.en.json']
    members = {9776:16,9778:8,9781:17,9782:23,9784:14,9787:4,9788:4,9792:7,9794:9,9797:8,9799:24,9801:8,9803:6,9805:12,9809:8,9811:4,9813:4,9817:3,9819:3,9821:3,9822:8,9825:3,9827:3,9829:3,9830:8,9833:3,9835:3,9836:8,9840:19,9842:19,9844:19,9846:24,9850:12,9852:179,9858:12,9860:12,9862:9,9864:5,9866:12,9868:4,9870:12,9872:13,9874:3,9876:24,9878:5,9927:2,9942:2,9944:2,9957:2,9959:2,9961:2}
    fields = {i:{'%001T':'9999'} for i in (9840,9842,9844,9846,9850)}
    seq = story_rows(rows,text,shipped,metrics,members,fields)
    menu_px = story_menus(rows,labels,metrics,{9798:1,9851:1})
    assert seq[9787]==seq[9788] and seq[9811]==seq[9813] and seq[9858]==seq[9860]
    assert seq[9858][4:6]==seq[9858][6:8]
    assert [seq[i][0][1] for i in (9792,9794,9797,9799,9801,9803)]==[seq[9792][0][1]]*6
    actor_call(9851,'011',2)
    assert b'set_txtchg( "%001C", cast4 );' in slot(9798)
    for i in (9927,9942,9944,9957,9959,9961):
        assert seq[i]==[('ダミーです。','Dummy text.')]*2
    items = {r['jp']:r['en'] for r in load(WORK/'glossary/items.json')['items']}
    used = []
    for i in (9840,9842,9844,9846):
        data = slot(i-1)
        name, = set(re.findall(rb'obj1 = "([^"]+)";',data))
        used.append(items[name.decode('cp932')])
        assert b'set_txtchg( "%001A", obj1 );' in data and b'del_item( obj1, cast1, 0 );' in data
        for jp,en in seq[i]:
            if '%001A' in en:
                expanded = en.replace('%001A',used[-1])
                assert len(expanded)<=46 and measured(expanded,*metrics)[1]<=526
    assert used==['Pocket Warmer','Kerosene (10 L)','Kerosene Heater','Cookies from Hell']
    for i in (9840,9844):
        assert seq[i]==seq[9840] and seq[i][1][1].startswith('If we had a ')
    assert seq[9842][1][1]=='If we had %001A,'
    for i,expected in [(9816,[20]),(9818,[-20]),(9824,[20]),(9826,[-20]),(9832,[-20]),
                       (9839,[20,-10]),(9841,[20,-10]),(9843,[20,-10]),(9845,[20]),
                       (9849,[-20]),(9851,[-10,30])]:
        assert [int(v) for v in re.findall(rb'chgParam[123]\s+"[^"]+", (-?\d+),',slot(i))]==expected
    assert all(k in shipped or k in text or any(k in g for g in groups.values())
               for k,r in rows.items() if k[:5].isdigit() and int(k[:5])<10009 and r['kind']=='dialogue')
    print('Endings menus',len(labels),'widest',menu_px,'px. Four item aliases. All earlier dialogue accounted for.')


def crushes(rows,groups,shipped,metrics):
    text = groups['crushes.en.json']
    names = ('%005A','%005B','%006A','%007A','%011A')
    fields = {10009:{token:chr(0x3000)*7 for token in names}}
    seq = story_rows(rows,text,shipped,metrics,{10009:466},fields)[10009]
    ts = [t.value.decode('cp932') for t in program(slot(10180),33)]
    for j,token in [(9,'%005B'),(81,'%006A'),(109,'%007A'),(139,'%011A')]:
        assert ts[j-2]=='set_txtchg' and ts[j]==token and ts[j+3:j+6]==['chr','act','name']
    assert ts[66]=='%005A' and ts[69]=='I_name'
    assert ts[27]=='I_name' and ts[29:32]==['chr','act','best'] and ts[33]=='愛情'
    assert ts[44:48]==['chr','pas','name','I_name'] and ts[51]=='I_name' and ts[57]=='愛情'
    assert [j for j,(_,s) in enumerate(seq) if 'Shimashima' in s]==[261,361,455]
    assert [j for j,(_,s) in enumerate(seq) if 'Scipio' in s]==[142,323,417]
    assert 'Eris' in seq[239][1]
    assert '%005B' in seq[30][1] and '%005A' in seq[30][1]
    print('CS002 program 33, five names, actor and romantic interest distinguished.')


def complaints_and_pranks(rows,groups,shipped,metrics):
    text = groups['complaints-and-pranks.en.json']
    cast = {10014:(53,[(9,'044B','act'),(79,'045A','act'),(102,'046A','act'),
                       (110,'046B','pas'),(132,'004A','act')]),
            10016:(118,[(12,'048A','act'),(20,'048B','pas'),(82,'049A','act'),(233,'051A','act')])}
    fields = {10014:{'%044A':chr(0x3000)*7},10016:{}}
    for i,(section,positions) in cast.items():
        ts = [t.value.decode('cp932') for t in program(slot(10180),section)]
        for j,name,person in positions:
            assert ts[j-2]=='set_txtchg' and ts[j]=='%'+name and ts[j+3:j+6]==['chr',person,'name']
            fields[i]['%'+name] = chr(0x3000)*7
        if i==10014:
            assert ts[56]=='%044A' and ts[59]=='worst'
            assert ts[19:22]==['chr','act','worst'] and ts[23]=='友情'
            assert ts[34:38]==['chr','pas','name','worst'] and ts[47]=='友情'
    seq = story_rows(rows,text,shipped,metrics,{10014:260,10016:226},fields)
    assert seq[10014][121][1]=='<%044B griped about %044A.>'
    assert seq[10016][61][1]=='<%048A tried to scare %048B>'
    assert seq[10016][163]==seq[10016][165]
    for i,expected in [(10014,[85,222]),(10016,[41,124,199])]:
        assert [j for j,(_,s) in enumerate(seq[i]) if 'Scipio' in s]==expected
    print('CS007 and CS009 programs 53 and 118, checked ten name assignments.')


def praise_and_training(rows,groups,shipped,metrics):
    text = groups['praise-and-training.en.json']
    cast = {10019:(29,[(9,'066A','act'),(17,'066B','pas'),(39,'067A','act'),
                       (61,'068A','act'),(83,'069A','act')]),
            10020:(47,[(12,'070A','act'),(20,'070B','pas')])}
    fields = {}
    for i,(section,positions) in cast.items():
        ts = [t.value.decode('cp932') for t in program(slot(10180),section)]
        fields[i] = {}
        for j,name,person in positions:
            assert ts[j-2]=='set_txtchg' and ts[j]=='%'+name and ts[j+3:j+6]==['chr',person,'name']
            fields[i]['%'+name] = chr(0x3000)*7
    seq = story_rows(rows,text,shipped,metrics,{10019:512,10020:592},fields)
    assert [j for j,(_,s) in enumerate(seq[10019]) if 'Scipio' in s]==[110,248,381,480]
    assert [j for j,(_,s) in enumerate(seq[10020]) if '%070B' in s]==[103,281,485]
    assert 'Hazuki' in text['10020:000c62']
    assert 'training' in text['10020:002d6a']
    assert ts[33]=='001_001'
    assert [sum(a<=rows[k]['offset']<b for k in text if k.startswith('10020:'))
            for a,b in split(slot(10020))]==[507,85,0,0,0]
    print('CS012 and CS013 programs 29 and 47. Training call 001_001, other variants preserved.')


def cookie_headers(rows):
    data = slot(10127)
    ids = {'10127:00003e','10127:00008e'}
    for key in ids:
        p = rows[key]['offset']
        assert rows[key]['jp']=='0,共通'
        assert data[p-2:].startswith(b'\r\n0,'+'共通'.encode('cp932')+b'\r\n')
    return ids


def check_cast(n,positions):
    t = [x.value.decode('cp932') for x in program(slot(10180),n)]
    for j,code,role in positions:
        assert t[j-2]=='set_txtchg' and t[j]=='%'+code and t[j+3:j+6]==['chr',role,'name']
    return {'%'+code:chr(0x3000)*7 for _,code,_ in positions}


def looks_and_rumors(rows,groups,shipped,metrics):
    fields = {10023:check_cast(122,[(72,'071B','pas'),(515,'036A','act'),(548,'071A','act'),
                                    (556,'071B','pas'),(584,'078A','act'),(612,'079A','act'),
                                    (687,'004A','act')])}
    looks = groups['looks-and-reactions.en.json']
    story_rows(rows,looks,shipped,metrics,{10021:2,10023:210,10024:1,10027:78,10029:8,10030:8,10039:24,10042:1,10045:4,10085:1,10088:24,10131:1,10133:1,10154:1,10155:2,10162:1,10164:2,10166:1,10167:1,10175:1},fields)
    fields = {10031:check_cast(60,[(59,'010A','act'),(89,'011A','act'),(114,'025A','act')]),
              10032:check_cast(119,[(9,'167A','act')])}
    data = slot(10180)
    setup,warning = ([x.value.decode('cp932') for x in program(data,n)] for n in [59,60])
    assert setup[113]=='set_cau_chr' and setup[118]==warning[15]=='悪い噂への罰' and setup[120]=='act'
    assert warning[13]=='cau_param' and warning[9]==warning[23]=='uwasa' and warning[20]=='%160A'
    fields[10031]['%160A'] = chr(0x3000)*7
    fields[10032]['%170A'] = 'your hopes and dreams'
    text = groups['rumors-and-company.en.json']
    story_rows(rows,text,shipped,metrics,{10031:167,10032:163},fields)
    labels = groups['company-fields.en.json']
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii')) for k,s in labels.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    assert len(labels)==21
    for n,positions,marker in [(119,list(range(785,1002,12))+[1011],b'%170A'),(122,[69],b'%071A')]:
        src,ts = program(data,n),program(after,n)
        assert {j for j,(x,y) in enumerate(zip(src,ts,strict=True)) if x.value!=y.value}==set(positions)
        for j in positions:
            assert ts[j-4].value==b'set_txtchg' and ts[j-2].value==marker
            value = ts[j].value.decode('ascii')
            if n==119:
                line = text['10032:0018c2'].replace('%170A',value)
            else:
                assert value=='You'
                line = looks['10023:000057'].replace('%071A',value).replace('%071B',chr(0x3000)*7)
            assert len(line)<=46 and measured(line,*metrics)[1]<=526


def training_and_jealousy(rows,groups,shipped,metrics):
    idle = check_cast(120,[(9,'171A','act'),(17,'171B','pas'),(37,'049A','act'),
                           (89,'172A','act'),(109,'173A','act')])
    talk = check_cast(121,[(28,'177A','act'),(36,'177B','pas'),(116,'004A','pas'),
                           (157,'178A','pas'),(251,'027A','pas'),(344,'027B','pas'),
                           (397,'027B','pas'),(471,'027B','pas')])
    seq = story_rows(rows,groups['idle-talk-and-cheers.en.json'],shipped,metrics,
                     {10033:335,10034:625},{10033:idle,10034:idle|talk})
    pairs = list(zip(seq[10033],seq[10034][290:],strict=True))
    assert [j for j,(x,y) in enumerate(pairs) if x[0]!=y[0]]==[42,227,263,273,309]
    assert [j for j,(x,y) in enumerate(pairs) if x[1]!=y[1]]==[227,263,309]
    assert '%178A' in seq[10034][128][1]
    taunt = check_cast(54,[(41,'333A','act'),(49,'333B','pas'),(153,'334A','pas')])
    story_rows(rows,groups['taunting-the-leader.en.json'],shipped,metrics,{10044:243},{10044:taunt})
    cast = check_cast(128,[(84,'348A','pas'),(92,'348B','pas2'),(100,'348C','act'),(108,'349A','act')])
    jealousy = groups['jealousy.en.json']
    seq = story_rows(rows,jealousy,shipped,metrics,{10061:596},{10061:cast})[10061]
    assert [i for i,(_,s) in enumerate(seq) if 'Setoguchi' in s]==[65,182]
    data = slot(10180)
    edits = []
    for name,n in [('training-talk-menu',4),('jealousy-menu',10),('broom-menu',2)]:
        labels = groups[name+'.en.json']
        assert len(labels)==n
        for k,s in labels.items():
            assert all(measured(line,*metrics)[1]<=326 for line in s.split('\\n'))
            edits.append((rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('cp932')))
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    for n,changed in [(121,{9,11,13,15}), (128,{133,149,151,153,155,157,284,286,288,290,292}),
                      (140,{10,12})]:
        src,ts = program(data,n),program(after,n)
        assert {j for j,(x,y) in enumerate(zip(src,ts,strict=True)) if x.value!=y.value}==changed
        if n==128:
            assert ts[80].value==src[80].value and ts[133].value==ts[149].value==seq[0][1][1:-1].encode()
            for j,i in [(151,6),(153,233),(155,234),(157,235),(286,238),(288,593),(290,594),(292,595)]:
                assert ts[j].value.decode('ascii')==seq[i][1].strip('<>')
        if n==140:
            assert ts[8].value==b'place_select' and ts[12].value.decode('cp932').endswith(r'\nPress × to exit.')


def support_and_items(rows,groups,shipped,metrics):
    name = chr(0x3000)*7
    cast = {10062:check_cast(27,[(53,'004A','act'),(78,'011A','act')]),
            10079:check_cast(43,[(12,'035A','act'),(20,'035B','pas'),(51,'035A','act'),(59,'035B','pas')]),
            10080:check_cast(42,[(53,'039A','act'),(61,'039B','pas')])}
    # CS073 section 5 has no corresponding call in program 42.
    cast[10080].update({'%040A':name,'%040B':name})
    story_rows(rows,groups['encouragement.en.json'],shipped,metrics,{10062:166,10079:2,10080:2,10084:3},cast)
    data = slot(10180)
    t,u,v = ([x.value.decode('cp932') for x in program(data,n)] for n in [141,142,143])
    assert t[16]=='%371C' and t[20]=='act' and t[377]=='set_para_eva'
    assert (t[380],t[382],t[385])==('name','act','pName')
    assert t[391:401:3]==['%371B','name','%371D','pName']
    assert u[174]=='name' and u[176:179]==['chr','主人公','name'] and u[193:195]==['talk_str','001_004']
    assert u[210:220:3]==['%372B','name','%372C','pName']
    for ts,j,code in ((t,24,'%371A'),(u,16,'%372A'),(v,16,'%373A')):
        assert ts[j-2]=='set_txtchg' and ts[j]==code and ts[j+3]=='item'
    choices = {'%371A':('00a736','00a814','00a8f0','00a9c5'),
               '%372A':('00647d','00654e','006621','0066f2'),
               '%373A':('00aa9c','00ab81','00ac64','00ad47','00ae2a')}
    values = {key:[shipped['10199:'+p] for p in ids] for key,ids in choices.items()}
    values['%371D'] = ['Friendship','Love','Trust']+[t[j] for j in (54,65,70)]
    values['%372C'] = ['Stamina','Morale','Energy','Charm']+[u[j] for j in (37,48,59,64)]
    for key in ('%371B','%371C','%372B'):
        values[key] = [name]
    fields = {k:max(v,key=lambda s:measured(s,*metrics)[1]) for k,v in values.items()}
    text = groups['broom-and-charms.en.json']
    story_rows(rows,text,shipped,metrics,{10064:4,10065:6,10066:4,10067:1},
               {i:fields for i in (10065,10066,10067)})
    for line in text.values():
        assert len(re.sub(r'%37\d[A-D]',lambda m:max(values[m[0]],key=len),line))<=46
    print('Verified training, jealousy, broom menus and item fields, preserving the jealousy flag.')


def gossip_and_mediation(rows,groups,shipped,metrics):
    name = chr(0x3000)*7
    fields = {10081:check_cast(57,[(9,'057A','act'),(17,'057B','pas'),(45,'007A','act'),(110,'058A','act')]),
              10083:{'%174A':name}}
    seq = story_rows(rows,groups['familiarity-and-mediation.en.json'],shipped,metrics,
                     {10081:290,10083:141},fields)
    assert 'Shimashima' in seq[10081][157][1] and 'Genju' in seq[10083][106][1]
    fields = check_cast(59,[(9,'119B','act'),(178,'120A','act'),(243,'121A','act')])
    ts = [t.value.decode('cp932') for t in program(slot(10180),59)]
    for j,code in [(64,'%119A'),(78,'%119C')]:
        assert ts[j-2]=='set_txtchg' and ts[j]==code and ts[j+3]=='uwasa'
        fields[code] = name
    # Section five is present in the text. No 122 assignment in program 59.
    fields.update({'%122A':name,'%122B':name})
    seq = story_rows(rows,groups['spreading-rumors.en.json'],shipped,metrics,
                     {10082:453},{10082:fields})[10082]
    assert seq[420][0].startswith('122A') and '%' not in seq[420][1] and '122A' not in seq[420][1]
    assert '\t' in seq[210][0] and '\t' not in seq[210][1]


def lovers_and_invitations(rows,groups,shipped,metrics):
    fields = check_cast(46,[(18,'364A','act'),(26,'364B','pas'),(87,'035A','act'),(95,'035B','pas'),
                            (166,'039A','act'),(174,'039B','pas'),(216,'031A','act'),
                            (328,'035A','act'),(336,'035B','pas'),(408,'039A','act'),(416,'039B','pas'),
                            (458,'031A','act'),(530,'058A','act')])
    seq = story_rows(rows,groups['lovers-and-startled-replies.en.json'],shipped,metrics,
                     {10086:586},{10086:fields})[10086]
    for i in [27,29]:
        assert '%365B' in seq[i][0] and '%364B' in seq[i][1]
    assert seq[163:249]==seq[249:335]
    earlier = [(rows[k]['jp'],s) for k,s in sorted(groups['familiarity-and-mediation.en.json'].items())
               if k.startswith('10081:')]
    assert seq[335:460]==seq[461:]==earlier[165:]
    assert 'ran off' in seq[460][1]
    data = slot(10180)
    assert b'%365B' not in [t.value for t in program(data,46)]
    labels = groups['sunday-venues.en.json']
    loc = load(WORK/'glossary/terms.json')['locations']
    assert len(labels)==6 and all(s==loc[rows[k]['jp']] for k,s in labels.items())
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii')) for k,s in labels.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    text = groups['sunday-invitations.en.json']
    fields = {10087:check_cast(16,[(9,'103A','act')]),10089:check_cast(17,[(12,'109A','act')])}
    for i,n,positions in [(10087,16,[120,133,139]),(10089,17,[82,95,101])]:
        src,ts = program(data,n),program(after,n)
        assert {j for j,(x,y) in enumerate(zip(src,ts,strict=True)) if x.value!=y.value}==set(positions)
        template, = [s for k,s in text.items() if int(k[:5])==i and '%023Z' in s]
        for j in positions:
            assert ts[j-4].value==b'set_txtchg' and ts[j-2].value==b'%023Z'
            value = template.replace('%023Z',ts[j].value.decode('ascii'))
            assert len(value)<=46 and measured(value,*metrics)[1]<=526
        fields[i]['%023Z'] = 'Entertainment District'
    seq = story_rows(rows,text,shipped,metrics,{10087:197,10089:350},fields)
    assert 'Scipio' in seq[10087][133][1] and 'Scipio' in seq[10089][153][1]


def television(rows,groups,shipped,metrics):
    labels = groups['television-menu.en.json']
    data = slot(10180)
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii'))
             for k,s in labels.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    src, ts = program(data,114), program(after,114)
    changed = {j for j,(x,y) in enumerate(zip(src,ts,strict=True)) if x.value!=y.value}
    assert len(labels)==12 and changed=={1166,1170,1172,1180,1182,1190,1192,1200,1202,
                                        1210,1212,1220,1222,1496,1579,1581,1583,1980,1982,1984}
    t = [x.value.decode('cp932') for x in ts]
    choices = t[1170:1221:10]
    assert t[1164]=='time_list' and t[1166]=='Watch TV'
    assert choices==['Politics','Anime','News','Sports','Drama','Variety']
    assert t[1172:1223:10]==['What will you watch?']*6
    assert t[1579:1584:2]==t[1980:1985:2]==['Watch the special?','Yes','No']
    assert t[1484:1487:2]==['set_txtchg','%130A'] and t[1489]==t[1495]=='select_str'
    assert t[1503]=='title'
    assert max(measured(s,*metrics)[1] for s in [*labels.values(),*(c+t[1496] for c in choices)])<=326

    # CS130 has a talk section followed by four multi-page demo_cs shows.
    # The second schedule also contains calls to absent sections 006-009.
    starts = [[17,334,579,845,1174,1524],[1931,2024,2109,2248,2408,2575],
              [2780,2898,3057,3139,3307],[3442]]
    calls = [(int(t[j+2]),int(t[j+4])) for j,v in enumerate(t) if v=='demo_cs']
    def episodes(counts, first):
        return [(i,j) for i,n in enumerate(counts,first) for j in range(1,n+1)]
    assert calls==episodes(map(len,starts),2)*2+episodes([12,5,5,2],6)
    keys = sorted(k for k in rows if k.startswith('10137:'))
    story = {k:v for name,g in groups.items() if name.startswith('tv-') for k,v in g.items()}
    assert len(keys)==3510 and sorted(story)==keys
    assert not shipped.keys() & story.keys()
    assert [k for k in keys if '%' in story[k]]==[keys[0]]
    raw,_ = check_member(rows,story,10137)
    assert len(split(raw))==5
    pages = []
    titles = ['Sea Parade March','Romance of Sui and Tang','World Yoke Literature','Puri Pochi']
    boundaries = [j for batch in starts for j in batch]+[len(keys)]
    ends = dict(zip(boundaries[:-1],boundaries[1:],strict=True))
    for series,title,(a,b) in zip(starts,titles,split(raw)[1:],strict=True):
        for ep,j in enumerate(series,1):
            tag = f'\r\n{ep:03}:\r\n0,\r\n\t'.encode()
            assert raw.index(tag,a,b)+len(tag)==rows[keys[j]]['offset']
            assert story[keys[j]].strip('< >▽')==title
            line = 0
            end = ends[j]
            assert story[keys[end-1]].strip('< >▽')=='The End'
            for k in keys[j:end]:
                line += 1
                assert line<=12,k
                assert ('▽' in rows[k]['jp'])==('▽' in story[k]),k
                if '▽' in story[k] or k==keys[end-1]:
                    pages.append(line)
                    line = 0
    widths = []
    for key,s in story.items():
        for choice in choices if '%' in s else ('',):
            expanded = s.replace('%130A',choice)
            assert '%' not in expanded and len(expanded)<=46,key
            widths.append((measured(expanded,*metrics)[1],key))
    assert max(widths)[0]<=526 and sum(pages)==len(story)-17 and len(pages)==435
    print('TV',len(story),'rows, widest',max(widths),len(pages),'special pages',max(pages),'lines max')


def walk_and_dinner(rows,groups,shipped,metrics):
    story = groups['walk-and-dinner.en.json']
    labels = groups['walk-and-dinner-menu.en.json']
    data = slot(10180)
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii'))
             for k,s in labels.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    assert len(labels)==14
    for n,positions in [(15,{82,84,88,94,100,901,906,911}),(78,{16,17,18,19,20,582})]:
        src = program(data,n)
        dst = program(after,n)
        assert {j for j,(x,y) in enumerate(zip(src,dst,strict=True)) if x.value!=y.value}==positions
        t = [tok.value.decode('cp932') for tok in dst]
        name = chr(0x3000)*7
        for j in positions:
            expanded = (name if j==901 else '')+t[j]
            assert measured(expanded,*metrics)[1]<=(526 if j==582 else 326)
        if n==15:
            assert t[80]=='select3' and t[88:101:6]==['Take the lead','Chat normally','Listen']
            assert t[895]=='first_name' and t[900]=='chara' and t[902]=='select2'
            for j,field,who in [(26,'%020B','act'),(66,'%131A','act'),(74,'%131B','pas'),
                                (169,'%131A','pas'),(177,'%131B','act'),(1029,'%007E','pas')]:
                assert t[j]==field and t[j+3:j+6]==['chr',who,'name']
            assert t[941]=='003_010' and t[945]=='003_009'
        else:
            cuisines = t[16:21]
            assert cuisines==['Japanese','Thai','French','Indian','Canadian']
            assert t[580]=='mess' and t[635]==t[742]=='%135A'
            assert t[643]==t[748]=='%135B' and t[646]==t[751]=='menu_name'
            assert t[640]=='name' and t[745]=='chara'
    fields = {10138:{key:name for key in ('%922A','%020B','%131A','%131B','%007E')},
              10140:{'%434A':name},10142:{'%A':name,'%180A':name,'%135A':name,'%135B':'Japanese'}}
    pairs = story_rows(rows,story,shipped,metrics,{10138:205,10139:24,10140:151,10141:12,10142:350},fields)
    assert pairs[10139][:12]==pairs[10141]
    assert pairs[10142][227:229]==pairs[10140][:2]
    for cuisine in cuisines:
        s = story['10142:0041c7'].replace('%135A',name).replace('%135B',cuisine)
        assert len(s)<=46 and measured(s,*metrics)[1]<=526
    # The shipped meals and replies occupy the other branches of the same files.
    for i in pairs:
        combined = {k:story.get(k,shipped.get(k)) for k in rows if k.startswith(f'{i}:')}
        assert all(combined.values())
        check_member(rows,combined,i)


def whereabouts(rows,groups,shipped,metrics):
    labels = groups['whereabouts-menu.en.json']
    data = slot(10180)
    edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),s.encode('ascii'))
             for k,s in labels.items()]
    after = rebuild_bank(data,10180,edits)
    verify_bank(data,after,10180,edits)
    expected = {92,311,322}
    for a,b in ((5,25),(26,50),(51,71),(503,523),(524,547),(548,568)):
        expected.update(range(a,b))
    pairs = zip(program(data,68),program(after,68),strict=True)
    assert {j for j,(x,y) in enumerate(pairs) if x.value!=y.value}==expected
    assert len(labels)==35 and max(measured(v,*metrics)[1] for v in labels.values())<=326
    story = groups['whereabouts.en.json']
    fields = {'%156'+c:chr(0x3000)*7 for c in 'ABC'}
    fields['%156D'] = chr(0x3000)*10
    for place in set(labels.values())-{'Who are you looking for?'}:
        for k,s in story.items():
            if '%156D' in s:
                expanded = s.replace('%156D',place).replace('%156C',chr(0x3000)*7)
                assert len(expanded)<=46 and measured(expanded,*metrics)[1]<=526,(k,place)
    story_rows(rows,story,shipped,metrics,{10163:311},{10163:fields})
    full = {k:v for k,v in shipped.items() if k.startswith('10163:')} | story
    assert len(full)==402
    check_member(rows,full,10163)
    t = [x.value.decode('cp932') for x in program(slot(10180),68)]
    assert t[104]=='%156A' and t[107]=='chara'
    assert t[128]=='%156B' and t[132]=='pas'
    for j in (136,325,352,480,580):
        assert t[j]=='%156C' and t[j+3]=='chara'
    for j in (331,486,377,405,426,605,633,654):
        assert t[j]=='%156D'
        assert t[j+3] in ('place','part1_place','part2_place','part3_place')
    for a,b in ((5,25),(26,50),(51,71),(503,523),(524,547),(548,568)):
        assert max(map(len,t[a:b]))<=10
    assert [story[k] for k in sorted(story)[73:78]]==['Item '+c for c in 'ABCDE']


def general_chat(rows,groups,shipped,metrics):
    # Unprefixed production notes before the first label in GT_NOEL_007 and GT_SATO_004.
    header = set()
    for member,offsets in ((10636,(0x45,0x5f,0x71)),(10787,(0x45,0x59))):
        data = slot(member)
        first = re.search(rb'(?m)^001:',data).start()
        for p in offsets:
            key = f'{member}:{p:06x}'
            line = rows[key]['jp'].encode('cp932')
            assert rows[key]['offset']==p and data[p-2:first].startswith(b'\r\n'+line+b'\r\n'),key
            header.add(key)
    dummy = groups['gh-placeholders.en.json']
    news = groups['gh-war-news.en.json']
    assert len(dummy)==756 and len(news)==414
    assert set(news)=={k for k in rows if '10215:'<=k<'10220:' and k not in dummy}
    holidays = groups['gh-holidays-return.en.json']
    assert len(holidays)==553
    assert set(holidays)=={k for k in rows if '10220:'<=k<'10227:' and k not in dummy}
    fallout = groups['gh-fallout.en.json']
    assert len(fallout)==578
    assert set(fallout)=={k for k in rows if '10227:'<=k<'10236:' and k not in dummy}
    bonds = groups['gh-bonds.en.json']
    assert len(bonds)==481
    assert set(bonds)=={k for k in rows if '10236:'<=k<'10243:' and k not in dummy}
    medals = groups['gh-medals.en.json']
    assert len(medals)==484
    assert set(medals)=={k for k in rows if '10243:'<=k<'10249:' and k not in dummy}
    honors = groups['gh-honors.en.json']
    assert len(honors)==522
    assert set(honors)=={k for k in rows if '10249:'<=k<'10255:' and k not in dummy}
    valor = groups['gh-valor.en.json']
    assert len(valor)==489
    assert set(valor)=={k for k in rows if '10255:'<=k<'10260:' and k not in dummy}
    friends = groups['gh-friends.en.json']
    assert len(friends)==683
    assert set(friends)=={k for k in rows if '10260:'<=k<'10268:' and k not in dummy}
    tips = groups['gh-tips.en.json']
    assert len(tips)==234 and set(tips)=={k for k in rows if k.startswith('10275:')}
    assert [k for k in tips if '⊂①' in tips[k]] == [k for k in tips if '⊂①' in rows[k]['jp']]
    reviewed = fallout | bonds | medals | honors | valor | friends | tips
    characters = []
    for name,start,stop,count in (
        ('ami',10356,10377,164),
        ('arisa',10380,10402,265),
        ('atsushi',10405,10425,191),
        ('aya',10428,10449,277),
        ('haruka',10453,10480,297),
        ('hazuki',10483,10504,245),  # Includes GT_HIDE guest arrivals.
        ('iwasaki',10507,10528,283),
        ('ko',10531,10555,248),
        ('maho',10558,10583,304),
        ('mibuya',10586,10607,218),
        ('mob',10607,10608,136),
        ('momo',10611,10629,261),
        ('noel',10632,10655,324),
        ('nozomi',10684,10713,268),
        ('penguin',10716,10727,226),
        ('renkou',10727,10728,125),
        ('ryoma',10731,10753,242),
        ('sato',10786,10804,253),
        ('seto',10807,10827,221),
        ('sora',10830,10853,350),
        ('sox',10853,10854,128),
        ('take',10857,10880,183),
        ('torao',10883,10908,421),
    ):
        scenes = groups[f'gt-{name}.en.json']
        assert len(scenes)==count,name
        assert set(scenes)=={k for k in rows if f'{start}:'<=k<f'{stop}:'} - header,name
        characters.extend(range(start,stop))
        reviewed.update(scenes)
    # The classroom event reuses the invitations and reluctant replies in CS114.
    classroom = sorted(k for k in rows if k.startswith('10121:'))
    for k,t in zip(sorted(groups['gt-renkou.en.json']),classroom[:69]+classroom[119:175],strict=True):
        assert rows[k]['jp']==rows[t]['jp'] and reviewed[k]==shipped[t],k
    def scene_pair(member):
        return [(rows[k]['jp'],reviewed[k]) for k in sorted(reviewed) if k.startswith(f'{member}:')]
    assert scene_pair(10748)==scene_pair(10749)
    sora = scene_pair(10841)
    assert sora[17:24] == sora[28:35]
    # Nozomi assembles eleven contributions into a duet and two reprises.
    def verse(member):
        return [reviewed[k].strip('▽"') for k in sorted(reviewed)
                if k.startswith(f'{member}:')]
    duet = verse(10705)[1:]
    assert verse(10704)[1:] == duet[:9]
    assert verse(10706) == duet[11:15] + duet[-2:]
    fragments = [(3,6),(0,4),(2,4),(2,4),(0,4),(0,3),(0,2),(3,5),(0,4),(1,4),(1,3)]
    assert duet == [line for n,(a,b) in enumerate(fragments,10693) for line in verse(n)[a:b]]
    assert verse(10876)[:2] == [duet[9],duet[10]+'...']
    # The solo version combines two lines and adds the platoon leader's interruption.
    pair,solo = verse(10903),verse(10904)
    shared = pair[:5] + pair[6:10] + [' '.join(pair[10:12])] + pair[12:]
    assert [s.strip('.!') for s in shared] == [s.strip('.!') for s in solo[:18]+solo[21:]]
    for k,s in reviewed.items():
        jp = rows[k]['jp']
        assert jp.startswith('/') == s.startswith('/'),k
        assert (jp.strip('▽。') in ('…','……')) == (s.strip('▽') in ('...','......')),k
        assert (jp.startswith('<'),jp.endswith('>▽')) == (s.startswith('<'),s.endswith('>▽')),k
    dialogue = news | holidays | reviewed
    values = shipped | dummy | dialogue
    widths = []
    for i in (*range(10210,10273),10275,*characters):
        d = slot(i)
        edits = []
        actors = []
        last = size = 0
        for k in sorted(k for k in values if k.startswith(f'{i}:')):
            r = rows[k]
            p = r['offset']
            before = r['jp'].encode('cp932')
            s = values[k]
            if k in dummy and len(actors)<4:
                if s.startswith('Look,'):
                    actors.append(int(d[:p].split(b'\r\n')[-2].strip(b',')))
            if k in dummy or k in dialogue:
                assert len(s)<=46,k
                if i in (10607,10719,10727):
                    tokens = re.compile({10607:r'%001[AB]',10719:r'%326[ABC]',10727:r'%924A'}[i])
                    assert tokens.findall(s)==tokens.findall(r['jp']),k
                    assert '%' not in tokens.sub('',s),k
                else:
                    assert '%' not in s,k
                widths.append((measured(s,*metrics)[1],k))
                size = size+1 if d[last:p]==b'\r\n\t' else 1
                assert size<=3,k
                # Preview only. The source and export keep their original waits.
                if k in PLAIN_WAITS:
                    s=add_wait(s)
                    assert len(s)<=46 and measured(s,*metrics)[1]<=526,k
                if '▽' in s:
                    size = 0
            edits.append((p,before,s.encode('cp932')))
            last = p+len(before)
        updated = rebuild(d,edits,False)
        if i == 10727:
            voices = [int(v) for v in re.findall(rb'(?m)^(\d+),',updated)]
            assert voices == [*range(1,16),*range(101,123)]*2
        if i >= 10275:
            labels = re.compile(rb'(?m)^[0-9]+:')
            original = labels.findall(d)
            assert original and len(set(original)) == len(original)
            if i == 10275:
                assert len(original)==77
            assert labels.findall(updated) == original
        else:
            assert actors==[9,12,13,15],(i,actors)
        delta = 0
        undo = []
        for p,src,dst in edits:
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        assert rebuild(updated,undo,False)==d
    assert max(widths)[0]<=526
    print('GH/GT',len(widths),'rows, widest',max(widths))
    return header


def staged_waits():
    # A conservative preview for three-line windows. Keep proposed pauses
    # separate from the approved translation and from retail wait tokens.
    ids = load(WORK/'ui/script-waits.json')
    assert ids==sorted(set(ids)) and len(ids)==104
    extra = load(WORK/'ui/war-log-waits.json')
    assert extra==sorted(set(extra)) and len(extra)==12 and not set(ids).intersection(extra)
    sunday = load(WORK/'ui/sunday-waits.json')
    assert sunday==['10087:0011e3']
    ids = sorted(ids+extra+sunday+['10163:003a21','10172:000373'])
    assert len(set(ids)|PLAIN_WAITS|WAITS)==133
    return ids

def staged_pages(rows,groups,metrics):
    for i,n in ((10170,228),(10171,211),(10172,225)):
        story_rows(rows,groups[f'reactions-{i-9868}.en.json'],{},metrics,{i:n})
    ids=staged_waits()
    preview = {}
    for name in ('war-log-origins','war-log-class','war-log-recovery',
                 'war-log-reputation','lovers-quarrel','war-log-command',
                 'war-log-suspicion','war-log-endings','crushes','complaints-and-pranks',
                 'praise-and-training','looks-and-reactions','rumors-and-company',
                 'idle-talk-and-cheers','taunting-the-leader','jealousy','encouragement',
                 'broom-and-charms','familiarity-and-mediation','spreading-rumors',
                 'lovers-and-startled-replies','sunday-invitations','walk-and-dinner'):
        preview.update(groups[name+'.en.json'])
    # S348A and S349A hold separate options, not four- and three-line speeches.
    for name in ('whereabouts','reactions-302','reactions-303','reactions-304'):
        preview.update(groups[name+'.en.json'])
    for k in sorted(groups['whereabouts.en.json'])[73:78]:
        assert measured(preview.pop(k),*metrics)[1]<=326
    data = slot(10061)
    for header,count in ((b'S348A:',4),(b'S349A:',3)):
        p = data.index(header)+len(header)+2
        for _ in range(count):
            assert data[p]==9
            s = preview.pop(f'10061:{p+1:06x}')
            assert measured(s,*metrics)[1]<=326
            p = data.index(b'\r\n',p)+2
    widest = (0,'')
    for k in ids:
        s = preview[k]
        assert '▽' not in s
        preview[k] = add_wait(s)
        value = re.sub('%001[ABC]',chr(0x3000)*7,preview[k]).replace('%001P','Inside Hangar')
        assert '%' not in value and len(value)<=46,(k,value)
        widest = max(widest,(measured(value,*metrics)[1],k))
    assert widest[0]<=526
    pages = 0
    seen = set()
    for i in sorted({int(k[:5]) for k in preview}):
        data = slot(i)
        by_offset = {rows[k]['offset']:k for k in preview if int(k[:5])==i}
        for a,b in split(data):
            p = a
            size = 0
            for line in data[a:b].split(b'\r\n'):
                key = by_offset.get(p+1) if line.startswith(b'\t') else None
                p += len(line)+2
                if not key:
                    size = 0
                    continue
                seen.add(key)
                if size==0:
                    pages += 1
                size += 1
                assert size<=3,(i,key)
                if '▽' in preview[key]:
                    size = 0
    assert seen==preview.keys(), sorted(preview.keys()-seen)[:10]
    print('Previewed',len(seen),'lines on',pages,'pages with',len(ids),'extra waits, widest edit',widest)

def guest_profiles(rows,groups,shipped,metrics):
    values = groups['guest-bios.en.json']
    data = slot(11022)
    display = {k for k,r in rows.items() if k.startswith('11022:')
               and data[r['offset']-1:r['offset']]==b'\t'}
    assert len(values)==421
    assert values.keys()==display-shipped.keys()
    # Corrupt adjective on the disc. Keep the recoverable clause pending
    # corroboration of the specific trait from a second source.
    assert values['11022:0088a9']=='Her personality changes.'
    edits,undo,widths = [],[],[]
    delta = 0
    for k in sorted(display & (values.keys()|shipped.keys())):
        p = rows[k]['offset']
        src = rows[k]['jp'].encode('cp932')
        text = values.get(k,shipped.get(k))
        dst = text.encode('ascii')
        if k in values:
            assert len(text)<=46 and not re.search(r'[\r\n\t]',text),k
            widths.append((measured(text,*metrics)[1],k))
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data
    for before,after in zip(data.split(b'\r\n'),result.split(b'\r\n'),strict=True):
        if not before.startswith(b'\t'):
            assert before==after
    assert max(widths)[0]<=526
    print('Guest profiles',len(values),max(widths))

def late_scenes(rows,groups,metrics):
    values = groups['late-scenes.en.json']
    counts = {10966:1,10969:1,11022:254,11024:3,11028:1,11041:2,11050:4,
              11054:10,11058:33,11060:1,11064:4,11065:1,11066:2,11067:45,
              11069:27,11070:11,11071:26,11117:25}
    command = re.compile(r'^(?:(?:voice|blackfade|bustup|goto|npc|face|wait|stop|destiny)\s|:|!|【\[(?:主人公|交際相手)\]】$)')
    keep,seen,widths = set(),set(),[]
    for i in sorted(counts.keys() | late_text.MEMBERS):
        data = slot(i)
        edits,undo = [],[]
        delta = n = 0
        for k in sorted(k for k in rows if k.startswith(f'{i}:')):
            r = rows[k]
            p,jp = r['offset'],r['jp']
            src = jp.encode('cp932')
            assert data[p:p+len(src)]==src,k
            prefix = data[data.rfind(b'\n',0,p)+1:p]
            if not prefix and command.match(jp):
                keep.add(k)
                n += 1
                continue
            if i not in late_text.MEMBERS:
                continue
            assert prefix==b'\t' or (not prefix and (i in late_text.TERMINALS or jp.startswith('【'))),k
            text = values[k]
            if '％' in jp:
                assert '20%' in text
                text = text.replace('20%','20％')
            rendered = late_text.render(k,jp,text)
            view = late_text.preview(rendered)
            assert max(map(len,view.splitlines()))<=46,k
            widths.append((measured(view,*metrics)[1],k))
            dst = rendered.encode('cp932')
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
            seen.add(k)
        assert n==counts.get(i,0),(i,n)
        result = rebuild(data,edits,False)
        assert rebuild(result,undo,False)==data,i
        for token in ('|','%s','【','】','{戦死者,0}','{軍事裁判,0}','Ω','ω'):
            t = token.encode('cp932')
            assert result.count(t)==data.count(t),(i,token)
    assert len(values)==107 and values.keys()==seen and max(widths)[0]<=526
    status = lambda i: [values[k] for k in sorted(values) if k.startswith(f'{i}:') and '%s' in values[k]]
    assert len(status(11013))==4 and status(11013)==status(11015)
    print('Late scenes',len(seen),'display lines',len(keep),'commands and labels',max(widths))
    return keep

def numeric_fields(rows):
    """Verify numeric data that coincidentally decodes as short CP932 text."""
    import struct
    from decimal import Decimal, localcontext
    from addresses import EE_FILE_BIAS
    data = (SRC/'SCPS_151.04').read_bytes()
    def word(i):
        return struct.unpack_from('<I',data,i)[0]
    # Reconstruct the math library's 66 radix-2^24 digits of 2/pi.
    with localcontext() as ctx:
        ctx.prec = 510
        a,b,t = Decimal(1),Decimal('0.5').sqrt(),Decimal('0.25')
        for j in range(10):
            mean = (a+b)/2
            t -= (1<<j)*(a-mean)**2
            a,b = mean,(a*b).sqrt()
        frac = 8*t/(a+b)**2
        for i in range(0x27ee38,0x27ef40,4):
            frac *= 1<<24
            assert int(frac)==word(i),hex(i)
            frac -= int(frac)
    offsets = {i for i in range(0x27ee38,0x27ef40,4) if f'ee:{i:06x}' in rows}
    assert len(offsets)==22
    assert struct.unpack_from('<dd',data,0x27e478)==(0.1,0.1)
    assert struct.unpack_from('<dd',data,0x27fff0)==(1e9,1e10)
    assert data[0x2730d0:0x2730d4]==b'PS2D'
    assert data[0x273134:0x27313c]==struct.pack('<ff',-0.4,-0.1)
    assert struct.unpack_from('<4i',data,0x26c6f0)==(500,2500,10000,-800)
    assert word(0x2779cc)==2500 and word(0x2779d0)==0x10002
    assert word(0x26c09c)==EE_FILE_BIAS+0x26bdb0
    offsets.update([0x27e478,0x27fff4,0x273134,0x26c6f4,0x2779cc,0x26c09c])
    for i,tag,value in [(0x26d700,b'B0',0.253),(0x26d8b0,b'G0',0.186),
                        (0x26d958,b'B0',0.253),(0x26de08,b'G2',0.221)]:
        p = word(i-4)-EE_FILE_BIAS
        assert data[p:p+3]==tag+b'\0' and data[i:i+4]==struct.pack('<f',value)
        offsets.add(i)
    for i in offsets:
        assert data.startswith(rows[f'ee:{i:06x}']['jp'].encode('cp932')+b'\0',i)
    return {f'ee:{i:06x}' for i in offsets}

def name_separators(rows):
    # The AQA routines use the same literal in a chara_name operation.
    # Preserve the delimiter so the Japanese source keys still split correctly.
    kept = set()
    for member,count in [(10178,1),(10180,2)]:
        data = slot(member)
        pattern = rb'chara_name\x00(?:\x9b\x14\x02\x00\x00){2}w\x80\x00\x00..Z\x01\x00\x00(\x81E)\x00w\x80\x00\x00..i\x80\x08\x00'
        hits = list(re.finditer(pattern,data,re.S))
        assert len(hits)==count
        for hit in hits:
            key = f'{member}:{hit.start(1):06x}'
            assert rows[key]['jp'].encode('cp932')==hit[1]
            assert rows[key]['kind']=='binary'
            kept.add(key)
    return kept

def check_substitutions(rows,translations):
    from build import controls, source_controls
    numbered = re.compile(r'%[0-9]{3}[A-Za-z]')
    token = re.compile(r'<[A-Za-z_][A-Za-z_0-9]*>')
    headings = {'10047:00011a':'<Date>', '10909:0000e1':'<Exams>',
                '10057:00083a':'<Meditate>', '10463:0000aa':'<Meanwhile>',
                '10085:000043':'<Sample>'}
    totals = Counter()
    for key,en in translations.items():
        jp = rows[key]['jp']
        source = Counter(x for x in source_controls(key,jp) if numbered.fullmatch(x))
        target = Counter(x for x in controls(en) if numbered.fullmatch(x))
        assert source == target, (key,source,target)
        totals.update(source)
        expected = Counter(token.findall(jp))
        actual = Counter(token.findall(en))
        if key in headings and en == headings[key]:
            assert not expected, key
            continue
        assert expected == actual, (key,expected,actual)
        totals.update(expected)
    print('Checked',sum(totals.values()),'angle-bracket and numbered substitutions')

def staff_roll(rows,groups,metrics):
    values = groups['staff-roll.en.json']
    keys = sorted(k for k in rows if k.startswith('11020:'))
    data = slot(11020)
    credit_info = load(WORK.parent/'docs/credit-readings.json')
    pending = credit_info['pending']
    assert sorted(map(int, credit_info['unverified_drafts'])) == pending
    keep = {keys[286],keys[320]}
    assert keep=={'11020:001a36','11020:001e03'}
    assert len(keys)==321 and len(values)==len(keys)-len(keep)-len(pending)
    assert values[keys[80]]=='Hiroshi Iwai (E-Game)'
    assert values[keys[89]]=='Kenichi Moriguchi'
    assert values[keys[84]]=='Kazumi Kusafuka (Assemblent)'
    assert values[keys[241]]=='Yuko Kitai'
    assert values[keys[245]]=='Yasushi Fukuya'
    assert values[keys[251]]=='Atsushi Katou'
    assert values[keys[141]]=='Masanori Takano'
    assert values[keys[271]]=='Akitaka Ito'
    assert values[keys[39]]==values[keys[42]]=='Kensuke Suzuki'
    assert values[keys[93]]==values[keys[121]]=='Tomohisa Ozawa'
    assert values[keys[57]]=='Keiichi Hayashi'
    assert values[keys[59]]==values[keys[122]]=='Setsu Fukugawa'
    assert values[keys[98]]==values[keys[123]]=='Sachiko Hirabaru'
    assert values[keys[45]]=='Kazunori Morisawa'
    assert values.keys()==set(keys)-keep-{keys[i] for i in pending}
    names = {r['en'] for r in load(WORK/'glossary/characters.json')['characters']}
    assert {values[k].split(' - ')[0] for k in keys[192:213]}==names-{'Hard-Boiled Penguin'}
    assert all(' - ' not in values[k] for k in keys[213:230])
    edits,undo,widths = [],[],[]
    delta = 0
    seen = {}
    for k in keys:
        p,jp = rows[k]['offset'],rows[k]['jp']
        src = jp.encode('cp932')
        assert data[p-2:].startswith(b'\r\n'+src+b'\r\n'),k
        if k not in values:
            continue
        text = values[k]
        assert seen.setdefault(jp,text)==text,k
        assert not re.search(r'[\r\n\t]',text)
        dst = text.encode('cp932')
        widths.append((measured(text,*metrics)[1],k))
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data
    replacements = {src:dst for _,src,dst in edits}
    for before,after in zip(data.split(b'\r\n'),result.split(b'\r\n'),strict=True):
        assert replacements.get(before,before)==after
    assert max(widths)[0]<=526
    print('Staff roll',len(values),max(widths))
    return keep

def look_fields(rows,values,metrics):
    kept = set()
    for member,fields in [(283,['label']*5),(10189,list('ABCDEFGH')),(11021,['name']),
                          (739,['name']*7),(10338,['face']*18)]:
        data = slot(member)
        keys = sorted(k for k,r in rows.items() if k.startswith(f'{member:05}:')
                      and (k in values or (member==739 and r['kind']=='field.name')
                           or (member==10338 and r['kind']=='field.face')))
        edits,undo,delta = [],[],0
        for k,field in zip(keys,fields,strict=True):
            r = rows[k]
            p = r['offset']
            assert r['kind']=='field.'+field
            assert data[data.rfind(b'\n',0,p)+1:p].strip()==field.encode()
            src = r['jp'].encode('cp932')
            assert data[p:p+len(src)]==src
            if member==739:
                assert b'tim2' in data[p:p+100]
                kept.add(k)
            elif member==10338:
                assert re.fullmatch(r'= \S+;',r['jp'])
                kept.add(k)
            else:
                dst = values[k].encode('ascii')
                assert measured(values[k],*metrics)[1]<=240
                assert not re.search(rb'[#\t\r\n]',dst)
                edits.append((p,src,dst))
                undo.append((p+delta,dst,src))
                delta += len(dst)-len(src)
        if edits:
            assert rebuild(rebuild(data,edits,False),undo,False)==data
    assert len(values)==14 and len(kept)==25
    return kept


def compiled_conditions(rows,values):
    import compiled
    kept=set()
    for bank in (10177,10178,10180,10181):
        data=slot(bank)
        for i,p,_ in compiled.sections(data,bank):
            k=f'{bank}:{4*i:06x}'
            if k in rows:
                assert rows[k]['kind']=='binary' and rows[k]['offset']==4*i
                assert p.to_bytes(4,'little').split(bytes(1))[0]==rows[k]['jp'].encode('cp932')
                kept.add(k)
    assert len(kept)==27
    refs=load(TR/'reference/compiled-conditions.en.json')
    assert len(refs)==358 and len(values)==3 and not refs.keys()&values.keys()
    assert all(t and t.isascii() and t.isprintable() for t in refs.values())
    uses=Counter()
    for _,a,b in compiled.sections(data,10181):
        ts=compiled.parse(data[a:b],condition=True)
        for j,t in enumerate(ts):
            k=f'10181:{a+ts[t.source].offset+4:06x}'
            if k not in rows:
                continue
            assert t.value==rows[k]['jp'].encode('cp932') and t.opcode in (90,92)
            printed=j>=2 and ts[j-2].value==b'print' and not ts[j-1].value
            assert k in (values if printed else refs)
            uses[k]+=1
    assert uses.keys()==refs.keys()|values.keys() and sum(uses.values())==447
    changes=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('ascii')) for k,t in values.items()]
    patched=compiled.rebuild_bank(data,10181,changes)
    compiled.verify_bank(data,patched,10181,changes)
    return kept|refs.keys()


def social_choices(rows,values,logs,metrics):
    import compiled
    assert len(values)==24
    src=slot(10178)
    edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('ascii'))
           for k,t in (values|logs).items() if k.startswith('10178:')]
    assert len(edits)==36
    rebuilt=compiled.rebuild_bank(src,10178,edits)
    compiled.verify_bank(src,rebuilt,10178,edits)
    for ix,a,b in compiled.sections(rebuilt,10178):
        if ix not in (11,15,121):
            continue
        ts=compiled.parse(rebuilt[a:b])
        if ix==11:
            assert ts[47].value!=ts[54].value==b'Karaoke'
            assert ts[349].value==ts[98].value==b'Enka'
            for j in (58,68,78,88,98):
                assert measured((ts[j].value+ts[271].value).decode(),*metrics)[1]<=526
        if ix==15:
            assert ts[978].value==b'first_name' and ts[983].value==b'chara'
            assert measured('Shimashima'+ts[984].value.decode(),*metrics)[1]<=526
        if ix==121:
            assert ts[56].value==ts[116].value and ts[62].value==ts[422].value


def compiled_actions(rows,inserts,all_values,metrics):
    import compiled
    import result_labels as rl
    parameters=load(TR/'reference/result-keys.en.json')
    terms={rows[k]['jp']:all_values[k] for k in rl.KEYS+rl.EXTRA}
    assert len(parameters)==129 and all(terms[rows[k]['jp']]==t for k,t in parameters.items())
    calls=Counter()
    windows=set()
    labels=load(TR/'reference/compiled-actions.en.json')
    assert len(labels)==472 and len(inserts)==16
    assert all(t and t.isascii() and t.isprintable() for t in labels.values())
    ops=set(b"""set_para_eva set_para del_cau_chr set_cau_chr move bup_chr move2
                general_deed2 motion general_deed general_deed_eva voice get_locator
                set_para_dir put del_cau free_req set_cau npc_walk set_eva_dir
                set_para_des npc_set_event del_item npc_chinjou get_item w_bup_chr set_bg""".split())
    seen=Counter()
    displayed=Counter()
    for bank in (10177,10178,10180):
        data=slot(bank)
        if bank==10177:
            edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('cp932'))
                   for k,t in all_values.items() if k.startswith('10177:')]
            compiled.verify_bank(data,compiled.rebuild_bank(data,bank,edits),bank,edits)
        for ix,a,b in compiled.sections(data,bank):
            ts=compiled.parse(data[a:b])
            def key(j):return f'{bank}:{a+ts[ts[j].source].offset+4:06x}'
            edited={j for j,t in enumerate(ts) if j==t.source and key(j) in inserts}
            copies=compiled.display_copies(bank,ix,ts,edited)
            def visit(j,command=None):
                t=ts[j]
                if t.opcode==105:command=t.value
                k=key(j)
                if k in parameters:
                    assert t.value==rows[k]['jp'].encode('cp932')
                    calls[command]+=1
                    if command in (b'param_win',b'param_win_chr'):windows.add(k)
                if k in labels:
                    assert command in ops and t.value==rows[k]['jp'].encode('cp932')
                    seen[k]+=1
                if k in inserts and (j in copies or t.source not in copies.values()):
                    if command==b'talk':
                        assert ix==79 and (j,t.source) in compiled.talk_speakers(ts)
                        assert inserts[k]=='Haruka Yoshida'
                    else:
                        assert command in (b'title',b'set_txtchg',b'yes_no')
                    assert measured(inserts[k],*metrics)[1]<=234
                    displayed[k]+=1
                j+=1
                for _ in range(t.argument):j=visit(j,command)
                return j
            assert visit(0)==len(ts)
    assert seen.keys()==labels.keys() and sum(seen.values())==1729
    assert displayed.keys()==inserts.keys() and sum(displayed.values())==22
    assert windows==parameters.keys()
    assert calls=={b'set_para':391,b'param_win_chr':135,b'param_win':121,b'set_para_dir':3}
    return labels.keys()|parameters.keys()


def box_lunches(rows,values,all_values,metrics):
    import compiled
    items={r['jp']:r['en'] for r in load(WORK/'glossary/items.json')['items']}
    expected=set()
    for bank in (10178,10180):
        src=slot(bank)
        for ix,a,b in compiled.sections(src,bank):
            if (bank,ix) not in compiled.LUNCH:continue
            ts=compiled.parse(src[a:b])
            sites=compiled.lunch_sites(ts,compiled.LUNCH[bank,ix])
            for j in set(sites.values()):
                k=f'{bank}:{a+ts[j].offset+4:06x}'
                assert values[k]==items[rows[k]['jp']] and measured(values[k],*metrics)[1]<=234
                expected.add(k)
        # The training order check already rebuilds all of bank 10180.
        if bank==10178:
            edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('cp932'))
                   for k,t in all_values.items() if k.startswith('10178:')]
            compiled.verify_bank(src,compiled.rebuild_bank(src,bank,edits),bank,edits)
    assert len(expected)==20 and expected==values.keys()


def training_orders(rows,values,all_values,metrics):
    import compiled
    src=slot(10180)
    _,a,b=next(s for s in compiled.sections(src,10180) if s[0]==3)
    ts=compiled.parse(src[a:b])
    assert {f'10180:{a+ts[j].offset+4:06x}' for j in compiled.ORDER_MENU}==values.keys()
    assert all(measured(t,*metrics)[1]<=234 for t in values.values())
    edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('cp932'))
           for k,t in all_values.items() if k.startswith('10180:')]
    rebuilt=compiled.rebuild_bank(src,10180,edits)
    compiled.verify_bank(src,rebuilt,10180,edits)
    old,new=program(src,91),program(rebuilt,91)
    starts=[j for j,t in enumerate(old) if t.opcode==105 and t.value==b'select5']
    assert len(starts)==36
    unmatched=[]
    for u,w in zip(starts[::2],starts[1::2]):
        end=next(j for j in range(w,len(old)) if old[j].value==b'time_list')
        options=[j+n for j in (u,w) for n in range(7,16,2)]
        tests=[j+1 for j in range(w,end) if old[j].value==b'select_str' and old[j+1].opcode==90]
        assert len(tests)==10 and len({new[j].value for j in options})==10
        assert all(new[j].value.isascii() for j in options+tests)
        for j in tests:
            matches=[x for x in options if old[x].value==old[j].value]
            assert matches==[x for x in options if new[x].value==new[j].value]
            if not matches:unmatched.append(j)
    assert unmatched==[869,5548,5584,5604,5608,7270]


def result_aliases(rows,values,metrics):
    import result_labels as rl
    aliases=load(TR/'result-labels.en.json')|{k:values[k] for k in rl.EXTRA+rl.EVENT}
    original=(SRC/'SCPS_151.04').read_bytes()
    elf=bytearray(original)
    rl.install(elf,aliases)
    rl.verify(original,elf,aliases)
    assert all(measured(t.ljust(12),*metrics)[1]<=144 for t in aliases.values())
    for k in aliases:
        assert elf.startswith(rows[k]['jp'].encode('cp932')+bytes(1),int(k[3:],16))
    terms={rows[k]['jp']:label for k,label in aliases.items()}
    refs=load(TR/'reference/event-parameters.en.json')
    assert len(refs)==15
    refs.update(load(TR/'reference/event-result-keys.en.json'))
    assert len(refs)==25
    deeds=0
    for k,label in refs.items():
        r=rows[k]
        data=slot(int(k[:5]))
        p=r['offset']
        prefix=data[data.rfind(b'\n',0,p)+1:p].strip()
        assert data[p:].startswith(r['jp'].encode('cp932')+b'"')
        if prefix==b'deed = "':
            assert k.startswith('10910:') and b'general_deed_eva("act", deed,' in data
            deeds+=1
        else:
            assert prefix.startswith(b'param_win_chr(') and terms[r['jp']]==label
    assert deeds==3
    return set(refs)


def compiled_lookups(rows,prints):
    import compiled
    labels=load(TR/'reference/compiled-lookups.en.json')
    assert len(labels)==856 and len(prints)==11
    assert all(t and t.isascii() and t.isprintable() for t in labels.values())
    allowed=set(b"""param flag eva cau loc chr locator cau_param have item_name place
                    name skillName paramName bup_chr voice get_item del_item move
                    set_para set_cau del_cau set_bg""".split())
    uses=Counter()
    sites=0
    for bank in (10177,10178,10180):
        src=slot(bank)
        edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('ascii'))
               for k,t in prints.items() if k.startswith(str(bank)+':')]
        positions={p for p,_,_ in edits}
        for ix,a,b in compiled.sections(src,bank):
            ts=compiled.parse(src[a:b])
            edited={j for j,t in enumerate(ts) if a+t.offset+4 in positions}
            copies=compiled.display_copies(bank,ix,ts,edited)
            assert set(copies.values())==edited
            sites+=len(copies)
            for j,t in enumerate(ts):
                k=f'{bank}:{a+ts[t.source].offset+4:06x}'
                if k not in labels:continue
                assert t.value==rows[k]['jp'].encode('cp932') and t.opcode in (90,92)
                assert j>=2 and (ts[j-1].value or ts[j-2].value) in allowed
                uses[k]+=1
        patched=compiled.rebuild_bank(src,bank,edits)
        compiled.verify_bank(src,patched,bank,edits)
    assert sites==17 and uses.keys()==labels.keys() and sum(uses.values())==1788
    return set(labels)


def meal_scenes(rows):
    refs=load(TR/'reference/meal-scenes.en.json')
    counts=Counter()
    seen=set()
    background=0
    for bank in (10178,10180):
        data=slot(bank)
        for ix,a,b in sections(data,bank):
            if ix not in ((8,77) if bank==10178 else (8,77,98,119)):continue
            ts=parse(data[a:b])
            names={b'menu'} if ix==98 else {b'a_hannou',b'b_hannou'} if ix==119 else {b'pc_menu_str',b'npc_menu_str'}
            for j,t in enumerate(ts):
                if t.value in names and ts[j-1].opcode==20:
                    command=next(u for u in reversed(ts[:j]) if u.opcode==105)
                    assert command.value==b'change_bg'
                    background+=1
                k=f'{bank}:{a+ts[t.source].offset+4:06x}'
                if k not in refs:continue
                assert t.value==rows[k]['jp'].encode('cp932')
                context=ts[j-1].value
                if context==b'chk_num':
                    assert ts[j-3].value==b'npc_menu_str'
                else:assert context in names and ts[j-2].opcode==155
                counts[context]+=1
                seen.add(k)
    assert seen==refs.keys() and len(refs)==37 and background==45
    assert counts=={b'pc_menu_str':36,b'npc_menu_str':32,b'chk_num':20,
                    b'menu':6,b'a_hannou':7,b'b_hannou':7}
    return seen


def scene_tables(rows,translations,metrics):
    data=slot(10180)
    refs={}
    for ix,a,b in sections(data,10180):
        if ix not in (75,115,119,123):continue
        ts=parse(data[a:b])
        key=lambda j:f'10180:{a+ts[ts[j].source].offset+4:06x}'
        def keep(j,label):
            k=key(j)
            assert rows[k]['jp'].encode('cp932')==ts[j].value
            refs[k]=label
        roles=['Heroine','Friend','Ally 0','Ally 1']+[f'Mechanic {i}' for i in range(4)]
        if ix==75:
            assert ts[4].value==b'chara_table' and ts[4].argument==11
            assert ts[37].source==ts[45].source==4 and ts[40].source==15
            for j,s in enumerate(roles+['Teacher','Animal','None'],5):keep(j,s)
        if ix==123:
            assert ts[4].value==b'member' and ts[4].argument==9
            assert all(ts[42+9*i].source==4 for i in range(9))
            for j,s in enumerate(['Player']+roles,5):keep(j,s)
            assert [ts[j-1].value for j,t in enumerate(ts) if t.source==936]==[b'',b'penalty1',b'',b'penalty1']
            keep(936,'None')
        if ix==115:
            assert ts[4].value==b'socks_list' and ts[4].argument==23 and not ts[27].value
            assert all(t.source not in range(4,28) for t in ts[28:])
            inv={rows[k]['jp']:v for k,v in translations.items() if k.startswith('10199:')}
            for j in range(5,27):keep(j,inv[rows[key(j)]['jp']])
        if ix==119:
            assert ts[490].value==b'des_tbl' and ts[579].value==b'val_tbl'
            origins=set()
            for j in [*range(778,1006,12),1005]:
                assert ts[j].value==b'wadai'
                q=j+2 if j==1005 else j+3
                assert ts[q].value==b'set_txtchg' and ts[q+2].value==b'%170A'
                label=translations[key(q+4)]
                line=translations['10032:0018c2'].replace('%170A',label)
                assert line.isascii() and measured(line,*metrics)[1]<=526
                keep(j+1,label)
                origins.add(ts[j+1].source)
            assert len(origins)==20
            uses=[i for i,t in enumerate(ts) if t.source in origins]
            assert len(uses)==100 and all(490<i<740 or ts[i-1].value==b'wadai' for i in uses)
    assert len(refs)==63
    return refs

def software_rewards(rows,values,translations,metrics):
    from dataclasses import replace
    import compiled
    inv={rows[k]['jp']:t for k,t in translations.items() if k.startswith('10199:')}
    data=slot(10180)
    _,a,b=next(x for x in sections(data,10180) if x[0]==89)
    ts=parse(data[a:b])
    key=lambda j:f'10180:{a+ts[j].offset+4:06x}'
    assert values.keys()=={key(j) for j in compiled.REWARD_KEYS}
    edits={j:values[key(j)].encode('ascii') for j in compiled.REWARD_KEYS}
    for j in compiled.REWARDS:
        s=inv[ts[j].value.decode('cp932')]
        assert s==('Virtual Pet' if j==885 else values[key(j)])
        msg=translations['10053:0000d8'].replace('%321A',s)
        assert measured(msg,*metrics)[1]<=526
    new=parse(compiled.reward_program(ts,edits))
    compiled.verify_rewards(ts,new,edits)
    for j in (777,781,954,993):
        bad=new.copy()
        bad[j]=replace(new[j],value=b'wrong')
        try:compiled.verify_rewards(ts,bad,edits)
        except AssertionError:pass
        else:raise AssertionError(j)


def requisition_keys(rows,translations):
    d=slot(10177)
    _,a,b=next(x for x in sections(d,10177) if x[0]==88)
    ts=parse(d[a:b])
    def key(j):
        k=f'10177:{a+ts[j].offset+4:06x}'
        assert ts[j].source==j and rows[k]['jp'].encode('cp932')==ts[j].value
        return k
    inv={rows[k]['jp']:v for k,v in translations.items() if k.startswith('10199:')}
    assert ts[107].value==b'flag' and ts[109].source==75
    assert ts[113].value==b'npc_chinjou' and ts[117].source==81
    refs={key(75):'Promotion',key(81):'Equipment'}
    for n,j in enumerate((4,12,20,28)):
        assert ts[j].value==f'skillv{3-n}_list'.encode()
        assert ts[j+4].value==f'skillv{3-n}_data'.encode()
        for p in range(j+1,j+4):refs[key(p)]=inv[rows[key(p)]['jp']]
    assert len(refs)==14 and not refs.keys()&translations.keys()
    assert refs==load(TR/'reference/requisition-keys.en.json')
    return set(refs)

def event_lookups(rows,translations):
    refs={}
    for bank in (10177,10178,10180):
        d=slot(bank)
        for ix,a,b in sections(d,bank):
            if ix not in {10177:{59,85,86},10178:{7,13,51,52,76,77,79,80,81,82},
                          10180:{0,1,4,7,51,52,70,71,72,77,80,92,103,104,106,107,108,111,115,125,127,129,133,134,136,140}}[bank]:continue
            ts=parse(d[a:b])
            def record(j,previous,en):
                t=ts[j]
                k=f'{bank}:{a+t.offset+4:06x}'
                assert t.source==j and rows[k]['jp'].encode('cp932')==t.value
                assert next(u.value for u in reversed(ts[:j]) if u.value)==previous.encode(),(ix,j)
                refs[k]=en
            if bank==10177:
                if ix==59:record(31,'chr','Player')
                else:record(47,'place','Behind Gym')
                continue
            if ix==7:
                p,q,r=(1153,1182,2415) if bank==10178 else (1265,1294,2524)
                record(p,'skillName','Experience')
                record(q,'param','Genius')
                record(r,'skillpara','Good Luck')
            if ix in (51,52):
                record({10178:{51:338,52:53},10180:{51:202,52:85}}[bank][ix],'place1','Behind School')
            if ix in (80,104):
                j=3435 if bank==10178 else (3009 if ix==80 else 4140)
                record(j,'king_chara','Hazuki Yamaguchi')
                assert ts[j+60-1].value==b'chara_a' and ts[j+61].value==b'chara_b'
                assert ts[j+85].value==b'talk' and ts[j+90].value==b'chara_name'
            if bank==10178:
                if ix in (13,76):record(25 if ix==13 else 44,'chr','Player')
                if ix in (77,79,80,81,82):record({77:77,79:105,80:78,81:44,82:37}[ix],'bup_chr','Player')
                continue
            if ix in (0,1):
                j=1101 if ix==0 else 874
                assert any(t.value==b'zone' for t in ts[j-8:j])
                record(j,'0','After School')
            if ix in (4,7,133,134):record({4:471,7:1115,133:56,134:156}[ix],'chr','Player')
            if ix==133:record(63,'chr','Teacher')
            if ix in (70,71,72):
                j={70:163,71:303,72:174}[ix]
                for n,name in enumerate(('Maho Suzuki','Naoya Sato') if ix==72 else ('Naoya Sato','Arisa Watanabe')):
                    record(j+n*9,'chara_name',name)
            if ix==77:
                assert any(t.value==b'del_item' for t in ts[1933:1940])
                record(1940,'item_name','Player')
            if ix==92:
                record(2402,'bg_str',"Player's Room (F)")
                record(2411,'bg_str',"Player's Room (M)")
            if ix in (103,106):
                inv={rows[k]['jp']:v for k,v in translations.items() if k.startswith('10199:')}
                for j in ((112,) if ix==103 else (223,243,263)):
                    record(j,'failure_item' if ix==103 else 'have',inv[ts[j].value.decode('cp932')])
            if ix in (107,108):record(564 if ix==107 else 566,'move_name','Behind School 2')
            if ix==111:
                assert ts[96].value==b'bup_chr' and ts[99].value==ts[127].value==b'cast1'
                record(41,'cast1','Commanding Officer')
            if ix==115:
                record(158,'SHOKUDO','School Roof')
                record(194,'SIM','Infirmary')
            if ix in (125,127,134):record({125:48,127:339,134:36}[ix],'plase_name','Downtown')
            if ix==125:
                record(186,'act','Michiya Noguchi')
                record(203,'name','Shion Ryuzoji')
            if ix==129:
                record(283,'family_name','Kojima')
                record(289,'family_name','Makihara')
            if ix in (136,140):
                assert [ts[i].value for i in (136,138,139,142)]==[b'place_name',b'select_str',b'move_auto',b'place_name']
                for j,name in zip((39,43,56,72),('Fast Food','Cafe','Local Eatery','Cafeteria')):
                    assert all(ts[n-1].value==b'select_str' for n,t in enumerate(ts) if t.source==j)
                    record(j,'select_str',name)
    assert not refs.keys()&translations.keys()
    assert refs==load(TR/'reference/event-lookups.en.json')
    return set(refs)

def lesson_tables(rows,translations,metrics):
    import build,charm_labels,compiled,result_labels as rl
    from dataclasses import replace
    refs={}
    names={rows[k]['jp']:translations[k] for k in rl.KEYS+rl.EXTRA+rl.EVENT}
    inv={rows[k]['jp']:v for k,v in translations.items() if k.startswith('10199:')}
    data=slot(10180)
    def program(bank,ix):
        buf=data if bank==10180 else slot(bank)
        _,a,b=next(x for x in sections(buf,bank) if x[0]==ix)
        ts=parse(buf[a:b])
        def key(j):
            assert ts[j].source==j
            k=f'{bank}:{a+ts[j].offset+4:06x}'
            assert rows[k]['jp'].encode('cp932')==ts[j].value
            return k
        return ts,key
    ai,ak=program(10177,124)
    day,dk=program(10180,124)
    assert day[1512].value==b'param_win' and ai[282].value==b'skillName'
    for j in (5,6,7,8,9,11,12,13,14,18,20,21,24,31,35):
        assert ai[j].value==day[j].value
        refs[ak(j)]=translations[dk(day[j].source)]
    for key,indices in [(ak,range(41,45)),(dk,(41,42,43,44,1228,1268,1357,1470,1480))]:
        for j in indices:refs[key(j)]=names[rows[key(j)]['jp']]
    refs[dk(185)]='Player'
    refs[dk(1134)]='Animal'
    assert translations[dk(2277)]==', '
    tv,key=program(10180,114)
    for j in (1256,1293,1330,1404,1441):
        assert tv[j-1].value==b'skill_name'
        refs[key(j)]=names[rows[key(j)]['jp']]
    skills,key=program(10177,91)
    assert skills[242].value==b'skillName'
    skill_names='Housework|Vehicles|Aviation|Maintenance|Administration|Staff Work|Leadership|Intelligence|Medicine|Development|Attunement|Military Music|Speech|Melee|Marksmanship|Artillery|Second Sight|Discretion'
    for j,en in zip((35,67,70,73,79,82,85,88,94,100,106,112,115,118,124,127,133,139),skill_names.split('|'),strict=True):
        refs[key(j)]=en
    pets,key=program(10177,106)
    assert (pets[4].value,pets[17].value)==(b'esa_tbl',b'drug_tbl')
    for j in (*range(5,17),*range(18,22)):refs[key(j)]=inv[rows[key(j)]['jp']]
    labels=charm_labels.labels(rows,translations)
    for ix,items in labels.items():
        ts,key=program(10180,ix)
        for j in {141:(70,202),142:(64,),143:(37,41,45,60,64,68)}[ix]:
            refs[key(j)]=inv[rows[key(j)]['jp']] if ix==143 else charm_labels.STATS[ix][j]
        test=parse(charm_labels.rewrite(ix,ts,items))
        p=next(i for i,t in enumerate(test) if t.value==items[0][1])
        test[p]=replace(test[p],value=b'wrong')
        try:charm_labels.restore(ix,ts,test,items)
        except AssertionError:pass
        else:raise AssertionError(('bad substitution accepted',ix))
    # The longer destination menus list the botanical garden before the zoo.
    for ix,start,step,count,first in ((125,317,29,8,1015),(127,524,21,5,807),(134,983,19,7,1350)):
        ts,key=program(10180,ix)
        tickets=[j for j,t in enumerate(ts) if t.value==b'ticket_name']
        assert tickets[:count]==list(range(first,first+20*count,20))
        for n,j in enumerate(tickets[:count]):
            origin=start+({4:5,5:4}.get(n,n) if count>5 else n)*step
            assert ts[j+1].source==origin and ts[origin-2].value==b'have'
            refs[key(origin)]=inv[rows[key(origin)]['jp']]
        assert [ts[j-3].value for j in tickets[count:]]==[b'have',b'del_item']*2
    for ix,indices in ((90,(35,77,83,89,95)),(92,(43,49,55,61))):
        ts,key=program(10177,ix)
        assert ts[106].value==b'paramName' and any(t.value==b'npc_AI' for t in ts)
        for j in indices:
            refs[key(j)]={35:'Max Stamina',77:'Max Energy'}.get(j) or names[rows[key(j)]['jp']]
    assert refs==load(TR/'reference/lesson-tables.en.json')|load(TR/'reference/ticket-training.en.json')
    assert not refs.keys()&translations.keys()
    edits=[]
    for k,en in translations.items():
        if not k.startswith('10180:'):continue
        r=rows[k]
        if '％' in r['jp']:en=re.sub(r'(?<=\d)%(?!\d{3}[A-Za-z])','％',en)
        edits.append((r['offset'],r['jp'].encode('cp932'),en.encode('cp932')))
    new=compiled.rebuild_bank(data,10180,edits,labels)
    compiled.verify_bank(data,new,10180,edits,labels)
    build.class_widths(new,translations,{},*metrics)
    with build.original().open('rb') as f:x=build.archive(f)[10180]
    packed=build.payload(x,new)
    x.length=len(new)
    assert len(packed)==184320 and build.unpack(packed,x)==new
    return set(refs)

def collection_menu(rows,values,translations,metrics):
    from dataclasses import replace
    import compiled
    data=slot(10180)
    refs=load(TR/'reference/collection-cast.en.json')
    inventory={rows[k]['jp']:t for k,t in translations.items() if k.startswith('10199:')}
    assert len(values)==23 and len(refs)==23
    _,a,b=next(x for x in sections(data,10180) if x[0]==150)
    ts=parse(data[a:b])
    key=lambda i:f'10180:{a+ts[i].offset+4:06x}'
    assert refs.keys()=={key(i) for i in (*range(28,50),1707)}
    assert ts[1134].source==27 and ts[1138].value==b'chr' and ts[1140].value==b'name'
    assert all(ts[i-3].value==b'bup_chr' for i in (1721,1774,1816))
    labels=[values[key(i)] for i in range(5,27)]
    assert len(set(labels))==22
    for i,t in enumerate(labels,5):
        assert t==inventory[rows[key(i)]['jp']] and measured(t,*metrics)[1]<=208
        msg=translations[key(543)]+t+translations[key(545)]
        assert measured(msg,*metrics)[1]<=526
    assert values['10180:024a07']==' it is!'
    assert all(translations[k]==values['10180:024a07'] for k in translations
               if k.startswith(('10178:','10180:')) and rows[k]['jp']==rows['10180:024a07']['jp'])
    edits={i:translations[key(i)].encode('cp932') for i in range(len(ts)) if key(i) in translations}
    new=parse(compiled.sock_program(ts,edits))
    compiled.verify_socks(ts,new,edits)
    for j in (1098,1103,1276):
        damaged=new.copy()
        damaged[j]=replace(new[j],value=b'wrong')
        try:compiled.verify_socks(ts,damaged,edits)
        except AssertionError:pass
        else:raise AssertionError(j)
    return set(refs)


def compiled_parameters(rows,translations):
    import result_labels as rl
    labels=load(TR/'reference/compiled-parameters.en.json')
    aliases={rows[k]['jp']:translations[k] for k in rl.KEYS+rl.EXTRA+rl.EVENT}
    allowed=set(b"""param set_para set_para_eva del_cau_chr cau eva cau_param
        set_para_dir type set_cau_chr best del_cau set_eva_dir desire set_para_des
        hp param_rate flag worst cau_pram set_cau human general_deed""".split())
    uses=Counter()
    windows=Counter()
    for bank in (10177,10178,10180):
        data=slot(bank)
        for _,a,b in sections(data,bank):
            ts=parse(data[a:b])
            for j,t in enumerate(ts):
                k=f'{bank}:{a+ts[t.source].offset+4:06x}'
                if k not in labels:continue
                assert t.value==rows[k]['jp'].encode('cp932') and t.opcode in (90,92)
                for i in range(j-1,max(-1,j-16),-1):
                    if ts[i].opcode in (105,121):break
                    assert ts[i].opcode in (22,20,90,92,119,124,91),k
                else:raise AssertionError(k)
                cmd=ts[i].value
                if cmd in (b'param_win',b'param_win_chr'):
                    assert aliases[rows[k]['jp']]==labels[k]
                    windows[cmd]+=1
                else:assert cmd in allowed,(k,cmd)
                uses[k]+=1
    assert len(labels)==145 and uses.keys()==labels.keys() and sum(uses.values())==676
    assert windows=={b'param_win':23,b'param_win_chr':6}
    return set(labels)


def command_headers(rows):
    import struct
    kept=set()
    for bank,n in ((10179,152),(10182,5)):
        data=slot(bank)
        assert struct.unpack_from('<I',data)[0]==n
        offsets=struct.unpack_from(f'<{n}I',data,4)
        assert offsets[0]==4+4*n and list(offsets)==sorted(set(offsets))
        assert all(re.match(rb'cs\d{3}\0',data[p:p+8]) for p in offsets)
        for k,r in rows.items():
            if not k.startswith(f'{bank}:'):continue
            p=r['offset']
            if p<offsets[0]:
                assert p%4==0 and 4<=p and len(r['jp'].encode('cp932'))==2
            elif p+2 in offsets:
                assert data[p:p+7]==r['jp'].encode('cp932')
            else:continue
            kept.add(k)
    assert len(kept)==27
    return kept


def compiled_nontext(rows):
    # A two-byte reference can form a CP932 pair across an opcode boundary.
    keys={f'{bank}:{p:06x}' for bank,positions in (
        (10178,(0x29e37,0x3172b,0x31a0f,0x3216b,0x3244b,0x34f96)),
        (10180,(0x6066,0x50d13,0x7179e,0x772c2,0x87e3f,0x87fea,0x88614,0xc466f,0xc48b9))
    ) for p in positions}
    found=set()
    for bank in (10178,10180,10183):
        data=slot(bank)
        for _,a,b in sections(data,bank):
            targets=[k for k in keys if k.startswith(str(bank)+':') and a<=rows[k]['offset']<b]
            if not targets and bank!=10183:continue
            ts=parse(data[a:b],condition=bank==10183)
            for j,t in enumerate(ts):
                k=f'{bank}:{a+t.offset+4:06x}'
                if k in targets:
                    assert t.flags&128 and t.source<j and ts[j+1].offset==t.offset+6
                    assert len(rows[k]['jp'].encode('cp932'))>2
                    found.add(k)
                if bank==10183 and t.value=='主人公'.encode('cp932'):
                    assert ts[j-1].value==b'chr' and ts[j+1].value==b'name'
                    found.add(f'{bank}:{a+ts[t.source].offset+4:06x}')
    assert found==keys|{'10183:00035d','10183:000417'}
    return found


def compiled_speakers(rows,labels,metrics):
    import compiled
    refs=load(TR/'reference/compiled-comparisons.en.json')
    assert len(refs)==221 and len(labels)==21
    assert all(t and t.isascii() for t in refs.values())
    uses=Counter()
    calls=Counter()
    for bank in (10177,10178,10180):
        src=slot(bank)
        edits=[]
        for ix,a,b in compiled.sections(src,bank):
            ts=compiled.parse(src[a:b])
            for j,t in enumerate(ts):
                k=f'{bank}:{a+ts[t.source].offset+4:06x}'
                if k in refs:
                    assert ts[j+1].opcode==8 and t.value==rows[k]['jp'].encode('cp932')
                    uses[k]+=1
            origins=compiled.SPEAKER_KEYS.get((bank,ix),())
            for j,origin in compiled.display_copies(bank,ix,ts,origins).items():
                p=a+ts[origin].offset+4
                k=f'{bank}:{p:06x}'
                assert (j,origin) in compiled.talk_speakers(ts) and ts[j].opcode==90
                assert measured(labels[k],*metrics)[0]<=208
                if not calls[k]:edits.append((p,rows[k]['jp'].encode('cp932'),labels[k].encode('ascii')))
                calls[k]+=1
        if edits:
            patched=compiled.rebuild_bank(src,bank,edits)
            compiled.verify_bank(src,patched,bank,edits)
    assert uses.keys()==refs.keys() and sum(uses.values())==260
    assert calls.keys()==labels.keys() and sum(calls.values())==72
    return set(refs)


def compiled_logs(rows,values,metrics):
    import compiled
    assert len(values)==69
    uses=0
    for bank,count in ((10177,24),(10178,12),(10180,33)):
        src=slot(bank)
        edits=[]
        for k,t in values.items():
            if not k.startswith(f'{bank}:'):
                continue
            r=rows[k]
            assert r['kind']=='binary' and measured(t,*metrics)[1]<=526
            edits.append((r['offset'],r['jp'].encode('cp932'),t.encode('ascii')))
        assert len(edits)==count
        positions={p for p,_,_ in edits}
        for _,a,b in compiled.sections(src,bank):
            tokens=compiled.parse(src[a:b])
            for j,tok in enumerate(tokens):
                if a+tokens[tok.source].offset+4 in positions:
                    assert j>=2 and tok.opcode==0x5a
                    assert tokens[j-2].value==b'print' and not tokens[j-1].value
                    uses+=1
        rebuilt=compiled.rebuild_bank(src,bank,edits)
        compiled.verify_bank(src,rebuilt,bank,edits)
    assert uses==85


def condition_keys(rows):
    from functools import lru_cache
    source = lru_cache(None)(slot)
    refs = load(TR/'reference/conditions.en.json')
    counts = Counter()
    for k,t in refs.items():
        r = rows[k]
        assert r['kind']=='quoted' and r['file'].endswith('.AQA')
        assert t and t.isascii() and t.isprintable()
        data = source(int(k[:5]))
        p = r['offset']
        jp = r['jp'].encode('cp932')
        assert data[p-1:p+len(jp)+1]==b'"'+jp+b'"'
        prefix = data[data.rfind(b'\n',0,p)+1:p].strip()
        if re.search(rb'(?:==|!=)\s*"$',prefix):
            counts['comparison']+=1
        elif re.search(rb'\$cau\s*\[\s*"$',prefix):
            counts['cause']+=1
        elif re.search(rb'\.(?:eva|flag)\s*\[\s*"[^"]+",\s*"$',prefix):
            counts['target']+=1
        elif re.search(rb'\.move\s*\[\s*"$',prefix):
            counts['move']+=1
        elif r['file']=='ATBDATA.AQA' and prefix.startswith(b'string'):
            counts['attribute']+=1
        else:
            assert prefix==b'"' and r['file'] in ('GY001.AQA','GY006.AQA','GY007.AQA')
            tag = b'ability' if r['file']=='GY001.AQA' else b'character_list'
            start = data.index(tag)
            assert start<p<data.index(b';',start)
            assert tag+b'[' in data[p:]
            counts['list']+=1
    assert counts==dict(comparison=250,cause=45,target=77,move=23,attribute=70,list=49)
    return set(refs)


def event_fields(rows):
    refs = load(TR/'reference/event-fields.en.json')
    tables = {10186:(b'n',{5},155),10190:(b'data',{1,3,*range(7,36,4)},102),
              10206:(b'npc',{1,3,5,7},78),10199:(b'i',{9,11},24),
              10207:(b'zone',{1},20),10944:(b'qu',{3,5},18)}
    for i,n in enumerate((44,41,42),10195):
        tables[i]=(b'evt',{1,3},n)
    labels = {}
    assert len(refs)==524
    for i,(tag,columns,count) in tables.items():
        data = slot(i)
        keys = [k for k in refs if k.startswith(f'{i}:')]
        assert len(keys)==count
        for k in keys:
            r = rows[k]
            p = r['offset']
            jp = r['jp']
            assert r['kind']=='quoted'
            assert data[p-1:p+len(jp.encode('cp932'))+1]==b'"'+jp.encode('cp932')+b'"'
            prefix = data[data.rfind(b'\n',0,p)+1:p].strip()
            assert re.match(tag+rb'\d*\s+',prefix) and prefix.count(b'"') in columns,k
            assert refs[k].isascii() and refs[k].isprintable()
            assert labels.setdefault(jp,refs[k])==refs[k]
    return set(refs)


def event_bank_menus(rows,values,translations,metrics):
    data = slot(10180)
    def checked(group):
        edits = [(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('cp932'))
                 for k,t in group.items() if k.startswith('10180:')]
        result = rebuild_bank(data,10180,edits)
        verify_bank(data,result,10180,edits)
        return result
    assert len(values)==82 and all(measured(t,*metrics)[1]<=400 for t in values.values())
    single = checked(values)
    combined = checked(translations)
    sites = {
        11:[147,151,153,161,163,171,173,181,183,191,193,232,260,288,316,344,438],
        36:list(range(5,37)),
        77:[610,639,651,656,668,677,694,703,733,769,1764,1766,1768,1770,
            1788,1799,1810,1821,1832,1841,1843,1921],
        87:[9,11,13],117:[9,11,13],
        123:[133,158,160,162,164,166,246,248,252,258,264,270,276,283,
             313,335,357,379,640,643,648,650,1312,1380,1397],
        130:[12]
    }
    for i,expected in sites.items():
        old = program(data,i)
        new = program(single,i)
        full = program(combined,i)
        assert [j for j,t in enumerate(new) if t.value!=old[j].value]==expected
        # The skip case follows the moved fallback and five new assignments.
        assert all(new[j].value==full[j+25 if i==77 and j==1921 else j].value for j in expected)
        if i==77:
            assert full[1841].value==full[1946].value
            assert full[1854].value==full[1858].value==b'select_str'
            assert full[1955].value==b'del_item' and full[1958].value==b'item_name'
            for option,case in zip((1786,1797,1808,1819,1830),(1897,1909,1885,1861,1873)):
                translated=case+5+4*((case-1861)//12)
                assert full[option].value==full[translated].value!=old[option].value
                assert full[translated+12].value==b'item_name'
                assert full[translated+13].value==old[option].value
        if i==123:
            assert all(full[j].value==old[35].value for j in (35,1071))
            for j in (252,258,264,270):
                subject = full[j].value+full[640].value
                assert measured(subject.decode('ascii'),*metrics)[1]<=400


def model_keys(rows):
    import struct
    from addresses import EE_FILE_BIAS
    from free_ui import u32,string
    data=(SRC/'SCPS_151.04').read_bytes()
    def word(i):return u32(data,i)
    assert [word(i) for i in (0x136898,0x13689c,0x1368a0,0x1368ec,0x1368f4)]==[
        0x2652e290,0x8e450000,0xc04eda4,0x2a020017,0x2652001c]
    cast={c['jp']:c['en'] for c in load(WORK/'glossary/characters.json')['characters']}
    cast['花嫁希望']='Nozomi (Bride)'
    result={}
    for j in range(23):
        p,sex,height,num,face=struct.unpack_from('<IIfII',data,0x28e390+28*j)
        assert num==101+j and 80<=height<=200 and sex in (0,1)
        code=string(data,face-EE_FILE_BIAS).decode('ascii')
        assert re.fullmatch(f'F_{num}[L*][ACF][0-3]',code)
        k=f'ee:{p-EE_FILE_BIAS:06x}'
        name=rows[k]['jp']
        assert name.encode('cp932')==string(data,p-EE_FILE_BIAS)
        assert name.endswith(';1')==(j not in (16,17))
        result[k]={'model':num,'face':code,'en':cast[name.removesuffix(';1').replace('　','')]}
    return result

def terrain_identifiers(rows):
    from addresses import EE_FILE_BIAS
    from free_ui import u32,string
    data=(SRC/'SCPS_151.04').read_bytes()
    def word(i):return u32(data,i)
    # During area loading the comparison loop consumes 16 strings at stride 12.
    assert [word(p) for p in (0x11af08,0x11af10,0x11af20,0x11af44,0x11af4c)]==[
        0x3c120039,0x26522690,0x0c04f620,0x2aa20010,0x2652000c]
    result={}
    for j in range(32):
        pc=0x2b37d8+48*j
        assert word(pc-4)==0xc04ed60 and word(pc)>>16==0x24a5
        assert word(pc-8)==0x24842690+12*j
        addr=0x390000+(word(pc)&65535)-EE_FILE_BIAS
        if j<16:
            k=f'ee:{addr:06x}'
            assert rows[k]['jp'].encode('cp932')==string(data,addr)
            result[k]=None
        else:
            k=list(result)[j-16]
            result[k]=string(data,addr).decode('ascii')
    assert list(result.values())=='nothing road building bridge concrete rough beach rock snow mud water forest heca_m heca_r heca_f heca_e'.split()
    return result

def executable_lookups(rows):
    from addresses import EE_FILE_BIAS as bias
    from collections import defaultdict
    data=(SRC/'SCPS_151.04').read_bytes()
    links=load(TR/'reference/executable-lookups.en.json')
    comparisons=load(TR/'reference/comparison-fields.en.json')
    assert len(comparisons)==117 and not links.keys()&comparisons.keys()
    links.update(comparisons)
    pending={rows[k]['offset']:k for k in links}
    words=memoryview(data).cast('I')
    sites=defaultdict(list)
    for n,op in enumerate(words):
        if op-bias in pending:
            assert 0x26cff0<=4*n<0x26d080 and 0x285550<=op-bias<=0x2855f8
        if not (n<0x26c000//4 or 0x2b3200//4<=n<0x2b6000//4) or op>>26 not in (9,13,25):continue
        high=0x3c00+(op>>21&31)
        for j in range(n-1,max(0,n-13),-1):
            if words[j]>>16!=high:continue
            p=((words[j]&65535)<<16)+(op&65535)-bias
            if op&32768 and op>>26!=13:p-=65536
            if p in pending:
                assert op>>16==0x24a5
                sites[p].append(n)
            break
    kinds=Counter()
    # The school routine reads 29 subjects, then selects one of four knowledge keys.
    schedule=[words[j//4]-bias for j in range(0x26cff0,0x26d064,4)]
    assert set(schedule)==set(range(0x285550,0x2855c8,8))
    assert [words[j//4]-bias for j in range(0x26d070,0x26d080,4)]==list(range(0x2855c8,0x285608,16))
    assert words[0x7f2d4//4]==0x2463cef0 and words[0x7f328//4]==0x2442cf70
    assert words[0x7f9bc//4]==0xc051e3c and words[0x7f9c0//4]==0x27a50170
    assert comparisons['ee:2855a8']['en']=='IT' and comparisons['ee:2855a8']['skill']=='Intelligence'
    for p,k in pending.items():
        entry=links[k]
        assert data.startswith(rows[k]['jp'].encode('cp932')+b'\0',p)
        assert entry['sites']==[4*n for n in sites[p]] and sites[p]
        if k in comparisons:
            assert entry['en'] and entry['en'].isascii()
            for n in sites[p]:
                if 0xc04eda4 in (words[n-1],words[n+1]):continue
                assert 0x2855a8<=p<=0x285660 and 0x7f300<=4*n<0x7f780
                assert words[n-1]==0xc041de8 and words[n-2] in (0x27a40170,0x27a40180)
            continue
        kind=entry['kind']
        kinds[kind]+=1
        for n in sites[p]:
            seq=[op for op in words[n-1:n+25] if op>>26==3]
            if kind=='actor':
                assert seq[:2]==[0xc041de8,0xc04f620]
                i=(p-0x29a858)//16
                b=0xc7380+16*{3:4,4:3}.get(i,i)
                assert entry['match']==f'btl:{b:06x}'
                assert rows[k]['jp']==rows[entry['match']]['jp']
                continue
            assert seq[0]==0xc04ed60
            while seq[0]==0xc04ed60:seq.pop(0)
            assert seq[0]=={'scene':0xc058e20,'character':0xc05268c,'get':0xc051ab4,'set':0xc051e3c}[kind]
            assert entry['en'] and entry['en'].isascii()
    assert kinds==dict(scene=57,character=20,get=39,set=7,actor=18)
    print('Executable lookups',len(links),'keys',sum(map(len,sites.values())),'references')
    from war_status import MATCH,key
    return set(links)-{key(p) for p in MATCH}

def profile_fields(rows,values,metrics):
    import free_ui as f
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    def word(i):return f.u32(src,i)
    def source(i,op=0x24a5):
        w=word(i)
        assert w>>16==op
        return 0x510000+(w&65535)-f.BASE
    assert not f.refs(src,0xc3568,0xc35c8)
    assert sorted(values)==[f'free:{i:06x}' for i in range(0xc3568,0xc35c8,8)]
    assert len(set(values.values()))==12
    out=bytearray(src)
    for k,t in values.items():
        p=rows[k]['offset']
        field=f.fixed_slot(src,p,t.encode('ascii'))
        out[p:p+len(field)]=field
        assert measured(t,*metrics)[1]<=96
    for i,p in enumerate((0xb2b8c,0xb2ba4)):
        assert source(p)==0xc3568+8*i and word(p-4)==0xc116d8c
    # The class helper returns the displayed string. The profile code then
    # compares it with the same labels to find the class-specific field.
    assert word(0xb2be8)==0xc141880 and word(0xb2c2c)==0xc0838b4
    assert src.count((0xc141880).to_bytes(4,'little'))==1
    inputs=(0xb2c40,0xb2c58,*range(0xb2ddc,0xb2edc,32))
    outputs=(0xb2fe4,0xb2f0c,0xb2f50,0xb2f60,0xb2f6c,0xb2f80,0xb2f94,0xb2fa8,0xb2fbc,0xb2fd0)
    for j,(test,load_at) in enumerate(zip(inputs,outputs,strict=True)):
        p=0xc3578+8*j
        assert source(test)==source(load_at)==p and word(test-4)==0xc116d70
        assert f.string(out,p)==values[f'free:{p:06x}'].encode('ascii')
    refs=load(TR/'reference/profile-fields.en.json')
    offset=[source(i) for i in (0xb329c,0xb32f4,0xb334c)]
    for i in (0xb329c,0xb32f4,0xb334c):assert word(i+8)==0xc051ab4
    for base,count in [(0xb3a74,10),(0xb4084,20)]:
        for j in range(count):
            i=base+16*j
            assert word(i-4)==0xc116b70
            offset.append(source(i))
    assert word(0xb4230)==0xc051ab4 and word(0xb4240)==0x2a420014
    assert [word(i) for i in (0xb3c30,0xb3c40,0xb3c50)]==[0xc051dc0,0xc051ec0,0xc051aec]
    assert source(0xb4770,0x24c6)==source(0xb47a0,0x24c6)==0xc3858
    offset.append(0xc3858)
    assert len(refs)==34 and refs.keys()=={f'free:{p:06x}' for p in offset}
    for p in offset:assert f.string(out,p)==rows[f'free:{p:06x}']['jp'].encode('cp932')
    return set(refs)

def hangar_fields(rows,values,metrics):
    from addresses import EE_FILE_BIAS
    from free_ui import u32,string,fixed_slot
    data=(SRC/'SCPS_151.04').read_bytes()
    def word(p):return u32(data,p)
    tables={0x2742f8:(0x299218,0x299228,0x299238),0x274328:(0x299240,0x299258,0x299268),
            0x274370:(0x2993d8,0x2993e8,0x2993f8),0x274380:(0x2993d8,0x299408),
            0x274390:tuple(range(0x299418,0x299440,8)),0x2743a8:(0x299440,0x299448,0x299450)}
    for start in (0x2743f0,0x274440):
        tables[start]=(0x299578,0x299580,0x299588)
        tables[start+16]=(0x299590,0x2995a0,0x2995b0)
    refs={0x28c938:[0xff248],0x298cf8:[0x167eb0,0x167f90],0x298d08:[0x168070,0x16814c],
          0x298e60:[0x169840],0x299310:[0x16df90],0x2995d0:[0x16ebe4,0x16fdcc],
          0x2995e8:[0x16ed50],0x299600:[0x16ee58],0x299628:[0x16eff8,0x16f13c],
          0x299660:[0x16f1f0,0x16f7f4,0x170174],0x299668:[0x16f288,0x17020c],
          0x299690:[0x16f364,0x16f888,0x1702ac],0x2996a0:[0x16f410,0x16f96c,0x170390],
          0x2996a8:[0x16f518],0x2996b0:[0x16f5e4],0x2996b8:[0x16f6b0,0x16f754]}
    offsets=set(refs)
    for base,items in tables.items():
        for j,p in enumerate(items):
            assert word(base+4*j)==p+EE_FILE_BIAS
            offsets.add(p)
    for p,sites in refs.items():
        for i in sites:
            assert word(i)&65535==(p+EE_FILE_BIAS)&65535
            delta=40 if i in (0x16f888,0x1702ac) else 16
            assert word(i+delta)==0xc0838b4
    assert word(0x15c68c)==0xc056e34 and word(0x15c690)==0x24c680a0
    offsets.add(0x2981a0)
    for p,i,other in ((0x298e88,0x16a55c,0x299218),(0x298e98,0x16a584,0x299228),
                      (0x298eb0,0x16a598,0x299240),(0x298ec8,0x16a5ac,0x299258)):
        assert word(i)==0x24a50000+((p+EE_FILE_BIAS)&65535)
        assert values[f'ee:{p:06x}']==values[f'ee:{other:06x}']
        offsets.add(p)
    assert word(0x16a620)==0xc0838b4
    assert len(offsets)==45 and values.keys()=={f'ee:{p:06x}' for p in offsets}
    for k,s in values.items():
        p=rows[k]['offset']
        assert string(data,p)==rows[k]['jp'].encode('cp932')
        fixed_slot(data,p,s.encode('ascii'))
        assert s.count('%')==rows[k]['jp'].count('％')
        assert measured(s,*metrics)[1]<=(208 if p==0x2981a0 else 144)
    print('Hangar displays',len(offsets),'labels')

def class_name_pointers(rows):
    from addresses import EE_FILE_BIAS
    from free_ui import u32,string
    data=(SRC/'SCPS_151.04').read_bytes()
    offsets=(0x27d138,0x27d3e0,0x27d590,0x28d360,0x28d390,0x28d750,0x29acd8,
             0x2ab1a8,0x2ab1c8,0x2ab278,0x2ac258,0x2ac278,0x2ad340,0x2ad850,0x2ad8a8,0x2adff0)
    result=set()
    for p in offsets:
        k=f'ee:{p:06x}'
        target=u32(data,p)-EE_FILE_BIAS
        assert p%8==target%8==0 and 0<p-target<=64
        assert data[p:p+4]==rows[k]['jp'].encode('cp932')+b'\0'
        name=string(data,target)
        assert re.fullmatch(rb'[A-Za-z][A-Za-z0-9_:<>, ]+',name)
        assert target+len(name)<p and not any(data[target+len(name):p])
        result.add(k)
    return result

def executable_records(rows):
    """Validate the executable's range index and its variable-length records."""
    import struct
    from addresses import EE_FILE_BIAS
    data=(SRC/'SCPS_151.04').read_bytes()
    start,index,end=0x2b9e30,0x2fa340,0x310798
    entries=list(struct.iter_unpack('<III',data[index:end]))
    assert len(entries)==7602
    previous=0
    targets=[]
    for address,length,field in entries:
        assert previous<=address and address%16==0 and length%4 in (0,1)
        assert 0x100000<=address and address+(length&~3)<=0x51ca00
        previous=address
        # Bit zero distinguishes an inline value from a pointer. The other
        # 3,270 entries point at aligned records immediately before the index.
        offset=field-EE_FILE_BIAS
        assert (start<=offset<index)==(length%4==0)
        if length%4==0:targets.append(offset)
    assert len(targets)==len(set(targets))==3270
    targets.sort()
    assert targets[0]==start
    spans=dict(zip(targets,targets[1:]+[index],strict=True))
    assert all(p%4==0 and 4<=q-p<=2940 for p,q in spans.items())
    from bisect import bisect_right
    checked={}
    for k,r in rows.items():
        p=r['offset']
        if not k.startswith('ee:') or not start<=p<end:continue
        assert p%4==0 and r['kind'] in ('binary','system')
        raw=r['jp'].encode('cp932')+b'\0'
        assert data[p:p+len(raw)]==raw and p+len(raw)<=end
        if p<index:
            base=targets[bisect_right(targets,p)-1]
            assert base<=p<spans[base]
            checked[k]='record'
        else:
            i,j=divmod(p-index,12)
            assert struct.unpack_from('<I',data,p)[0]==entries[i][j//4]
            checked[k]=('address','length','field')[j//4]
    assert Counter(checked.values())=={'record':616,'address':1894,'length':13,'field':1029}
    print('Executable range index',len(entries),'entries and',len(checked),'non-text matches')
    assert data[0x3108e4:0x3108fc]==struct.pack('<6f',0.05,0.01,0.5,0.15,1.5,0.5)
    checked['ee:3108e4']='float array'
    for p,target in ((0x310c00,0x2ab360),(0x310c04,0x2ab370)):
        assert struct.unpack_from('<I',data,p)[0]==target+EE_FILE_BIAS
        assert data[target:].startswith(rows[f'ee:{target:06x}']['jp'].encode('cp932')+b'\0')
        checked[f'ee:{p:06x}']='label pointer'
    return set(checked)

def probable_addresses(rows):
    """Track probable address table entries separately. Never edit their bytes."""
    import struct
    files = {name:(SRC/name).read_bytes() for name in
             ('SCPS_151.04','OVL_BTL.BIN','OVL_FREE.BIN')}
    elf = files['SCPS_151.04']
    start = struct.unpack_from('<I',elf,28)[0]
    stride,count = struct.unpack_from('<HH',elf,42)
    segments = [struct.unpack_from('<8I',elf,start+i*stride) for i in range(count)]
    ranges = [(s[2],s[2]+s[5]) for s in segments if s[0]==1]
    def mapped(n):
        return n%4==0 and any(lo<=n<hi for lo,hi in ranges)
    found = {}
    for k,r in rows.items():
        if r['kind'] not in ('binary','system') or r['file'] not in files:
            continue
        data,p = files[r['file']],r['offset']
        if p%4 or p<24 or p+28>len(data) or data[p:p+4]!=r['jp'].encode('cp932')+b'\0':
            continue
        words = struct.unpack_from('<13I',data,p-24)
        support = sum(mapped(n) for n in words)-1
        if mapped(words[6]) and support>=2:
            found[k] = [hex(words[6]),support]
    return found


def cast_and_actions(rows,values,queued,metrics):
    from functools import lru_cache
    source = lru_cache(None)(slot)
    assert set(values)=={'09382:000b6d','09382:000cee','09685:000365','10208:013e6d','10208:013ea7'}
    for i in (9382,9685):
        check_member(rows,queued,i)
    edits,undo,delta = [],[],0
    for k,t in sorted(values.items()):
        i = int(k[:5])
        data = source(i)
        p = rows[k]['offset']
        old = rows[k]['jp'].encode('cp932')
        assert data[p-1:p+len(old)+1]==b'"'+old+b'"'
        field = {9382:b'cast9',9685:b'cast5',10208:b'txt_num'}[i]
        assert data[data.rfind(b'\n',0,p)+1:p].strip()==field+b' = "'
        assert measured(t,*metrics)[1]<=208
        if i==10208:
            new=t.encode('ascii')
            edits.append((p,old,new))
            undo.append((p+delta,new,old))
            delta+=len(new)-len(old)
    data=source(10208)
    assert rebuild(rebuild(data,edits,False),undo,False)==data
    refs=load(TR/'reference/cast-and-actions.en.json')
    assert len(refs)==382
    kept=set()
    for k,t in refs.items():
        r=rows[k]
        p=r['offset']
        data=source(int(k[:5]))
        jp=r['jp'].encode('cp932')
        assert r['kind']=='quoted' and t.isascii() and t.isprintable()
        assert data[p-1:p+len(jp)+1]==b'"'+jp+b'"'
        prefix=data[data.rfind(b'\n',0,p)+1:p].strip()
        # Leave mixed display/lookup uses in the queue.
        if (r['file'] in ('ARMS1ST.AQA','ARMS000.AQA','EVTTUTO.AQA','DEFINE.AQA')
            or re.match(rb'(?:move|motion|pass_item)\s*\(',prefix)
            or re.search(rb'\.(?:move|best|human_lv|cau_param_int)\[',prefix)
            or re.match(rb'(?:place|bg_str|event_place|choco_name|state|experience_name)\s*=',prefix)
            or prefix==b'case "'
            or (r['file']=='GTA_ENDING.AQA' and prefix==b'cast2 = "')
            or (prefix==b'cast10 = "' and k.startswith('09382:'))):
            kept.add(k)
    assert len(kept)==175
    return kept


def battle_numeric(rows):
    import struct
    data=(SRC/'OVL_BTL.BIN').read_bytes()
    for p in range(0xb7320,0xb94e0,36):
        x,y,z,rx,ry,rz,sx,sy,sz=struct.unpack_from('<9f',data,p)
        assert x==z==rx==rz==0 and -.101<y<=0 and -181<ry<181
        assert 0<sx==sz<=1 and 0<sy<=1.5
    kept=set()
    counts=Counter()
    for k,r in rows.items():
        if not k.startswith('btl:'):continue
        p=r['offset']
        if 0xb7320<=p<0xb94e0:
            assert (p-0xb7320)%36 in (4,16,24)
            counts['transform']+=1
        elif 0xba390<=p<=0xba7d4:
            x,y,index=struct.unpack_from('<ffI',data,p)
            assert (p-0xba390)%12==0 and abs(x)<5 and abs(y)<8 and index<=119
            counts['pair']+=1
        elif 0xbe3c0<=p<=0xbe580:
            x,y,z,name=struct.unpack_from('<fff16s',data,p)
            assert (p-0xbe3c0)%28==0 and 0<x<5 and y==1 and 0<z<5
            assert re.fullmatch(rb'(bldg|hous)_[a-z]',name.rstrip(bytes(1)))
            counts['building']+=1
        else:continue
        assert data.startswith(r['jp'].encode('cp932'),p)
        kept.add(k)
    assert counts=={'transform':119,'pair':15,'building':6},counts
    for p,name in [(0xc05e0,b'CBtlDamageParts'),(0xc7980,b'CSupportObjSet')]:
        assert struct.unpack_from('<II',data,p)==(0x453300+p-16,0)
        assert data[p-16:p]==name.ljust(16,bytes(1))
        k=f'btl:{p:06x}'
        assert rows[k]['jp'].encode('cp932')==data[p:p+3]
        kept.add(k)
    return kept


def battle_identifiers(rows):
    import struct
    data=(SRC/'OVL_BTL.BIN').read_bytes()
    base=0x453300
    keep=set()
    def check(p):
        k=f'btl:{p:06x}'
        text=rows[k]['jp']
        assert data.startswith(text.encode('cp932')+b'\0',p)
        keep.add(k)
        return text
    for i,p in enumerate(range(0xc7380,0xc74a0,16)):
        check(p)
        q=0x500d0c-base+40*i+4*(i//6)
        words=struct.unpack_from('<8I',data,q)
        assert words[0]==0x24a50000|((p+base)&65535)
        assert words[2]==0x0c000000|(0x471c70>>2)
        assert 0x24100045+i in words[6:]
    for i,s in enumerate('　０１２３４５６７８９ー'):
        p=0xc0a90+8*i
        assert struct.unpack_from('<I',data,0xb9780+4*i)[0]==base+p
        assert check(p)==s
    for p in (0xc2cd0,0xc3e78,0xc6c20):assert check(p)=='　'
    assert check(0xc0a88)=='○' and check(0xc3650)=='－'*10
    assert check(0xc7200)=='%d％' and check(0xc7230)=='－'
    return keep


def battle_narration(rows,values,shipped,metrics,status):
    import battle_ui
    data=(SRC/'OVL_BTL.BIN').read_bytes()
    edits=[]
    for k,t in (shipped|values|status).items():
        if not k.startswith('btl:'):
            continue
        r=rows[k]
        assert r['file']=='OVL_BTL.BIN'
        if k in values:
            assert measured(t,*metrics)[1]<=320,k
        if k in status:assert measured(t,*metrics)[1]<=320,k
        edits.append((r['offset'],r['jp'].encode('cp932'),(t if k in status else t.replace('%','％')).encode('cp932')))
    result=battle_ui.rebuild(data,edits)
    clean=battle_ui.verify_narration(data,result,{rows[k]['offset']:t.encode('ascii') for k,t in values.items()})
    clean=battle_ui.verify_status(data,clean,{rows[k]['offset']:t.encode('ascii') for k,t in status.items()})
    for p,n in battle_ui.SIZES.items():
        clean[p:p+n]=data[p:p+n]
    assert clean==data


def mission_selection(rows):
    from addresses import EE_FILE_BIAS
    from free_ui import u32,string
    src=(SRC/'SCPS_151.04').read_bytes()
    refs=load(TR/'reference/mission-selection.en.json')
    table=0x26cf50
    assert len(refs)==18
    assert u32(src,0x17925c-EE_FILE_BIAS)==0x0c000000|(0x13b690>>2)
    assert u32(src,0x179274-EE_FILE_BIAS)==0x2a220012
    for i,k in enumerate(sorted(refs)):
        pos=u32(src,table+4*i)-EE_FILE_BIAS
        assert k==f'ee:{pos:06x}' and string(src,pos)==rows[k]['jp'].encode('cp932')
    return set(refs)


def confirm_buttons(rows,values,metrics):
    import free_ui as f
    from addresses import EE_FILE_BIAS
    elf=(SRC/'SCPS_151.04').read_bytes()
    free=(SRC/'OVL_FREE.BIN').read_bytes()
    expected={'ee:2a5428':'OK'}
    for j,label in enumerate(('Yes','No')):
        for prefix,p in [('ee',0x28a918),('ee',0x2a5430),('ee',0x2abc40),('free',0xc2988)]:
            expected[f'{prefix}:{p+8*j:06x}']=label
        for site,p,call in [(0xe0930+16*j,0x28a918,0x0c041de8),(0x1d1ed4+64*j,0x2abc40,0x0c04ed60)]:
            assert f.u32(elf,site-4)==call
            assert f.u32(elf,site)==0x24a50000+((EE_FILE_BIAS+p+8*j)&65535)
        site=0xae130+20*j
        assert f.u32(free,site)==0x24a55c88+8*j and f.u32(free,site+4)==0x0c116d8c
        assert f.u32(free,site+8)==0x2444000c+12*j
    assert values==expected
    for j in range(3):
        assert f.u32(elf,0x277004+4*j)==EE_FILE_BIAS+0x2a5428+8*j
    for k,v in values.items():
        src=free if k.startswith('free:') else elf
        p=rows[k]['offset']
        assert f.string(src,p)==rows[k]['jp'].encode('cp932')
        assert len(f.fixed_slot(src,p,v.encode()))<=8
        assert measured(v,*metrics)[1]<=measured(rows[k]['jp'],*metrics)[1]

def overlay_keys(rows):
    import free_ui as f
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    def word(i):return f.u32(src,i)
    comparisons={
        0xbe540:'Red Eyes',0xbe548:'Black Eyes',0xbe588:'Stop Time',0xbe5b0:'Clear Extras',
        0xbe910:'Animal',0xbe918:'Classroom',0xbf028:'Middle-aged Man',0xbf038:'Middle-aged Woman',
        0xbf048:'Man',0xbf050:'Woman',0xbf058:'Boy',0xbf060:'Girl',0xbf0f8:'Spencer',
        0xbf460:'Nothing',0xc00c0:'None',0xc00f8:'Classroom',0xc0e90:'Losing Ground',
        0xc0ec0:'At a Disadvantage',0xc1c30:'Hard-Boiled Penguin'}
    stats={0xbdde0:'Stamina',0xbdde8:'Energy',0xbddf0:'Morale',0xbddf8:'Influence',
           0xbf910:'Stamina',0xbf920:'Max Stamina',0xbf948:'Energy',0xbf950:'Max Energy'}
    names=comparisons|stats
    assert not set(names).intersection(f.refs(src,min(names),max(names)+1).values())
    sites=Counter()
    for i in range(20,0xb9000,4):
        if word(i)>>16!=0x24a5:continue
        p=0x510000+(word(i)&65535)-f.BASE
        if p not in names:continue
        assert 0x3c050051 in [word(x) for x in range(i-20,i,4)]
        if p in comparisons:
            assert 0x0c116d70 in (word(i-4),word(i+4))
        else:
            assert word(i-4)==0x0c116b70
            assert 0x0c051ab4 in [word(x) for x in range(i+4,i+32,4)]
        sites[p]+=1
    result={}
    for p,t in names.items():
        n=3 if p in (0xbf0f8,0xc00c0) else 2 if 0xbf028<=p<=0xbf060 or 0xbdde0<=p<=0xbddf0 else 1
        assert sites[p]==n,(p,sites[p])
        k=f'free:{p:06x}'
        assert rows[k]['jp'].encode('cp932')==f.string(src,p)
        result[k]=t
    assert result==load(TR/'reference/overlay-lookups.en.json')
    return set(result)

def recovery_menu(values,events,metrics):
    import free_ui as f
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    assert set(values)=={f'free:{p:06x}' for p in f.RECOVERY}
    for p,i,delta in [(0xbdb88,0x316dc,36),(0xbdc98,0x32940,36),(0xbdc98,0x329a4,48),
                      (0xbf908,0x48c9c,0),(0xbf908,0x48d94,0),(0xbf918,0x48cfc,0),(0xbf918,0x48df4,0)]:
        assert f.u32(src,i)==0x24a50000+((p+f.BASE)&65535)
        assert f.u32(src,i-4)==(0x0c116b70 if delta else 0x0c116dc0)
        if delta:assert f.u32(src,i+delta)==0x0c117948
    for k in ('free:0bf8f0','free:0bf930'):
        line=events[k].strip()+'9999'+values['free:0bf908']+'9999'+values['free:0bf918']+'9999'
        assert line.endswith('+9999  Now: 9999/9999') and measured(line,*metrics)[1]<=526

def appearance_menu(rows,values,metrics):
    import free_ui as f
    src=(SRC/'OVL_FREE.BIN').read_bytes()
    menu=load(WORK/'glossary/overlay-appearance.json')['menu']
    assert set(values)=={f'free:{p:06x}' for p in f.APPEARANCE}
    assert not f.refs(src,0xbd958,0xbd9b8) and not f.refs(src,0xbda00,0xbda50)
    targets={f.BASE+p for p in f.APPEARANCE}
    sites={}
    for i in range(12,0xb9000,4):
        op=f.u32(src,i)
        if op>>16!=0x24a5:continue
        addr=0x510000+(op&65535)
        if addr not in targets:continue
        assert addr not in sites and f.u32(src,i-12)==0x3c050051
        assert [f.u32(src,i+n) for n in (-4,36,48)]==[0x0c116b70,0x0c117948,0x0c116e84]
        assert f.u32(src,i-8)==f.u32(src,i+44)
        sites[addr]=i
    assert sites.keys()==targets
    sizes=[]
    for k,t in values.items():
        p=rows[k]['offset']
        assert t==menu[rows[k]['jp']]
        f.fixed_slot(src,p,t.encode('ascii'))
        sizes.append(measured(t,*metrics)[1])
    for p in range(0xbd958,0xbd9b8,16):
        assert values[f'free:{p:06x}']=='*'+values[f'free:{p+8:06x}']
    assert max(sizes)<=208,max(sizes)
    print('Appearance menu',len(values),'widest',max(sizes))

def hangar_status(rows,groups,metrics):
    from free_ui import fixed_slot,string,u32
    from addresses import EE_FILE_BIAS as bias
    src=(SRC/'SCPS_151.04').read_bytes()
    dst=bytearray(src)
    word=lambda i:u32(src,i)
    keys=load(WORK/'glossary/hangar-stat-keys.json')
    kinds=Counter()
    for k,item in keys.items():
        p=rows[k]['offset']
        assert string(src,p)==rows[k]['jp'].encode('cp932')
        for site in item['sites']:
            i=int(site,16)
            reg={0xc04ed60:5,0xc056e34:6}[word(i-4)]
            assert word(i)==0x24000000+(reg<<21)+(reg<<16)+((bias+p)&65535)
            assert 0x3c000000+(reg<<16)+((bias+p)>>16) in [word(j) for j in range(i-48,i,4)]
            op=next(word(j) for j in range(i+4,i+48,4) if word(j)>>26==3)
            kinds[op]+=1
    assert len(keys)==9 and kinds=={0xc051ca8:6,0xc051ab4:11,0xc051e3c:1}
    labels=groups['hangar-status.en.json']
    assert len(labels)==23
    text={int(k[3:],16):t for k,t in (groups['system-events.en.json']|labels).items()
          if k in labels or k in ('ee:2a4f70','ee:2a4f80','ee:2a4f90')}
    for p,t in text.items():
        assert string(src,p)==rows[f'ee:{p:06x}']['jp'].encode('cp932')
        field=fixed_slot(src,p,t.encode('ascii'))
        dst[p:p+len(field)]=field
        assert string(dst,p)==t.encode('ascii')
    for table,start,end,n in ((0x275850,0x1957c0,0x195848,9),(0x276d20,0x1a7880,0x1a78c0,4),
                              (0x276f10,0x1b03c8,0x1b0400,4)):
        loads={word(i)&65535 for i in range(start,end,4) if word(i)>>26==49}
        for j in range(n):
            slot=table+j*4
            assert (slot+bias)&65535 in loads
            p=u32(dst,slot)-bias
            assert measured(text[p],*metrics)[1]<=96
    for i in (0x194fe4,0x1952c0,0x195380):
        assert word(i)==0xc0a55b0 and word(i+32)==0x24060007
    for i in (0x1b0438,0x1b08f8,0x1b15fc):
        assert word(i)==0x24c64e20 and word(i-4)==0xc056e34
    for letter in 'ABCD':
        dock=text[0x2a44c0]+letter
        stop=text[0x2a4f20]
        assert text[0x2a4f10]+dock+stop==f'Unit is at Dock {letter}.'
        assert 'Sara'+text[0x2a4f70]+dock+stop==f'Sara is at Dock {letter}.'
        assert text[0x2a4fc0]+dock+stop==f'At Dock {letter}.'
        assert 'FOX'+text[0x2a4fc8]+' '+text[0x2a4fd0]=='FOX is under repair.'
        assert 'FOX'+text[0x2a4f80]=='FOX under repair.'
    print('Hangar status and unit categories',len(labels),'labels and',sum(kinds.values()),'stat references')
    return set(keys)

def system_events(rows,events,notices,shipped,metrics):
    import free_ui
    assert len(events)==782
    examples = [events['ee:2973c0'] % (22,4,999999), events['ee:297338'] % (99,99)]
    units = [events[f'ee:{p:06x}'] for p in range(0x29ff98,0x2a0028,16)]
    examples.extend(a+events['ee:2a0028']+b+events['ee:2a0030'] for a in units for b in units)
    assert all(measured(t,*metrics)[1]<=526 for t in examples)
    overlay = (SRC/'OVL_FREE.BIN').read_bytes()
    elf = (SRC/'SCPS_151.04').read_bytes()
    scratch = bytearray(elf)
    edits,undo = [],[]
    labels = {}
    base = {k:t for group in ('locations','campus-menus','battle-ui')
            for k,t in load(TR/(group+'.en.json')).items() if k.startswith('free:')}
    assert all(shipped[k]==t for k,t in base.items())
    for k,t in (base|notices|events).items():
        r = rows[k]
        p = r['offset']
        a,b = r['jp'].encode('cp932'),t.encode('cp932')
        if k in events:
            assert r['kind'] in ('system','binary') and measured(t,*metrics)[1]<=526
        if k.startswith('free:'):
            if k in events or k in notices:
                assert p in free_ui.NOTICES
            labels[p]=b
            edits.append((p,a,b))
        else:
            assert k.startswith('ee:') and scratch[p:p+len(a)+1]==a+b'\0'
            field = free_ui.fixed_slot(elf,p,b)
            scratch[p:p+len(field)]=field
            undo.append((p,field))
    assert len(undo)==563 and len(labels)==394 and free_ui.NOTICES<=labels.keys()
    assert not free_ui.ACTIVITIES.intersection(free_ui.refs(overlay,0xbbd78,0xc0211).values())
    suffixes={0xbc198,0xbc1e8,0xbeb10,0xbeb28}
    for p in free_ui.ACTIVITIES:
        label=labels[p].decode('ascii')
        assert label.startswith(' ')==(p in suffixes)
        assert measured(label,*metrics)[1]<=208
        if p in suffixes:
            assert measured('Hard-Boiled Penguin'+label,*metrics)[1]<=526
    patched = free_ui.rebuild_ui(overlay,edits)
    assert free_ui.verify_ui(overlay,patched,labels)==overlay
    for p,field in undo:
        assert scratch[p:p+len(field)]==field
        scratch[p:p+len(field)]=elf[p:p+len(field)]
    assert scratch==elf


def system_notices(rows,values,metrics):
    assert len(values)==31 and values['free:0c2940']=='Home'
    for file in ('SCPS_151.04','OVL_FREE.BIN'):
        original = (SRC/file).read_bytes()
        out = bytearray(original)
        undo = []
        for k,t in values.items():
            r = rows[k]
            if r['file']!=file:
                continue
            assert r['kind']=='system'
            p = r['offset']
            src,dst = r['jp'].encode('cp932'),t.encode('cp932')
            assert out[p:p+len(src)+1]==src+b'\0' and len(dst)<=len(src),k
            assert max(measured(l,*metrics)[1] for l in t.split('▽'))<=526
            out[p:p+len(src)] = dst.ljust(len(src),b'\0')
            undo.append((p,src,dst))
        assert len(undo)==(16 if file=='OVL_FREE.BIN' else 15) and len(out)==len(original)
        for p,src,dst in undo:
            assert out[p:out.index(0,p)]==dst
            out[p:p+len(src)]=src
        assert out==original


def chapter_profiles(rows,values,metrics):
    data = slot(11247)
    names = {}
    for char in load(WORK/'glossary/character-display.json')['characters']:
        field = char['fields']['name']
        names[rows[field['source']]['jp'].replace('\u3000','')] = field['en']
    names['\u30b9\u30ad\u30d4\u30aa'] = 'Scipio'
    edits,undo,delta = [],[],0
    bios = {}
    for k,t in sorted(values.items()):
        r = rows[k]
        assert r['file']=='TITLEMESS.AQA' and r['kind']=='quoted'
        p = r['offset']
        src,dst = r['jp'].encode('cp932'),t.encode('ascii')
        assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
        if r'\n' not in r['jp']:
            assert names[r['jp'].replace('\u3000','')]==t
            continue
        assert bios.setdefault(src,dst)==dst
        assert all(len(l)<=46 and measured(l,*metrics)[1]<=462 for l in t.split(r'\n'))
        assert not re.search(rb'["#\r\n]',dst)
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    assert len(values)==126 and len(edits)==60 and len(bios)==41
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data


def reunion_names(rows,values,queued):
    assert len(values)==38 and values['10005:000055']=='Ending'
    for member in (9983,10005):
        # Include diagnostic output in the same relocated member.
        check_member(rows,queued,member)
    data = slot(9983)
    first = {}
    for char in load(WORK/'glossary/character-display.json')['characters']:
        fields = char['fields']
        key = rows[fields['name']['source']]['jp'].strip()
        given = fields['firstName']
        first[key] = rows[given['source']]['jp'].strip(),given['en']
    kept = set()
    for k,t in values.items():
        if k.startswith('10005:'):
            continue
        assert k.startswith('09983:')
        p = rows[k]['offset']
        a = data.rfind(b'\n',0,p)+1
        m = re.fullmatch(rb'\s*"([^"]+)"\s*,\s*"',data[a:p])
        key = m[1].decode('cp932').strip()
        assert first[key]==(rows[k]['jp'],t),(key,t)
        full = f'09983:{a+m.start(1):06x}'
        assert rows[full]['jp'].strip()==key
        kept.add(full)
    assert len(kept)==37
    return kept


def scene_keys(rows,reference):
    from functools import lru_cache
    @lru_cache(None)
    def data(i):
        return slot(i)
    groups = {}
    counts = Counter()
    kept = set()
    other = load(TR/'reference/other-locators.en.json')
    assert len(other)==460 and all(k[:5] in ('10201','10202') for k in other)
    for k,t in sorted((reference|other).items()):
        i = int(k[:5])
        r = rows[k]
        jp = r['jp']
        p = r['offset']
        raw = data(i)
        prefix = raw[raw.rfind(b'\n',0,p)+1:p].strip()
        assert r['kind']=='quoted' and t.isascii() and t.isprintable() and t
        assert raw[p-1:p+len(jp.encode('cp932'))+1]==b'"'+jp.encode('cp932')+b'"'
        if i==10188:
            n = int(re.match(rb'cause\s+(\d+),',prefix)[1])
            if t=='?':
                assert n==307 and jp=='\uff1f' and prefix.count(b'"')==3
            else:
                assert n==counts[i]+1 and prefix.count(b'"')==1
                counts[i]+=1
        elif i in (10200,10201,10202):
            assert re.match(rb'(Locator|loc)\s+"',prefix)
        else:
            assert i in (10203,10204,10205)
            assert re.match(rb'(TIME|PLACE)_TBL\d+\s+"',prefix)
        assert groups.setdefault(i,{}).setdefault(jp,t)==t
        kept.add(k)
    assert len(kept)==1895 and counts[10188]==355
    labels = groups[10200]|groups[10201]|groups[10202]
    assert len(labels)==192
    for i in (10200,10201,10202):
        assert groups[i].items()<=labels.items()
    assert len(groups[10200])==150 and len(groups[10203])==41
    assert groups[10203]==groups[10204]==groups[10205]
    causes = groups[10188]
    schedule = groups[10203]
    assert len(set(causes.values()))==356
    for k,r in rows.items():
        if r['kind']!='quoted' or not re.fullmatch(r'SC\d_.*\.BIN',r['file']):
            continue
        jp = r['jp']
        p = r['offset']
        raw = data(int(k[:5]))
        prefix = raw[raw.rfind(b'\n',0,p)+1:p].strip()
        if jp.lstrip('&~') in causes and (re.match(rb'(chkCause|cause[1-4]|sttCause|nextScene|battle)\s+"',prefix)
                                         or prefix.endswith((b'$cau["',b'.cau["'))):
            tag = 'cause'
        elif re.match(rb'(chkPlace|chkTime|nextTime)\s+"',prefix):
            assert jp in schedule or jp in {'1\u65e5','\uff11\u65e5','\u5348\u524d','\u5348\u5f8c',
                '\u5eca\u4e0b','\u5915\u65b9','\u63b2\u793a\u677f','\u5c45\u9593','\u81ea\u5b85'}
            tag = 'constraint'
        elif jp in schedule and re.match(rb'(move\(|put\(|targetP\s+|place\s*=|sttCause\s+|cause1\s+)',prefix):
            tag = 'schedule'
        elif re.match(rb'(?:sttCause|cause[1-4]|chgParam[1-3]|sttParam|target[TDIP]|targetIP|battle)\s+',prefix):
            tag = 'rules'
        elif re.search(rb'(?:\$chr|\.param|\.flag|\.eva)\s*\[\s*"$',prefix):
            tag = 'index'
        elif re.match(rb'(?:set_para_dir|set_para|set_para_eva|general_deed2|get_item|put|move|set_bg|get_locator)\s*\(',prefix):
            tag = 'operations'
        elif re.match(rb'(?:else\s+)?if\s*\(',prefix) and re.search(rb'(?:==|!=)\s*"$',prefix):
            tag = 'comparison'
        elif re.fullmatch(rb'(?:place|obj1)\s*=\s*"',prefix):
            tag = 'assignment'
        else:
            continue
        assert raw[p-1:p+len(jp.encode('cp932'))+1]==b'"'+jp.encode('cp932')+b'"'
        counts[tag]+=1
        kept.add(k)
    assert counts=={10188:355,'cause':1109,'constraint':710,'schedule':404,
                    'rules':1176,'index':1329,'operations':413,'comparison':119,'assignment':22}
    print('Scene and schedule references',counts)
    return kept


def editor_names(rows,values,metrics):
    data = slot(10194)
    assert len(values)==400 and re.search(rb'col\s+100,\s*4;',data)
    edits,undo,delta = [],[],0
    for k in sorted(values):
        r = rows[k]
        p = r['offset']
        assert r['file']=='EDITNAME.AQA' and r['kind']=='quoted'
        src,dst = r['jp'].encode('cp932'),values[k].encode('ascii')
        assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
        assert re.fullmatch(rb'[A-Z][a-z]{1,9}',dst)
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data
    names = re.findall(rb'n(\d{3})\s+"(\w+)","(\w+)","(\w+)","(\w+)";',result)
    assert len(names)==100
    for i,(index,family,given,reading1,reading2) in enumerate(names):
        assert int(index)==i and (family,given)==(reading1,reading2)
        assert measured((given+b' '+family).decode(),*metrics)[1]<=224


def penguin_skills(rows,values):
    from build import skill_displays
    refs=load(TR/'reference/penguin-skills.en.json')
    data=slot(10713)
    edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),label.encode('ascii'))
           for k,label in values.items() if k.startswith('10713:')]
    result=rebuild(data,skill_displays(10713,data,edits),False)
    names=re.findall(rb'set_txtchg\( "%326A", "([^"]+)" \);',result)
    assert names==[b'Marksmanship',b'Second Sight',b'Attunement',b'Speech']
    assert list(refs.values())==[v.decode() for v in names[1:3]]
    assert [rows[k]['jp'] for k in refs]==[rows[k]['jp'] for k in ('10713:005025','10713:005128')]
    assert [l for l in data.splitlines() if b'skillName' in l and b'%326A' not in l]==[
        l for l in result.splitlines() if b'skillName' in l]
    return set(refs)


def cast_references(rows,shipped,metrics):
    import display_names
    _,aliases=display_names.labels(rows,shipped,metrics)
    refs=load(TR/'reference/scene-roles.en.json')
    assert len(refs)==68
    files={}
    matched=0
    for k,label in refs.items():
        r=rows[k]
        i=int(k[:5])
        if i not in files:files[i]=slot(i)
        data=files[i]
        p=r['offset']
        assert data[p:].startswith(r['jp'].encode('cp932')+b'"')
        var=re.search(rb'(cast\d+)\s*=\s*"$',data[:p])[1]
        if r['jp'] in aliases:
            assert aliases[r['jp']]==label
            matched+=1
        else:
            if r['file'].endswith('.BIN'):
                a,b=next((a,b) for a,b in split(data) if a<=p<b)
                data=data[a:b]
            assert not re.search(rb'\btalk_\w+\([^;]*\b'+var+rb'\b',data),k
    assert matched==52
    return set(refs)


def check_scene_roles(rows,labels,metrics):
    from build import SCENE_ROLES, scene_speakers
    assert labels.keys()=={f'{i:05}:{p:06x}' for i,ps in SCENE_ROLES.items() for p in ps}
    calls=0
    for i,positions in SCENE_ROLES.items():
        src=slot(i)
        edits=[]
        for p in positions:
            k=f'{i:05}:{p:06x}'
            assert measured(labels[k],*metrics)[1]<=208,k
            edits.append((p,rows[k]['jp'].encode('cp932'),labels[k].encode('ascii')))
        expanded=sorted(scene_speakers(i,src,edits))
        result=rebuild(src,expanded,True)
        reverse=[]
        delta=0
        for p,var,label in expanded:
            reverse.append((p+delta,label,var))
            delta+=len(label)-len(var)
        assert rebuild(result,reverse,True)==src,i
        calls+=len(expanded)
    assert calls==26,calls


def action_keys(rows,menus,metrics,speakers,shipped):
    import display_names
    _,aliases = display_names.labels(rows,shipped,metrics)
    covered = Counter()
    seen_speakers = set()
    # Only commands with internal literal arguments. Exclude dialogue and UI calls.
    ops = set(b"""move set_para_eva bup_chr get_item set_para set_cau_chr put motion
        set_bg set_target voice set_cau move3 leave free_req general_deed run
        set_cau_chr_int set_para_dir del_cau_chr del_cau general_deed2 ret_move
        dbg_all_param_max del_item kill approach general_deed_eva""".split())
    arrays = {10208:(b'item_List',489,b'get_item( item_List[ item ]'),
              10349:(b'socks_list',22,b'soks_name = socks_list[i]'),
              10910:(b'character_list',22,b'target = character_list[i]'),
              10922:(b'ability',5,b'skill = ability[ period ]')}
    files = {}
    for k,r in rows.items():
        if r['kind']=='quoted' and r['file'].endswith('.AQA'):
            files.setdefault(int(k[:5]),{})[r['offset']]=k
    kept = set()
    seen = set()
    for member,indices in files.items():
        data = slot(member)
        clean = re.sub(rb'#[^\r\n]*',lambda m:b' '*len(m[0]),data)
        if member in arrays:
            name,n,use = arrays[member]
            a = clean.index(name)
            b = clean.index(b';',a)
            keys = {k for p,k in indices.items() if a<p<b}
            assert len(keys)==n and use in clean[b:]
            assert all(data[p:p+len(rows[k]['jp'].encode('cp932'))]==rows[k]['jp'].encode('cp932')
                       for p,k in indices.items() if k in keys)
            kept.update(keys)
        edits = []
        speaker_edits = []
        for m in re.finditer(rb'(?m)^\s*(\w+)\s*\(((?:"[^"\r\n]*"|[^";()])*)\)\s*;',clean):
            for z in re.finditer(rb'"([^"\r\n]*)"',m[2]):
                p = m.start(2)+z.start(1)
                if p not in indices or re.search(rb'[\[.]\s*"$',clean[max(0,p-12):p]):
                    continue
                k = indices[p]
                if m[1] in (b'talk_gt',b'talk_gy',b'talk_tu',b'param_win_chr'):
                    jp = rows[k]['jp']
                    assert z[1]==jp.encode('cp932')
                    if k in speakers:
                        assert m[1] in (b'talk_gt',b'talk_tu',b'talk_gy')
                        assert re.fullmatch(rb'\s*"\w+"\s*,\s*"\d+"\s*,\s*',m[2][:z.start()])
                        tail=m[2][z.end():].strip()
                        assert tail==(b', 1' if k in ('10908:002c28','10922:003414') else b'')
                        en = speakers[k]
                        assert re.fullmatch(r"[A-Za-z '?-]{1,20}",en)
                        assert measured(en,*metrics)[0]<=min(208,9*len(en)+6)
                        speaker_edits.append((p,z[1],en.encode('ascii')))
                        seen_speakers.add(k)
                    elif jp in aliases and m[1]!=b'param_win_chr':
                        covered['alias']+=1
                        kept.add(k)
                    elif jp=='\u4e3b\u4eba\u516c':
                        covered['player']+=1
                        kept.add(k)
                if m[1] in ops:
                    assert z[1]==rows[k]['jp'].encode('cp932')
                    kept.add(k)
                if k in menus:
                    assert member==10208 and m[1] in (b'comm_select',b'shop_time_list')
                    assert measured(menus[k],*metrics)[1]<=320
                    assert re.fullmatch(r"[\w ?]+",menus[k])
                    edits.append((p,z[1],menus[k].encode('ascii')))
                    seen.add(k)
        if speaker_edits:
            undo,delta = [],0
            for p,src,dst in speaker_edits:
                undo.append((p+delta,dst,src))
                delta += len(dst)-len(src)
            updated=rebuild(data,speaker_edits,False)
            assert rebuild(updated,undo,False)==data
            portraits=rb'\bbup_chr\s*\([^;]*\);'
            assert re.findall(portraits,updated)==re.findall(portraits,data)
        if edits:
            undo,delta = [],0
            for p,src,dst in edits:
                undo.append((p+delta,dst,src))
                delta += len(dst)-len(src)
            result = rebuild(data,edits,False)
            assert rebuild(result,undo,False)==data
            times = re.findall(rb'"(\d+) (minutes?|hours?)",\s*"",\s*(\d+),',result)
            assert len(times)==20
            for i,(amount,unit,minutes) in enumerate(times):
                assert int(minutes)==(60*i or 30)==int(amount)*(60 if unit.startswith(b'hour') else 1)
    assert len(seen)==len(menus)==35
    assert covered=={'alias':378,'player':63},covered
    assert seen_speakers==speakers.keys() and len(speakers)==110
    assert len(kept)==3187,len(kept)
    return kept


def extra_choices(rows,values,metrics):
    assert len(values)==89
    check_member(rows,values,9660)
    for k,t in values.items():
        assert measured(t,*metrics)[1]<=320,k
        assert not re.search(r'["\\\r\n#]',t)
    for i in (10208,10209,10332,10338,10713,10804):
        data = slot(i)
        edits,undo,delta = [],[],0
        pairs = {}
        for k,t in sorted(values.items()):
            if int(k[:5])!=i:
                continue
            p = rows[k]['offset']
            src,dst = rows[k]['jp'].encode('cp932'),t.encode('ascii')
            assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
            if (i==10713 and p>=0x8bfd) or (i==10804 and p>=0x55ba):
                prefix = data[data.rfind(b'\n',0,p)+1:p].strip()
                pairs.setdefault(src,[]).append((prefix,dst))
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        assert len(pairs)=={10713:3,10804:9}.get(i,0)
        assert len({v[0][1] for v in pairs.values()})==len(pairs)
        for pair in pairs.values():
            assert pair==[(b'"',pair[0][1]),(b'case "',pair[0][1])]
        assert edits and rebuild(rebuild(data,edits,False),undo,False)==data


def relationship_notices(rows,values,metrics):
    assert len(values)==44
    for member in (10174,10176):
        check_member(rows,values,member)
        template = values[f'{member}:000041']
        assert re.findall(r'%950.',template)==['%950A','%950B','%950C']
        for name,rating,change in [('Nozomi Higashihara','Friendship','decreased'),
                                   ('\u3000'*7,'\u3000'*3,'\u3000'*2)]:
            msg = template.replace('%950A',name).replace('%950B',rating).replace('%950C',change)
            assert measured(msg,*metrics)[1]<=526
    data = slot(10208)
    edits,undo,delta = [],[],0
    for k,t in sorted(values.items()):
        if not k.startswith('10208:'):
            continue
        r = rows[k]
        p = r['offset']
        src,dst = r['jp'].encode('cp932'),t.encode('ascii')
        assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
        assert re.match(rb'\s*(str|disp_txt|ud_name|midasi|chara_str) =',data[data.rfind(b'\n',0,p)+1:p])
        assert not re.search(rb'["#\r\n]',dst)
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    assert len(edits)==42
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data
    assert values['10208:00fbb1']==values['10208:018a05']
    for target in ('Takayuki Setoguchi','Higashihara'+values['10208:00fbb1']):
        msg = 'Nozomi Higashihara'+values['10208:0106c9']+target+values['10208:0106db']
        msg += 'Friendship'+values['10208:0106ef']+values['10208:010309']+values['10208:010700']
        assert all(measured(s,*metrics)[1]<=526 for s in msg.split(r'\n'))


def debug_print(rows,values):
    files = {}
    for k in sorted(values):
        files.setdefault(int(k[:5]),[]).append(k)
    assert len(files)==85 and len(values)==2260
    for member,keys in files.items():
        data = slot(member)
        edits,undo,delta = [],[],0
        for k in keys:
            r = rows[k]
            p = r['offset']
            assert r['kind']=='quoted'
            assert re.fullmatch(rb'\s*print\(\s*"',data[data.rfind(b'\n',0,p)+1:p]),k
            src,dst = r['jp'].encode('cp932'),values[k].encode('ascii')
            assert data[p:p+len(src)+1]==src+b'"'
            assert not re.search(rb'["\\#\r\n]',dst)
            if tag := re.match(rb'\w+:',src):
                assert dst.startswith(tag[0])
            if src.startswith(b'hint'):
                assert values[k].endswith(' '+str(int(r['jp'][-1])))
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        assert rebuild(rebuild(data,edits,False),undo,False)==data


def debug_options(rows,values,translations,metrics):
    import debug_choices
    assert len(values)==93 and load(TR/'reference/debug-menu-keys.en.json').keys()<=values.keys()
    assert all(measured(t,*metrics)[1]<=400 and t.isascii() for t in values.values())
    data=slot(10208)
    edits=[(rows[k]['offset'],rows[k]['jp'].encode('cp932'),t.encode('cp932'))
           for k,t in translations.items() if k.startswith('10208:')]
    result=debug_choices.rewrite(data,edits)
    assert len(result)<=len(data)
    debug_choices.verify(result,edits)


def debug_menus(rows,values,metrics):
    data = slot(10208)
    clean = re.sub(rb'#[^\r\n]*',lambda m:b' '*len(m[0]),data)
    calls = list(re.finditer(rb'(?m)^[ \t]*(select|yes_no|mess)\s*\(((?:"[^"\r\n]*"|[^";()])*)\)\s*;?',clean))
    held = load(TR/'reference/debug-menu-keys.en.json')
    assert len(held)==90 and len(values)==633 and values.keys().isdisjoint(held)
    edits,undo,delta = [],[],0
    for k,t in sorted((values | held).items()):
        r = rows[k]
        assert r['file']=='DBG.AQA' and r['kind']=='quoted'
        p = r['offset']
        call, = [m for m in calls if m.start()<p<m.end()]
        src,dst = r['jp'].encode('cp932'),t.encode('cp932')
        assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
        if k in held:
            assert call[1]==b'select'
            continue
        assert not re.search(r'["#\r\n]|\\(?!n)',t)
        assert re.findall(r'^\d+:|\(B\d+\)|×|→',t)==re.findall(r'^\d+:|\(B\d+\)|×|→',r['jp']),k
        limit = 400 if call[1]==b'select' else 526
        assert all(measured(line,*metrics)[1]<=limit for line in t.split(r'\n')),k
        edits.append((p,src,dst))
        undo.append((p+delta,dst,src))
        delta += len(dst)-len(src)
    result = rebuild(data,edits,False)
    assert rebuild(result,undo,False)==data


def event_prompts(rows,prompts,choices,metrics):
    values = prompts | choices
    assert len(choices)==304 and len(values)==503
    menus = variables = 0
    counts = Counter()
    files = {}
    for k in sorted(values):
        r = rows[k]
        assert r['kind']=='quoted' and r['file'].endswith('.AQA')
        files.setdefault(int(k[:5]),[]).append(k)
    for member,keys in files.items():
        data = slot(member)
        clean = re.sub(rb'#[^\r\n]*',lambda m:b' '*len(m[0]),data)
        spans = {}
        for k in keys:
            if k not in prompts:
                continue
            p = rows[k]['offset']
            a = clean.rfind(b'\n',0,p)+1
            if clean[a:p].lstrip().startswith(b'select2('):
                b = a+re.search(rb'\)\s*;',clean[a:a+1024]).end()
                spans[a,b] = []
        edits,undo,delta = [],[],0
        for k in keys:
            p = rows[k]['offset']
            src,dst = rows[k]['jp'].encode('cp932'),values[k].encode('ascii')
            assert data[p-1:p+len(src)+1]==b'"'+src+b'"'
            prefix = data[data.rfind(b'\n',0,p)+1:p]
            if k in choices:
                op = b'choice'
                if re.fullmatch(rb'\s*(?:str|select_str(?:00|01)?)\s*=\s*"',prefix):
                    assert member in (10629,10827)
                    variables+=1
                else:
                    span, = [s for s in spans if s[0]<=p<s[1]]
                    spans[span].append(values[k])
            else:
                op = re.match(rb'\s*(title|mess|select2)\s*\(',prefix)[1]
                counts[op]+=1
            assert not re.search(rb'["\\\r\n#]',dst)
            limit = 526 if op==b'mess' else 400 if op==b'choice' else 320
            assert measured(values[k],*metrics)[1]<=limit,k
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        for (a,b),answers in spans.items():
            menus+=1
            refs = re.findall(rb'\b(?:str|select_str(?:00|01)?)\b',clean[a:b])
            assert len(answers)+len(refs)==2 and len(set(answers))==len(answers),(member,a,answers)
        result = rebuild(data,edits,False)
        assert rebuild(result,undo,False)==data
    assert (menus,variables)==(149,11),(menus,variables)
    assert counts=={b'select2':169,b'title':28,b'mess':2}

def character_keys(rows,groups):
    from functools import lru_cache
    @lru_cache(None)
    def source(member):
        return slot(member)
    def prefix(k,r):
        p = r['offset']
        data = source(int(k[:5]))
        assert data[p:].startswith(r['jp'].encode('cp932')),k
        return data[data.rfind(b'\n',0,p)+1:p]

    display = load(WORK/'glossary/character-display.json')['characters']
    items = {r['jp'] for r in load(WORK/'glossary/items.json')['items']}
    names = {r['source']: (c['charaId'],field,r['en']) for c in display
             for field,r in c['fields'].items()}
    roster = groups['battle-roster.en.json']
    full = [roster[k] for k in sorted(roster) if k.startswith('01590:')]
    assert len(names)==276 and len(display)==len(full)==69
    kept = set()
    counts = Counter()
    for k,r in rows.items():
        if r['file'] in ('CHR000.DBX','CHR001.DBX','CHR002.DBX'):
            field = r['kind'][6:]
            assert prefix(k,r).strip()==field.encode('ascii'),k
            if k in names:
                i,label,value = names[k]
                data = source(int(k[:5]))
                record = data[data.rfind(b'\n{',0,r['offset']):r['offset']]
                assert int(re.search(rb'charaId\s+(\d+)',record)[1])==i and field==label,k
                assert value and value.isascii() and value in full[i],k
                if label=='name':
                    assert value==full[i]
                counts['display']+=1
            elif re.fullmatch(r'item0[1-4]|npc_item',field):
                assert r['jp'] in items,k
                counts['item']+=1
            elif field=='npc_word':
                assert r['jp']=='靴下' and any(r['jp'] in s for s in items)
                counts['substring']+=1
            else:
                assert re.fullmatch(r'flag|f\d\d',field) and re.search(r'フラグ$|カウンタ[１２]?$',r['jp']),k
                counts['flag']+=1
            kept.add(k)
        elif r['kind']=='quoted' and r['file'].endswith('.AQA'):
            # Match only the first literal index, never a display call or comparison.
            m = re.search(rb'(\$chr|\.(?:flag|eva|cau|cau_param|param|have))\s*\[\s*"$',prefix(k,r))
            if m:
                assert source(int(k[:5]))[r['offset']+len(r['jp'].encode('cp932')):][:1]==b'"',k
                kept.add(k)
                counts[m[1].decode()]+=1
    assert counts['display']==276 and counts['item']==156 and counts['flag']==1076
    print('Character fields and literal indices',counts)
    return kept

def paired_battle_labels(rows,values,metrics, *, output=None):
    pairs = [(1609,1610,38),(1611,1592,98),(1593,1594,99),(1595,1596,75)]
    counts = {member:n for a,b,n in pairs for member in (a,b)}
    battle_strings(rows,values,metrics,counts,output=output)
    labels = {m:sorted(k for k in values if k.startswith(f'{m:05}:')) for m in counts}
    terms = load(WORK/'glossary/genju.json')['terms']
    for k in labels[1609][:36]:
        assert terms[rows[k]['jp']]==values[k],k
    for a,b,n in pairs:
        for x,y in zip(labels[a],labels[b],strict=True):
            assert measured(values[y],*metrics)[1]<=measured(values[x],*metrics)[1],(x,y)
            if rows[x]['jp']==rows[y]['jp']:
                assert values[x]==values[y],(x,y)
    for a,b in [(1609,1611),(1610,1592)]:
        assert [values[k] for k in labels[a][-2:]]==[values[k] for k in labels[b][:2]]

def battle_strings(rows,values,metrics,counts, *, output=None):
    import unicodedata
    assert len(values)==sum(counts.values())
    for member,count in counts.items():
        data = slot(member)
        keys = sorted(k for k in rows if k.startswith(f'{member:05}:')
                      and rows[k]['kind']=='field.strdata')
        assert len(keys)==count and set(keys)<=values.keys()
        edits,undo,delta = [],[],0
        for k in keys:
            p = rows[k]['offset']
            src,dst = rows[k]['jp'].encode('cp932'),values[k].encode('ascii')
            assert data[p-8:p].rstrip()==b'strdata' and data[p:p+len(src)]==src
            assert not re.search(rb'[\r\n\t#]',dst)
            assert measured(values[k],*metrics)[1]<=240,k
            if member==1608:
                assert unicodedata.normalize('NFKC',rows[k]['jp'])==values[k].replace(' ','')
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        result = rebuild(data,edits,False)
        assert rebuild(result,undo,False)==data
        assert result.count(b'strdata')==data.count(b'strdata')
        if output is not None:
            assert member not in output
            output[member]=result

ROSTER_COUNTS={1590:69,1591:69,1597:8,1598:16,1599:27,1600:16,1601:9,
               1602:69,1603:17,1604:8,1605:8,1606:8,1607:21,1608:20}

def scene_menus(rows,groups,shipped,metrics):
    text = groups['scene-menus.en.json']
    files = {'COMMAND.DBX','TITLE.DBX','OPTION.DBX','FREE2DSYSTEM.DBX',
             'TEST.DBX','TEXTTEST.DBX','D-15.DBX'}
    keys = {k for k,r in rows.items() if r['kind']=='field.title' or
            r['file']=='DEBUGLIST.DBX' or (r['kind']=='field.text' and
            r['file'] in files and k not in shipped)}
    kept = {k for k in keys if rows[k]['jp'] in 'ＡＣＤ●'}
    assert len(kept)==4 and len(text)==128 and set(text)==keys-kept
    assert sum(k.startswith('00006:') for k in text)==48
    assets={0xa95:b'black',0xf3d:b's04',0xf4e:b'SCHEDULE',0xf61:b's06',0xf72:b's12'}
    for member in {int(k[:5]) for k in text}:
        data = slot(member)
        edits,undo,delta = [],[],0
        for k in sorted(k for k in text if int(k[:5])==member):
            p = rows[k]['offset']
            src,dst = rows[k]['jp'].encode('cp932'),text[k].encode('ascii')
            assert data[p:p+len(src)]==src and not re.search(rb'[\t\r\n#]',dst),k
            before = data[:p].rstrip(b' \t').split(b'\n')[-1].strip()
            if rows[k]['kind']=='field.assetLabel':
                assert member==6 and not before and dst.split()==[dst]
                assert data[p+len(src):].split(b'\r\n',1)[0].strip()==assets.pop(p)
                assert src.partition(b':')[:2]==dst.partition(b':')[:2] or b':' not in src+dst
            else:
                assert before==rows[k]['kind'][6:].encode('ascii'),(k,before)
            cap = 526
            if member in (11,11246) and b'textsize' in data[p-60:p]:
                cap = 18*int(re.findall(rb'textsize\s+(\d+)',data[p-60:p])[-1])
            if member==1323:
                left,right = re.findall(rb'box\s+(\d+),\s*\d+,\s*(\d+)',data[p-80:p])[-1]
                cap = min(int(right)-int(left),168)
            assert measured(text[k],*metrics)[1]<=cap,(k,cap)
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        assert rebuild(rebuild(data,edits,False),undo,False)==data
    assert not assets
    return kept

def animal_hangar(rows,groups,shipped,metrics):
    import unicodedata
    text = groups['animal-hangar.en.json']
    kept = set()
    for member,count in [(0,28),(15,13),(9274,27)]:
        data = slot(member)
        keys = sorted(k for k,r in rows.items() if k.startswith(f'{member:05}:')
                      and r['kind']=='field.text')
        assert len(keys)==count
        edits,undo,delta = [],[],0
        for k in keys:
            if k in shipped:
                continue
            jp = rows[k]['jp']
            if k not in text:
                assert unicodedata.normalize('NFKC',jp).strip() in {'/','+','%','-','m','ms'},k
                kept.add(k)
                continue
            p = rows[k]['offset']
            src,dst = jp.encode('cp932'),text[k].encode('ascii')
            assert data[p:p+len(src)]==src
            cap = int(re.findall(rb'textsize\s+(\d+)',data[p-90:p])[-1])*18
            assert jp.count(r'\n')==text[k].count(r'\n')
            assert all(measured(l,*metrics)[1]<=cap for l in text[k].split(r'\n')),k
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        assert rebuild(rebuild(data,edits,False),undo,False)==data
    assert len(text)==40 and len(kept)==20
    return kept

def battle_reports(rows,groups,metrics):
    import unicodedata
    values = groups['battle-reports.en.json']
    assert len(values)==104
    scenes = groups['battle-scenes.en.json']
    assert len(scenes)==250
    values = values | scenes
    # Member, English group, first message number, count, TESTMSG start and end.
    characters = [(4206,'battle-c00',173,131,174,306),
                  (4207,'battle-c01',304,131,306,437),
                  (4208,'battle-c02',435,131,437,569),
                  (4209,'battle-c03',566,135,569,702),
                  (4210,'battle-c04',697,131,702,834),
                  (4211,'battle-c05',828,132,834,966),
                  (4212,'battle-c06',959,131,966,1097),
                  (4213,'battle-c07',1090,131,1097,1228),
                  (4214,'battle-c08',1221,132,1228,1360),
                  (4215,'battle-c09',1352,132,1360,1492),
                  (4216,'battle-c10',1483,131,1492,1624),
                  (4217,'battle-c11',1614,131,1624,1755),
                  (4218,'battle-c12',1745,131,1755,1886),
                  (4219,'battle-c13',1876,131,1886,2017),
                  (4220,'battle-c14',2007,131,2017,2148),
                  (4221,'battle-c15',2138,131,2148,2279),
                  (4222,'battle-c16',2269,131,2279,2410),
                  (4223,'battle-c17',2400,131,2410,2541),
                  (4224,'battle-c18',2531,131,2541,2672),
                  (4225,'battle-c19',2662,131,2672,2803),
                  (4226,'battle-c20',2793,131,2803,2934),
                  (4227,'battle-c21',2924,131,2934,3065),
                  (4228,'battle-c22',3055,131,3065,3196),
                  (4229,'battle-c23',3186,131,3196,3327),
                  (4230,'battle-c24',3317,131,3327,3458),
                  (4231,'battle-c25',3448,131,3458,3589),
                  (4232,'battle-c26',3579,131,3589,3720),
                  (4233,'battle-c27',3710,131,3720,3851),
                  (4234,'battle-c28',3841,131,3851,3982),
                  (4235,'battle-c29',3972,131,3982,4113),
                  (4236,'battle-c30',4103,131,4113,4244),
                  (4237,'battle-c31',4234,131,4244,4375)]
    # C32 onward share C31's speaker layout but have no TESTMSG copy.
    shared_positions = (2,43,68,69,70,71,72)
    for n in range(32,73):
        characters.append((4206+n,f'battle-c{n}',173+131*n,131,4375,4375))
    briefings = groups['battle-briefings.en.json']
    assert len(briefings)==105 and set(briefings)=={
        k for k,r in rows.items() if r['file']=='SMSGDB1.DBX' and r['kind']=='field.text'}
    values.update(briefings)
    alerts = groups['battle-alerts.en.json']
    assert len(alerts)==33 and set(alerts)=={
        k for k,r in rows.items() if r['file'] in ('BAMSGDB1.DBX','BEMSGDB1.DBX')
        and r['kind']=='field.text'}
    values.update(alerts)
    limits = {4204:21,4205:12,4279:180,4280:105,4281:174}
    for member,group,start,count,first,last in characters:
        part = groups[group+'.en.json']
        if member >= 4239 and len(part) == len(shared_positions):
            assert first==last==limits[4281]
        else:
            assert len(part)==count+last-first and first==limits[4281]
        limits[member],limits[4281] = count,last
        values.update(part)
    cast = load(WORK/'glossary/characters.json')['characters']
    widest = lambda field: max((c[field] for c in cast),key=lambda s:measured(s,*metrics)[1])
    samples = {'<name>':widest('short'),'<name2>':widest('short'),'<fullname>':widest('en'),
               '<year>':'2006','<month>':'12','<num>':'999','<area>':'Aomori',
               '<strategy>':'Civilian Rescue','<enemy>':'Penta Fifth Generation',
               '<pentaname>':'Penta Fifth Generation','<unit>':'Heavy Assault Scout',
               '<tname>':'Heroine Heaven','<pcname>':widest('en'),'<uragen>':'Penta Fifth Generation',
               '<meiyo>':widest('en'),'<uragiri>':widest('en')}
    samples.update({'<ccname>':'Heavy Assault Scout','<ccpart>':'Right Shoulder',
                    '<pmareadata>':'Northwest Aomori',
                    **{f'<pmtime{i}>':'999' for i in range(3)}})
    compare = {}
    widths = []
    fields = {}
    for bank,limit in limits.items():
        keys = sorted(k for k,r in rows.items() if k.startswith(f'{bank:05}:')
                      and r['kind']=='field.text')[:limit]
        assert len(keys)==limit
        if 4238 <= bank <= 4278:
            part = groups[f'battle-c{bank-4206}.en.json']
            positions = shared_positions if len(part)==len(shared_positions) else range(limit)
            assert set(part)=={keys[i] for i in positions},bank
        else:
            positions = range(limit)
        fields[bank] = []
        data = slot(bank)
        edits,undo = [],[]
        delta = 0
        for i in positions:
            k = keys[i]
            jp,text = rows[k]['jp'],values[k]
            # Literal references in C43, C57 and C67 are not angle-bracket tags.
            refs = r'%|KBM[0-9]+'
            assert re.findall(refs,unicodedata.normalize('NFKC',jp))==re.findall(refs,text),k
            p = rows[k]['offset']
            src,dst = jp.encode('cp932'),text.encode('cp932')
            assert data[p-5:].startswith(b'text\t'+src+b'\r\n'),k
            prefix = data[data.rfind(b'msgno',0,p):p]
            msg = int(re.search(rb'msgno\s+(\d+)',prefix)[1])
            speaker = int(re.findall(rb'chara\s+(-?\d+)',prefix)[-1])
            fields[bank].append((msg,speaker,jp,text))
            if bank in (4204,4205):
                assert msg==i and text.count('%')==jp.count('％'),k
            if bank in (4279,4281) and 52<=i<(180 if bank==4279 else 174):
                assert msg==(30000+i-173 if i>=173 else i-(3 if bank==4281 else 0)),k
                if i not in (53,93,94,95,96):
                    signature = speaker,jp.replace('▽',r'\n'),text.replace('▽',r'\n')
                    assert compare.setdefault(i,signature)==signature,k
                if i==96:
                    assert ('Wounded Lion Medal' if bank==4279 else 'two ranks') in text
            for pattern in (r'<[a-z0-9]+>',r'\d+(?:\.\d+)?%',r'\\n|▽|[<>]'):
                source = unicodedata.normalize('NFKC',jp).replace('・','.')
                assert re.findall(pattern,source)==re.findall(pattern,text),k
            for line in re.split(r'\\n|▽',text):
                assert len(line)<=46 and measured(line,*metrics)[1]<=526,k
                preview = re.sub(r'<[a-z0-9]+>',lambda m:samples[m[0]],line.lstrip('\t'))
                assert len(preview)<=46,(k,preview)
                widths.append((measured(preview,*metrics)[1],k,preview))
            edits.append((p,src,dst))
            undo.append((p+delta,dst,src))
            delta += len(dst)-len(src)
        if bank==4280:
            assert sorted({r[0] for r in fields[bank]})==list(range(43))
        result = rebuild(data,edits,False)
        assert rebuild(result,undo,False)==data
        assert re.sub(rb'\ttext\t[^\r\n]*',b'',result)==re.sub(rb'\ttext\t[^\r\n]*',b'',data)
    for member,group,start,count,first,last in characters:
        reference = fields[member]
        if member >= 4239:
            partial = len(reference)==len(shared_positions)
            for j,pos in enumerate(shared_positions):
                record = reference[j if partial else pos]
                assert record[0]==start+pos and record[1:]==fields[4238][pos][1:],(member,pos)
            if partial:
                continue
        def grouped(records,base):
            buckets = {}
            for number,speaker,jp,text in records:
                buckets.setdefault(number-base,[]).append((speaker,jp,text))
            assert list(buckets)==list(range(131)),member
            return buckets
        original = grouped(reference,start)
        if first == last:
            assert [r[1] for r in reference] == [r[1] for r in fields[4237]],member
            continue
        shadow = grouped(fields[4281][first:last],start-3)
        for pos,lines in original.items():
            parallel = shadow[pos]
            if len(lines)!=len(parallel):
                assert (member,pos,len(lines),len(parallel)) in {
                    (4206,40,1,2),(4208,40,1,2),(4209,115,2,1),(4209,116,2,1),
                    (4210,40,1,2),(4216,40,1,2)}
                assert len({r[0] for r in lines+parallel})==1
            for (role,source,english),(speaker,jp,text) in zip(lines,parallel):
                assert speaker==role,(member,pos)
                if member==4224 and pos==59:
                    assert jp.replace('\t','')==source and text.replace('\t','')==english
                if jp==source.replace('▽',r'\n'):
                    assert text==english.replace('▽',r'\n'),(member,pos)
    assert max(widths)[0]<=526,max(widths)
    print('Battle reports and scenes',len(values),max(widths))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true',help='write the separate script progress report')
    args=p.parse_args()
    # Baseline before scripts/ was integrated into the disc.
    version='0.1.42'
    build=load(WORK/'ui'/f'build-{version}.json')
    rows={r['id']:r for r in load(SRC/'rows.json')}
    sources={k:r['jp'] for k,r in rows.items()}
    shipped={}
    for path in TR.glob('*.en.json'):
        values=load(path)
        assert not shipped.keys()&values.keys(),path
        shipped.update(values)
    assert shipped.keys()==build['widths'].keys()|set(build['deferred'])
    queued={}
    groups={}
    for path in sorted(QUEUE.glob('*.en.json')):
        values=load(path)
        check(values,sources)
        assert not (queued.keys()|shipped.keys())&values.keys(),path
        working=path.with_name(path.name.replace('.en.json','.json'))
        if working.exists():
            items=load(working)
            assert len({r['id'] for r in items})==len(items)
            assert all(r['jp']==sources[r['id']] for r in items)
            assert {r['id']:r['en'] for r in items if r['status']=='proofread'}==values,path
        queued.update(values)
        groups[path.name]=values
    rival_menu(rows,groups['rival-menu.en.json'],build['metrics'])
    topics=argument_topics(rows,groups['argument-topics.en.json'])
    dialogue(rows,groups['rivals.en.json']|groups['arguments.en.json'],shipped,build['metrics'],topics)
    kept=addresses(rows,groups['addresses.en.json'])
    kept.update(cookie_headers(rows))
    war_log(rows,groups,shipped,build['metrics'])
    class_challenge(rows,groups,shipped,build['metrics'])
    recovery(rows,groups,shipped,build['metrics'])
    reputation(rows,groups,shipped,build['metrics'])
    lovers_quarrel(rows,groups,shipped,build['metrics'])
    command_events(rows,groups,shipped,build['metrics'])
    suspicion_events(rows,groups,shipped,build['metrics'])
    war_endings(rows,groups,shipped,build['metrics'])
    crushes(rows,groups,shipped,build['metrics'])
    complaints_and_pranks(rows,groups,shipped,build['metrics'])
    praise_and_training(rows,groups,shipped,build['metrics'])
    looks_and_rumors(rows,groups,shipped,build['metrics'])
    training_and_jealousy(rows,groups,shipped,build['metrics'])
    support_and_items(rows,groups,shipped,build['metrics'])
    gossip_and_mediation(rows,groups,shipped,build['metrics'])
    lovers_and_invitations(rows,groups,shipped,build['metrics'])
    television(rows,groups,shipped,build['metrics'])
    walk_and_dinner(rows,groups,shipped,build['metrics'])
    whereabouts(rows,groups,shipped,build['metrics'])
    kept.update(general_chat(rows,groups,shipped,build['metrics']))
    kept.update(late_scenes(rows,groups,build['metrics']))
    guest_profiles(rows,groups,shipped,build['metrics'])
    kept.update(staff_roll(rows,groups,build['metrics']))
    kept.update(animal_hangar(rows,groups,shipped,build['metrics']))
    kept.update(scene_menus(rows,groups,shipped,build['metrics']))
    kept.update(character_keys(rows,groups))
    event_prompts(rows,groups['event-prompts.en.json'],groups['event-choices.en.json'],build['metrics'])
    debug_menus(rows,groups['debug-menus.en.json'],build['metrics'])
    debug_options(rows,groups['debug-options.en.json'],shipped|queued,build['metrics'])
    debug_print(rows,groups['debug-print.en.json'])
    relationship_notices(rows,groups['relationship-notices.en.json'],build['metrics'])
    extra_choices(rows,groups['extra-choices.en.json'],build['metrics'])
    editor_names(rows,groups['editor-names.en.json'],build['metrics'])
    chapter_profiles(rows,groups['chapter-profiles.en.json'],build['metrics'])
    system_notices(rows,groups['system-notices.en.json'],build['metrics'])
    kept.update(mission_selection(rows))
    import save_names
    save_names.audit(rows,groups['save-names.en.json'])
    import character_events
    kept.update(character_events.actor_index(rows))
    kept.update(name_separators(rows))
    numbers=numeric_fields(rows)
    kept.update(numbers)
    kept.update(character_events.audit(rows,groups,build["metrics"]))
    import war_status
    kept.update(war_status.audit(rows,groups,build['metrics']))
    import life_history
    kept.update(life_history.audit(rows,groups,build["metrics"]))
    import parameter_panel
    kept.update(parameter_panel.audit(rows,groups,build['metrics']))
    from free_event_keys import audit_free_events
    kept.update(audit_free_events(rows,groups['map-caption.en.json'],build['metrics']))
    from free_event_keys import audit_routines
    kept.update(audit_routines(rows,groups['free-fallback.en.json']))
    from status_fields import audit_status
    kept.update(audit_status(rows,groups['status-traits.en.json'],build['metrics']))
    kept.update(hangar_status(rows,groups,build['metrics']))
    import result_screen
    import unit_screen
    unit_screen.audit(rows,groups['unit-screen.en.json'],build['metrics'])
    result_screen.audit(rows,groups['result-screen.en.json'],build['metrics'])
    for name,read in [('model-keys',model_keys),('terrain-keys',terrain_identifiers)]:
        links=read(rows)
        assert links==load(TR/'reference'/(name+'.en.json'))
        kept.update(links)
    kept.update(profile_fields(rows,groups['profile-classes.en.json'],build['metrics']))
    kept.update(executable_lookups(rows))
    hangar_fields(rows,groups['hangar-fields.en.json'],build['metrics'])
    confirm_buttons(rows,groups['confirm-buttons.en.json'],build['metrics'])
    kept.update(overlay_keys(rows))
    recovery_menu(groups['overlay-recovery.en.json'],groups['system-events.en.json'],build['metrics'])
    appearance_menu(rows,groups['appearance-menu.en.json'],build['metrics'])
    system_events(rows,groups['system-diagnostics.en.json']|groups['system-events.en.json']|groups['stat-readouts.en.json']|
                  groups['search-log.en.json']|groups['scene-log.en.json']|groups['gear-help.en.json']|
                  groups['results-log.en.json']|groups['free-log.en.json']|groups['motion-menu.en.json']|
                  groups['confirm-buttons.en.json']|groups['hangar-fields.en.json'],
                  groups['system-notices.en.json']|groups['free-activities.en.json']|groups['appearance-menu.en.json']|
                  groups['overlay-recovery.en.json']|groups['profile-classes.en.json']|groups['status-traits.en.json']|groups['map-caption.en.json']|groups['free-fallback.en.json'],
                  shipped,build['metrics'])
    kept.update(event_fields(rows))
    kept.update(condition_keys(rows))
    compiled_logs(rows,groups['compiled-log.en.json'],build['metrics'])
    kept.update(compiled_lookups(rows,groups['shared-print.en.json']))
    training_orders(rows,groups['training-orders.en.json'],shipped|queued,build['metrics'])
    kept.update(result_aliases(rows,groups['training-results.en.json']|groups['event-results.en.json'],build['metrics']))
    box_lunches(rows,groups['box-lunches.en.json'],shipped|queued,build['metrics'])
    kept.update(compiled_actions(rows,groups['event-inserts.en.json'],shipped|queued,build['metrics']))
    social_choices(rows,groups['social-choices.en.json'],groups['compiled-log.en.json'],build['metrics'])
    kept.update(compiled_conditions(rows,groups['condition-log.en.json']))
    kept.update(battle_identifiers(rows))
    kept.update(battle_numeric(rows))
    battle_narration(rows,groups['battle-narration.en.json'],shipped,build['metrics'],groups['battle-status.en.json'])
    kept.update(cast_and_actions(rows,groups['commanders.en.json'],queued,build['metrics']))
    event_bank_menus(rows,groups['event-bank-menus.en.json'],shipped|queued,build['metrics'])
    kept.update(scene_keys(rows,load(TR/'reference/scene-keys.en.json')))
    kept.update(reunion_names(rows,groups['reunion-names.en.json'],queued))
    check_scene_roles(rows,groups['scene-speakers.en.json'],build['metrics'])
    mob=slot(10338)
    names=groups['civilian-speakers.en.json']
    assert len(names)==5 and mob.count(b'mname')==7
    assert b'bup_name( cast2, mname );' in mob and b'talk_gt("gt_mob", str_num , mname );' in mob
    for k,label in names.items():
        p=rows[k]['offset']
        assert k.startswith('10338:') and mob[:p].endswith(b'mname = "')
        assert measured(label,*build['metrics'])[1]<=208
    check_substitutions(rows,shipped|queued)
    kept.update(cast_references(rows,shipped,build['metrics']))
    kept.update(penguin_skills(rows,shipped|queued))
    kept.update(compiled_speakers(rows,groups['compiled-speakers.en.json'],build['metrics']))
    kept.update(compiled_nontext(rows))
    kept.update(command_headers(rows))
    kept.update(compiled_parameters(rows,shipped|queued))
    kept.update(requisition_keys(rows,shipped|queued))
    import requisition_menu
    kept.update(requisition_menu.audit(rows,groups,shipped|queued,build['metrics']))
    import activity_prompts
    kept.update(activity_prompts.audit(rows,groups['activity-prompts.en.json'],build['metrics']))
    import scene_parameters
    kept.update(scene_parameters.audit(rows,groups['item-window.en.json'],shipped|queued))
    kept.update(event_lookups(rows,shipped|queued))
    kept.update(lesson_tables(rows,shipped|queued,build['metrics']))
    kept.update(collection_menu(rows,groups['collection-menu.en.json'],shipped|queued,build['metrics']))
    software_rewards(rows,groups['software-rewards.en.json'],shipped|queued,build['metrics'])
    tables=scene_tables(rows,shipped|queued,build['metrics'])
    assert tables==load(TR/'reference/scene-tables.en.json')
    kept.update(tables)
    kept.update(meal_scenes(rows))
    kept.update(action_keys(rows,groups['debug-clock.en.json'],build['metrics'],
                            groups['event-speakers.en.json']|groups['tutorial-speakers.en.json'],shipped))
    kept.update(look_fields(rows,groups['look-and-labels.en.json'],build['metrics']))
    battle_strings(rows,groups['battle-roster.en.json'],build['metrics'],
                   ROSTER_COUNTS)
    paired_battle_labels(rows,groups['battle-labels.en.json'],build['metrics'])
    battle_reports(rows,groups,build['metrics'])
    staged_pages(rows,groups,build['metrics'])
    kept.update(class_name_pointers(rows))
    records=executable_records(rows)
    assert not records&kept
    kept.update(records)
    assert not kept&(shipped.keys()|queued.keys())
    probable=probable_addresses(rows)
    assert len(records&probable.keys())==2952
    assert numbers&probable.keys()=={'ee:27eea0'}
    for k in records|numbers:probable.pop(k,None)
    assert not probable.keys()&(shipped.keys()|queued.keys()|kept)
    remaining=rows.keys()-shipped.keys()-queued.keys()-kept-probable.keys()
    counts=Counter(rows[k]['kind'] for k in remaining)
    from build import OUT, VERSION
    included = set(shipped)
    if OUT.exists():
        version = VERSION
        build = load(WORK/'ui'/f'build-{version}.json')
        included = build['widths'].keys() | set(build['deferred'])
        assert shipped.keys() <= included <= shipped.keys() | queued.keys()
        assert len(included) == len(build['widths']) + len(build['deferred'])
    report=dict(last_iso=version,applied=len(build['widths']),deferred=len(build['deferred']),
                reviewed_off_disc=len(queued.keys()-included),reviewed_unchanged=len(kept),pending_candidates=len(remaining),
                probable_addresses=len(probable),pending_dialogue=counts['dialogue'],
                groups={k:len(v) for k,v in groups.items()},pending_by_kind=dict(counts.most_common()))
    assert len(rows)==sum(report[k] for k in ('applied','deferred','reviewed_off_disc','reviewed_unchanged','pending_candidates','probable_addresses'))
    print({k:v for k,v in report.items() if k!='pending_by_kind'})
    if args.write:
        dump(SRC/'pending-ids.json',sorted(remaining))
        dump(SRC/'reviewed-unchanged-ids.json',sorted(kept))
        dump(SRC/'reviewed-off-disc-ids.json',sorted(queued.keys()-included))
        dump(SRC/'address-candidates.json',probable)
        audit = Counter((rows[k]['kind'],rows[k]['file']) for k in remaining)
        dump(WORK.parent/'docs/script-audit.json',
             [dict(kind=t,file=f,candidates=n) for (t,f),n in
              sorted(audit.items(),key=lambda item:(-item[1],item[0]))])
        dump(WORK.parent/'docs/script-progress.json',report)


if __name__=='__main__':
    main()
