"""Preview the installed staff scene using a disposable PCSX2 checkpoint."""
from argparse import ArgumentParser
from zipfile import ZipFile
from build import OUT,SRC,TABLE,VERSION,archive,readat,slot

def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    with OUT.open('rb') as f:
        entries=archive(f)
        table=readat(f,TABLE,474256)
    opening,credits,roll=[entries[i] for i in (10972,11019,11020)]
    assert (opening.name,credits.name,roll.name)==('D-01.DBX','STAFFROLL.DBX','STAFFROLL.TXT')
    assert opening.stored==credits.stored and credits.length<=opening.length
    with ZipFile(SRC/'opening79.p2s') as src:
        ram=bytearray(src.read('eeMemory.bin'))
        assert ram.count(table[:32])==1 and slot(10972)[:80] not in ram
        base=ram.index(table[:32])
        saved=bytearray(ram[base:base+len(table)])
        length=roll.toc+12
        saved[length:length+4]=table[length:length+4]
        assert saved==table
        saved[opening.toc+6:opening.toc+20]=table[credits.toc+6:credits.toc+20]
        ram[base:base+len(table)]=saved
        target=SRC/f'credits-{VERSION}.p2s'
        print(target)
        if args.write:
            with ZipFile(target,'x') as dst:
                for item in src.infolist():
                    dst.writestr(item,ram if item.filename=='eeMemory.bin' else src.read(item))

if __name__=='__main__':
    main()
