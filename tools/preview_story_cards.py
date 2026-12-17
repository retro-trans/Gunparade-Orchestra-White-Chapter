"""Play story groups in place of opening scenes in a disposable PCSX2 state."""
from argparse import ArgumentParser
from zipfile import ZipFile
from build import OUT, SRC, TABLE, VERSION, archive, readat

GROUPS={'short':(11106,11104,11108),
        'a':(11084,11086,11082,11080),
        'b':(11088,11090,11094,11092),
        'c':(11100,11102,11098,11096)}

def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    cli.add_argument('--group',choices=GROUPS,default='short')
    args=cli.parse_args()
    with OUT.open('rb') as f:
        entries=archive(f)
        table=readat(f,TABLE,474256)
    with ZipFile(SRC/'opening79.p2s') as src:
        ram=bytearray(src.read('eeMemory.bin'))
        assert ram.count(table)==1, 'Requires matching resident file index'
        base=ram.index(table)
        for old,new in zip(range(11072,11080,2),GROUPS[args.group]):
            assert sum(x.length for x in entries[new:new+2])<=sum(x.length for x in entries[old:old+2])
            for k in (0,1):
                dest,scene=entries[old+k],entries[new+k]
                assert dest.name.endswith(('.SUFF','.TUFF')[k])
                assert scene.name.endswith(('.SUFF','.TUFF')[k])
                # Keep the lookup key. Only the test state's resource locations change.
                ram[base+dest.toc+6:base+dest.toc+20]=table[scene.toc+6:scene.toc+20]
                print(dest.name,'->',scene.name)
        suffix='' if args.group=='short' else '-'+args.group
        target=SRC/f'story-{VERSION}{suffix}.p2s'
        if args.write:
            with ZipFile(target,'x') as out:
                for e in src.infolist():
                    out.writestr(e,ram if e.filename=='eeMemory.bin' else src.read(e))
            print(target)

if __name__=='__main__':
    main()
