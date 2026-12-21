"""Compare script bodies on the built disc with original ranges and approved rows."""
from build import *
from collections import Counter
from compiled import sections as programs,parse as parse_tokens

def approved_tokens(old,bank,j,tokens,*groups):
    base=next(a for i,a,b in programs(old,bank) if i==j)
    approved={k:v.encode('ascii') for group in groups
              for k,v in load(TR/(group+'.en.json')).items()}
    return {n:approved[key] for n,x in enumerate(tokens)
            if (key:=f'{bank}:{base+x.offset+4:06x}') in approved}

def outing_routes(old,data,metrics):
    def extract(bank):
        return {i:parse_tokens(bank[a:b]) for i,a,b in programs(bank,10180) if i in (104,105)}
    before=extract(old)
    after=extract(data)
    glossary=load(WORK/'glossary/terms.json')['outings']
    rows=load(TR/'outing-menus.en.json')
    assert len(rows)==78
    assert all(measured(t,*metrics)[1]<=326 for t in rows.values())
    for i,first in ((104,62),(105,55)):
        term=before[i][first].value.decode('cp932')
        assert after[i][first].value.decode('ascii')==glossary[term]
        for index in ((72,4372) if i==104 else (65,)):
            assert after[i][index].value==b'1000'
    t=after[104]
    for n in (118,154):
        assert t[n].value==before[104][62].value
    assert t[550].value==t[1003].value==t[62].value
    for j in range(5):
        origin=554+j*10
        label=glossary[before[104][origin].value.decode('cp932')].encode('ascii')
        for site in (origin,1007+10*j,1865+11*j,1927+11*j,2006+28*j,
                     635+28*j,1088+28*j,2027+28*j):
            assert t[site].value==label and t[site].source==origin,(j,site)
        assert measured('You both sing '+label.decode('ascii')+'.',*metrics)[1]<=526
    assert t[1982].value==t[2146].value==b"King's Game"
    assert [t[j].value for j in (2547,2553,2567)]==[b'Queen',b'King',b'You']
    # A single switch on select_str assigns a zero-based partner number.
    assert t[3098].value==b'select_str'
    for j in range(10):
        for base in (2795,3007,3100):
            assert t[base+8*j].value==f'No. {j+1}'.encode()
        assert t[3099+8*j].opcode==47
        assert t[3104+8*j].value==b'num_b' and t[3105+8*j].value==str(j).encode()
    dares=[t[3187+6*j].value.decode('ascii') for j in range(10)]
    assert len(set(dares))==10 and max(measured(s,*metrics)[1] for s in dares)<=234
    assert all(t[j].value==b'You' for j in (4245,4266))
    print('Verified outing menus, 5 genres, 10 number comparisons and 10 dares')

def excursion_routes(old,data,metrics):
    glossary=load(WORK/'glossary/terms.json')['outings']
    labels=load(TR/'excursion-menus.en.json')
    dialogue=load(TR/'excursions.en.json')
    assert len(labels)==46 and max(measured(v,*metrics)[1] for v in labels.values())<=326
    assert len(dialogue)==4748
    for member in ('10052','10124'):
        ids=sorted(k for k in dialogue if k.startswith(member+':'))
        if member=='10052':ids=ids[:-530]
        venues=[dialogue[k] for k in ids[-12:]]
        assert len(set(venues))==12 and set(venues)<=set(glossary.values())
        assert all(len(v)<=16 and measured(v,*metrics)[1]<=measured('Fancy Restaurant',*metrics)[1] for v in venues)
    def extract(bank):
        return {i:parse_tokens(bank[a:b]) for i,a,b in programs(bank,10180) if i in (125,127,134)}
    before=extract(old)
    after=extract(data)
    backgrounds=0
    for i,first,count in ((125,908,9),(127,733,6),(134,1254,8)):
        src=before[i]
        dst=after[i]
        choices=list(range(first,first+count*11,11))
        if i==134:choices.append(1706)
        assert len(set(dst[n].value for n in choices))==len(choices)
        for n in choices:
            term=glossary[src[n].value.decode('cp932')]
            assert term in venues
            sites=[j for j,t in enumerate(src) if t.source==n]
            shown=[]
            for j in sites:
                if src[j-2].value==b'set_bg':
                    assert dst[j].value==src[n].value and dst[j].source==j
                    backgrounds+=1
                else:
                    assert dst[j].source==n and dst[j].value==term.encode('ascii')
                    shown.append(j)
            assert len(shown)==(2 if n==1706 else 4)
            j=shown[-1]
            assert dst[j-4].value==b'set_txtchg'
            assert dst[j-2].value==(b'%310A' if i==125 else b'%316A')
        for n,t in enumerate(src):
            if n and src[n-1].value in (b'have',b'ticket_name'):
                assert dst[n].value==t.value
    assert backgrounds==22
    print('Verified outing menus, 24 venue substitutions and 22 background lookups')

def date_routes(old,data,metrics):
    def extract(bank):
        return {i:parse_tokens(bank[a:b]) for i,a,b in programs(bank,10180) if i in (125,126)}
    src,dst=extract(old),extract(data)
    script=load(TR/'dates.en.json')
    labels=load(TR/'date-menu.en.json')
    terms=load(WORK/'glossary/terms.json')['outings']
    assert len(script)==4287 and len(labels)==2
    assert labels['10180:0adf17']==terms[src[125][24].value.decode('cp932')]
    assert dst[125][269].value==b'title' and dst[125][271].source==271
    assert dst[125][271].value.decode('ascii')==labels['10180:0adf17']==script['10047:00011a'][1:-1]
    for i,sites in ((125,(24,150,2529)),(126,(22,33,46))):
        for j in sites:
            assert dst[i][j].value==src[i][j].value==src[125][24].value
    for j in (38,92,191):
        assert dst[126][j-2].value==b'set_txtchg' and dst[126][j].value==b'%311A'
    assert dst[126][41].value==dst[126][95].value==b'man'
    group=dst[126][193].value.decode('ascii')
    assert group==labels['10180:0b1e96']==terms[src[126][193].value.decode('cp932')]
    assert measured(script['10048:00004b'].replace('%311A',group),*metrics)[1]<=526
    venues=[dst[125][j].value.decode('ascii') for j in range(1231,1392,20)]
    assert len(set(venues))==9
    choices=[s for s in script.values() if '%310A' in s]
    assert len(choices)==57
    for s in choices:
        for label in venues:
            rendered=s.replace('%310A',label)
            assert len(rendered)<=46 and measured(rendered,*metrics)[1]<=526
    print('Verified date title, 513 destination combinations and missed appointments')

def relationship_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank) if i in (6,37,39,76,80,81)}
    src,dst=tables(old),tables(data)
    glossary=load(WORK/'glossary/terms.json')
    script=load(TR/'relationships.en.json')
    assert len(script)==3166 and len(load(TR/'relationship-menu.en.json'))==34
    assert len(load(TR/'group-menu.en.json'))==167
    assert len(data)<=len(old)
    npc=bank==10178
    # Both programs schedule the same event. Only replace visible weekday strings.
    before,after=src[76],dst[76]
    key=630 if npc else 498
    assert after[key-2].value==b'set_cau' and after[key].value==before[key].value
    assert glossary['terms'][after[key].value.decode('cp932')]=='Planning Meeting'
    first=600 if npc else 472
    for n,field in enumerate((b'mon',b'day',b'week_day')):
        j=first+n*6
        assert after[j-2].value==b'set_txtchg' and after[j+3].value==field
        assert after[j].value==('%003'+chr(65+n)).encode('ascii')
    days=[]
    for n in (409,420,431,442,453,464,469):
        j=n+128 if npc else n
        assert after[j-1].value==b'week_day'
        day=after[j].value.decode('ascii')
        assert day==glossary['meetingDays'][before[j].value.decode('cp932')]
        days.append(day)
    assert days=='Mon Tue Wed Thu Fri Sat Sun'.split()
    dates=[s for s in script.values() if '%003C' in s]
    assert len(dates)==53
    def check(s):
        assert '%' not in s and len(s)<=46 and measured(s,*metrics)[1]<=526,s
    for s in dates:
        for day in days:
            check(s.replace('%003A','12').replace('%003B','31').replace('%003C',day))
    # Compare the two player lists and the lookup used to identify each selection.
    party=dst[80]
    for n in range(10):
        j=(2090 if npc else 1664)+8*n
        for k in (j,j+212,j+305):
            assert party[k].source==j and party[k].value==f'No. {n+1}'.encode('ascii')
    for prog,n in ((80,922 if npc else 653),(81,863 if npc else 618)):
        assert dst[prog][n-2].value==b'set_bg' and dst[prog][n].value==src[prog][n].value
    for n in (261,287,313,677,703,729):
        j=n if npc else n+45
        assert dst[6][j].value.decode('cp932').count('％')==1
    print('Verified meeting dates',bank,371,'combinations and 10 party choices')
    if npc:return
    names=glossary['chatTopics']|glossary['relationshipTopics']
    topics=set()
    for j,t in enumerate(src[37][:254]):
        if not t.value.isascii():
            topic=dst[37][j].value.decode('ascii')
            assert topic==names[t.value.decode('cp932')]
            topics.add(topic)
    assert len(topics)==20 and dst[37][299].value==b'%914A' and dst[37][302].value==b'wadai'
    lines=[s for s in script.values() if '%914A' in s]
    assert len(lines)==57 and script['10049:000c45'] in lines
    for s in lines:
        for topic in topics:check(reaction_expanded(s.replace('%914A',topic)))
    for i,n in ((37,1432),(39,235)):
        for j,suffix,actor in ((n,b'A',b'act'),(n+8,b'B',b'pas')):
            assert dst[i][j].value==b'%089'+suffix and dst[i][j+4].value==actor
    print('Verified 1140 topic substitutions and both breakup routes')

