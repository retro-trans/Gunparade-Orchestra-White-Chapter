"""Export approved working rows to English-only JSON or validate existing exports.
Never promote machine drafts. Usage: strip_jp.py [FILE.json] [--write].
"""
from gpo import *
from build import controls,source_controls
import re
def check(rows,sources):
    for key,s in rows.items():
        if not re.fullmatch(r'(?:ee|free|btl|\d{5}):[0-9a-f]{6}',key) or key not in sources:raise ValueError(key)
        if not isinstance(s,str) or not s.strip():raise ValueError(key)
        visible=s
        if key=='04281:04b596':
            indent='\\n\t'
            if s.count(indent)!=1 or sources[key].count(indent)!=1:raise ValueError(('indent',key))
            visible=s.replace(indent,r'\n')
        if re.search(r'[^\x20-\x7e\n▽▼△▲○□×∈∋♪★→↑↓※●■⊂⊃①②⊆⊇◆]',visible):raise ValueError(key)
        # The guides use paired controller glyphs. The order matters.
        if key.startswith(('10159:','10160:','10161:','10180:')) or re.search('[●■⊂⊃①②⊆⊇◆]',s):
            buttons=lambda t:re.findall('[●■⊂⊃①②▲→⊆⊇◆∈∋▽]',t)
            if buttons(s)!=buttons(sources[key]):raise ValueError(('buttons',key))
        if key.startswith(('10161:','btl:')) and len(re.findall(r'(?<=\d)%(?!\d{3}[A-Za-z])',s))!=sources[key].count('％'):
            raise ValueError(('percentage',key))
        if any(s.count(c)!=sources[key].count(c) for c in '★→↑↓※' if c in s):raise ValueError(('symbols',key))
        if controls(s)!=source_controls(key,sources[key]):raise ValueError(('controls',key))
    print(len(rows),'checked',[(k,ascii(rows[k][:40])) for k in list(rows)[:2]])
def main():
    p=argparse.ArgumentParser()
    p.add_argument('file',nargs='?',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    sources={r['id']:r['jp'] for r in load(SRC/'rows.json')}
    if not args.file:
        for f in sorted([*TR.glob('*.en.json'),*(TR/'scripts').glob('*.en.json')]):
            print(f.name)
            check(load(f),sources)
        return
    f=args.file.resolve(strict=True)
    if f.parent not in (TR,TR/'scripts') or f.name.endswith('.en.json') or f.stem=='draft':raise ValueError('Use a working JSON under work/translation/en')
    rows=load(f)
    output=f.parent/(f.stem+'.en.json')
    out=load(output) if output.exists() else {}
    for r in rows:
        if r.get('status')!='proofread':continue
        if r['jp']!=sources[r['id']]:raise ValueError('Stale source '+r['id'])
        if out.get(r['id'])!=r['en']:print(r['id'],ascii(out.get(r['id'])),'->',ascii(r['en']))
        out[r['id']]=r['en']
    check(out,sources)
    if args.write and out:dump(output,out)
if __name__=='__main__':main()
