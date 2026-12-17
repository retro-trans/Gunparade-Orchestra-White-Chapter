"""English result glyphs for the three TRAININGOK.DBX cells."""
from ui_font import Atlas, typeset, load, TR, WORK, slot


def generate():
    labels = load(TR/'graphics/training.en.json')
    source = load(WORK/'ui/training-terms.json')
    assert len(labels) == len(source) == 3
    assert b'/TR_RS\r\n\tcellSize\t452,148' in slot(26)
    sheet = Atlas(11189)
    assert sheet.colors[1] == (0,0,0,76)
    # Preserve the retail frame, rank icon and its lettering in each cell.
    for j,(left,right,mid,shadow) in enumerate([(140,440,225,81),(161,410,168,37),(172,410,142,29)]):
        top = j*148+14
        width = right-left
        label = labels[j]
        bitmap,w,h = typeset(label,width-20,58,3.3)
        x,y = left+(width-w)//2,top+(116-h)//2
        sheet.regions.append(dict(text=label,rect=[left,top,width,119],ink=[x,y,w,h]))
        if j==2:
            # The original caption starts just below the lower X stroke.
            sheet.regions.append(dict(text='',rect=[150,408,22,21],ink=[150,408,0,0]))
            for v in range(408,429):
                p = v*sheet.w+150
                sheet.pixels[p:p+22] = bytes([1])*22
        for v in range(119):
            p = (top+v)*sheet.w+left
            sheet.pixels[p:p+width] = bytes([1])*width
        for layer in (2,1,0):
            for v,row in enumerate(bitmap):
                for u,t in enumerate(row):
                    if t < .42:continue
                    p = (y+v)*sheet.w+x+u
                    if layer:
                        p += (sheet.w+1)*(3 if layer==2 else 0)
                        for dy in range(-1,2):
                            for dx in range(-1,2):
                                sheet.pixels[p+dy*sheet.w+dx] = shadow if layer==2 else 5
                    else:
                        ratio = abs(2*v/(h-1)-1)
                        color = tuple(round(a+(b-a)*ratio) for a,b in zip(sheet.colors[mid],sheet.colors[253]))
                        sheet.pixels[p] = sheet.nearest(color)
    return sheet


if __name__ == '__main__':
    from build import original, archive, payload, unpack, dump
    with original().open('rb') as disc:
        entry = archive(disc)[11189]
    sheet = generate()
    data = sheet.encode()
    assert unpack(payload(entry,data),entry) == data
    dump(WORK/'ui/training-preview.json',sheet.regions)
    print(entry.name,entry.stored,'bytes verified')