def confession_routes(old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,10180) if i in (30,31,32,41)}
    src,dst=tables(old),tables(data)
    script=load(TR/'confessions.en.json')
    assert len(script)==2465
    assigned=set()
    for i,tokens in dst.items():
        for n,t in enumerate(tokens):
            if not t.value.startswith(b'%') or t.value==b'%019C':continue
            assert tokens[n-2].value==b'set_txtchg'
            assert tokens[n+3].value==b'chr' and tokens[n+5].value==b'name'
            assert tokens[n+4].value==(b'act' if t.value.endswith(b'A') else b'pas')
            assigned.add(t.value.decode('ascii'))
    unknown=[(k,x) for k,s in script.items() for x in controls(s)
             if x.startswith('%') and x!='%019C' and x not in assigned]
    assert sorted(unknown)==[('10012:000362','%203A'),('10063:0020be','%910B'),
        ('10063:007fe0','%040A'),('10063:007fe0','%040B'),
        ('10063:008046','%040A'),('10063:008046','%040B')]
    before,after=src[30],dst[30]
    terms=load(WORK/'glossary/terms.json')['confessionDestinations']
    labels=load(TR/'confession-menu.en.json')
    assert len(labels)==2
    for j in (41,60,72):
        assert before[j].value==after[j].value
        assert after[j-1].value==(b'place' if j==41 else b'virtual_place')
    directions=[s for s in script.values() if '%019C' in s]
    assert len(directions)==2
    for j,k in ((37,'10180:02c06c'),(54,'10180:02c0d6'),(66,'10180:02c06c')):
        assert after[j-4].value==b'set_txtchg' and after[j-2].value==b'%019C'
        dest=after[j].value.decode('ascii')
        assert dest==terms[before[j].value.decode('cp932')]==labels[k]
        for line in directions:
            text=line.replace('%019C',dest)
            assert '%' not in text and len(text)<=46 and measured(text,*metrics)[1]<=526
    print('Verified confession destinations, location keys and actor substitutions. Four source lines lack local assignments.')

def request_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank) if i in (3,18,19,20,22,69)}
    src,dst=tables(old),tables(data)
    script=load(TR/'requests.en.json')
    menu=load(TR/'request-menu.en.json')
    glossary=load(WORK/'glossary/terms.json')
    assert len(script)==1950 and len(menu)==38
    assert all(measured(s,*metrics)[1]<=350 for s in menu.values())
    npc=bank==10178
    for i,base,player,other,field,topic in (
            (18,b'%186',45,142,b'select_str',b'001_002'),
            (19,b'%203',49,41,b'name',b'001_003'),
            (20,b'%204',46,98,b'name',b'001_003')):
        t=dst[i]
        assert t[9].value==base+b'B' and t[13].value==b'act' and t[14].value==b'name'
        n=other if npc else player
        assert t[n-2].value==b'set_txtchg' and t[n].value==base+b'A'
        assert t[n+3].value==(b'chara' if npc and i!=20 else field)
        assert t[n+4].value==b'talk' and t[n+6].value==topic
        if not npc:
            j=23 if i==20 else 26
            assert t[j-2].value==b'act_select' and t[j].value.decode('ascii') in menu.values()
    for k in ('10114:000e80','10114:002060'):
        assert controls(script[k])==['%204A']
    t=dst[22]
    for n,marker in zip((72,182) if npc else (45,121),(b'%198A',b'%092A')):
        assert t[n].value==marker and t[n+3].value==b'kingaku'
    n=150 if npc else 98
    assert t[n].value==b'%092B' and t[n+4].value==b'pas' and t[n+5].value==b'name'
    n=163 if npc else 111
    assert [t[n+j].value for j in (0,2,4)]==[b'debt',b'pas',b'act']
    if npc:
        assert t[196].value==b'002_003' and t[87].value==b'shop_list'
        assert [t[n].value for n in (93,100,106)]==[b'Lend',b'Be vague',b'Refuse']
        assert all(t[n].value==b'What will you do?' for n in (95,102,108))
        print('Verified request and loan routes',bank)
        return
    assert t[142].value==b'002_002' and t[17].value.decode('ascii')==script['10108:000cab']
    t=dst[69]
    assert [t[n].value for n in (52,55,58)]==[b'select_str',b'%375A',b'index']
    assert t[75].value==src[69][75].value and t[81].value==b'select'
    assert controls(script['10076:0015df'])==['%375A']
    values=[script[k] for k in sorted(script) if k.startswith('10076:') and '%375A' in script[k]]
    assert len(values)==55
    categories=[script[k] for k in sorted(script) if k.startswith('10076:') and '10076:001c6c'<=k][:12]
    for k,n in enumerate(range(25,48,2)):
        s=t[n].value.decode('ascii')
        assert s==categories[k]==glossary['errandCategories'][src[69][n].value.decode('cp932')]
        for v in values:
            line=v.replace('%375A',s)
            assert len(line)<=46 and measured(line,*metrics)[1]<=526
    t=dst[3]
    from compiled import verify_orders
    edits=approved_tokens(old,bank,3,src[3],'request-menu','scripts/training-orders')
    assert len(edits)==42
    verify_orders(src[3],t,edits)
    assert t[103].value==b'select_str' and t[108].value==b'%202A'
    suffix=(t[104].value+t[105].value).decode('ascii')
    topics=[t[n].value.decode('ascii')+suffix for n in range(53,88,2)]
    delta=len(t)-len(src[3])
    for k,n in enumerate((189,209,229,249,269,289,309,329,342)):
        n+=delta-2
        assert t[n-2].value==b'%202A' and t[n+7].value==src[3][151+2*k].value
        base=glossary['terms'][t[n+7].value.decode('cp932')]
        name=t[n].value.decode('ascii')
        assert name==base+(' training' if k<5 else ' studies')
        topics.append(name)
    for name in topics:
        s=script['10112:000c9a'].replace('%202A',name)
        assert len(s)<=46 and measured(s,*metrics)[1]<=526
    print('Verified request and loan routes',bank,'660 errand substitutions and 27 training choices')

def gift_body(before,after,start,changes):
    """Check wrapped disc lines at their original script positions, then fold
    them back into the catalog rows for the ordinary byte comparison."""
    offsets={p-start:(k,en) for p,k,jp,en in changes
             if start<=p<start+len(before) and (k in GIFT_BREAKS or k in GIFT_PAGES)}
    rows=after.split(b'\r\n')
    restored=[]
    n=p=0
    for src in before.split(b'\r\n'):
        if p+1 in offsets:
            k,en=offsets.pop(p+1)
            assert src.startswith(b'\t')
            lines=gift_lines(k,en)
            assert rows[n:n+len(lines)]==[b'\t'+s.encode('cp932') for s in lines],k
            assert ' '.join(s.strip('<>').rstrip('▽') for s in lines)==en.strip('<>'),k
            assert sum(s.count('▽') for s in lines)==int(k in GIFT_PAGES)
            restored.append(b'\t'+en.encode('cp932'))
            n+=len(lines)
        else:
            restored.append(rows[n])
            n+=1
        p+=len(src)+2
    assert not offsets and n==len(rows)
    # Menu choices each occupy a row outside the speech window.
    height=0
    for row in rows:
        if row in (b'S205A:',b'S185A:'):break
        if not row.startswith(b'\t'):
            height=0
            continue
        height+=1
        assert height<=3,row
        if '▽' in row.decode('cp932'):height=0
    return b'\r\n'.join(restored)

