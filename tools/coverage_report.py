"""Compare all members against the original catalog, plus an independent Japanese run scan."""
from collections import Counter,defaultdict
import re
from build import *
from strings import rows
# Byte scan includes mixed ASCII and half-width kana. Graphics and sound are not decoded here.
RUN=re.compile(rb'(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\xa1-\xdf\x20-\x7e])+')
def hits(d):
    total=0
    for m in RUN.finditer(d):
        if m[0].isascii():continue
        s=m[0].decode('cp932','replace')
        if re.search('[ぁ-ヿ一-龠ｦ-ﾝ]',s):total+=1
    return total
def disc_hash(patches):
    """Require every byte outside the declared edits to match the source."""
    digest=hashlib.sha256()
    size=original().stat().st_size
    assert OUT.stat().st_size==size
    cursor=0
    with original().open('rb') as src, OUT.open('rb') as dst:
        for offset,edit in sorted(patches.items())+[(size,b'')]:
            assert cursor<=offset<=offset+len(edit)<=size
            while cursor<offset:
                n=min(offset-cursor,4*1024*1024)
                block=readat(dst,cursor,n)
                assert block==readat(src,cursor,n),cursor
                digest.update(block)
                cursor+=n
            assert readat(dst,offset,len(edit))==edit,offset
            digest.update(edit)
            cursor+=len(edit)
    return digest.hexdigest()

def review_status(extracted,meta):
    # script_pass validates these lists against the English files and build.
    progress=load(ROOT/'docs/script-progress.json')
    assert progress['last_iso']==VERSION, 'Run script_pass.py --write first'
    status={}
    for label,ids in (
        ('applied',meta['widths']),('deferred',meta['deferred']),
        ('reviewed_unchanged',load(SRC/'reviewed-unchanged-ids.json')),
        ('reviewed_off_disc',load(SRC/'reviewed-off-disc-ids.json')),
        ('probable_addresses',load(SRC/'address-candidates.json')),
        ('pending_candidates',load(SRC/'pending-ids.json'))):
        assert len(ids)==progress[label] and status.keys().isdisjoint(ids),label
        status.update(dict.fromkeys(ids,label))
    assert status.keys()=={r['id'] for r in extracted}
    return status

def main():
    opt=argparse.ArgumentParser()
    opt.add_argument('--write',action='store_true')
    args=opt.parse_args()
    patches,meta=prepare(True)
    verify(OUT,patches,meta)
    catalog=load(SRC/'catalog.json')
    extracted=load(SRC/'rows.json')
    drafts=load(TR/'draft.json')
    assert len(set(r['id'] for r in extracted))==len(extracted)
    assert len(set(r['id'] for r in drafts))==len(drafts)
    built=set(meta['widths'])
    display=set(meta['display_only'])
    assert display<=built
    drafted={r['id'] for r in drafts}
    assert not ({r['id'] for r in extracted}-built-drafted)
    status=review_status(extracted,meta)
    counts=defaultdict(Counter)
    for r in extracted:
        c=counts[r['id'].split(':')[0]]
        c['candidates']+=1
        c[status[r['id']]]+=1
        if r['id'] in display:c['display_only']+=1
    summary={}
    def report(k,name,old,new):
        rec=dict(file=name,**counts[k],runs_before=hits(old),runs_after=hits(new))
        summary[k]=rec
        if new!=old:print(k,name,rec['runs_before'],'->',rec['runs_after'])
    with OUT.open('rb') as f:
        entries=archive(f)
        assert len(entries)==len(catalog)
        for x,c in zip(entries,catalog):
            assert (x.id,x.name,x.offset,x.stored)==(c['id'],c['name'],c['offset'],c['stored'])
            d=unpack(readat(f,DATA+x.offset,x.stored),x)
            if x.id not in meta['files']:
                assert hashlib.sha256(d).hexdigest()==c['sha256'],x
            if x.name.endswith(('.BIN','.TXT','.DBX','.AQA','.SUFF','.FILTER')) and x.id not in (9130,9131,9132,9133,10964):
                report(f'{x.id:05}',x.name,x.path.read_bytes() if x.id in meta['files'] else d,d)
        for k,(name,(a,n)) in zip(('ee','free','btl'),MAIN.items()):
            report(k,name,(SRC/name).read_bytes(),readat(f,a,n))
    result=dict(version=VERSION,sha256=disc_hash(patches),verified_members=len(entries),candidates=len(extracted),
                unique_sources=len({r['jp'] for r in extracted}),applied=len(built),deferred=len(meta['deferred']),
                review_status=dict(Counter(status.values())),
                original_draft_flags_by_status=dict(Counter(status[r['id']] for r in drafts if r['status']=='check')),
                display_only=len(display),kinds=dict(Counter(r['kind'] for r in extracted)))
    print({k:v for k,v in result.items() if k!='kinds'})
    if args.write:
        dump(ROOT/'docs/coverage.json',result)
        dump(SRC/'coverage-by-file.json',summary)
if __name__=='__main__':main()
