"""Compare 0.1.65 and 0.1.66 while both local test images are present."""
import re
from collections import Counter
from build import WORK, TR, DATA, archive, readat, unpack, load, dump, split, rebuild
from compiled import sections, parse


def main():
    ui = WORK / 'ui'
    old, new = [load(ui/f'build-0.1.{n}.json')['files'] for n in (65,66)]
    assert old.keys() == new.keys()
    changed = sorted(int(k) for k in old if old[k]['sha256'] != new[k]['sha256'])
    exports = {k:v for path in TR.rglob('*choices.en.json') for k,v in load(path).items()}
    report = {}
    def member(f, e):
        return unpack(readat(f, DATA+e.offset, e.stored), e)
    root = WORK/'output'
    with (root/'GPO-White-v0.1.65.iso').open('rb') as a, (root/'GPO-White-v0.1.66.iso').open('rb') as b:
        left, right = archive(a), archive(b)
        for i in changed:
            x,y = left[i],right[i]
            assert (x.name,x.offset,x.stored)==(y.name,y.offset,y.stored)
            src,dst = member(a,x),member(b,y)
            expected = Counter(s for k,s in exports.items() if int(k[:5])==i)
            edits = []
            if i==10178:
                before = b"Move. You're in my way."
                assert src.count(before)==1
                edits.append((src.index(before),before,exports['10178:039c39'].encode()))
                for (j,p,q),(k,r,s) in zip(sections(src,i),sections(dst,i),strict=True):
                    assert j==k
                    if src[p:q]==dst[r:s]:
                        continue
                    assert j==121
                    for u,v in zip(parse(src[p:q]),parse(dst[r:s]),strict=True):
                        assert (u.opcode,u.flags,u.argument,u.source)==(v.opcode,v.flags,v.argument,v.source)
                        assert v.value==(edits[0][2] if u.value==before else u.value)
                assert before not in dst
            else:
                nested = bool(split(src))
                def strings(data):
                    for start,end in split(data) or [(0,len(data))]:
                        for m in re.finditer(rb'"([^"\r\n]*)"',data[start:end]):
                            yield start+m.start(1),m[1]
                for (pos,first),(_,second) in zip(strings(src),strings(dst),strict=True):
                    if first!=second:
                        edits.append((pos,first,second))
                assert rebuild(src,edits,nested)==dst, i
            assert edits
            for _,before,after in edits:
                label = after.decode('ascii')
                assert expected[label]>0 and len(label)<=20, (i,label)
                expected[label]-=1
            report[i]=[dict(before=s.decode(),after=t.decode()) for _,s,t in edits]
    total = sum(map(len,report.values()))
    assert total==114,total
    dump(ui/'choice-revision-0.1.66.json',dict(total=total,members=report))
    print(total,'answers verified in',len(report),'members')


if __name__=='__main__':
    main()