def rumor_routes(old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,10180) if i in (24,34,35,36,73)}
    src,dst=tables(old),tables(data)
    script=load(TR/'rumors.en.json')
    labels=load(TR/'rumor-labels.en.json')
    assert Counter(k[:5] for k in script)=={'10069':174,'10070':166,'10071':161,'10073':234,'10074':191,'10075':180}
    assert len(GIFT_BREAKS.keys()&script.keys())==42 and len(GIFT_PAGES&script.keys())==19
    answers=[]
    for j in (24,34,35,36,73):
        ts=dst[j]
        edits=[n for n,(a,b) in enumerate(zip(src[j],ts,strict=True)) if a.value!=b.value]
        extra=approved_tokens(old,10180,j,src[j],'scripts/event-bank-menus','scripts/compiled-log')
        answers_at={35:[92,98],36:[364]}.get(j,[])
        assert edits==sorted(answers_at+list(extra))
        assert all(ts[n].value==s for n,s in extra.items())
        for n in answers_at:
            assert [k for k,x in enumerate(ts) if x.source==n]==[n]
            answers.append(ts[n].value.decode('ascii'))
    assert answers==[labels[k] for k in sorted(labels)]==['you','you','socks']
    assert dst[24][40].value==b'B111'
    assert dst[73][20].value==b'001' and dst[73][30].value==b'002'
    for j,base,positions in ((34,389,[43,54]),(35,390,[64,90,145]),(36,391,[76,367,378])):
        for n,suffix in zip(positions,'ABC'):
            assert dst[j][n-2].value==b'set_txtchg'
            assert dst[j][n].value==f'%{base}{suffix}'.encode()
    t=dst[36]
    assert t[101].value==b'random_item' and t[370].value==b'str'
    assert not any(x.value.startswith(b'%390') for x in t)
    assert all('%390' not in s for k,s in script.items() if k.startswith('10071:'))
    for k,v in (('000c65','A'),('000c79','B'),('000e7a','A'),('000e8e','B')):
        assert controls(script['10071:'+k])==['%391'+v]
    assert sum(s.count('%391B') for s in script.values())==59
    items=load(WORK/'glossary/items.json')['items']
    variants=[s[f] for s in items for f in ('jp','en')]+[answers[-1]]
    assert len(variants)==979
    for k,s in script.items():
        for line in gift_lines(k,s):
            if '%391B' not in line:continue
            assert controls(line).count('%391B')==1
            prefix,suffix=line.split('%391B')
            assert '%' not in prefix+suffix
            assert all(len(prefix+item+suffix)<=46 and measured(prefix+item+suffix,*metrics)[1]<=526
                       for item in variants),k
    print('Verified rumor and commendation programs, 59 item positions and 979 substitutions each')

def check_in_routes(old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,10180) if i in (28,48,64,65,66,67)}
    src,dst=tables(old),tables(data)
    dialog=load(TR/'check-ins.en.json')
    answers=load(TR/'answer-labels.en.json')
    assert len(answers)==42
    assert Counter(k[:5] for k in dialog)=={'10095':187,'10099':273,'10100':155,'10101':219,'10102':202,'10103':211}
    labels=[]
    for j,base in ((28,187),(48,183),(64,192),(65,188),(66,189),(67,190)):
        t=dst[j]
        edits=[n for n,(a,b) in enumerate(zip(src[j],t,strict=True)) if a.value!=b.value]
        assert edits=={64:list(range(35,44)),66:[85],67:list(range(42,74))}.get(j,[])
        for n in edits:
            assert [p for p,x in enumerate(t) if x.source==n]==[n]
            labels.append(t[n].value.decode('ascii'))
        for n,suffix,role in ((9,'A',b'act'),(17,'B',b'pas')):
            if n==17 and j==48:continue
            assert t[n].value==f'%{base}{suffix}'.encode()
            assert [x.value for x in t[n+3:n+6]]==[b'chr',role,b'name']
    assert labels==[answers[k] for k in sorted(answers)]
    for j,n,calls in ((64,49,[b'002_006']),(65,39,[b'002_003',b'002_002',b'002_001']),
                      (66,44,[b'002_004']),(67,79,[b'002_005'])):
        t=dst[j]
        assert t[n].value==b'%094D' and t[n+4].value==b'act'
        assert [x.value for x in t if x.value.startswith(b'002_')]==calls
    t=dst[64]
    assert t[57].value==b'%094E' and t[61].value==b'pas'
    assert (t[112].value,t[115].value,t[117].value)==(b'%094C',b'textHuman',b'p')
    t=dst[66]
    assert t[83].value==t[89].value==b'%094A'
    assert (t[85].value,t[92].value)==(b'you',b'best_chara')
    t=dst[67]
    assert (t[111].value,t[114].value,t[116].value)==(b'%094B',b'answer_txt',b'data')
    for key,variants in (('%094C',labels[:9]),('%094B',labels[10:])):
        widest=reaction_expanded(key)
        assert widest in variants and len(widest)==max(map(len,variants))
        assert measured(widest,*metrics)[1]==max(measured(x,*metrics)[1] for x in variants)
        for s in dialog.values():
            if key not in s:continue
            for v in variants:
                line=reaction_expanded(s.replace(key,v))
                assert '%' not in line and len(line)<=46 and measured(line,*metrics)[1]<=526
    print('Verified check-in routes, 9 opinions, 32 preferences and second-person reply')

def challenge_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank) if i in (51,52)}
    src,dst=tables(old),tables(data)
    dialog=load(TR/'challenges.en.json')
    assert Counter(k[:5] for k in dialog)=={'10096':729,'10097':874}
    npc=bank==10178
    for j,ts in dst.items():
        edits=[n for n,(a,b) in enumerate(zip(src[j],ts,strict=True)) if a.value!=b.value]
        menu=[] if j==52 else [352] if npc else [29,31,33,35,67,106]
        first,player={(10178,51):(453,None),(10178,52):(82,503),
                      (10180,51):(231,748),(10180,52):(114,558)}[bank,j]
        labels={first+d:b'Attack points' for d in (0,127)}
        labels.update({first+d:b'Melee' for d in (7,134)})
        if player is not None:
            assert ts[player-2].value==b'print'
            labels[player]=b'Player'
        assert edits==sorted(menu+list(labels))
        assert all(ts[n].value==text for n,text in labels.items())
        assert ts[2].value==(b'CS_090_001' if j==51 else b'CS_089_001')
        assert ts[9].value==(b'%185B' if j==51 else b'%184A')
        assert ts[-1].value==b'003' and ts[-14].value==b'%091A'
        assert all(ts[n].value.isascii() for n in edits)
        for n,x in enumerate(ts):
            if x.value==b'%090A':
                assert ts[n+8].value==b'%090B'
                assert {ts[n+4].value,ts[n+12].value}=={b'act',b'pas'}
    t=dst[51]
    assert not any(x.value==b'%185A' for x in t)
    def markers(key):return [n for n,x in enumerate(t) if x.value==key]
    assert markers(b'%185K')==([77,115,232,286,312] if npc else [89,144])
    assert markers(b'%185L')==([362] if npc else [483])
    assert markers(b'%090C')==([1365,1380,1884] if npc else [1189,1694])
    for n in markers(b'%090D'):
        assert t[n+8].value==b'%090E' and t[n+11].value==b'chara'
        assert t[n+14].value==b'002_009'
    assert len(markers(b'%090D'))==2
    print('Verified challenge programs',bank)
    if npc:return
    items=load(WORK/'glossary/items.json')['items']
    labels=[x[k] for x in items for k in ('jp','en')]
    assert len(labels)==978 and max(map(len,labels))==30
    assert max(measured(s,*metrics)[1] for s in labels)==360
    positions=0
    for k,s in dialog.items():
        for line in gift_lines(k,s):
            if not GIFT_ITEMS.search(line):continue
            prefix,suffix=GIFT_ITEMS.split(line)
            assert '%' not in prefix+suffix
            assert len(prefix+suffix)+30<=46 and measured(prefix+suffix,*metrics)[1]+360<=526,k
            positions+=1
    assert positions==116
    print('Verified challenge layout',positions,'positions,',len(labels),'labels')

