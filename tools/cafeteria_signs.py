"""Compile cafeteria labels into existing indexed GPO-BUFF character regions."""
import struct
from gpo import TR, WORK, load
from font import slot
from ui_font import typeset


# Three-bit rows for the five-pixel capitals in the distant view.
FONT = dict(P='65644', I='72227', Z='71247', G='74757', A='25755', B='65656', D='65556', E='74647', L='44447', N='57775',
            O='75557', R='65655', S='74717', T='72222', U='55557', W='55775')


def tiny(text):
    return [[int(FONT[c][y]) >> bit & 1 for c in text for bit in (2,1,0,3)][:-1]
            for y in range(5)]


def address(x, y, width):
    tile = 64 + (y//64*(width//64) + x//64)*5120
    return tile+(y%64)*64+x%64, tile+4096


def compile_member(member):
    meta = load(WORK/'ui/cafeteria-signs.json')
    labels = load(TR/'graphics/cafeteria-signs.en.json')
    wide = member in meta['wide']['members']
    layout = meta['wide' if wide else 'close']
    assert member in layout['members']
    data = slot(member)
    magic,w,h,n = struct.unpack_from('<8sHHI',data)
    assert magic==b'GPO-BUFF' and [w,h]==layout['size'] and len(data)==64+n*5120
    buf = bytearray(data)
    palette = {}
    def pen(base, rgb):
        key = base,rgb
        if key not in palette:
            def distance(k):
                c = (k&231) | ((k&8)<<1) | ((k&16)>>1)
                p = base+4*c
                return sum((a-b)**2 for a,b in zip(data[p:p+3],rgb))
            palette[key] = min(range(256),key=distance)
        return palette[key]
    for key, spec in layout['glyphs'].items():
        x,y,width,height = spec
        assert 0<=x<x+width<=w and 0<=y<y+height<=h
        if wide:
            rows = tiny(labels['short'][key])
            if key=='noodles':
                # Extend the left and right rails in their own palette tiles.
                for yy in range(122,135):
                    for xx in range(758,791):
                        src = min(767,xx+5) if xx<768 else max(768,xx-5)
                        dst,clut = address(xx,yy,w)
                        ref,other = address(src,yy,w)
                        assert clut==other
                        buf[dst] = data[ref]
        else:
            rows = typeset(labels[key],width-2,height-2)[0]
        dx,dy = (width-len(rows[0]))//2,(height-len(rows))//2
        assert dx>=0 and dy>=0
        ink = (115,32,20) if key=='tray_return' else (24,23,21)
        for j in range(height):
            for i in range(width):
                p,base = address(x+i,y+j,w)
                a = 0
                if dy<=j<dy+len(rows) and dx<=i<dx+len(rows[0]):
                    a = min(1, rows[j-dy][i-dx]*1.35)
                paper = 221 if wide or member==724 else 245
                rgb = tuple(round(paper+(v-paper)*a) for v in ink)
                buf[p] = pen(base,rgb)
    return bytes(buf)


def members():
    meta = load(WORK/'ui/cafeteria-signs.json')
    return {i:compile_member(i) for view in ('wide','close') for i in meta[view]['members']}
