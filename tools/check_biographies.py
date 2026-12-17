"""Check D-04.TXT display lines and commands against the installed ISO."""
from build import OUT, DATA, TR, archive, readat, unpack, load
from script_pass import slot


def check(path=OUT):
    expected = {}
    for name in ('bios', 'intro', 'scripts/guest-bios'):
        for key, text in load(TR / (name + '.en.json')).items():
            if key.startswith('11022:'):
                assert key not in expected, key
                expected[key] = b'\t' + text.encode('ascii')
    assert len(expected) == 644
    with path.open('rb') as disc:
        entry = archive(disc)[11022]
        assert entry.name == 'D-04.TXT'
        actual = unpack(readat(disc, DATA + entry.offset, entry.stored), entry)
    offset = 0
    original = slot(11022).split(b'\r\n')
    for src, dst in zip(original, actual.split(b'\r\n'), strict=True):
        key = f'11022:{offset + 1:06x}'
        offset += len(src) + 2
        if src.startswith(b'\t') and src.decode('cp932').strip():
            assert dst == expected.pop(key), key
        else:
            assert src == dst, key
    assert not expected, expected.keys()
    print('Verified 644 English lines and all D-04 commands and blank lines')


if __name__ == '__main__':
    check()
