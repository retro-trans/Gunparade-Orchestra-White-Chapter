"""Show sampled dialogue in a disposable War Log opening state."""
import argparse,hashlib,re,struct,zipfile
from pathlib import Path
from build import OUT,SRC,TR,WORK,VERSION,DATA,readat,archive,unpack,load,measured,gift_lines
from check_inventory import read
from debug import STATES,own,CONTROL

PAGES=[
    ['10020:0058a6','10020:0058cd'],
    ['10074:005844','10074:005867'],
    ['10074:005890','10074:0058b1'],
    ['10020:007882'],
]
SAMPLES={
    1:[PAGES[0],PAGES[3]],
    2:PAGES[1:3],
    3:[['10093:001845','10093:001854'],['10093:00395d','10093:003980','10093:0039a3']],
    4:[['10104:001de4','10104:001df5','10104:001e18'],['10104:00176b']],
    5:[['10146:002140','10146:00215f','10146:00218e'],['10143:00005b']],
    6:[['10143:006913'],['10143:00ecb5','10143:00ecce'],['10143:01d72d','10143:01d742']],
    7:[['10052:001256','10052:00126e'],['10052:004e69','10052:004e82']],
    8:[['10124:002104','10124:00211b','10124:002134'],['10052:0045e6']],
    9:[['10047:000099'],['10048:00004b'],['10047:001712','10047:001723','10047:00172f']],
    10:[['10047:015f16','10047:015f3d'],['10047:01024c','10047:01026b']],
    11:[['10047:028294','10047:0282ab'],['10047:0282c9','10047:0282f2','10047:028315']],
    12:[['10049:000c2e','10049:000c45'],['10050:003cfa'],['10049:00abae','10049:00abc1']],
    13:[['10051:001e5e','10051:001e98'],['10051:0046c3','10051:0046e8']],
    14:[['10107:009d2c','10107:009d3a','10107:009d54'],['10107:009d6b','10107:009d79','10107:009d95']],
    15:[['10077:008be0','10077:008bfe'],['10077:008c37','10077:008c55']],
    16:[['10077:003028','10077:003039','10077:003056'],['10077:002bba','10077:002bd6']],
    17:[['10063:000649','10063:000658','10063:000681'],['10063:0006af','10063:0006ba','10063:0006e3']],
    18:[['10098:000fce','10098:000fd9'],['10113:0010fa','10113:001105'],['10112:000c9a','10112:000ca6']],
    19:[['10114:000e80','10114:000e9d','10114:000ebe'],['10114:002060','10114:002074','10114:00208d']],
    20:[['10076:0015df','10076:0015f2','10076:00160b'],['10108:002ee3','10108:002ef1'],['10108:002f1d','10108:002f29']],
    21:[['10090:001f61','10090:001f84'],['10090:001fa5','10090:001fc6']],
    22:[['10123:003a15'],['10123:003a37'],['10123:003a9e','10123:003ac5']],
    23:[['10109:001614','10109:00162a','10109:001647'],['10109:001d22'],['10109:002e66']],
    24:[['10115:000dba','10115:000dc5','10115:000dd6'],['10118:002e17','10118:002e25']],
    25:[['10116:001293'],['10116:0012b2','10116:0012c7']],
    26:[['10116:0019ec'],['10116:001a01','10116:001a1e']],
    27:[['10117:000e78','10117:000e95'],['10117:001164','10117:001185','10117:001198']],
    28:[['10119:00109e','10119:0010c7','10119:0010f0'],['10122:0000a5']],
    29:[['10120:0008d5','10120:0008e6'],['10121:0043c6'],['10121:00106b','10121:00107b']],
    30:[['10096:0018ec','10096:00190b','10096:001930'],['10096:00612a']],
    31:[['10097:00102a'],['10097:002c0d','10097:002c25','10097:002c3e']],
    32:[['10097:0073c2','10097:0073d7'],['10097:00744a'],['10097:0074ad','10097:0074d2']],
    33:[['10095:0001e1','10095:000200'],['10099:000357','10099:000372']],
    34:[['10100:0003ec'],['10100:001425'],['10101:001d0c','10101:001d24','10101:001d3c']],
    35:[['10102:001bcb','10102:001be0'],['10103:001cfe','10103:001d19']],
    36:[['10069:0017d8','10069:0017f8','10069:00181c'],['10070:0003e0']],
    37:[['10071:000355','10071:00036a'],['10071:000c65','10071:000c79','10071:000c8f']],
    38:[['10073:00042d','10073:000448','10073:00046b'],['10074:001ea2']],
    39:[['10075:0013ca','10075:0013ed','10075:00140e'],['10075:001423'],['10075:001a69']],
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state',type=Path)
    parser.add_argument('--write',action='store_true',help='write an isolated copy of the biography state')
    parser.add_argument('--part',type=int,choices=SAMPLES,required=True)
    args=parser.parse_args()
    src=args.state.resolve(strict=True)
    assert src.parent==STATES.resolve() and src.name.startswith('v'+VERSION.replace('.','')+'_')
    target=SRC/('reaction-pages-'+str(args.part)+'-'+src.name)
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    english=load(TR/'reactions.en.json')|load(TR/'responses.en.json')|load(TR/'outings.en.json')|load(TR/'excursions.en.json')
    english.update(load(TR/'dates.en.json'))
    english.update(load(TR/'relationships.en.json'))
    english.update(load(TR/'confessions.en.json'))
    english.update(load(TR/'requests.en.json'))
    english.update(load(TR/'partners.en.json'))
    english.update(load(TR/'gifts.en.json'))
    english.update(load(TR/'reconciliation.en.json'))
    english.update(load(TR/'challenges.en.json'))
    english.update(load(TR/'check-ins.en.json'))
    english.update(load(TR/'rumors.en.json'))
    longest=max((c['short'] for c in load(WORK/'glossary/characters.json')['characters']),
                key=lambda s:measured(s,*meta['metrics'])[1])
    pages=[]
    with OUT.open('rb') as f:
        files=archive(f)
        def member(i):
            x=files[i]
            d=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(d).hexdigest()==meta['files'][str(i)]['sha256']
            return d
        scene=member(9654)
        original=scene.split(b'\n002:\r\n1,\r\n',1)[1].split(b'\r\n\r\n',1)[0]
        old=original.replace(b'\t',b'').replace(b'\r',b'')+b'\n'
        assert old.startswith(b'As of today, you command this unit.')
        for ids in SAMPLES[args.part]:
            lines=[re.sub(r'(?<=\d)%(?!\d{3}[A-Za-z])','％',line)
                   for k in ids for line in gift_lines(k,english[k])]
            assert ('\r\n\t'.join(lines)).encode('cp932') in member(int(ids[0][:5]))
            # Use the widest two distinct glossary forms for the display sample.
            text='\n'.join(s.strip('<>').rstrip('▽') for s in lines)
            text=text.replace('%037A',longest).replace('%037B','Yamaguchi')
            if args.part==5:
                from compiled import sections,parse
                bank=member(10180)
                _,a,b=next(x for x in sections(bank,10180) if x[0]==104)
                text=text.replace('%136A',parse(bank[a:b])[584].value.decode('ascii'))
            if args.part==6:
                text=text.replace('%138C','10').replace('%138D','9')
                text=text.replace('%138E',longest).replace('%138F','Yamaguchi')
            if args.part==7:
                from compiled import sections,parse
                bank=member(10180)
                _,a,b=next(x for x in sections(bank,10180) if x[0]==127)
                text=text.replace('%316A',parse(bank[a:b])[777].value.decode('ascii'))
            if args.part==9:
                from compiled import sections,parse
                bank=member(10180)
                tables={i:parse(bank[a:b]) for i,a,b in sections(bank,10180) if i in (125,126)}
                text=text.replace('%310A',tables[125][1351].value.decode('ascii'))
                text=text.replace('%311A',tables[126][193].value.decode('ascii'))
                text=text.replace('%310B',longest)
            if args.part in (10,11):
                text=text.replace('%310C',longest).replace('%310D',longest)
            if args.part in (12,13):
                from compiled import sections,parse
                bank=member(10180)
                tables={i:parse(bank[a:b]) for i,a,b in sections(bank,10180) if i in (37,76)}
                text=text.replace('%914A',tables[37][28].value.decode('ascii'))
                text=text.replace('%912A',longest).replace('%912B','Yamaguchi')
                text=text.replace('%003A','12').replace('%003B','01')
                text=text.replace('%003C',tables[76][431].value.decode('ascii'))
            if args.part==14:
                text=text.replace('%089A',longest).replace('%089B','Yamaguchi')
            if args.part in (15,16):
                text=text.replace('%019A',longest).replace('%019B','Yamaguchi')
            if args.part==15:
                from compiled import sections,parse
                bank=member(10180)
                _,a,b=next(x for x in sections(bank,10180) if x[0]==30)
                text=text.replace('%019C',parse(bank[a:b])[(37,54)[len(pages)]].value.decode('ascii'))
            if args.part in (18,20):
                from compiled import sections,parse
                bank=member(10180)
                program,n,marker=(3,289,'%202A') if args.part==18 else (69,29,'%375A')
                _,a,b=next(x for x in sections(bank,10180) if x[0]==program)
                text=text.replace(marker,parse(bank[a:b])[n].value.decode('ascii'))
                for base in ('%186','%203'):
                    text=text.replace(base+'B','Scipio').replace(base+'A',longest)
                text=text.replace('%092A','10000').replace('%092B','Yamaguchi')
            if args.part==19:
                text=text.replace('%204A','Ishida')
            if args.part==22:
                from compiled import sections,parse
                bank=member(10180)
                _,a,b=next(x for x in sections(bank,10180) if x[0]==7)
                skill=parse(bank[a:b])[192].value.decode('ascii')
                # Stress the English label independently of the runtime key.
                if len(pages)==2:
                    text=text.replace('%326A',longest).replace('%326B',skill)
                    text=text.replace('%326C','0').replace('%326D','1')
                else:
                    text=text.replace('%326A',skill).replace('%326B','1').replace('%326C','2')
            if args.part==23:
                text=text.replace('%199A','10000').replace('%093B','Yamaguchi').replace('%093A','10000')
            if args.part in (24,25,26):
                items=load(WORK/'glossary/items.json')['items']
                first,second=sorted(items,key=lambda item:-item['width24'])[:2]
                text=text.replace('%205A',first['en']).replace('%406C',first['en'])
                text=text.replace('%406A',longest).replace('%406B','Yamaguchi')
                text=text.replace('%206A',first['en']).replace('%206B',second['en'])
                assert len(lines)<=3 and measured(text,*meta['metrics'])[1]<=526
            if args.part==28:
                text=text.replace('%115B',longest)
            if args.part in (36,37,38):
                from compiled import sections,parse
                bank=member(10180)
                def literal(j,n):
                    _,a,b=next(s for s in sections(bank,10180) if s[0]==j)
                    return parse(bank[a:b])[n].value.decode('ascii')
                entry=max(load(WORK/'glossary/items.json')['items'],key=lambda x:x['width24'])
                item=literal(36,364) if pages else entry['en']
                text=text.replace('%389A',longest).replace('%081A',longest)
                text=text.replace('%390A','Yamaguchi').replace('%390B',literal(35,92))
                text=text.replace('%390C','Scipio').replace('%391C','Scipio')
                text=text.replace('%391A',longest).replace('%391B',item)
                assert len(lines)<=3 and measured(text,*meta['metrics'])[1]<=526
            if args.part in (34,35):
                from compiled import sections,parse
                bank=member(10180)
                def answer(j,n):
                    _,a,b=next(s for s in sections(bank,10180) if s[0]==j)
                    return parse(bank[a:b])[n].value.decode('ascii')
                text=text.replace('%188A','Scipio').replace('%188B',longest)
                text=text.replace('%094D',longest).replace('%094E','Yamaguchi')
                text=text.replace('%094A',answer(66,85)).replace('%094B',answer(67,47))
                text=text.replace('%094C',answer(64,43))
                assert len(lines)<=3 and measured(text,*meta['metrics'])[1]<=526
            if args.part in (31,32):
                labels={x['en'] for x in load(WORK/'glossary/items.json')['items']}
                first,second='Dangerous Sandwich','Lopsided Chocolate'
                assert {first,second}<=labels
                text=text.replace('%185A','Scipio').replace('%185K',first).replace('%185L',second)
                text=text.replace('%090A',longest).replace('%090B','Yamaguchi').replace('%090C',first)
                text=text.replace('%090E',longest).replace('%090D','Yamaguchi')
                assert len(lines)<=3 and measured(text,*meta['metrics'])[1]<=526
            if args.part==29:
                from compiled import sections,parse
                from build import EXE,display_names as dn
                bank=member(10178)
                _,a,b=next(x for x in sections(bank,10178) if x[0]==13)
                key=parse(bank[a:b])[586].value
                pool=readat(f,EXE+dn.NAMES-dn.EE_FILE_BIAS,dn.PAIRS-dn.NAMES)
                p=0
                while pool[p]:
                    raw,label,tail=pool[p+1:p+pool[p]].split(b'\0',2)
                    if raw==key:break
                    p+=pool[p]
                else:raise ValueError('Lunch label absent from the ISO')
                assert tail==bytes([0,len(label)]) and label==b'Something Like Lunch'
                text=text.replace('%114A',longest).replace('%114C',longest).replace('%114B',label.decode('ascii'))
            assert '%' not in text and '▽' not in text
            print(ids,repr(text),measured(text,*meta['metrics'])[1],'px')
            pages.append(text)
    sample=('▽\n'.join(pages)+'\n').encode('cp932')
    with zipfile.ZipFile(src) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert len(ram)==0x2000000 and scene in ram and ram[CONTROL:CONTROL+4]==bytes(4)
        records=[]
        for m in re.finditer(re.escape(old+b'\0'),ram):
            for ptr in re.finditer(re.escape(struct.pack('<I',m.start())),ram):
                p=ptr.start()-8
                if p%4==0 and read(ram,p)==old:records.append((p,m.start()))
        (p,a),=records
        capacity=struct.unpack_from('<I',ram,p)[0]>>1
        assert len(sample)<=len(old)<capacity<=512 and a+capacity<len(ram)
        print('Temporary string',hex(p),len(sample),'of',len(old),'original bytes',target.name)
        if not args.write:return
        if own():raise RuntimeError('Close project PCSX2 first')
        ram[a:a+len(sample)+1]=sample+b'\0'
        struct.pack_into('<I',ram,p+4,len(sample))
        assert read(ram,p)==sample
        with zipfile.ZipFile(target,'x') as out:
            for name in z.namelist():out.writestr(name,ram if name=='eeMemory.bin' else z.read(name))
        with zipfile.ZipFile(target) as out:
            assert out.namelist()==z.namelist()
            for name in z.namelist():
                assert out.read(name)==(ram if name=='eeMemory.bin' else z.read(name))
        print('Verified disposable dialogue state')

if __name__=='__main__':main()
