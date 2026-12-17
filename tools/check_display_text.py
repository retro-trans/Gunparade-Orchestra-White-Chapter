"""Independent post-build check of plain scenes, segmented dialogue and subtitles."""
import argparse
from collections import Counter
import re
import struct
from build import OUT,DATA,VERSION,WORK,SRC,archive,readat,unpack,load,dump,split

JAPANESE=re.compile(r'[\u3041-\u3096\u30a1-\u30fa\u3400-\u9fff\uff66-\uff9d]')
COMMAND=re.compile(r'^(?:goto|npc|face|bustup|voice|destiny)\s|^[!:♪]')
TOKEN=re.compile(r'\[(?:主人公|交際相手|ヒロイン|友人|仲間[01]|整備兵[0-3]|性別|戦況|相手の性別)\]|\{(?:探し物|戦死者|軍事裁判),0\}')

def inspect(x,d,counts):
    if x.name.endswith('.SUFF'):
        assert d.startswith(b'UFF File')
        off,size=struct.unpack_from('<QQ',d,16)
        assert 4<size<=len(d)-off
        for m in re.finditer(rb'[^\0]+',d[off+4:off+size]):
            value=m[0].decode('cp932')
            counts['subtitle_table_strings']+=1
            if JAPANESE.search(value):yield off+4+m.start(),value
        return
    segmented=x.name.endswith('TXT.BIN')
    blocks=split(d) if segmented else [(0,len(d))]
    assert blocks,x.name
    for start,end in blocks:
        for m in re.finditer(rb'[^\r\n\0]+',d[start:end]):
            counts['lines']+=1
            s=m[0].decode('cp932','surrogateescape').strip()
            if not JAPANESE.search(s):continue
            if s.startswith(('#','/*',';','//')):
                counts['comment_lines']+=1
                continue
            if segmented:
                if x.id==10127 and s=='0,共通':
                    counts['shared_section_keys']+=1
                    continue
            elif x.id!=11020:
                if x.id in (10636,10787) and start+m.start()<d.index(b'001:'):
                    counts['pre_label_notes']+=1
                    continue
                if COMMAND.match(s):
                    counts['commands_and_labels']+=1
                    continue
                if not JAPANESE.search(TOKEN.sub('',s.split(';',1)[0])):
                    counts['tokens_and_inline_notes']+=1
                    continue
            yield start+m.start(),s

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    counts=Counter()
    findings=[]
    with OUT.open('rb') as f:
        for x in archive(f):
            if not x.name.endswith(('.TXT','TXT.BIN','.SUFF')):continue
            counts['files']+=1
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            for offset,value in inspect(x,data,counts):
                findings.append((x.id,offset,value))
    roster=[r for r in load(SRC/'rows.json') if r['id'].startswith('11020:')]
    pending=load(WORK.parent/'docs/credit-readings.json')['pending']
    expected=[roster[i]['jp'].strip() for i in pending]
    assert [s for i,p,s in findings if i==11020]==expected
    unexpected=[(i,hex(p)) for i,p,s in findings if i!=11020]
    if unexpected:raise ValueError(('Review Japanese text at',unexpected[:25]))
    report=dict(version=VERSION,scope=['*.TXT','*TXT.BIN','*.SUFF'],counts=dict(counts),
                remaining=[dict(member=i,offset=p) for i,p,s in findings])
    if args.write:dump(WORK.parent/'docs/display-text-check.json',report)
    print(counts['files'],'files checked,',len(findings),'remaining staff entries')

if __name__=='__main__':main()
