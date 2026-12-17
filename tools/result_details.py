"""Small battle summary captions in the RSLFONT1 alpha palette."""
from ui_font import Atlas, typeset, load, TR, WORK, slot


def generate():
    assert b'/RSLFONT1\r\n\tcellSize\t44, 16' in slot(1306)
    a = Atlas(2273)
    labels = load(TR/'graphics/result-details.en.json')
    assert len(labels) == len(load(WORK/'ui/result-details-terms.json')) == 8
    assert (a.w,a.h) == (176,32)
    assert all(c[:3] == (91,203,255) for c in a.colors)
    assert a.colors[15][3] == 0
    for i,label in enumerate(labels):
        x,y = i%4*44,i//4*16
        mask,w,h = typeset(label,42,14)
        dx,dy = (44-w)//2,(16-h)//2
        a.regions.append(dict(text=label,rect=[x,y,44,16],ink=[x+dx,y+dy,w,h]))
        for v in range(16):
            for u in range(44):
                alpha = mask[v-dy][u-dx] if dx<=u<dx+w and dy<=v<dy+h else 0
                a.pixels[(y+v)*176+x+u] = a.nearest((91,203,255,round(alpha*128)))
    return a


if __name__ == '__main__':
    from build import original, archive, payload, unpack, dump
    with original().open('rb') as disc:
        entry = archive(disc)[2273]
    sheet = generate()
    data = sheet.encode()
    assert unpack(payload(entry,data),entry) == data
    dump(WORK/'ui/result-details-preview.json',sheet.regions)
    print(entry.name,entry.stored,'bytes verified')
