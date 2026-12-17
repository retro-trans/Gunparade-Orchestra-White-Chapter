"""Prepare a separate regression state for the 0.1.5 to 0.1.6 D-04 transition."""
import zipfile, datetime
from build import *
OLD = WORK/'output/GPO-White-v0.1.5.iso'
TEST = WORK/'output/GPO-White-v0.1.6.iso'
STATES = WORK/'emulator/states'
SITES = [(EVENT_DISPATCH,32),(EVENT_ADVANCE,24),(EVENT_CENTER,24),(EVENT_LEFT,8)]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    state=STATES/'v015_after_k4_20261215_200049_260604.p2s'
    def executable(path):
        with path.open('rb') as f:return readat(f,EXE,MAIN['SCPS_151.04'][1])
    old=executable(OLD)
    new=executable(TEST)
    def table(path):
        with path.open('rb') as f:return readat(f,TABLE,474256)
    before,after=table(OLD),table(TEST)
    with zipfile.ZipFile(state) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert len(ram)==EE_SIZE and b'Age 3 - Already' not in ram
        expected=bytearray(old)
        for addr,n in SITES:
            p=addr-EE_FILE_BIAS
            assert ram[addr:addr+n]==old[p:p+n] and old[p:p+n]!=new[p:p+n]
            print(hex(addr),n,old[p:p+4].hex(),'->',new[p:p+4].hex())
            ram[addr:addr+n]=expected[p:p+n]=new[p:p+n]
        assert expected==new
        # The game keeps the entire disc table in EE memory. The original
        # allocation is too short for the new biography, even before load.
        assert len(before)==len(after)==474256 and ram.count(before)==1
        pos=ram.index(before)
        print('table',hex(pos),sum(a!=b for a,b in zip(before,after)),'changed bytes')
        ram[pos:pos+len(before)]=after
        path=STATES/('v016_bio_table_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.p2s')
        print(path)
        if not a.write:return
        with zipfile.ZipFile(path,'x') as out:
            for entry in z.infolist():
                out.writestr(entry.filename,ram if entry.filename=='eeMemory.bin' else z.read(entry))
        folder=WORK/'ui/runs'/path.stem
        folder.mkdir()
        (folder/'screen.png').write_bytes(z.read('Screenshot.png'))
    with zipfile.ZipFile(path) as z:assert z.testzip() is None
if __name__=='__main__':main()
