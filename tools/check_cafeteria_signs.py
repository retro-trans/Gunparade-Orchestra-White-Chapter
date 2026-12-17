"""Audit installed sign bounds, palette data, opacity and block allocations."""
from collections import Counter
import struct
from build import OUT, DATA, WORK, VERSION, original, archive, readat, unpack, load, dump
from cafeteria_signs import members


def spans(raw, count):
    pos = 0
    for _ in range(count):
        stored, decoded = struct.unpack_from('<iI',raw,pos)
        assert 0 < abs(stored) <= len(raw)-pos
        yield abs(stored), decoded
        pos += abs(stored)
    assert pos == len(raw)


def check_pixels(before, after, layout):
    assert before[:64] == after[:64] and len(before)==len(after)
    w,h = layout['size']
    assert struct.unpack_from('<HH',after,8)==(w,h)
    counts = Counter()
    for off,(old,new) in enumerate(zip(before,after)):
        if old == new:
            continue
        tile, pixel = divmod(off-64,5120)
        assert pixel < 4096, 'palette modified'
        x = tile%(w//64)*64 + pixel%64
        y = tile//(w//64)*64 + pixel//64
        name, = [key for key in layout['glyphs']
                 for left,top,width,height in [layout[key]]
                 if left<=x<left+width and top<=y<top+height]
        counts[name] += 1
        def opacity(index):
            entry = (index & 0xe7) + ((index & 8)<<1) + ((index & 16)>>1)
            return before[64+tile*5120+4096+4*entry+3]
        assert opacity(old)==opacity(new)
    assert set(counts)==set(layout['glyphs'])
    return dict(counts)


def main():
    meta = load(WORK/'ui/cafeteria-signs.json')
    expected = members()
    report = {}
    with original().open('rb') as src, OUT.open('rb') as disc:
        entries, installed = archive(src),archive(disc)
        for i in [*expected,*meta['depth_members']]:
            e = entries[i]
            assert installed[i]==e
            a,b = [readat(f,DATA+e.offset,e.stored) for f in (src,disc)]
            if i in meta['depth_members']:
                assert a==b
                continue
            assert list(spans(a,e.blocks))==list(spans(b,e.blocks))
            before,after = unpack(a,e),unpack(b,e)
            assert after==expected[i]
            view = 'wide' if i in meta['wide']['members'] else 'close'
            report[i] = check_pixels(before,after,meta[view])
    print(VERSION, sum(map(len,report.values())), 'signs checked', report)
    dump(WORK/'ui'/f'cafeteria-check-{VERSION}.json',dict(pixels_changed=report,
         unchanged_depth=meta['depth_members']))


if __name__=='__main__':
    main()
