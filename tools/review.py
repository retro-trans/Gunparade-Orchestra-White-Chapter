"""Prepare an 80-row review slice with adjacent context from local files."""
from gpo import *
from build import controls
from draft import TOK
import re
def main():
    p=argparse.ArgumentParser()
    p.add_argument('key',help='Archive member number or ee, free, btl')
    p.add_argument('start',nargs='?',type=int,default=0)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    key=a.key.zfill(5) if a.key.isdecimal() else a.key
    rows=[r for r in load(SRC/'rows.json') if r['id'].startswith(key+':')]
    if not 0<=a.start<len(rows):raise ValueError(('bad start',len(rows)))
    draft={r['id']:r for r in load(TR/'draft.json')}
    manual={k:v for x in TR.glob('*.en.json') for k,v in load(x).items()}
    roster=load(WORK/'glossary/characters.json')['characters']
    roster+=load(WORK/'glossary/guests.json')['characters']
    terms=load(WORK/'glossary/terms.json')
    glossary={c['jp'].replace(' ','').replace('　',''):c['en'] for c in roster}
    for group in ('terms','locations','organizations'):glossary.update(terms[group])
    out=[]
    for r in rows[a.start:a.start+80]:
        k=r['id']
        jp=r['jp']
        en=manual.get(k,draft.get(k,{}).get('en',''))
        normal=jp.replace('　','')
        matches={s:t for s,t in glossary.items() if s in normal}
        status='existing' if k in manual else 'draft'
        if status=='draft' and normal in glossary:en=glossary[normal]
        flags=[]
        if controls(jp)!=controls(en) or TOK.findall(jp)!=TOK.findall(en):flags.append('check tokens')
        if re.search(r'[\u3040-\u9fff]',en):flags.append('Japanese remains')
        if r['kind']=='binary' or r['kind'].startswith('field.') or r['kind']=='quoted':flags.append('verify player-facing')
        if r['file'].startswith('D-') and (jp.startswith(':') or re.match('[a-z]+[ \t]',jp)):flags.append('possible engine instruction')
        out.append(dict(**r,en=en,status=status,glossary=matches,flags=flags))
    folder=TR/f'review_{key}_{a.start:05}'
    context=dict(previous=rows[max(0,a.start-80):a.start],following=rows[a.start+80:a.start+160])
    print(folder,len(out),'of',len(rows),'candidate rows. First and last:')
    for r in [out[0],out[-1]]:print(r['id'],ascii(r['en'][:100]),r['flags'])
    if a.write:
        if folder.with_suffix('.json').exists():raise FileExistsError('Review file already exists')
        dump(SRC/'context'/(folder.name+'.json'),context)
        dump(folder.with_suffix('.json'),out)
if __name__=='__main__':main()
