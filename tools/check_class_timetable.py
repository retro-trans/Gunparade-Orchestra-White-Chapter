"""Verify wall headings directly against the installed ISO and original pixels."""
from build import OUT, DATA, archive, unpack, readat, slot, original
from class_timetable import members, pixels, address
from read_background import decode


def main():
    edits = members()
    assert set(edits) == {497, 501, 506, 510}
    with original().open('rb') as src, OUT.open('rb') as disc:
        before, after = archive(src), archive(disc)
        for i, expected in edits.items():
            entry = after[i]
            assert entry == before[i]
            installed = unpack(readat(disc, DATA+entry.offset, entry.stored), entry)
            assert installed == expected
            old = slot(i)
            changes = {p for p, (a,b) in enumerate(zip(old,installed,strict=True)) if a!=b}
            count = len(changes)
            im = decode(installed)
            for x,y,ink in pixels():
                assert 520 <= x < 555 and 282 <= y < 292
                p,base = address(x,y,1536)
                def alpha(k):
                    return old[base+4*((k&231)|((k&8)<<1)|((k&16)>>1))+3]
                assert alpha(old[p]) == alpha(installed[p])
                assert (im.getpixel((x,y))[1] < 170) == ink
                changes.discard(p)
            assert not changes and count>60
            print(i, count, 'heading pixels changed')


if __name__ == '__main__':
    main()
