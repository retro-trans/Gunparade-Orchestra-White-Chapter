"""Compare two equal-layout discs with an explicit list of changed archive members."""
import argparse
from pathlib import Path
from build import OUT, DATA, archive

def compare(old,new,ids):
    size=old.stat().st_size
    if size!=new.stat().st_size:
        raise ValueError('Disc sizes differ')
    with old.open('rb') as a,new.open('rb') as b:
        table=archive(a)
        a.seek(0)
        def compare_to(end):
            if not a.tell()<=end<=size:
                raise ValueError('Overlapping or out-of-range member')
            while a.tell()<end:
                pos=a.tell()
                n=min(end-pos,8<<20)
                left,right=a.read(n),b.read(n)
                if len(left)!=n or len(right)!=n:
                    raise EOFError(pos)
                if left!=right:
                    diff=next(k for k in range(n) if left[k]!=right[k])
                    raise ValueError(f'Unexpected change at disc offset {pos+diff:#x}')
        if len(set(ids))!=len(ids) or min(ids)<0:
            raise ValueError('Expected unique nonnegative member IDs')
        for i in sorted(ids,key=lambda i:table[i].offset):
            entry=table[i]
            compare_to(DATA+entry.offset)
            if a.read(entry.stored)==b.read(entry.stored):
                raise ValueError(f'Expected a change in {i}')
        compare_to(size)
    print(f'{size} bytes compared. Changes confined to {sorted(ids)}')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old',type=Path)
    parser.add_argument('members',type=int,nargs='+')
    parser.add_argument('--new',type=Path,default=OUT)
    args=parser.parse_args()
    compare(args.old,args.new,args.members)
