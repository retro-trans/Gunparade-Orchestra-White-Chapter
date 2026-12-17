"""Find embedded TIM2 v4 textures independently of the pack build list."""
import argparse
import hashlib
import re
import struct
from collections import defaultdict
from functools import lru_cache

from build import DATA, OUT, SRC, VERSION, WORK, archive, dump, load, readat, slot, unpack


def textures(data):
    for match in re.finditer(b'TIM2\x04', data):
        start = match.start()
        alignment, count = struct.unpack_from('<BH', data, start + 5)
        assert alignment in (0, 1) and count
        end = start + (128 if alignment else 16)
        for _ in range(count):
            length = struct.unpack_from('<I', data, end)[0]
            assert length >= 48 and end + length <= len(data)
            end += length
        yield start, end


def audit():
    catalog = load(SRC / 'catalog.json')
    sources = defaultdict(list)
    for entry in catalog:
        if entry['name'].endswith('.TM2'):
            sources[entry['sha256']].append(entry['id'])
    groups = {}
    with OUT.open('rb') as disc:
        files = archive(disc)
        assert len(files) == len(catalog)

        @lru_cache(maxsize=256)
        def installed(i):
            x = files[i]
            return unpack(readat(disc, DATA+x.offset, x.stored), x)

        for entry in catalog:
            i = entry['id']
            if entry['name'].endswith('.TM2'):
                continue
            original = slot(i)
            ranges = list(textures(original))
            if not ranges:
                continue
            assert hashlib.sha256(original).hexdigest() == entry['sha256']
            current = installed(i)
            assert list(textures(current)) == ranges
            group = groups[str(i)] = dict(file=entry['name'], total=len(ranges),
                                          matched=0, changed=[], embedded_only=[])
            for j, (p, q) in enumerate(ranges):
                digest = hashlib.sha256(original[p:q]).hexdigest()
                if current[p:q] != original[p:q]:
                    group['changed'].append(j)
                if digest not in sources:
                    group['embedded_only'].append(j)
                    continue
                for source in sources[digest]:
                    assert current[p:q] == installed(source), (i, j, source)
                group['matched'] += 1
    assert sum(g['total'] for g in groups.values()) == 382
    assert sum(g['matched'] for g in groups.values()) == 367
    return dict(version=VERSION, members_scanned=len(catalog)-sum(map(len,sources.values())),
                packs=groups)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    report = audit()
    if args.write:
        dump(WORK/'ui/embedded-textures.json', report)
    for i, g in report['packs'].items():
        print(i, g['total'], 'textures,', g['matched'], 'standalone matches,',
              len(g['changed']), 'changed')
