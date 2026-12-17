"""Compare installed item descriptions and labels, then exercise item substitutions."""
import argparse
import re

import display_names as dn
import validate_scripts as routes
from compiled import sections, parse
from check_compiled_display import bounds
from build import DATA, EXE, OUT, TR, VERSION, WORK, archive, load, readat, slot, unpack


def messages(data):
    source = slot(10199)
    expected = load(TR/'inventory.en.json')
    assert len(expected) == 801
    records = list(re.finditer(rb'(?m)^\s*i(\d+)\s+([^\r\n;]+);', source))
    installed = dn.table(data, b'i')
    for i, (record, fields) in enumerate(zip(records, installed, strict=True)):
        assert int(record[1]) == i
        original = list(re.finditer(rb'"([^"]*)"', record[2]))
        assert len(original) == len(fields) == 9
        assert fields[0] == original[0][1], i
        for n in (1, 2):
            field = original[n]
            key = f'10199:{record.start(2)+field.start(1):06x}'
            value = expected.pop(key).encode('cp932') if field[1] else b''
            assert fields[n] == value, (i, n, key)
    assert not expected
    print('Verified 489 original keys and 801 English inventory messages')


def shared_keys(bank,data,glossary):
    # Flag variables that receive a literal inventory key and are also used
    # directly by set_txtchg. This does not cover indirect or computed values.
    keys={x['jp'].encode('cp932') for x in glossary}
    expected={
        10178:[(13,351,b'%114B',b'item_name'),(13,665,b'%114B',b'item_name')],
        10180:[(36,365,b'%391B',b'str'),(150,593,b'%127A',b'socks'),
               (150,1085,b'%127A',b'socks')]}
    found=[]
    for j,a,b in sections(data,bank):
        ts=parse(data[a:b])
        names={ts[n-1].value for n,t in enumerate(ts)
               if n>=2 and t.value in keys and ts[n-2].opcode==155}
        for n,t in enumerate(ts[:-5]):
            if t.value==b'set_txtchg' and ts[n+5].value in names:
                found.append((j,n,ts[n+2].value,ts[n+5].value))
    assert found==expected[bank], (bank,found)
    print(bank, len(found), 'known shared item substitutions')


def crafting(bank, glossary, metrics):
    # Resolve both variables for every outcome, using block boundaries rather
    # than the encoder's source positions. The inventory must get the JP key.
    cases = {144: ('10126', b'%922A', [34,33,35]),
             145: ('10127', b'%923A', [31,300,30]),
             147: ('10129', b'%926A', [77,301,78])}
    campus = load(TR/'campus.en.json')
    for j,a,b in sections(bank,10180):
        if j not in cases:continue
        member,marker,ids = cases.pop(j)
        line, = [s for k,s in campus.items() if k.startswith(member+':') and marker.decode() in s]
        ts = parse(bank[a:b])
        end = bounds(ts)
        give, = [i for i,t in enumerate(ts) if t.value==b'get_item' and ts[i+3].value==b'item_name']
        show, = [i for i,t in enumerate(ts) if t.value==b'set_txtchg' and ts[i+2].value==marker]
        assert end[give]==show and ts[show+5].value==b'craft_en'
        assert ts[end[show]].value==b'talk' and ts[end[show]+2].value==b'001_002'
        outcomes = []
        for p,t in enumerate(ts[:give]):
            if t.opcode!=8 or t.argument!=5:continue
            values = {}
            q = p+1
            while q<end[p]:
                if ts[q+1].opcode==155 and ts[q+1].flags==4:
                    values[ts[q+2].value] = ts[q+3].value
                q=end[q]
            if b'item_name' in values:
                outcomes.append((values[b'item_name'],values[b'craft_en']))
        for item,(key,label) in zip(ids,outcomes,strict=True):
            assert key==glossary[item]['jp'].encode('cp932')
            assert label==glossary[item]['en'].encode('ascii')
            text=line.replace(marker.decode(),label.decode())
            assert len(text)<=46 and routes.measured(text,*metrics)[1]<=526
    assert not cases
    print('Verified nine crafting outcomes and English result substitutions')


