"""Link retained cast keys to PCSX2 name renders. Requires check_display --cpu --write."""
import argparse
import re
from zipfile import ZipFile
from PIL import Image
from build import OUT,MAIN,WORK,VERSION,readat,load,dump
from check_inventory import read
from check_initial_cast import bounds
import cast_aliases as ca
import display_names as dn

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    ui=WORK/'ui'
    audit=load(WORK.parent/'docs/display-aliases.json')
    assert audit['version']==VERSION
    aliases=audit['entries']
    assert set(aliases)==set(load(ui/f'build-{VERSION}.json')['deferred'])
    sources={}
    for source in ('initial-cast','cast-preview','later-cast-preview'):
        index=load(ui/(source+'.json'))
        for entry in index['entries']:
            assert aliases[entry['alias']]['english']==entry['name']
            sources[entry['name']]=(ui/entry['screen'],source)
    for n,key in enumerate(('ee:287d60','ee:287d90','ee:287fd8'),1):
        # These captures were made on 0.1.81. Check their resident tables
        # against the requested disc below, just as for the 0.1.62 picker.
        tag=f'v0181_extraName{n}_*'
        sources[aliases[key]['english']]=(max((ui/'runs').glob(tag+'/screen.png')),'name-only')
    assert set(sources)=={v['english'] for v in aliases.values()}
    with OUT.open('rb') as disc:
        elf=readat(disc,*MAIN['SCPS_151.04'])
    report=[]
    gallery=Image.new('RGB',(4*252,18*40),'#142039')
    for n,(name,(screen,mode)) in enumerate(sorted(sources.items())):
        state=WORK/'emulator/states'/(screen.parent.name+'.p2s')
        with ZipFile(state) as z:
            assert screen.read_bytes()==z.read('Screenshot.png')
            ram=z.read('eeMemory.bin')
        for a,b in ((ca.TAIL,ca.LIMIT),(dn.CODE,dn.LIMIT)):
            assert ram[a:b]==elf[a-ca.BIAS:b-ca.BIAS],name
        assert any(read(ram,m.start()-36)==name.encode('ascii')
                   for m in re.finditer(b'\x90\x65\x3b\x00',ram)
                   if m.start()>=36 and m.start()%4==0),name
        im=Image.open(screen).convert('RGB')
        box=bounds(im,(177,87,421,119))
        gallery.paste(im.crop((176,86,422,120)),(3+252*(n%4),3+40*(n//4)))
        keys=[k for k,v in aliases.items() if v['english']==name and v['alias']]
        report.append(dict(name=name,keys=keys,mode=mode,box=box,
                           screen=screen.relative_to(ui).as_posix()))
    assert len(report)==72 and sum(len(e['keys']) for e in report)==136
    print('136 keys mapped to 72 rendered names. Rightmost glyph edge',max(e['box'][2] for e in report))
    if args.write:
        dump(ui/'cast-evidence.json',dict(version=VERSION,entries=report))
        gallery.save(ui/'cast-evidence.png')

if __name__=='__main__':
    main()