def school_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank)
                if i in ((13,) if bank==10178 else (2,13,14,26,93))}
    src,dst=tables(old),tables(data)
    script=load(TR/'reconciliation.en.json')
    menu=load(TR/'class-menu.en.json')
    assert Counter(k[:5] for k in script)=={'10117':517,'10119':170,'10120':122,'10121':437,'10122':4}
    assert len(menu)==4 and all(measured(s,*metrics)[1]<=186 for s in menu.values())
    for j,ts in dst.items():
        changes=[n for n,(a,b) in enumerate(zip(src[j],ts,strict=True)) if a.value!=b.value]
        extra=approved_tokens(old,bank,j,src[j],'scripts/compiled-log')
        assert all(ts[n].value==s for n,s in extra.items())
        assert changes==([126,128,130,132] if (bank,j)==(10178,13) else list(extra))
    def name(j,n,key,who):
        assert [dst[j][n+k].value for k in (-2,0,3,4,5)]==[b'set_txtchg',key,b'chr',who,b'name']
    t=dst[13]
    assert not any(v.value==b'%310D' for v in t)
    if bank==10180:
        for n,marker,q,part in ((9,b'%207A',27,b'001'),(36,b'%114A',49,b'002'),
                                (202,b'%115A',215,b'003'),(224,b'%209A',238,b'004')):
            name(2,n,marker,b'act')
            assert dst[2][q-2].value==b'talk' and dst[2][q].value==part
        assert [dst[26][n].value for n in (17,38,40,42,45)]==[b'001',b'motion',b'B111',b'act',b'002']
        name(13,23,b'%924A',b'act')
        name(13,158,b'%020B',b'pas')
        name(14,14,b'%922A',b'act')
        name(14,31,b'%020B',b'act')
        name(14,39,b'%020C',b'pas')
        assert [dst[14][n].value for n in (57,67,69,71)]==[b'002_001',b'npc_follow',b'pas',b'act']
        assert not any(v.value in (b'002_002',b'002_003') for v in dst[14])
        assert dst[93][10].value==b'repair' and not any(v.value==b'%115B' for v in dst[93])
        print('Verified school, apology, praise and walk routes',bank)
        return
    name(13,114,b'%924A',b'act')
    name(13,183,b'%020B',b'pas')
    assert t[124].value==b'select2' and t[136].value==b'select'
    assert not any(v.value==b'select_str' for v in t)
    assert [t[n].value.decode('ascii') for n in (126,128,130,132)]==[menu[k] for k in sorted(menu)]
    for n,marker,source in ((66,b'%114A',b'cast2'),(347,b'%114A',b'cast2'),
                            (448,b'%114C',b'pas_chara'),(661,b'%114A',b'pas_chara')):
        assert [t[n+k].value for k in (-2,0,3)]==[b'set_txtchg',marker,source]
    items=load(WORK/'glossary/items.json')['items']
    aliases=display_names.lunch_labels([r['en'] for r in items])
    seen=set()
    for choices,award,n in (((298,314,330,335),336,353),((586,611,636,650),651,667)):
        assert t[award].value==b'get_item' and t[award+3].value==b'item_name'
        assert [t[n+k].value for k in (-2,0,3,4,6)]==[b'set_txtchg',b'%114B',b'item_name',b'talk',b'002_004']
        for q in choices:
            assert t[q-1].value==b'item_name'
            jp=t[q].value.decode('cp932')
            seen.add(jp)
            for label in (jp,aliases[jp]):
                s=script['10121:00107b'].replace('%114B',label)
                assert '%' not in s and len(s)<=46 and measured(s,*metrics)[1]<=526
    assert seen==set(aliases)
    assert [t[n].value for n in (690,691,695,702)]==[b'week_date',b'6',b'005_006',b'005_002']
    print('Verified school menu and both lunch routes',bank,len(seen),'lunch keys')

def gift_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank) if i in (70,71,72)}
    src,dst=tables(old),tables(data)
    npc=bank==10178
    menu=load(TR/'gift-menu.en.json')
    script=load(TR/'gifts.en.json')
    assert len(menu)==7 and len(script)==787
    assert set(GIFT_BREAKS)|GIFT_PAGES<=script.keys()|load(TR/'challenges.en.json').keys()|load(TR/'rumors.en.json').keys()
    assert controls(script['10115:000dba'])==['%205A']
    def at(j,n,marker,*values):
        tokens=dst[j]
        assert tokens[n-2].value==b'set_txtchg' and tokens[n].value==marker
        assert tuple(t.value for t in tokens[n+3:n+3+len(values)])==values
    for j in (70,71,72):
        assert len(src[j])==len(dst[j])
        edits=[] if npc else {70:[20,22],71:[28,30,57,59],72:[28,30]}[j]
        extra=approved_tokens(old,bank,j,src[j],'scripts/compiled-log')
        assert all(dst[j][n].value==s for n,s in extra.items())
        assert [n for n,(x,y) in enumerate(zip(src[j],dst[j])) if x.value!=y.value]==sorted(edits+list(extra))
        for n in edits:
            assert dst[j][n].value.decode('ascii') in menu.values()
    if npc:
        at(70,52,b'%405A',b'chr',b'pas',b'item')
        at(70,75,b'%405A',b'best_idx')
        at(71,32,b'%206A',b'chr',b'act',b'item')
        at(71,89,b'%206B',b'chr',b'pas',b'item')
        at(71,112,b'%206B',b'best_itm')
        at(72,60,b'%205A',b'chr',b'act',b'item')
        at(72,83,b'%205A',b'pre_item')
        at(72,174,b'%191A',b'item')
        at(71,205,b'%200B',b'item_pas')
        at(70,139,b'%406C',b'item')
    else:
        assert max(measured(v,*metrics)[1] for v in menu.values())<=320
        for j,n,role,marker in ((70,16,b'pas',b'%405A'),(71,24,b'act',b'%206A'),
                                  (71,53,b'pas',b'%206B'),(72,24,b'act',b'%205A')):
            assert dst[j][n].value==b'item_select' and dst[j][n+2].value==role
            at(j,{(70,16):35,(71,24):35,(71,53):73,(72,24):43}[j,n],marker,b'select_str')
        assert dst[71][28].value==dst[71][57].value
    at(70,88 if npc else 41,b'%405B',b'chr',b'act',b'name')
    at(71,9,b'%206C',b'chr',b'act',b'name')
    at(72,9,b'%205B',b'chr',b'act',b'name')
    for j,n,base in ((70,105 if npc else 858,b'%406'),(72,135 if npc else 1231,b'%191')):
        at(j,n,base+(b'A' if j==70 else b'B'),b'chr',b'act',b'name')
        at(j,n+8,base+(b'B' if j==70 else b'C'),b'chr',b'pas',b'name')
    at(70,154 if npc else 881,b'%406C',b'chr',b'act',b'item')
    at(71,183 if npc else 978,b'%200A',b'chr',b'act',b'item')
    at(71,228 if npc else 989,b'%200B',b'chr',b'pas',b'item')
    at(72,192 if npc else 1254,b'%191A',b'chr',b'act',b'item')
    print('Verified gift, trade and item request routes',bank)
    if npc:return
    items=load(WORK/'glossary/items.json')['items']
    assert len(items)==489
    labels=[item[k] for item in items for k in ('jp','en')]
    assert max(len(v) for v in labels)==30 and max(measured(v,*metrics)[1] for v in labels)==360
    # Each rendered line contains at most one item, so checking each slot
    # independently covers every pair without enumerating a Cartesian product.
    slots=0
    for k,s in script.items():
        for line in gift_lines(k,s):
            if not GIFT_ITEMS.search(line):continue
            assert len(GIFT_ITEMS.findall(line))==1
            fixed=re.sub(r'%(?:205B|206C|191[BC]|405B|406[AB])',chr(0x3000)*7,line)
            prefix,suffix=GIFT_ITEMS.split(fixed)
            assert '%' not in prefix+suffix
            assert len(prefix+suffix)+30<=46 and measured(prefix+suffix,*metrics)[1]+360<=526,k
            slots+=1
    assert slots==241,slots
    print('Verified gift layout',slots,'item positions,',len(labels),'labels')

def partner_routes(bank,old,data,metrics):
    def tables(buf):
        return {i:parse_tokens(buf[a:b]) for i,a,b in programs(buf,bank) if i in (4,5,6,7,21,23)}
    src,dst=tables(old),tables(data)
    gloss=load(WORK/'glossary/terms.json')['terms']
    menu=load(TR/'partner-menu.en.json')
    script=load(TR/'partners.en.json')
    assert len(menu)==58 and len(script)==3671
    assert max(measured(x,*metrics)[1] for x in menu.values())<=350
    npc=bank==10178
    off=0 if npc else 80
    left,right=(b'act',b'pas') if npc else (b'pas',b'act')
    def name(j,n,marker,participant):
        assert [dst[j][n+k].value for k in (0,3,4,5)]==[marker,b'chr',participant,b'name']
    for j,n,marker in ((4,9,b'%113A'),(5,9,b'%111A'),(7,9,b'%926A')):
        name(j,n,marker,b'act')
    name(5,56+off,b'%083A',right)
    name(6,57,b'%097A',right)
    name(6,172 if npc else 170,b'%458B',left)
    assert not any(t.value==b'%112A' for t in dst[6])
    for j,first,count,actor in ((4,97+off,5,74+off),(7,106+off,18,82+off)):
        name(j,actor,b'%208A',left)
        name(j,actor+8,b'%208B',right)
        t=dst[j]
        assert t[first-6].value==b'select2' and t[first+2*count+2].value==b'select'
        labels=range(first,first+2*count,2)
        for n in labels:
            label=t[n].value.decode('ascii')
            assert label==gloss[src[j][n].value.decode('cp932')] and label in menu.values()
            assert measured(label,*metrics)[1]<=142
        refs=[n for n,x in enumerate(src[j]) if x.source in labels and n!=x.source]
        assert len(refs)==(30 if j==4 else 93 if npc else 94)
        assert all(t[n].value==src[j][n].value and t[n].source not in labels for n in refs)
    actual=[(x.value,t[n+3].value) for n,x in enumerate(t) if x.value.startswith(b'%326')]
    assert actual==[(b'%326A',b'skillName'),(b'%326B',b'level_pc'),(b'%326C',b'skillevel'),
                    (b'%326A',b'master'),(b'%326B',b'skillpara'),(b'%326C',b'skill_lv'),(b'%326D',b'level')]*3
    assert [x.value for x in t if x.value in (b'004_008',b'004_010')]==[b'004_008',b'004_010']*3
    if not npc:
        assert dst[23][18].value==b'%199A' and dst[23][21].value==b'kingaku'
        for j,k,prefix in ((21,0,b'001_'),(23,48,b'002_')):
            name(j,k+9,b'%093B',b'pas')
            assert [dst[j][k+n].value for n in (20,21,23,24,26,28,36,39,42,45)]==[
                b'act',b'debt',b'pas',b'repay',b'act',b'pas',b'%093A',b'kingaku',prefix+b'001',prefix+b'002']
    print('Verified partner menus, original keys and substitutions',bank)

