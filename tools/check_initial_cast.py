"""Check fresh War Log choices or the six disposable cast text previews."""
import argparse
import io
import re
import zipfile

from PIL import Image
from build import TR, VERSION, WORK, dump, load
from check_inventory import read


def bounds(im, rect):
    left, top, right, bottom = rect
    pixels = im.load()
    # White glyph faces. Exclude the blue outline, icons and navigation arrows.
    points = [(x, y) for y in range(top, bottom) for x in range(left, right)
              if min(pixels[x, y]) > 215]
    assert points, rect
    x, y = zip(*points)
    box = [min(x), min(y), max(x)+1, max(y)+1]
    assert left < box[0] and top < box[1] and box[2] < right and box[3] < bottom, box
    return box


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--extra', action='store_true')
    mode.add_argument('--later', action='store_true')
    parser.add_argument('--version', default=VERSION)
    args = parser.parse_args()
    assert re.fullmatch(r'0\.\d+\.\d+', args.version)
    prefix = 'v'+args.version.replace('.', '')+('_roster' if args.later else '_picker' if args.extra else '_cast')
    labels = {k: v for folder in (TR, TR/'scripts') for f in folder.glob('*.en.json')
              for k, v in load(f).items() if k.startswith('11247:')}
    keys = sorted(k for k in labels if '11247:000455' <= k <= '11247:000bcd')
    assert len(keys) == 42 and keys[30] == '11247:000a04'
    pairs = [(keys[i],keys[i+1]) for i in range(0,32,2)]
    pairs.extend([(keys[32],None),(keys[33],None)])
    pairs.extend((keys[i],keys[i+1]) for i in range(34,42,2))
    if args.extra:
        from build import slot
        data = slot(11247)
        for nk, _ in pairs[16:18]:
            p = int(nk.split(':')[1],16)
            assert data[p:].split(b'\r',1)[0].rstrip().endswith(b'"";')
    from preview_cast import roster
    indexed = roster(labels)
    assert all(indexed[n]==pair for n,pair in enumerate(pairs))
    indices = range(22,69) if args.later else range(16,22) if args.extra else range(16)
    entries = []
    for n in indices:
        nk, bk = indexed[n]
        name, bio = labels[nk], labels[bk] if bk else ''
        number = n if args.later else n+1
        state = max((WORK/'emulator/states').glob(f'{prefix}{number:02}_*.p2s'))
        screen = WORK/'ui/runs'/state.stem/'screen.png'
        with zipfile.ZipFile(state) as z:
            ram = z.read('eeMemory.bin')
            png = z.read('Screenshot.png')
        assert screen.read_bytes() == png
        sprites = {read(ram, m.start()-36) for m in re.finditer(b'\x90\x65\x3b\x00', ram)
                   if m.start() >= 36 and m.start()%4 == 0}
        assert name.encode('ascii') in sprites and bio.encode('ascii') in sprites, name
        im = Image.open(io.BytesIO(png)).convert('RGB')
        assert im.size == (640, 480)
        name_box = bounds(im, (177, 87, 421, 119))
        lines = bio.split(r'\n') if bio else []
        if not lines:
            pixels = im.load()
            assert not any(min(pixels[x,y])>215 for y in range(331,415) for x in range(43,609))
        assert len(lines) <= 3
        line_boxes = [bounds(im, (43, 331+28*j, 609, 359+28*j))
                      for j in range(len(lines))]
        entries.append(dict(name=name, alias=nk, biography=bk, name_box=name_box,
                            line_boxes=line_boxes, screen=screen.relative_to(WORK/'ui').as_posix()))
    assert len({e['name'] for e in entries}) == len(indices)
    if args.write:
        output = 'cast-preview.json' if args.extra else 'initial-cast.json'
        if args.later:output='later-cast-preview.json'
        dump(WORK/'ui'/output, dict(version=args.version, size=[640,480], preview=args.extra or args.later,
             bounds='white glyphs, left/top inclusive, right/bottom exclusive', entries=entries))
    print(len(entries), 'cast names and', sum(len(e['line_boxes']) for e in entries),
          'biography lines checked')


if __name__ == '__main__':
    main()
