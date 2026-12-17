"""Resume the 0.1.46 classroom introduction on test discs 0.1.48 through 0.1.54."""
import argparse
import hashlib
import datetime
import struct
import zipfile
from build import WORK, OUT, VERSION, TABLE, MAIN, load, readat, archive, SRC
import guide_names as gn

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    assert VERSION in ('0.1.48','0.1.49','0.1.50','0.1.51','0.1.52','0.1.53','0.1.54')
    revision=VERSION.split('.')[-1]
    ov=(SRC/'OVL_FREE.BIN').read_bytes()
    hooks=gn.changes(ov) if revision!='48' else {}
    states=WORK/'emulator/states'
    source=states/'v0146_arrival_20261216_220449_635448.p2s'
    old,current=[load(WORK/'ui'/f'build-0.1.{v}.json')['files'] for v in (46,revision)]
    changes={int(k) for k in current if current[k]!=old.get(k)}
    expected={331,1625,11020,11165,11173,11174,11175}
    if hooks:expected.add(1531)
    if int(revision)>=50:expected.update((1298,1301,1307,1309,1315,1318,10964))
    if int(revision)>=51:expected.update((1534,1629,11024,11237))
    lengths={11020,11024}
    if int(revision)>=53:
        expected.update((10178,10180))
        lengths.update((10178,10180))
    if revision=='54':
        expected.add(11022)
        lengths.add(11022)
    assert changes==expected
    assert not old.keys()-current.keys()
    with OUT.open('rb') as f:
        sections={k:bytearray(readat(f,*v)) for k,v in MAIN.items()}
        previous={}
        for p,b in hooks.items():
            key,base=('OVL_FREE.BIN',gn.BASE) if p>=gn.BASE else ('SCPS_151.04',gn.EE_FILE_BIAS)
            i=p-base
            assert sections[key][i:i+len(b)]==b
            previous[p]=ov[i:i+len(b)] if p>=gn.BASE else bytes(len(b))
            sections[key][i:i+len(b)]=previous[p]
        digest=hashlib.sha256(b''.join(sections.values()))
        assert digest.hexdigest()=='70305536fbbd2c569c0dadae9a36eefb8936587de38525f0854617d9bb8d53e3'
        after=readat(f,TABLE,474256)
        before=bytearray(after)
        entries=archive(f)
        for i in changes:
            k=str(i)
            if i not in lengths:
                assert entries[i].length==current[k]['length']
                continue
            offset=entries[i].toc+12
            assert struct.unpack_from('<I',after,offset)[0]==current[k]['length']
            struct.pack_into('<I',before,offset,old[k]['length'])
        assert sum(a!=b for a,b in zip(before,after))==(
            6 if revision=='54' else 5 if revision=='53' else 3 if int(revision)>=51 else 1)
    with zipfile.ZipFile(source) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert len(ram)==0x2000000 and ram.count(before)==1
        start=ram.index(before)
        ram[start:start+len(before)]=after
        for p,b in hooks.items():
            assert ram[p:p+len(b)]==previous[p],hex(p)
            ram[p:p+len(b)]=b
        print('Map code and data spans',len(hooks))
        print('Disc table at',hex(start),'changed bytes',sum(a!=b for a,b in zip(before,after)))
        if not args.write:return
        dest=states/(f'v01{revision}_school_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.p2s')
        with zipfile.ZipFile(dest,'x') as out:
            for item in z.infolist():
                out.writestr(item,ram if item.filename=='eeMemory.bin' else z.read(item))
    with zipfile.ZipFile(dest) as z:assert z.testzip() is None
    print(dest)

if __name__=='__main__':main()