def guide_routes(data,metrics):
    for program,member,prefix,labels,first in (
        (109,10159,'SCHOOL',[*range(138,229,6),236,244],273),
        (110,10160,'TRAINING',[106,108,110],129),
        (111,10161,'BATTLE',range(143,160,2),196)):
        _,a,b=next(s for s in programs(data,10180) if s[0]==program)
        tokens=parse_tokens(data[a:b])
        values=[x.value.decode('cp932') for x in tokens]
        def choice(j,origin):
            assert tokens[j].source==origin and values[j]==values[origin]
            assert 0<measured(values[j],*metrics)[1]<=234
        def lesson(j,origin,n,delta=4):
            choice(j,origin)
            assert values[j+delta]==f'001_{n:03d}'
        jexit=170 if program==111 else first-8
        choice(jexit,{109:252,110:112,111:161}[program])
        assert values[jexit]=='Exit'
        for i,origin in enumerate(labels):
            j=first+6*i
            choice(j,origin)
            assert values[j].startswith(str(i+1)+'. ')
            assert values[j+3]==f'{prefix}_HELP{i+1:03d}'
        expected=re.findall(rb'(?m)^(\d+):',slot(member))
        unused={str(j).encode() for j in range(1650,1658)} if program==109 else set()
        if program==111:unused={b'301',b'310',b'401',b'501',b'601',b'701'}
        assert unused<=set(expected)
        called=[s[4:].encode() for s in values if re.fullmatch(r'001_\d+',s)]
        assert Counter(called)==Counter(k for k in expected if k not in unused)
        if program==109:
            assert values[388]=='name'
            for j,letter in zip(range(396,453,8),'BCDEFGHI',strict=True):
                assert values[j-7:j-4:2]==['set_txtchg','%018'+letter]
                assert values[j]=='first_name'
            for i,n in [(9358,22),(9359,22),(9360,25)]:
                names=re.findall(r'(?m)^\s*firstName\s+([^\r\n\t #]+)',slot(i).decode('cp932'))
                assert len(names)==n and max(map(len,names))<=4
            for i in range(5):lesson(532+10*i,501+2*i,201+i)
            for i,j in enumerate([676,686,869]):choice(j,649+2*i)
            assert values[725:750:12]==['友情','愛情','信頼']
            for i in range(8):lesson(1158+10*i,1127+2*i,1602+i)
            for i in range(6):lesson(1273+10*i,1246+2*i,1620+i)
        elif program==110:
            for i in range(6):lesson(211+10*i,178+2*i,101+i)
            for i in range(4):lesson(304+10*i,281+2*i,107+i)
            for i in range(18):lesson(421+10*i,360+2*i,201+i)
            lesson(601,396,219,12)
            lesson(619,398,220,12)
            for j in [199,298,409]:choice(j,190)
        else:
            assert values[16:25:2]==['Review combat details?','Yes','No','1','Combat Guide']
            choice(139,24)
            choice(370,333)
            assert values[373]=='Animal001'
            for j,origin,n,total in [(350,310,302,2),(409,384,304,5),(508,475,402,9),
                                     (645,614,502,8),(855,832,702,4)]:
                for i in range(total):lesson(j+10*i,origin+2*i,n+i)
            choice(743,628)
            for i,origin in enumerate([741,745,747,749,628]):lesson(766+10*i,origin,602+i)
            choice(914,828)
            lesson(931,314,803)
            lesson(943,918,801,12)
            lesson(961,920,802,12)
        print('Verified guide',program,len(called),'lesson targets')

def group_routes(bank,data,metrics):
    def values(n):
        _,a,b=next(s for s in programs(data,bank) if s[0]==n)
        return [x.value.decode('cp932') for x in parse_tokens(data[a:b])]
    if bank==10178:
        for n,p,title in [(76,55,'Planning Meeting?'),(79,112,"Let's all go out!"),(82,44,"Let's give it our all!")]:
            labels=values(n)[p-2:p+9:2]
            assert labels==['select2',title,'What will you do?','Accept','Hedge and decline','Decline']
            assert all(measured(s,*metrics)[1]<=234 for s in labels[1:])
    b=values(79)
    for j,name in zip((26,39,45),('Downtown','Village Center','Entertainment District')):
        assert b[j-4:j+1:2]==['set_txtchg','%023Z',name]
        assert measured(name+', Sunday at 9 AM.',*metrics)[1]<=526
    p=1418 if bank==10178 else 959
    assert b[p-2:p+1:2]==['mess','Nobody accepted the invitation.']
    print('Verified group invitations and destinations',bank)

def event_prompts(i,data,metrics):
    indices={10330:range(19),10341:range(4),10345:range(4),10655:range(8),
             10353:[3],10402:[3],10504:[4],10713:[6],10804:[5],10827:[6]}
    if i not in indices:return
    active=[]
    for m in re.finditer(rb'(?m)^\s*select2\(',data):
        block=data[m.end():data.index(b');',m.end())]
        if b'mess00' not in block:active.append((m.start(),block))
    for j in indices[i]:
        p,block=active[j]
        title,prompt,a,b=[s.decode('ascii') for s in re.findall(rb'"([^"]*)"',block)]
        assert title==("Let's go to class" if (i,j)==(10655,7) else '')
        assert prompt=='What will you do?' and a and b and a!=b
        assert all(measured(s,*metrics)[1]<=234 for s in (title,prompt,a,b))
        if i==10330 or i in (10353,10402,10504,10713,10804,10827):
            preceding=re.findall(rb'talk_gt\("gt_endding",\s*"(\d+)"',data[:p])
            section=preceding[-1].decode()
            if i==10330:
                assert section=='011 017 064 312 414 163 212 214 512 712 714 719 762 763 863 912 1012 1013 1014'.split()[j],(j,section)
            else:
                assert section=={10353:'050',10402:'1100',10504:'550',10713:'900',10804:'951',10827:'850'}[i],(i,section)
    if i==10330:
        assert len(active)==19 and data.count(b'"That day..."')==1
        assert data.count(b'cast1 );')>=5
    print('Verified event menus',i,len(indices[i]))

def meal_routes(bank,old,data,metrics):
    # Check choice order and the original inventory names independently of
    # the general comparison of token types and relocated references.
    def values(buf,n):
        _,a,b=next(s for s in programs(buf,bank) if s[0]==n)
        return [x.value.decode('cp932') for x in parse_tokens(buf[a:b])]
    first,cuisine,cancel=(884,48,334) if bank==10178 else (922,59,341)
    for n,start in [(8,first)]+([(77,2201)] if bank==10178 else []):
        a,b=values(old,n),values(data,n)
        assert b[start-2]=='select2'
        assert b[start:start+7:2]==['Choose a Meal','What will you eat?','Eat a box lunch','Cafeteria menu']
        pos=b.index('pow_list',start)
        for j in range(pos+6,pos+61,11):
            assert b[j]==a[j] and not b[j].isascii()
            assert b[j+2]=='Which box lunch will you eat?'
        assert b[pos+61:pos+64:2]==['Skip lunch','Cancel.']
        assert b.count('Skip lunch')==2
        for i,x in enumerate(a):
            if x=='del_item':assert a[i:i+7]==b[i:i+7]
        if n==77:
            assert b[84:93:2]==['Lunch, everyone?','What will you do?','Accept','Hedge and decline','Decline']
            assert b[1024]==a[1024] and not b[1024].isascii()
            assert [i for i,x in enumerate(b) if x=='Cafeteria']==[1183,1225]
            assert all(b[i+2]==a[i+2] for i,x in enumerate(a) if x in ('move','get_locator'))
    b=values(data,10)
    names=b[cuisine:cuisine+5]
    assert names==['Japanese','Thai','French','Indian','Canadian']
    assert b[cancel:cancel+5:2]==['Really cancel?','Yes','No'] and b[cancel+8]=='Cancel'
    for name in names:
        assert measured(chr(0x3000)*7+' is eating '+name+' food.',*metrics)[1]<=526
    print('Verified meal prompts, item keys and cuisine names',bank)
def recap_routes(data):
    # Preserve the identity of each choice in each local text comparison.
    body=data.split(b'osarai001:',1)[1]
    menus=re.split(rb'\bselect3?\s*\(',body)[1:]
    assert len(menus)==4
    result=[]
    for m,size in zip(menus,[14,4,13,21]):
        prompt,logic=m.split(b');',1)
        answers=re.findall(rb'"([^"]*)"',prompt)[2:]
        assert len(set(answers))==len(answers)==size
        equals=re.findall(rb'\$select_str\s*==\s*"([^"]+)"',logic)
        assert len(equals)==(size if size!=21 else 1)
        result.append([answers.index(e) for e in equals])
    return result
