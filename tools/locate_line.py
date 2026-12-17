"""Match an extracted row and its duplicate contexts against an offline state."""
import zipfile
from gpo import *
from font import slot
from strings import split

def built_contexts(ram,rows,row):
    """Match dialogue by its section and line after relocation."""
    from build import OUT,VERSION,TR,WORK,archive,readat,unpack,DATA
    import hashlib
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    translations={k:s for path in TR.glob('*.en.json') for k,s in load(path).items()
                  if k in meta['widths']}
    if row not in translations:raise ValueError('Choose a built dialogue ID')
    source=next(r for r in rows if r['id']==row)
    if source['kind']!='dialogue':raise ValueError('Only dialogue rows have stable line numbers')
    needle=translations[row]
    hits=0
    complete=[]
    with OUT.open('rb') as f:
        files=archive(f)
        for r in rows:
            if r['kind']!='dialogue' or translations.get(r['id'])!=needle:continue
            i=int(r['id'].split(':')[0])
            x=files[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(data).hexdigest()==meta['files'][str(i)]['sha256']
            old=slot(i)
            if r['file'].endswith('TXT.BIN'):
                a,b=split(old)[r['section']]
                lo,hi=split(data)[r['section']]
            else:
                a,b,lo,hi=0,len(old),0,len(data)
            assert a<=r['offset']<b
            lines=data[lo:hi].split(b'\n')
            n=old.count(b'\n',a,r['offset'])
            if len(lines)!=old.count(b'\n',a,b)+1:
                print(r['id'],'changed line count, skipped')
                continue
            line=lines[n].strip(b' \t\r\0')
            expected=needle.encode('cp932')
            if '％' in r['jp']:expected=expected.replace(b'%', '％'.encode('cp932'))
            if line!=expected:
                print(r['id'],'nonliteral rendering, skipped')
                continue
            p=lo+sum(len(t)+1 for t in lines[:n])+lines[n].index(line)
            start=max(lo,p-32)
            context=data[start:min(hi,p+len(line)+48)]
            addr=ram.find(context)
            sites=[]
            while addr>=0:
                ptr=addr+p-start
                if ptr>=p and ram.startswith(data,ptr-p):
                    level='whole file'
                    complete.append((r['id'],hex(ptr)))
                elif ptr>=p-lo and ram.startswith(data[lo:hi],ptr-p+lo):
                    level='section'
                else:
                    level='nearby text only'
                sites.append(f'{ptr:#x} ({level})')
                addr=ram.find(context,addr+1)
            if sites:hits+=1
            print(r['id'],r['file'],'line',n+1,'built',hex(p),'context',','.join(sites) or '-')
    print(hits,'matching translated contexts. A cached context does not prove execution.')
    print('Complete file matches:',complete)
    print('Literal hits without context check:',ram.count(needle.encode('cp932')))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('state',type=Path)
    p.add_argument('row',help='Original row ID, including any duplicate of the visible line')
    p.add_argument('--built',action='store_true',help='match translated dialogue in the current test ISO')
    a=p.parse_args()
    with zipfile.ZipFile(a.state) as z:
        if z.getinfo('eeMemory.bin').file_size!=0x2000000:raise ValueError('Unexpected RAM size')
        ram=z.read('eeMemory.bin')
    rows=load(SRC/'rows.json')
    if a.built:
        from build import VERSION
        import re
        tag=re.match(r'v(\d+)_',a.state.name)
        if tag and tag[1]!=VERSION.replace('.',''):
            p.error(f'Use a save state from version {VERSION} for --built')
        return built_contexts(ram,rows,a.row)
    source=next(r for r in rows if r['id']==a.row)['jp']
    needle=source.encode('cp932')
    hits=0
    for r in rows:
        if r['jp']!=source:continue
        k=r['id'].split(':')[0]
        d=slot(int(k)) if k.isdecimal() else (SRC/list(MAIN)[('ee','free','btl').index(k)]).read_bytes()
        lo,hi=0,len(d)
        if r['file'].endswith('.BIN') and r['section'] is not None:
            lo,hi=split(d)[r['section']]
        pos=r['offset']
        assert d[pos:pos+len(needle)]==needle
        begin=max(lo,pos-32)
        sample=d[begin:min(hi,pos+len(needle)+48)]
        loc=ram.find(sample)
        matches=[]
        while loc!=-1:
            ptr=loc+pos-begin
            whole=ptr>=pos and ram.startswith(d,ptr-pos)
            matches.append(hex(ptr)+(' (whole file)' if whole else ' (context)'))
            loc=ram.find(sample,loc+1)
        hits+=bool(matches)
        print(r['id'],r['file'],', '.join(matches) or '-')
    print(hits,'matching source contexts. A cached file alone does not prove execution.')
if __name__=='__main__':main()
