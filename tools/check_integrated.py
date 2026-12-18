"""Read the installed aliases and substitution tokens directly from the ISO."""
from collections import Counter, defaultdict
import hashlib
import re
import struct
from addresses import EE_FILE_BIAS

import cast_aliases
import display_names
from build import (OUT, VERSION, WORK, TR, SRC, DATA, EXE, MAIN, load, disc_export,
                   readat, archive, unpack, slot)
from script_pass import check_substitutions


def main():
    meta = load(WORK/'ui'/f'build-{VERSION}.json')
    rows = {r['id']:r for r in load(SRC/'rows.json')}
    text = {}
    for root in (TR, TR/'scripts'):
        for path in sorted(root.glob('*.en.json')):
            values = disc_export(path)
            assert not text.keys() & values.keys()
            text.update(values)
    assert text.keys() == meta['widths'].keys() | set(meta['deferred'])
    check_substitutions(rows, text)
    expected = defaultdict(Counter)
    pattern = re.compile(rb'%[0-9]{3}[A-Za-z]|<[a-z][a-z_0-9]*>')
    for key, value in text.items():
        prefix = key.split(':')[0]
        if prefix.isdigit():
            tokens = pattern.findall(value.encode('cp932'))
            if tokens:
                expected[int(prefix)].update(tokens)
    with OUT.open('rb') as disc:
        entries = archive(disc)
        def member(i):
            x = entries[i]
            data = unpack(readat(disc, DATA+x.offset, x.stored), x)
            assert hashlib.sha256(data).hexdigest() == meta['files'][str(i)]['sha256']
            return data
        ee = readat(disc, EXE, MAIN['SCPS_151.04'][1])
        overlay = readat(disc, *MAIN['OVL_FREE.BIN'])
        items, names = display_names.labels(rows, text, meta['metrics'])
        names = display_names.title_names(rows, text, names)
        extra = cast_aliases.aliases(rows, text, names, meta['deferred'])
        primary, more = cast_aliases.primary(names, extra)
        cast_aliases.verify(ee, more)
        # The verified continuation branch replaces one word of the base lookup.
        base = bytearray(ee)
        if tuple(map(int,VERSION.split('.'))) >= (0,8,1):
            p=0x37ae68-EE_FILE_BIAS
            assert base[p:p+8]==display_names.jump(0x39b8e4,False)+bytes(4)
            base[p:p+8]=bytes.fromhex('3700093c70b02935')
        if tuple(map(int,VERSION.split('.'))) >= (0,1,57):
            import item_insert
            item_insert.apply(base,reverse=True)
        struct.pack_into('<I', base, cast_aliases.MISS-EE_FILE_BIAS,
                         0x11400000 | cast_aliases.branch(cast_aliases.MISS,cast_aliases.RET))
        display_names.verify(base, overlay, member(10199), items, primary, title=True)
        report = display_names.check_title_keys(slot(11247), member(11247),
            (SRC/'SCPS_151.04').read_bytes(), ee, rows, text, primary | more, meta['deferred'])
        print(len(report), 'lookup keys verified against installed aliases')
        missing = {}
        for i, tokens in expected.items():
            absent = tokens - Counter(pattern.findall(member(i)))
            if absent:
                missing[i] = absent
        assert not missing, missing
        print(sum(sum(c.values()) for c in expected.values()), 'tokens present in',
              len(expected), 'archive members')


if __name__ == '__main__':
    main()