def bodies(x,buf):
    if x.name.endswith('.BIN'):
        parts=split(buf)
        assert parts,x.name
        for start,end in parts:
            yield start,buf[start:end]
    else:
        yield 0,buf
def check_holiday(i,old,data,changes,metrics):
    # Keep the ordinary row-by-row check on the localized source, then
    # independently inspect the actual compiled input that was read from disc.
    rows=[(p,jp.encode('cp932'),en.encode('cp932')) for p,k,jp,en in changes]
    text=rebuild(old,rows,False)
    assert data==holidays.adapt(i,old,text)
    s=data.decode('cp932')
    def active(buf):
        return [t.strip() for t in buf.decode('cp932').splitlines() if t.strip() and not t.strip().startswith('#')]
    before,after=active(text),active(data)
    start=after.index('en_list')
    aliases=[v.rstrip(',;').strip('"') for v in after[start+1:start+23]]
    keys,labels=holidays.roster(s)
    assert aliases==labels and all(measured(x,*metrics)[1]<=168 for x in aliases)
    del after[start:start+23]
    lookups=gifts=places=0
    for expected in before:
        cmd=after.pop(0)
        if cmd.startswith('en_word = '):
            name=cmd[10:-1]
            assert name in ('target','chara','$chr["主人公"].name')
            assert after[:7]==['en_idx = 0;','while( en_idx <= 21 ) {','if( en_word == character_list[en_idx] ) {',
                               'en_word = en_list[en_idx];','}','en_idx = en_idx + 1;','}']
            del after[:7]
            cmd=after.pop(0).replace('en_word',name)
            assert re.sub(r'\s','',cmd)==re.sub(r'\s','',expected)
            lookups+=1
            continue
        if cmd.startswith('event_place = '):
            key=cmd.split('"')[1]
            assert after.pop(0)=='en_place = "'+holidays.PLACES[key]+'";'
            assert measured(holidays.PLACES[key],*metrics)[1]<=216
            places+=1
        if cmd.startswith('set_txtchg("%007C"'):
            assert cmd=='set_txtchg("%007C",en_place);'
            cmd=cmd.replace('en_place','event_place')
        if cmd.startswith('pray_target = en_word'):
            assert i==10912 and cmd.endswith('+ " and me";')
            cmd=cmd.replace('en_word','target')
        if cmd=='choco_name = $select_str;':
            original=holidays.choices(old.decode('cp932'))
            visible=holidays.choices(s)
            for en,jp in zip(visible,original,strict=True):
                assert after[:3]==['if( choco_name == "'+en+'" ) {','choco_name = "'+jp+'";','}']
                del after[:3]
            assert after[0].startswith('pass_item( choco_name, target,')
            gifts+=1
        assert cmd==expected,(cmd,expected)
    assert not after and lookups==holidays.EVENTS[i]
    assert (places,gifts)==((6,2) if i==10914 else (0,0))
    print('Verified holiday',i,lookups*len(keys),'cast mappings,',places,'locations,',gifts*4,'item choices')
    return text
def check_ending_labels(i,old,data):
    # Associate each label with the first non-label instruction or text row
    # that follows. Adjacent labels in the original already share one passage.
    titles=load(WORK/'glossary/terms.json')['questTitles']
    def targets(buf):
        lines=buf.decode('cp932').splitlines()
        targets={}
        for j,line in enumerate(lines):
            if not line.startswith(':'):continue
            assert line[1:] not in targets
            targets[line[1:]]=next(n for n in range(j+1,len(lines))
                                   if lines[n].strip() and not lines[n].startswith((':',';')))
        return targets
    before,after=targets(old),targets(data)
    pairs={jp:en.replace(' ',chr(DBX_SPACE)) for jp,en in titles.items() if jp in before}
    assert all(v.split()==[v] for v in pairs.values())
    assert len(set(pairs.values()))==len(pairs)
    assert len(pairs)=={11069:7,11071:4}[i]
    assert set(after)==set(before)|set(pairs.values())
    for jp,en in pairs.items():
        assert after[jp]==after[en],(i,en)
        data=data.replace(b'\n:'+en.encode('ascii')+b'\r\n',b'\n')
    assert targets(data)==before
    print('Verified paired quest labels',i,list(pairs.values()))
    return data

