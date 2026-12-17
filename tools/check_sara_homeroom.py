"""Compare 0.1.63 War Log page captures with their English homeroom rows."""
import json
import zipfile
from build import WORK, TR, load

UI = WORK / 'ui'
BUFFER = 0x1BD3C70  # Specific to the captured Sara route


def capture(number):
    tag = f'v0163_hall{number:02}_*'
    state, = (WORK / 'emulator/states').glob(tag + '.p2s')
    picture = UI / 'runs' / state.stem / 'screen.png'
    with zipfile.ZipFile(state) as z:
        assert picture.read_bytes() == z.read('Screenshot.png'), number
        page = z.read('eeMemory.bin')[BUFFER:BUFFER+256].split(b'\0')[0]
    return dict(path=picture.relative_to(UI).as_posix()), page


def main():
    rows = load(TR / 'homeroom.en.json')
    keys = sorted(k for k in rows if '10157:00031f' <= k <= '10157:0005bd'
                  or '10157:0025d7' <= k <= '10157:002bac'
                  or '10157:002d0f' <= k <= '10157:002d6d')
    # The archived captures predate the clarification about noncombat days.
    rows['10157:002989'] = 'On your days off, sleep all you like'
    pages = []
    for n, label in [(1, 'Main Entrance'), (4, '1F Hall'), (6, 'Classroom'), (7, 'Homeroom')]:
        info, _ = capture(n)
        pages.append(dict(**info, visual_label=label))
    start = 0
    counts = [1,2,2,3,3,2,2,1,3,2,2,3,2,3,2,2,3,3,2,2,3,2,3,2,3,1,3]
    # 31 and 36 are mid-animation frames.
    captures = [n for n in range(9, 38) if n not in (31, 36)]
    for n, count in zip(captures, counts, strict=True):
        info, actual = capture(n)
        ids = keys[start:start+count]
        lines = [rows[k].rstrip('▽').replace('%150A', 'Ishida') for k in ids]
        assert ''.join(lines).encode('cp932') == actual, (n, ids, actual)
        pages.append(dict(**info, ids=ids, lines=lines))
        start += count
    assert start == len(keys)
    result = dict(version='0.1.63', route='Sara Ishida / War Log', resolution=[640,480],
                  dialogue_xywh=[30,311,580,107], pages=pages)
    (UI / 'sara-homeroom-0.1.63.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    print(len(keys), 'rows,', len(counts), 'dialogue pages, 4 visual labels')


if __name__ == '__main__':
    main()
