"""Check installed title graphics and locate packed pixels in cold-boot captures."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile
from build import OUT, WORK, VERSION, DATA, archive, readat, unpack, dump
from ui_font import Atlas, assets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('states', nargs='+', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    expected = assets(preview=True)
    screens = {}
    for path in args.states:
        assert path.name.startswith('v'+VERSION.replace('.','')+'_')
        with ZipFile(path) as state:
            screens[path.stem] = state.read('eeMemory.bin')
    report = {}
    with OUT.open('rb') as f:
        entries = archive(f)
        for i in (11237,11254,11255,11256,11257):
            e = entries[i]
            data = unpack(readat(f, DATA+e.offset, e.stored), e)
            assert data == expected[i].encode()
            a = Atlas(i, embedded=data)
            size = a.w*a.h//(2 if a.half else 1)
            pixels = data[a.start:a.start+size]
            assert len(pixels) == size and a.start+size <= a.end
            matches = {name:hex(pos) for name,ram in screens.items()
                       if (pos:=ram.find(pixels)) >= 0}
            labels = [r for r in expected[i].regions if r['text']]
            for region in labels:
                x,y,w,h = region['rect']
                u,v,s,t = region['ink']
                assert 0 <= x <= u < u+s <= x+w <= a.w
                assert 0 <= y <= v < v+t <= y+h <= a.h
            report[i] = dict(asset=e.name, bytes=size, labels=labels,
                             digest=hashlib.sha256(pixels).hexdigest(), matches=matches)
            print(i,size,len(labels),len(matches))
    assert all(report[i]['matches'] for i in (11237,11254,11255))
    if args.write:
        dump(WORK/'ui'/f'title-pixels-{VERSION}.json',dict(version=VERSION,assets=report))


if __name__ == '__main__':
    main()
