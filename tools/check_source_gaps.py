"""Find Japanese spans outside extracted rows in line-oriented resources."""
import argparse,re
from collections import Counter,defaultdict
from gpo import SRC,load,dump
from strings import split
from compiled import BANKS

def gaps():
    fields=defaultdict(dict)
    for row in load(SRC/'rows.json'):
        fields[row['id'].split(':')[0]][row['offset']]=row['jp'].encode('cp932')
    for path in sorted((SRC/'files').iterdir()):
        if not path.name.endswith(('.DBX','.AQA','.TXT','.FILTER','TXT.BIN','AQA.BIN')):continue
        key=path.name[:5]
        if int(key) in BANKS:continue  # compiled, not lines
        buf=bytearray(path.read_bytes())
        for p,raw in fields[key].items():
            assert buf[p:p+len(raw)]==raw,(key,p)
            buf[p:p+len(raw)]=b' '*len(raw)
        parts=split(buf) if path.suffix=='.BIN' else []
        for a,b in parts or [(0,len(buf))]:
            for m in re.finditer(rb'[^\0\r\n]+',buf[a:b]):
                if m[0].isascii():continue
                s=m[0].decode('cp932','replace').strip()
                if s.startswith(('#','/*','//',';')):continue
                s=s.split('#')[0].strip()
                if re.search('[ぁ-ヺ一-龿]',s):
                    yield dict(file=path.name,offset=a+m.start(),remaining=s)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    hits=list(gaps())
    counts=Counter(h['file'] for h in hits)
    if args.write:dump(SRC/'source-gaps.json',hits)
    print(len(hits),'lines including identifiers and commands in',len(counts),'members')
    print(counts.most_common(5))
    assert not any(f.endswith(('.TXT','TXT.BIN','DEBUGLIST.DBX')) for f in counts)
