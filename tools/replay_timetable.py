"""Copy the classroom state with matching guide code and current resource lengths."""
import argparse
import struct
import zipfile
import guide_names as gn
from build import OUT,VERSION,WORK,SRC,TABLE,load,archive,readat

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    assert VERSION=='0.1.52'
    states=WORK/'emulator/states'
    source=states/'v0148_faceboard_20261216_223816_022745.p2s'
    old,new=[load(WORK/'ui'/f'build-0.1.{v}.json')['files'] for v in (48,52)]
    assert not old.keys()-new.keys()
    assert {int(k) for k,v in new.items() if v!=old.get(k)}=={
        1531,11237,1629,1298,1301,1307,1309,1315,1318,10964,1534,11024,11020}
    assert old['331']==new['331']
    with OUT.open('rb') as f:
        entries=archive(f)
        table=readat(f,TABLE,474256)
    before=bytearray(table)
    for i in (11020,11024):
        struct.pack_into('<I',before,entries[i].toc+12,old[str(i)]['length'])
    with zipfile.ZipFile(source) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        for p,b in gn.changes((SRC/'OVL_FREE.BIN').read_bytes()).items():
            assert ram[p:p+len(b)]==b
        assert ram.count(before)==1
        start=ram.index(before)
        ram[start:start+len(table)]=table
        print('Resource table',hex(start),'position',struct.unpack_from('<3f',ram,0x5249b0))
        if not args.write:return
        dest=SRC/'timetable-52.p2s'
        with zipfile.ZipFile(dest,'x') as out:
            for e in z.infolist():
                out.writestr(e,ram if e.filename=='eeMemory.bin' else z.read(e))
    with zipfile.ZipFile(dest) as z:assert z.testzip() is None
    print(dest)

if __name__=='__main__':main()
