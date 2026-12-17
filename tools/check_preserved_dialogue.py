"""Audit the non-prose rows the extractor grouped with dialogue."""
import argparse
from collections import Counter, defaultdict
from build import DATA, OUT, SRC, VERSION, WORK, archive, dump, load, readat, slot, unpack


def classify(key, text, source, offset):
    if key in ('11020:001a36','11020:001e03'):
        return 'copyright'
    if key in ('10127:00003e','10127:00008e'):
        assert text=='0,共通'
        return 'channel'
    if key[:5] in ('10636','10787'):
        assert offset<source.index(b'\r\n001:') and text.startswith(('○','＊','（'))
        return 'production_note'
    if text.startswith(':'):
        return 'branch_label'
    if text.startswith('!'):
        assert key.startswith('11117:')
        return 'character_key'
    if text in ('【[主人公]】','【[交際相手]】'):
        return 'speaker_placeholder'
    command = text.split()[0]
    assert command in ('blackfade','bustup','destiny','goto','npc','face','voice','stop','wait'),key
    return 'command'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    keep = set(load(SRC/'reviewed-unchanged-ids.json'))
    rows = defaultdict(list)
    for row in load(SRC/'rows.json'):
        if row['kind']=='dialogue' and row['id'] in keep:
            rows[int(row['id'][:5])].append(row)
    groups = defaultdict(list)
    with OUT.open('rb') as disc:
        files = archive(disc)
        for i, subset in rows.items():
            entry = files[i]
            before = slot(i)
            after = unpack(readat(disc,DATA+entry.offset,entry.stored),entry)
            expected = Counter()
            for row in subset:
                key, text, p = row['id'], row['jp'], row['offset']
                value = text.encode('cp932')
                assert before[p:p+len(value)]==value,key
                groups[classify(key,text,before,p)].append(key)
                line = before[before.rfind(b'\n',0,p)+1:].split(b'\n',1)[0]
                expected[line]+=1
            old,new = Counter(before.split(b'\n')),Counter(after.split(b'\n'))
            for line,count in expected.items():
                assert old[line]==new[line]>=count,(i,old[line],new[line],count)
            assert ([s for s in before.split(b'\n') if s in expected] ==
                    [s for s in after.split(b'\n') if s in expected]),i
    counts = {k:len(v) for k,v in groups.items()}
    assert sum(counts.values())==460
    if args.write:
        dump(WORK.parent/'docs/preserved-dialogue.json',
             dict(version=VERSION, members=len(rows), counts=counts, ids=groups))
    print(len(rows),'members',counts)


if __name__=='__main__':
    main()
