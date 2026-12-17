"""Index status and day-end DBX sprites without storing dialogue or artwork."""
import re
import argparse
from gpo import SRC, WORK, dump, load
from font import slot


def fields(data):
    current = None
    offset = 0
    for raw in data.splitlines(keepends=True):
        start = offset
        offset += len(raw)
        line = raw.split(b'#', 1)[0].strip()
        if not line:
            continue
        if line == b'{':
            assert current is None
            current = []
        elif line == b'}':
            assert current
            yield current
            current = None
        else:
            attr, value = line.split(None, 1)
            current.append((attr.decode('ascii'), value, start + raw.index(value, raw.index(attr) + len(attr))))
    assert current is None


def convert(value):
    if re.fullmatch(rb'-?\d+(?:\s*,\s*-?\d+)*', value):
        nums = list(map(int, value.split(b',')))
        return nums if len(nums) > 1 else nums[0]
    return value.decode('ascii')


def index(i, names, sources):
    groups, textures, widgets = [], {}, []
    for block in fields(slot(i)):
        header = {}
        obj = header
        for key, value, offset in block:
            if key in ('strspr', 'subspr', 'numspr'):
                obj = dict(group=header['name'], kind=key, name=convert(value), offset=offset)
                widgets.append(obj)
            elif key == 'text':
                k = f'{i:05}:{offset:06x}'
                assert sources[k].encode('cp932') == value
                obj['id'] = k
            else:
                assert key not in obj, (i, obj, key)
                obj[key] = convert(value)
        if header['class'] == 'Texture':
            path = header['fileName']
            assert path.startswith('free2d/status/')
            textures[header['name']] = dict(member=names[path.split('/')[-1].upper()+'.TM2'],
                                             cellSize=header['cellSize'])
        elif 'layer' in header:
            groups.append(header)
    origins = {g['name']:g.get('sprpos',[0,0]) for g in groups}
    for w in widgets:
        w['xy'] = [a+b for a,b in zip(origins[w['group']][:2], w['pos'], strict=True)]
        if 'texName' in w:
            if i==9315 and w['texName']=='BUSTUP':
                w['externalTexture']=True
                continue
            texture = textures[w['texName']]
            w['member'] = texture['member']
            w['cellSize'] = texture['cellSize']
    print(i, len(textures), 'textures', len(widgets), 'sprite elements',
          sum('id' in w for w in widgets+groups), 'literal text fields')
    print(next(w for w in widgets if 'id' in w))
    return dict(member=i, groups=groups, textures=textures, widgets=widgets)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    names = {r['name']:r['id'] for r in load(SRC/'catalog.json') if 9301<=r['id']<=9341}
    sources = {r['id']:r['jp'] for r in load(SRC/'rows.json') if r['id'][:5] in ('00004','09315')}
    out = [index(i,names,sources) for i in (4,9315)]
    assert {w['id'] for d in out for w in d['widgets']+d['groups'] if 'id' in w} == sources.keys()
    if args.write:
        dump(WORK/'ui/status-layout.json',out)


if __name__=='__main__':
    main()