def main():
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    source={r['id']:r for r in load(SRC/'rows.json')}
    reaction_ids=set(load(TR/'reactions.en.json'))|set(load(TR/'responses.en.json'))|set(load(TR/'outings.en.json'))|set(load(TR/'excursions.en.json'))|set(load(TR/'dates.en.json'))
    reaction_ids.update(load(TR/'relationships.en.json'))
    reaction_ids.update(load(TR/'confessions.en.json'))
    reaction_ids.update(load(TR/'requests.en.json'))
    reaction_ids.update(load(TR/'partners.en.json'))
    reaction_ids.update(load(TR/'gifts.en.json'))
    reaction_ids.update(load(TR/'reconciliation.en.json'))
    reaction_ids.update(load(TR/'challenges.en.json'))
    reaction_ids.update(load(TR/'check-ins.en.json'))
    reaction_ids.update(load(TR/'rumors.en.json'))
    actor_notes=reaction_rows=objective_rows=0
    notices={}
    narration={}
    battle_status={}
    work=defaultdict(list)
    seen=set()
    english_ee={}
    for path in TR.glob('*.en.json'):
        for k,en in load(path).items():
            if k not in meta['widths']:continue
            assert k not in seen
            seen.add(k)
            if k.startswith('ee:'):english_ee[k]=en
            if k in meta['display_only']:continue
            r=source[k]
            if k.startswith('free:') and r['offset'] in free_ui.NOTICES:
                notices[r['offset']]=en.encode('ascii')
            if k.startswith('btl:') and r['offset'] in battle_ui.NARRATION:
                narration[r['offset']]=en.encode('ascii')
            if k.startswith('btl:') and r['offset'] in battle_ui.STATUS:
                battle_status[r['offset']]=en.encode('ascii')
            if r['kind']=='caption' or k.startswith(('ee:','free:','btl:')):continue
            if k.startswith(('09273:','09310:')):en=wrap_status(en,meta['metrics'][1])
            if k=='09274:0040eb':en='°'
            if k.startswith('10944:') or r['file']=='BG.DBX' or r['file'].endswith('_SIGN.DBX') or k=='09274:0015a4':
                en=en.replace(' ',chr(DBX_SPACE))
                assert en.split()==[en]
            if '％' in r['jp'] and (r['kind']=='dialogue' or k.startswith(('10178:','10180:'))):
                en=re.sub(r'(?<=\d)%(?!\d{3}[A-Za-z])','％',en)
            if int(k[:5]) in myth.DEMOS | {11024,11050,11060,11117}:
                en=en.replace('{name}','{戦死者,0}' if k.startswith('11050:') else '{軍事裁判,0}').replace('~','\r\n\t')
                if en.startswith('@'):en='【'+en[1:]+'】'
                en=en.replace('[player]','[主人公]').replace('{quest}','{探し物,0}')
            if k=='10971:00000b':en=en.replace('Omega','Ω',1)
            if k=='11015:0001b7':en=en.replace('omega','ω')
            work[int(k.split(':')[0])].append((r['offset'],k,r['jp'],en))
    assert seen==set(meta['widths'])
    count=0
    with OUT.open('rb') as f:
        aliases=load(TR/'result-labels.en.json')
        original_ee=(SRC/'SCPS_151.04').read_bytes()
        ee=readat(f,EXE,len(original_ee))
        if 'ee:285bd0' in seen:
            import scene_parameters
            scene_parameters.verify(ee)
        if 'ee:28aa58' in seen:
            import activity_prompts
            activity_prompts.verify(original_ee,ee,english_ee)
        if 'ee:2a3660' in seen:
            import requisition_menu
            requisition_menu.verify(original_ee,ee,english_ee)
        import result_screen
        import unit_screen
        if 'ee:273190' in seen:
            import save_names
            save_names.verify(original_ee,ee,load(TR/'scripts/save-names.en.json'))
        if unit_screen.key(unit_screen.START) in seen:
            unit_screen.verify(original_ee,ee,load(TR/'unit-screen.en.json'))
        if result_screen.key(result_screen.START) in seen:
            result_screen.verify(original_ee,ee,load(TR/'result-screen.en.json'))
        labels=load(TR/'shops.en.json')
        shops.verify(original_ee,ee,labels)
        for k,s in labels.items():
            p=int(k[3:],16)
            if not shops.pooled(p):
                assert ee.startswith(s.encode('ascii')+b'\0',p),k
            if 0x2846c0<=p<=0x284830:
                assert re.findall(r'\+\d+',s)==re.findall(r'\+\d+',source[k]['jp'])
        import result_labels
        if set(result_labels.EXTRA)&seen:
            additions=load(TR/'training-results.en.json')
            aliases.update({k:additions[k] for k in result_labels.EXTRA})
        if set(result_labels.EVENT)&seen:
            aliases.update(load(TR/'event-results.en.json'))
        result_labels.verify(original_ee,ee,aliases)
        for key in aliases:
            p=int(key[3:],16)
            assert original_ee[p:].startswith(source[key]['jp'].encode('cp932')+bytes(1))
        print('Verified',len(aliases),'display aliases and unchanged Japanese result keys')
        a,n=MAIN['OVL_FREE.BIN']
        src=(SRC/'OVL_FREE.BIN').read_bytes()
        data=readat(f,a,n)
        en=load(TR/'relations.en.json')
        labels={source[k]['offset']:t.encode('ascii') for group in ('locations','campus-menus','battle-ui')
                for k,t in load(TR/(group+'.en.json')).items() if k.startswith('free:')}
        assert set(meta['display_only'])==set(display_names.load_ids())
        item_names,profile_names=display_names.labels(source,load(TR/'cast.en.json'),meta['metrics'])
        x=archive(f)[10199]
        inventory=unpack(readat(f,DATA+x.offset,x.stored),x)
        data=display_names.verify(ee,data,inventory,item_names,profile_names)
        print('Verified 489 English item aliases and 42 profile and speaker names')
        labels.update(notices)
        clean=free_ui.verify_ui(src,bytes(data),labels)
        print('Verified both calendars, 27 map records, day-end and location labels')
        checked=set()
        for i in [0xbaaf4+j*8 for j in range(27)]+[0xbabd0+j*4 for j in range(81)]:
            old,new=(struct.unpack_from('<I',d,i)[0]-0x453300 for d in (src,data))
            key=f'free:{old:06x}'
            assert 0xc15e8<=new<0xc1a00 and new%4==0
            assert data[new:data.index(0,new,0xc1a00)].decode('ascii')==en[key],key
            checked.add(key)
            clean[i:i+4]=src[i:i+4]
        assert data[0xc1a70:0xc1a80].rstrip(b'\0').decode('ascii')==en['free:0c1a70']
        assert checked|{'free:0c1a70'}==set(en)
        for lo,hi in [(0xc15e8,0xc1a00),(0xc1a70,0xc1a80)]:clean[lo:hi]=src[lo:hi]
        assert clean==src
        print('Verified 108 references, 73 strings and all surrounding overlay bytes')
        a,n=MAIN['OVL_BTL.BIN']
        src=(SRC/'OVL_BTL.BIN').read_bytes()
        data=readat(f,a,n)
        assert free_ui.refs(data,0xc38c8,0xc38f0)=={0xbaa30+4*i:0xc38c8+8*i for i in range(4)}
        clean=battle_ui.verify_narration(src,data,narration) if narration else bytearray(data)
        if battle_status:clean=battle_ui.verify_status(src,clean,battle_status)
        repeated={}
        offsets=set()
        for k,en in load(TR/'battle-ui.en.json').items():
            if not k.startswith('btl:'):continue
            p=source[k]['offset']
            jp=source[k]['jp']
            size=battle_ui.SIZES[p]
            assert p not in offsets
            offsets.add(p)
            if 0xc2b10<=p<=0xc3e80:assert repeated.setdefault(jp,en)==en
            assert data[p:p+size]==en.replace('%','％').encode('cp932').ljust(size,b'\0'),k
            clean[p:p+size]=src[p:p+size]
        assert offsets==set(battle_ui.SIZES) and clean==src
        print('Verified 125 battle labels, repeated objectives, filters and surrounding bytes')
        entries=archive(f)
        def member(i):
            x=entries[i]
            return unpack(readat(f,DATA+x.offset,x.stored),x)
        if 'ee:28aa58' in seen:
            activity_prompts.verify_groups(ee,member)
        traits.verify(original_ee,ee,slot(10186),member(10186),slot(10199),member(10199))
        print('Verified 336 trait pairs, 22 EE checks and 22 item prerequisites')
        for i,changes in sorted(work.items()):
            x=entries[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            old=slot(i)
            if i in (9273,9310):
                # Restore only unused commented entries for the byte comparison.
                before,after=old.split(b'\r\n'),data.split(b'\r\n')
                restored=0
                for j,(a,b) in enumerate(zip(before,after,strict=True)):
                    if re.match(rb'^#[ \t]*[ams]\d\d[ \t]',a):
                        assert b==b'#'
                        after[j]=a
                        restored+=1
                assert (restored,len(changes))=={9273:(8,66),9310:(20,141)}[i]
                entries_en=re.findall(rb'(?m)^[ \t]*(\w\d\d)\s+"([^"]*)"\s*,\s*"([^"]*)";',data)
                assert (len(entries_en),sum(not desc for _,_,desc in entries_en))=={9273:(33,0),9310:(71,1)}[i]
                for key,title,desc in entries_en:
                    assert title.isascii() and desc.isascii() and b'\\n' not in title
                    lines=desc.split(b'\\n')
                    assert len(lines)<=8 and measured(desc.decode(),*meta['metrics'])[1]<=266
                data=b'\r\n'.join(after)
            event_prompts(i,data,meta['metrics'])
            for p,k,jp,en in changes:
                if jp=='達成条件':
                    a=old.rfind(b'\n',0,p)+1
                    line=old[a:old.find(b'\n',p)]
                    assert en=='Objective' and b'talk_sc(' in line
                    assert line.replace(jp.encode('cp932'),en.encode()) in data
                    objective_rows+=1
            if i in (10178,10180):group_routes(i,data,meta['metrics'])
            if i in (11069,11071):
                data=check_ending_labels(i,old,data)
            if i in (10480,10555,10783,10880):
                expected={
                    10480:[('Yes.','...')],
                    10555:[('It did.','Is there a dragon?')],
                    10783:[('Shut the hell up!','You of all people?'),('What a brat.','How old are you?')],
                    10880:[("What's before -o?" if tuple(map(int, VERSION.split('.'))) >= (0,1,65)
                            else 'What comes before -o?', 'Nice to meet you.')]
                }[i]
                def choices(buf):
                    src=re.sub(r'(?m)#[^\r\n]*','',buf.decode('cp932'))
                    return list(re.finditer(r'\bselect2\s*\(([^()]*?)\)\s*;\s*switch\s*\(\s*\$select\s*\)',src))
                prior,current=choices(old),choices(data)
                assert len(prior)==len(current)>=len(expected)
                for n,answers in enumerate(expected):
                    fields=re.findall(r'"([^"]*)"',current[n][1])
                    assert fields==['','What will you do?',*answers],(i,n,fields)
                    for match in (prior[n],current[n]):
                        block=match.string[match.end():].split('}',1)[0]
                        assert re.findall(r'\bcase\s+(\d+)\s*:',block)==['0','1'],(i,n,block[:120])
                print('Verified character menus',i,expected)
            if i in myth.DEMOS:
                for token in ('[主人公]','[交際相手]','{探し物,0}','【','】'):
                    t=token.encode('cp932')
                    assert old.count(t)==data.count(t),(i,token)
            if i in (9891,9907,9924,9926,9948):
                menu=data.split(b'select2(',1)[1].split(b');',1)[0]
                fields=re.findall(rb'"([^"]*)"',menu)
                assert fields==[b'']+[v.encode('ascii') for _,_,_,v in sorted(changes)]
                assert b'$select' in data and b'$select_str' not in data
                print('Verified numbered choices',i,fields[2:])
            if i==10944:
                titles=load(WORK/'glossary/terms.json')['questTitles']
                def quests(buf):
                    return re.findall(r'(?m)^\s*(qu\d+)\s+"([^"]+)"([^\n]+)',buf.decode('cp932'))
                prior,current=quests(old),quests(data)
                assert len(prior)==len(current)==len(titles)==len(changes)==9
                assert sum(len(work[h]) for h in range(10923,10944))==142
                for (q,jp,tail),(code,en,flags) in zip(prior,current,strict=True):
                    assert (q,titles[jp].replace(' ',chr(DBX_SPACE)),tail)==(code,en,flags)
                    assert measured(en,*meta['metrics'])[1]<=144
                    hints=flags.split(';',1)[0].rsplit(',',3)[1:]
                    assert len(hints)==3 and all(1<=int(h)<=21 and work[10922+int(h)] for h in hints)
                print('Verified quest flags, nine titles, 27 hint links and 142 hint rows')
            if i in (9941,9943,9956,9958,9960,9981):
                terms=load(WORK/'glossary/terms.json')['terms']
                key='targetI' if i==9981 else 'targetIP'
                def objective(buf):
                    s='\n'.join(b.decode('cp932') for _,b in bodies(x,buf))
                    item=re.search(r'\b'+key+r'\s+"([^"]+)"',s).group(1)
                    return item,re.findall(r'\bobj2\s*=\s*"([^"]+)"',s)
                jp,before=objective(old)
                assert before==[jp]*3 and objective(data)==(jp,[terms[jp]]*3)
                assert measured(terms[jp],*meta['metrics'])[1]<=216
                print('Verified objective key and three item captions',i,terms[jp])
            if i in holidays.EVENTS:
                data=check_holiday(i,old,data,changes,meta['metrics'])
            if i==10125:
                note=next(en for _,k,_,en in changes if k=='10125:00040d')
                clue=note.split('"')[1]
                assert (clue[::2],clue[1::2])==('BRIEFCASE','BEHINDMAP')
                print('Verified both readings of the classroom clue')
            if i in (10908,10922):
                subjects=load(WORK/'glossary/terms.json')['schoolSubjects']
                def timetable(script):
                    fields=script.split(b'\tsubject',1)[1].split(b';',1)[0]
                    return re.findall(r'"([^"]+)"',fields.decode('cp932'))
                names=timetable(data)
                assert names==[subjects[s] for s in timetable(old)]
                assert old.split(b'\tability',1)[1].split(b';')[0]==data.split(b'\tability',1)[1].split(b';')[0]
                periods=re.findall(rb'jigen\s*=\s*"Period (\d)"',data)
                assert periods==[b'1',b'2',b'3',b'4',b'5']
                assert b'test_num = jigen + " - " + subject[ period ];' in data
                widths=[measured(f'Period {j} - {s}',*meta['metrics'])[1] for j,s in enumerate(names,1)]
                assert max(widths)<=526
                print('Verified exam timetable and grading table',i,names,widths)
            if i in command_labels.TABLES:
                # Check the fixed offsets independently of the builder. Restore
                # only the approved text fields and compare all remaining bytes.
                assert len(data)==len(old)
                restored=bytearray(data)
                expected={p for a,b in split(old) for p in range(a+52,b,92)}
                assert len(expected)==len(changes)=={10179:480,10182:5}[i]
                for p,key,jp,en in changes:
                    expected.remove(p)
                    assert data[p:p+32]==en.encode('ascii').ljust(32,b'\0')
                    assert measured(en,*meta['metrics'])[1]<=234
                    restored[p:p+32]=jp.encode('cp932').ljust(32,b'\0')
                assert not expected and restored==old
                print('Verified fixed command slots, script IDs and surrounding bytes',i,len(changes))
                count+=len(changes)
                continue
            if i in BANKS:
                if i in (10178,10180):
                    meal_routes(i,old,data,meta['metrics'])
                    relationship_routes(i,old,data,meta['metrics'])
                    request_routes(i,old,data,meta['metrics'])
                    partner_routes(i,old,data,meta['metrics'])
                    gift_routes(i,old,data,meta['metrics'])
                    school_routes(i,old,data,meta['metrics'])
                    challenge_routes(i,old,data,meta['metrics'])
                if i==10180:
                    assert len(chat_topics(data))==20
                    check_in_routes(old,data,meta['metrics'])
                    rumor_routes(old,data,meta['metrics'])
                    outing_routes(old,data,meta['metrics'])
                    excursion_routes(old,data,meta['metrics'])
                    date_routes(old,data,meta['metrics'])
                    confession_routes(old,data,meta['metrics'])
                    guide_routes(data,meta['metrics'])
                edits=[(p,jp.encode('cp932'),en.encode('cp932')) for p,k,jp,en in changes]
                import charm_labels
                charms=None
                if i==10180 and '10065:00007e' in seen:
                    charms=charm_labels.labels(source,load(TR/'status-names.en.json')|load(TR/'inventory.en.json'))
                print(i,'compiled tokens and references',verify_bank(old,data,i,edits,charms))
                count+=len(edits)
                continue
            if i==10208 and any(p==0xc8ec for p,k,jp,en in changes):
                import debug_choices
                edits=[(p,jp.encode('cp932'),en.encode('cp932')) for p,k,jp,en in changes]
                assert debug_choices.rewrite(old,edits)==data
                debug_choices.verify(data,edits)
                count+=len(edits)
                continue
            if i==10303:
                assert recap_routes(old)==recap_routes(data)
                print('Recap menu comparison targets verified',recap_routes(data))
            if i==10753:
                assert all(measured(s,*meta['metrics'])[1]<=234
                           for p,k,jp,s in changes if p<0x5900 or p>=0x6100)
                prompt=data.split(b'talk_gt("gt_sara_003","002");',1)[1].split(b'return;',1)[0]
                choices=re.findall(
                    rb'"([^"]*)"',prompt.split(b'select2(',1)[1].split(b');',1)[0])
                assert choices==[b'',b'What will you do?',b'It is a bit warm today.',b'R-really?']
                assert re.findall(rb'talk_gt\("gt_sara_003","(\d+)"\)',prompt)==[b'003',b'004',b'005',b'006']
            if i==10273:
                a,b=load(TR/'homeroom.en.json'),load(TR/'recap.en.json')
                for start,other,length in [(11,7,203),(489,210,86)]:
                    assert [a[k].rstrip('▽') for k in sorted(a)[start:start+length]]==[b[k].rstrip('▽') for k in sorted(b)[other:other+length]]
            if i in SCENE_ROLES or i==10713:
                keys={p:k for p,k,_,_ in changes}
                edits=[(p,jp.encode('cp932'),en.encode('cp932')) for p,k,jp,en in changes]
                expanded=skill_displays(i,old,scene_speakers(i,old,edits))
                count+=len(changes)-len(expanded)
                changes=[(p,keys.get(p,'display argument'),a.decode('cp932'),b.decode('cp932'))
                         for p,a,b in expanded]
            chunks=list(bodies(x,data))
            reaction_sections={source[k]['section'] for p,k,jp,en in changes if k in reaction_ids}
            if reaction_sections:
                assert len(data)<=len(old)
                reaction_rows+=sum(k in reaction_ids for _,k,_,_ in changes)
            n=0
            restored=0
            for section,((p,before),(_,after)) in enumerate(zip(bodies(x,old),chunks,strict=True)):
                if (i,section) in ((10070,0),(10071,0),(10097,0),(10115,0),(10116,0),(10118,0),(10118,1)):
                    after=gift_body(before,after,p,changes)
                if reaction_sections and reaction_annotation(i,section,reaction_sections):
                    # Restore only annotations directly preceding unchanged speaker IDs.
                    src_lines=before.split(b'\r\n')
                    dst_lines=after.split(b'\r\n')
                    assert len(src_lines)==len(dst_lines)
                    for j,line in enumerate(src_lines[:-1]):
                        if len(line)<=2 or not line.startswith(b'/*'):continue
                        if not re.fullmatch(rb'\d+,',src_lines[j+1]):continue
                        assert dst_lines[j]==b'/*' and dst_lines[j+1]==src_lines[j+1]
                        dst_lines[j]=line
                        actor_notes+=1
                    after=b'\r\n'.join(dst_lines)
                if (i==10027 and section>=10) or i in (9974,10029,10039,10088,10159,10161,10449):
                    src_lines=before.split(b'\r\n')
                    dst_lines=after.split(b'\r\n')
                    assert len(src_lines)==len(dst_lines)
                    for j,line in enumerate(src_lines[:-1]):
                        # The first divider in 9974 follows the binary header.
                        if i==9974 and j==0:
                            assert dst_lines[j]==line
                            continue
                        if i==10449 and (not j or not line[2:].strip(b'-')):continue
                        if i in (10159,10161) and not line[2:].strip(b'*+-'):continue
                        if line.startswith(b'/*') and len(line)>2 and (i in (9974,10159,10161,10449) or re.fullmatch(rb'\d+,',src_lines[j+1])):
                            assert dst_lines[j]==b'/*'
                            if i in (10027,10029,10039,10088):assert dst_lines[j+1]==src_lines[j+1]
                            dst_lines[j]=line
                            restored+=1
                    after=b'\r\n'.join(dst_lines)
                q=z=0
                for pos,k,jp,en in sorted(changes):
                    if not p<=pos<p+len(before):continue
                    u=pos-p
                    a,b=jp.encode('cp932'),en.encode('cp932')
                    assert q<=u and before[u:u+len(a)]==a,k
                    assert before[q:u]==after[z:z+u-q],k
                    z+=u-q
                    assert after[z:z+len(b)]==b,k
                    q,z=u+len(a),z+len(b)
                    n+=1
                assert before[q:]==after[z:],x.name
                assert before.count(b'\n')==after.count(b'\n'),x.name
                assert before.count(b'\0')==after.count(b'\0'),x.name
            assert n==len(changes)
            if i==10027:assert restored==1184 and n==3529
            if i==10029:assert restored==321 and n==475
            if i==10030:assert restored==0 and n==515
            if i==10039:assert restored==534 and n==877
            if i==10088:assert restored==474 and n==886
            if i==9974:assert restored==39 and n==138
            if i==10159:assert restored==152 and n==1284
            if i==10160:assert restored==0 and n==1121
            if i==10161:assert restored==137 and n==1646
            if i==10449:assert restored==183 and n==751
            if 10949<=i<=10963:
                assert n==sum(k.startswith(str(i)+':') for k in source)
            count+=n
            print(i,x.name,len(chunks),'sections',n,'rows',changes[0][1],ascii(changes[0][3][:30]))
    assert (actor_notes,reaction_rows,objective_rows)==(21774,52193,80),(actor_notes,reaction_rows,objective_rows)
    print('Verified reaction rows',reaction_rows,'actor annotations',actor_notes,'objective headings',objective_rows)
    print(count,'text and script rows verified in',len(work),'members')
if __name__=='__main__':main()
