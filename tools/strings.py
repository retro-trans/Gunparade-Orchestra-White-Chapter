"""Extract byte-exact rows. Never writes translations."""
import re,collections
from gpo import *
JP=re.compile(r'[\u3000-\u30ff\u3400-\u9fff\uff01-\uff9f\u2026\u2600-\u26ff\u25a0-\u25ff]')
def split(d):
    if len(d)<8:return []
    n=struct.unpack_from('<I',d)[0]
    if not 0<n<4096 or 4*n+4>len(d):return []
    offsets=struct.unpack_from('<%dI'%n,d,4)
    if offsets[0]!=4*n+4 or list(offsets)!=sorted(offsets) or offsets[-1]>=len(d):return []
    return list(zip(offsets,offsets[1:]+(len(d),)))
def rows(key,name,d):
    def row(p,s,kind,section=None):
        return dict(id=f'{key}:{p:06x}',file=name,offset=p,kind=kind,section=section,jp=s)
    if name.endswith('.SUFF'):
        assert d[:8]==b'UFF File'
        off,n=struct.unpack_from('<QQ',d,16)
        for m in re.finditer(rb'[^\0]+',d[off+4:off+n]):
            if not m[0].isascii():
                s=m[0].decode('cp932')
                if s!='▽':yield row(off+4+m.start(),s,'caption')
        return
    if key=='10187':
        for p in range(0,len(d),20):
            s=d[p:p+20].decode('cp932').rstrip(' \0')
            if s:yield row(p,s,'address')
        return
    parts=split(d) if name.endswith('.BIN') and key.isnumeric() else []
    if name.endswith(('.DBX','.TXT','.AQA','.FILTER')) or (parts and int(key)<=10176):
        dialogue=name.endswith(('TXT.BIN','.TXT'))
        for ix,(a,b) in enumerate(parts or [(0,len(d))]):
            for line in re.finditer(rb'[^\0\r\n]+',d[a:b]):
                raw=line[0]
                s=raw.decode('cp932','surrogateescape')
                pos=a+line.start()
                if not JP.search(s) or s.lstrip().startswith(('#','/*','//',';')):continue
                if name=='DEBUGLIST.DBX' and (match:=re.fullmatch(
                        r'[ \t]*([^\s#]+)[ \t]+(black|s04|SCHEDULE|s06|s12)[ \t]*',s)):
                    # IMAGELIST and POPUPLIST put the label before the asset ID.
                    fields=[(match.start(1),match[1],'field.assetLabel')]
                elif dialogue:
                    phrase=s.strip(' \t')
                    if phrase.startswith('♪') or not phrase.strip():continue
                    fields=[(s.index(phrase),phrase,'dialogue')]
                else:
                    fields=[(m.start(1),m[1],'quoted') for m in re.finditer(r'"([^"]*)"',s.split('#')[0])]
                    if not fields:
                        m=re.match(r'^\s*([a-zA-Z_]\w*)[ \t]+([^#\t]+)',s)
                        if not m and name=='DEBUGLIST.DBX':
                            # Scene selectors contain a hyphen. Only extract their display labels.
                            m=re.match(r'^\s*(D-\d+[A-Z0-9_]*)[ \t]+([^#\t]+)',s)
                        if m:
                            value=m[2]
                            # TESTMSG 2587 indents the second spoken line after a literal \n.
                            if name=='TESTMSG.DBX' and m[1]=='text' and value.endswith(r'\n'):
                                value=s[m.start(2):].split('#',1)[0]
                            fields=[(m.start(2),value.rstrip(),'field.'+m[1])]
                for start,v,kind in fields:
                    if not JP.search(v) or re.search('[\udc80-\udcff]',v):continue
                    p=pos+len(s[:start].encode('cp932','surrogateescape'))
                    if d[p:p+len(v.encode('cp932'))]==v.encode('cp932'):
                        yield row(p,v,kind,ix)
        return
    # Restrict executable candidates to aligned, terminated data, including embedded newlines.
    base={'ee':0x26c000,'free':0xb7440,'btl':0xb7240}.get(key,0)
    for m in re.finditer(rb'[^\0]{2,1024}\0',d[base:]):
        p=base+m.start()
        if not key.isnumeric() and p%4:continue
        try:s=m[0][:-1].decode('cp932')
        except UnicodeError:continue
        if not JP.search(s) or re.search(r'[\x01-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]',s):continue
        if key.isnumeric() and not re.search('[ぁ-ヿ一-龠]',s):continue
        candidate=key.isnumeric() or (len(s)<5 and re.search('[ -~ｱ-ﾝ]',s))
        if s.encode('cp932')==m[0][:-1]:yield row(p,s,'binary' if candidate else 'system')
def gather():
    for key,name in zip(('ee','free','btl'),MAIN):
        yield from rows(key,name,(SRC/name).read_bytes())
    for x in sorted((SRC/'files').iterdir()):
        if x.suffix in ('.TXT','.DBX','.AQA','.FILTER','.BIN','.SUFF') and x.name[:5] not in ('09130','09131','09132','09133','10964'):
            yield from rows(x.name[:5],x.name[6:],x.read_bytes())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    data=list(gather())
    print(len(data),len(set(r['jp'] for r in data)),collections.Counter(r['kind'] for r in data).most_common(30))
    assert len(set(r['id'] for r in data))==len(data)
    for r in data[::max(1,len(data)//10)]:print(r['id'],r['file'],ascii(r['jp'][:40]))
    if args.write:dump(SRC/'rows.json',data)
