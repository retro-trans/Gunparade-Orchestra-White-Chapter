"""Index actual 0.1.65 introduction and SELECT captures, excluding preview states."""
import struct
import zipfile
import guide_names as gn
from build import SRC, WORK, TR, load, dump

UI = WORK / 'ui'
STATES = WORK / 'emulator/states'


def main():
    old = b'What comes before -o?'
    new = load(TR/'introductions.en.json')['10880:00266f'].encode()
    source, = STATES.glob('v0164_noon2_*.p2s')
    with zipfile.ZipFile(source) as z:
        data = z.read('eeMemory.bin')
        assert old not in data and new not in data
    overlay = (SRC/'OVL_FREE.BIN').read_bytes()
    labels = load(TR/'locations.en.json')
    keys = ['free:%06x' % (struct.unpack_from('<I', overlay, gn.MAP+36*j+32)[0]-gn.BASE)
            for j in range(27)]
    observed = ('Gate|Bike Racks|Entrance|Board|Meeting Room|1F Hall|Infirmary|Classroom|'
                'Comms Room|School Roof|Walkway|Behind School|School Store|Cafeteria|'
                'Athletic Field|Hangar Front|Hangar Entrance|Hangar|Simulator Room|Gym|'
                'Behind Gym|Back Gate|School Route|Downtown|Fast Food|Hotateya|Home').split('|')
    assert observed == [labels[k] for k in keys]
    pages = {}
    for tag in ('uedastart','uedaname','uedapick','uedaother','uedatiger','uedanext',
                'uedaimpression','uedastats','uedafree','manualmap','maphome'):
        s, = STATES.glob(f'v0165_{tag}_*.p2s')
        p = UI / 'runs' / s.stem / 'screen.png'
        with zipfile.ZipFile(s) as z:
            assert p.read_bytes() == z.read('Screenshot.png')
            if tag in ('uedapick','uedaother'):
                data = z.read('eeMemory.bin')
                assert old not in data and new+b'\0' in data
        pages[tag] = dict(path=p.relative_to(UI).as_posix())
        if tag in ('manualmap','maphome'):
            offset = 0 if tag == 'manualmap' else 13
            pages[tag].update(labels=observed[offset:offset+14], ids=keys[offset:offset+14])
    dump(UI/'ueda-map-0.1.65.json', dict(version='0.1.65', pages=pages,
         menu_xywh=[56,88,268,76], map_list_xywh=[20,65,219,346]))
    print(len(pages), 'captures, both cursor positions, 27 destination labels')


if __name__ == '__main__':
    main()
