"""Disposable PCSX2 assignment scene. Substitute one actual inventory key for %001A.

Do not play past the test message or save. No test input goes into the ISO.
"""
import argparse
import struct
import zipfile
from build import EXE, MAIN, OUT, SRC, WORK, load, readat
from check_inventory import read
from debug import STATES, own
import display_names as dn
import item_insert as ii


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index',type=int,choices=range(489),metavar='ITEM')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    state=STATES/'v0157_dec1_20261217_003123_702893.p2s'
    dst=SRC/f'preview-dec1-item-{args.index}.p2s'
    with OUT.open('rb') as f:
        elf=readat(f,EXE,MAIN['SCPS_151.04'][1])
    with zipfile.ZipFile(state) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        assert b'Yokoyama was assigned' not in ram and b'%001A was assigned' not in ram
        def word(p):return struct.unpack_from('<I',ram,p)[0]
        base=word(word(word(0x410f28)+0x600)+8)
        record=word(base+4*args.index)
        key=read(ram,record+8)
        entry=load(WORK/'glossary/items.json')['items'][args.index]
        assert key==entry['jp'].encode('cp932') and word(record+4)==args.index
        ptr=word(record+16) if ram[record+8]&1 else record+9
        assert ram[ptr:ptr+len(key)]==key
        for p,old,new in ii.changes():
            assert elf[p-ii.BIAS:p-ii.BIAS+len(new)]==new
            assert ram[p:p+len(new)]==new
        assert ram[dn.CODE:dn.LIMIT]==elf[dn.CODE-ii.BIAS:dn.LIMIT-ii.BIAS]
        # Only the two input-range registers are changed before the real adapter.
        test=0x39b8e0
        stub=struct.pack('<II',0x3c070000|(ptr>>16),0x34e70000|(ptr&65535))
        stub+=dn.jump(ii.ENTRY,False)+struct.pack('<I',0x24e80000|len(key))
        assert not any(ram[test:test+len(stub)])
        ram[test:test+len(stub)]=stub
        ram[ii.SITE:ii.SITE+4]=dn.jump(test)
        print(dst,entry['en'])
        if not args.write:return
        assert not own()
        with zipfile.ZipFile(dst,'x') as out:
            for item in z.infolist():
                out.writestr(item,ram if item.filename=='eeMemory.bin' else z.read(item))
    with zipfile.ZipFile(dst) as z:assert z.testzip() is None


if __name__=='__main__':main()
