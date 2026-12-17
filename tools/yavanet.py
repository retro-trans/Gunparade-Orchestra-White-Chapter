"""Yavanet shopping graphics in the two middle pictures of YAVANETALL."""
from math import atan2, hypot
from struct import unpack_from
from ui_font import Atlas, slot, typeset, validate

ID = 11193


def pictures(data):
    assert data[:8] == b'TIM2\x04\x00\x04\x00'
    p = 16
    for i in range(4):
        end = p + unpack_from('<I', data, p)[0]
        assert p < end <= len(data)
        yield p, end, data[:6] + b'\x01\x00' + data[8:16] + data[p:end]
        p = end
    assert p == len(data)


def lettering(a, text, rect, project, scale, face, outline):
    x, y, w, h = rect
    bitmap, width, height = typeset(text, *scale)
    ink = set()
    for v in range(y, y+h):
        for u in range(x, x+w):
            s, t, clear = project(u, v)
            if clear is None:
                continue
            a.pixels[v*a.w+u] = clear
            i, j = int(s+width/2), int(t+height/2)
            if 0 <= i < width and 0 <= j < height and bitmap[j][i] >= .46:
                ink.add((u, v))
    for u, v in ink:
        for dx, dy in outline:
            assert x <= u+dx < x+w and y <= v+dy < y+h
            a.pixels[(v+dy)*a.w+u+dx] = face(None)
    for u, v in ink:
        a.pixels[v*a.w+u] = face(v)
    xs, ys = zip(*ink)
    a.regions.append(dict(text=text, rect=rect,
                          ink=[min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1]))


def badge(x, y):
    # Center of the oval and baseline radius in texture pixels.
    dx, dy = x-79, (y-74)*1.06
    angle = atan2(dx, dy)
    r = hypot(dx, dy)
    clear = 82 if 60 <= r <= 76 and abs(angle) < .71 else None
    return angle*68, r-68, clear


class Shop:
    def __init__(self):
        self.src = slot(ID)
        self.parts = list(pictures(self.src))
        self.images = {i: Atlas(ID, embedded=self.parts[i][2]) for i in (1, 2)}
        ring, logo = self.images.values()
        assert (ring.w, ring.h, logo.w, logo.h) == (160, 152, 160, 40)
        white = ring.nearest((255, 255, 255, 128))
        black = ring.nearest((0, 0, 0, 128))
        lettering(ring, 'WE HAVE IT', [27, 115, 105, 33], badge, (78, 11, .8),
                  lambda y: black if y is None else white,
                  [(x,y) for x in range(-1,2) for y in range(-1,2)])
        lettering(logo, 'YAVANET', [0, 0, 160, 40],
                  lambda x,y: (x-79+(y-18)*.19, y-18, 15), (142, 28, 2),
                  lambda y: 5 if y is None else 13 if y < 18 else 11 if y < 26 else 9,
                  [(x,y) for x in range(-2,3) for y in range(-2,5)])
        self.regions = [dict(r, picture=i) for i,a in self.images.items() for r in a.regions]

    def encode(self):
        out = bytearray(self.src)
        for i, a in self.images.items():
            p, q, _ = self.parts[i]
            out[p:q] = a.encode()[16:]
        return bytes(out)

    def check(self, data):
        assert data[:16] == self.src[:16]
        for i, (p, q, raw) in enumerate(pictures(data)):
            assert (p, q) == self.parts[i][:2]
            if i in self.images:
                validate(self.images[i], raw)
            else:
                assert raw == self.parts[i][2]
