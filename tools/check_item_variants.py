"""Find possible item spelling variants without changing game keys or assuming identity."""
from collections import defaultdict
from unicodedata import normalize
from build import SRC, WORK, VERSION, TR, load, disc_export
import json

def shape(text):
    return ''.join(normalize('NFKC',text).split()).casefold().translate(str.maketrans('il','11'))

def main():
    items=load(WORK/'glossary/items.json')['items']
    by_shape=defaultdict(list)
    for item in items:
        by_shape[shape(item['jp'])].append(item)
    applied=load(WORK/'ui'/f'build-{VERSION}.json')['widths']
    labels={}
    for folder in (TR,TR/'scripts'):
        for path in folder.glob('*.en.json'):
            labels.update(disc_export(path))
    hits=[]
    for row in load(SRC/'rows.json'):
        key=row['id']
        if key not in applied:
            continue
        for item in by_shape.get(shape(row['jp']),()):
            if row['jp']==item['jp']:
                continue
            hits.append(dict(row=key,item=item['item'],label=labels[key],inventory=item['en']))
    print(len(hits),'possible aliases')
    for hit in hits[:15]:
        print(hit)
    report=dict(version=VERSION,scope='Applied source rows compared with working English exports',candidates=hits)
    (WORK/'ui'/f'item-variants-{VERSION}.json').write_bytes((json.dumps(report,indent=1)+'\n').encode())

if __name__=='__main__':
    main()
