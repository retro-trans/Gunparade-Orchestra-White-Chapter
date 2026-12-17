"""Paint only the title of the classroom wall timetable."""
from cafeteria_signs import address
from gpo import WORK, TR, load
from font import slot
from struct import unpack_from

GLYPHS = dict(T='72222', I='72227', M='57755', E='74647', A='25755',
              B='65656', L='44447')


def pixels():
    spec = load(WORK/'ui/class-timetable.json')
    title = load(TR/'graphics/class-timetable.en.json')['heading']
    x, y, w, h = spec['xywh']
    assert 4*len(title)-1 == w
    for col in range(w):
        top = y + round((col//4*4+1)*spec['rise_per_column'])
        for dy in range(6):
            assert top+dy < y+h
            bits = int(GLYPHS[title[col//4]][dy]) if dy < 5 else 0
            yield x+col, top+dy, bool(bits & (4 >> (col%4)))


def members():
    result = {}
    for member in load(WORK/'ui/class-timetable.json')['members']:
        raw = slot(member)
        assert unpack_from('<8sHH',raw)==(b'GPO-BUFF',1536,448)
        out = bytearray(raw)
        def color(k):
            start = base+4*((k&231)|((k&8)<<1)|((k&16)>>1))
            return raw[start:start+4]
        for x,y,ink in pixels():
            pos,base = address(x,y,1536)
            paper = color(raw[address(520,283,1536)[0]])
            rgb = (99,92,91) if ink else paper[:3]
            alpha = color(raw[pos])[3]
            out[pos] = min((k for k in range(256) if color(k)[3]==alpha),
                           key=lambda k: sum((a-b)**2 for a,b in zip(color(k),rgb)))
        result[member] = bytes(out)
    return result
