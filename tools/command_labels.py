"""Read the fixed-size CSPC / CSSC command records and check a PCSX2 capture."""
import argparse
import re
import struct
import zipfile
from pathlib import Path
from strings import split
from font import TR,load,slot
from check_quests import string_at

TABLES={10179:(152,480),10182:(5,5)}

def labels(bank,data):
    sections,total=TABLES[bank]
    parts=split(data)
    assert len(parts)==sections
    records={}
    for a,b in parts:
        assert re.fullmatch(rb'cs\d{3}\0',data[a:a+6])
        number=int(data[a+2:a+5])
        count=struct.unpack_from('<H',data,a+48)[0]
        assert b-a==50+92*count
        for j in range(count):
            p=a+52+92*j
            ident=f'CS_{number:03}_{j+1:03}'.encode('ascii')
            assert data[p+32:p+43]==ident+b'\0'
            name=data[p:p+32].split(b'\0')[0]
            assert 0<len(name)<32 and data[p:p+32]==name.ljust(32,b'\0')
            records[p]=(ident,name)
    assert len(records)==total==len({tag for tag,_ in records.values()})
    return records

def rebuild(bank,src,changes):
    records=labels(bank,src)
    assert set(records)=={p for p,_,_ in changes} and len(changes)==len(records)
    buf=bytearray(src)
    for p,old,new in changes:
        assert records[p][1]==old and new.isascii() and 0<len(new)<32 and b'\0' not in new
        buf[p:p+32]=new.ljust(32,b'\0')
    return bytes(buf)

def check(path,original):
    names=load(TR/'commands.en.json')
    with zipfile.ZipFile(path) as z:ram=z.read('eeMemory.bin')
    found={}
    for m in re.finditer(rb'\x14(CS_\d{3}_\d{3})\x00',ram):
        # Each object holds a label string 20 bytes before the script ID.
        p=m.start()-20
        if p%4 or ram[p+12:p+16]!=struct.pack('<I',0x3b5d70):continue
        key=m[1]
        assert key not in found,key
        found[key]=string_at(ram,p)
    for bank in TABLES:
        expected=labels(bank,slot(bank))
        matches=0
        for p,(key,old) in expected.items():
            if key not in found and bank==10182:continue
            want=old if original else names[f'{bank}:{p:06x}'].encode('ascii')
            assert found.get(key)==want,(key,found.get(key),want)
            matches+=1
        print(bank,matches,'of',len(expected),'parsed commands verified')
        assert matches==len(expected) or (bank==10182 and not matches)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state',type=Path)
    parser.add_argument('--original',action='store_true',help='compare to the original labels in pre-0.1.18 saves')
    args=parser.parse_args()
    check(args.state,args.original)
