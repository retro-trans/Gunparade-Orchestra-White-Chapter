"""Synchronize duplicated TIM2 assets inside battle UI packs."""
import hashlib
import struct
from font import slot,WORK,dump

PACKS={1298:(70,14),1301:(70,14),1307:(26,7),1309:(26,7),1315:(74,7),1318:(65,7)}

def records(data):
    magic,count=struct.unpack_from('<II',data)
    assert magic==80
    cursor=8+count*8
    for j in range(count):
        off,n=struct.unpack_from('<II',data,8+j*8)
        assert off*4==cursor and data[cursor:cursor+5]==b'TIM2\x04'
        h=128 if data[cursor+5] else 16
        assert n==h+struct.unpack_from('<I',data,cursor+h)[0]
        yield j,cursor,data[cursor:cursor+n]
        cursor+=n
    assert cursor==len(data)

def sync(sheets):
    lookup={}
    for i,out in sorted(sheets.items()):
        src=slot(i)
        if not src.startswith(b'TIM2'):continue
        assert len(out)==len(src)
        if src in lookup:assert out==sheets[lookup[src]]
        lookup[src]=i
    report={}
    for i,(count,expected) in PACKS.items():
        original=slot(i)
        data=bytearray(original)
        rows=[]
        items=list(records(original))
        assert len(items)==count
        for j,p,tex in items:
            if tex not in lookup:continue
            key=lookup[tex]
            data[p:p+len(tex)]=sheets[key]
            rows.append(dict(index=j,offset=p,source=key,size=len(tex),
                             sha256=hashlib.sha256(sheets[key]).hexdigest()))
        if i in (1315,1318) and 1629 in sheets:expected+=1
        assert len(rows)==expected,(i,len(rows))
        assert i not in sheets
        sheets[i]=bytes(data)
        report[str(i)]=rows
    return report

if __name__=='__main__':
    import argparse
    from build import original,OUT,archive,readat,unpack,DATA,preview_payload,VERSION
    import ui_font,hangar_pack
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    future=not args.verify or tuple(map(int,VERSION.split('.')))>=(0,1,51)
    sheets={k:a.encode() for k,a in ui_font.assets(True,info=future).items()}
    report=sync(sheets)
    sheets[10964],hangar=hangar_pack.generate()
    alternate=None
    if future:
        from alternate_hud import generate
        sheets[1534],alternate=generate()
    with (OUT if args.verify else original()).open('rb') as f:
        entries=archive(f)
        def read(i):
            x=entries[i]
            raw=readat(f,DATA+x.offset,x.stored) if args.verify else preview_payload(x,sheets[i])
            return unpack(raw,x)
        for i in [*PACKS,10964]+([1534] if alternate else []):
            data=read(i)
            assert data==sheets[i],i
            if i in PACKS and args.verify:
                for r in report[str(i)]:
                    assert data[r['offset']:r['offset']+r['size']]==read(r['source'])
            print(i,entries[i].name,len(data),flush=True)
    if args.write:
        suffix='' if args.verify else '-preview'
        dump(WORK/'ui'/f'packed-ui{suffix}.json',report)
        dump(WORK/'ui'/f'hangar-pack{suffix}.json',{str(i):a.regions for i,a in hangar.items()})
        if alternate:dump(WORK/'ui'/f'alternate-hud{suffix}.json',alternate.regions)
    print(sum(map(len,report.values())),'duplicate sheets and',sum(len(a.regions) for a in hangar.values()),'hangar regions')
