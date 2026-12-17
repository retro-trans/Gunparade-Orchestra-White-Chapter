"""Play character journals via the SC2_1AA opener on a disposable test disc."""
import argparse
import hashlib
import re
import shutil
from build import DATA, OUT, SRC, VERSION, WORK, archive, load, payload, readat, unpack, split


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sections',nargs='*',default=['260','165','060','310','510','566','860','810'])
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--refresh',action='store_true',help='reuse a previously generated preview with PCSX2 stopped')
    parser.add_argument('--dialogue',action='store_true',help='also test three ordinary narration boxes')
    args=parser.parse_args()
    target=SRC/f'journal-test-{VERSION}.iso'
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    with OUT.open('rb') as f:
        entries=archive(f)
        def read(i):
            x=entries[i]
            body=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(body).hexdigest()==meta['files'][str(i)]['sha256']
            return body
        intro,script,journal=map(read,[9653,10330,10449])
    calls={s.decode():cmd for cmd,s in re.findall(
        rb'(?m)^\s*(demo2\("gt/gt_endding","(\d+)"[^;]*\);)',script)}
    for section in args.sections:
        assert section in calls and journal.count(b'\n'+section.encode()+b':\r\n')==1
    # Start the requested journal sequence in place of the first narration.
    # Do not change section offsets or the cached disc table.
    a,b=split(intro)[1]
    original=b'demo("001","001", 1);'
    start=intro.index(original,a,b)
    p=intro.index(b'\n',intro.index(b'event_student9',a,start))+1
    q=intro.index(b'\n',intro.index(b'#---',start,b))+1
    assert all(not line.strip() or line.lstrip().startswith(b'#') or line.strip()==original
               for line in intro[p:q].splitlines())
    body=b''.join(calls[s]+b'\r\n' for s in args.sections)
    if args.dialogue:
        for n in (b'561',b'562',b'815'):
            cmd=b'talk_gt("gt_endding", "'+n+b'");'
            assert cmd in script and journal.count(b'\n'+n+b':\r\n')==1
            body+=cmd+b'\r\n'
    event=intro[a:p]+body+intro[q:b]
    if len(event)>b-a:
        # Keep the section header and reclaim only enough divider lines.
        for line in event.splitlines(keepends=True):
            if len(event)<=b-a:break
            if line.startswith(b'#---'):
                event=event.replace(line,b'',1)
    if len(event)>b-a:raise ValueError('Choose fewer sections')
    result=intro[:a]+event.replace(body,body.ljust(len(body)+b-a-len(event)),1)+intro[b:]
    x=entries[9653]
    test=payload(x,result)
    assert len(test)==x.stored and len(result)==len(intro) and unpack(test,x)==result
    print('Temporary journal preview',target,x.name,len(result),'bytes')
    print(body.decode('ascii'))
    if args.refresh:
        assert not target.is_symlink() and target.stat().st_nlink==1
        assert target.stat().st_size==OUT.stat().st_size and not target.samefile(OUT)
        with target.open('rb') as f:
            assert archive(f)[9653]==x
            old=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert b'demo2("gt/gt_endding"' in old and old[:a]==intro[:a] and old[b:]==intro[b:]
        print('Refresh',x.offset,x.stored)
    if args.write:
        with OUT.open('rb') as source,target.open('r+b' if args.refresh else 'xb') as dest:
            if not args.refresh:shutil.copyfileobj(source,dest,4*1024*1024)
            dest.seek(DATA+x.offset)
            dest.write(test)
        with target.open('rb') as f:
            assert unpack(readat(f,DATA+x.offset,x.stored),x)==result
        print('Verified preview',target)


if __name__=='__main__':
    main()
