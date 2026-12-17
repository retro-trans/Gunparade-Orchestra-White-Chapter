"""Check the installed credits against the export and group outstanding readings."""
from build import OUT, DATA, TR, WORK, VERSION, archive, readat, unpack, load, slot


def main():
    info = load(WORK.parent / 'docs/credit-readings.json')
    rows = sorted((r for r in load(WORK / 'source/rows.json')
                   if r['id'].startswith('11020:')), key=lambda r: r['offset'])
    translated = load(TR / 'scripts/staff-roll.en.json')
    evidence = info['studio_evidence']['185']
    assert rows[185]['id']=='11020:001094'
    assert translated[rows[185]['id']]==evidence['reading']=='Katsu Nakajima'
    assert translated[rows[188]['id']]=='Shigeru Fujibayashi'
    pending = info['pending']
    drafts = info['unverified_drafts']
    assert sorted(map(int, drafts)) == pending
    assert len(rows) == 321
    # The same artist appears in two sections with different trailing spaces.
    assert rows[97]['jp'].strip() == rows[103]['jp'].strip()
    assert translated.get(rows[97]['id']) == translated.get(rows[103]['id'])
    with OUT.open('rb') as disc:
        entry = archive(disc)[11020]
        installed = unpack(readat(disc, DATA + entry.offset, entry.stored), entry)
    source = slot(11020)
    expected = bytearray()
    cursor = 0
    groups = {}
    for i, row in enumerate(rows):
        key, offset = row['id'], row['offset']
        original = row['jp'].encode('cp932')
        assert cursor <= offset and source.startswith(original, offset), key
        expected.extend(source[cursor:offset])
        if i in pending:
            name = ''.join(row['jp'].split())
            groups.setdefault(name, []).append(i)
            expected.extend(original)
        elif i in (286, 320):
            assert b'COPYRIGHT' in original or b'2006 Sony' in original
            expected.extend(original)
        else:
            expected.extend(translated.pop(key).encode('cp932'))
        cursor = offset + len(original)
    expected.extend(source[cursor:])
    assert expected.splitlines().count(b'Alphonte Music ,Inc.')==1
    expected=expected.replace(b'\r\nAlphonte Music ,Inc.\r\n',b'\r\nAlphonte Music, Inc.\r\n')
    assert installed.splitlines().count(b'Alphonte Music, Inc.')==1
    assert b'"' not in installed
    assert not translated
    assert installed == expected, 'Staff roll differs from the expected text or formatting'
    for indices in groups.values():
        assert len({drafts[str(i)] for i in indices}) == 1, indices
    print(VERSION, len(rows), 'entries,', len(pending), 'pending,', len(groups),
          'distinct pending names, repeated indices', [g for g in groups.values() if len(g)>1])


if __name__ == '__main__':
    main()