def crosscheck_labels(glossary, applied):
    """Compare exact source matches only where the build applies English."""
    from build import SRC, disc_export
    names = {r['jp']: r['en'] for r in glossary}
    assert len(names) == len(glossary)
    english = {}
    for folder in (TR, TR/'scripts'):
        for path in folder.glob('*.en.json'):
            english.update(disc_export(path))
    # Short menu labels, sentence case and a weekday sharing the water glyph.
    variants = {
        'free:0bda18': 'Gym Kit', '10180:02faee': 'socks',
        '10180:081d97': 'Special lunch', '10180:081df4': 'Deluxe lunch',
        '10180:081d3e': 'Boxed lunch', '10180:081c5b': 'Simple lunch',
        '10179:00cb1e': "Detective's notebook",
        '01592:0002f4': '90 Field Gun Tank', '01592:00032c': '99 Amphibian',
        '01592:0008bf': '90 Tapered Gun Tank', '01592:0008de': '99 Amph. Mortar',
        '01592:0008fd': '99 Amph. Armor', '01592:000931': '80 Supply 6W',
        '01594:0000df': '54 Auto Gun Mod', '01596:0002a3': 'Type 92 Auto Gun',
        '01594:000140': 'Type 99 GL', '01596:0002ba': 'Type 99 Lance',
    }
    rows = load(SRC/'rows.json')
    checked = set()
    for i, row in enumerate(rows):
        key, jp = row['id'], row['jp']
        if key not in applied or jp not in names:
            continue
        expected = names[jp]
        if expected == 'Water' and english[key] == 'Wed':
            assert [english.get(r['id']) for r in rows[i-2:i+3]] == [
                'Mon', 'Tue', 'Wed', 'Thu', 'Fri'], key
        else:
            assert english[key] in (expected, variants.get(key)), (key, expected, english[key])
        checked.add(key)
    assert {r['id'] for r in glossary} <= checked
    print(f'Checked {len(checked)} translated rows against the item glossary')


def battle_labels(glossary, member):
    """Match each original strdata line to its installed counterpart by row."""
    linked = [r for r in glossary if 'battleRows' in r]
    assert len(linked) == 12
    pattern = rb'(?m)^[ \t]*strdata[ \t]+([^\r\n]*)'
    for index, i in enumerate((1592, 1611)):
        before = list(re.finditer(pattern, slot(i)))
        after = re.findall(pattern, member(i))
        records = {f'{i:05}:{m.start(1):06x}': (m[1], text)
                   for m, text in zip(before, after, strict=True)}
        for r in linked:
            key = r['battleRows'][index]
            source, actual = records[key]
            assert source.decode('cp932').startswith(r['jp'][:5]), key
            expected = r.get('battleLabels', [r['en']]*2)[index]
            assert actual == expected.encode('ascii'), (key, actual, expected)
    print('Verified 24 model labels in both battle menus')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu', action='store_true')
    args = parser.parse_args()
    manifest = load(WORK/'ui'/f'build-{VERSION}.json')
    metrics = manifest['metrics']
    labels = dn.load_ids()
    glossary = load(WORK/'glossary/items.json')['items']
    items = [labels[r['id']] for r in glossary]
    assert items == [r['en'] for r in glossary]
    assert len(set(items)) == len(items) == 489
    crosscheck_labels(glossary, manifest['widths'])
    with OUT.open('rb') as disc:
        entries = archive(disc)
        def member(i):
            x = entries[i]
            return unpack(readat(disc, DATA+x.offset, x.stored), x)
        messages(member(10199))
        battle_labels(glossary, member)
        block = readat(disc, EXE+dn.CODE-dn.EE_FILE_BIAS, dn.LIMIT-dn.CODE)
        packed, pairs = dn.pack(items)
        start = dn.LABELS-dn.CODE
        assert block[start:] == b''.join(packed).ljust(len(block)-start, b'\0')
        assert block[dn.TITLE_PAIRS-dn.CODE:][:256] == pairs
        if args.cpu:
            from check_display import exercise
            exercise(block, items, {}, items_only=True)
        for i in (10178, 10180):
            old, data = slot(i), member(i)
            if tuple(map(int,VERSION.split('.'))) >= (0,1,56):
                shared_keys(i, data, glossary)
            for check in (routes.gift_routes, routes.school_routes, routes.challenge_routes,
                          routes.request_routes):
                check(i, old, data, metrics)
            if i == 10180:
                routes.rumor_routes(old, data, metrics)
                if tuple(map(int,VERSION.split('.'))) >= (0,1,56):
                    crafting(data, glossary, metrics)


if __name__ == '__main__':
    main()
