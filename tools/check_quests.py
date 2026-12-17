"""Compare all nine parsed mission records in a PCSX2 state with QUEST.AQA. Read only."""
import argparse
import re
import struct
import zipfile
from font import WORK, TR, load, slot, DBX_SPACE

def string_at(ram, p):
    if p < 0 or p+12 > len(ram):
        return None
    tag=ram[p]
    if tag&1:
        size,start=struct.unpack_from('<II',ram,p+4)
        if size > 255 or start+size >= len(ram):
            return None
    else:
        start,size=p+1,tag//2
        if size>10:
            return None
    if ram[start+size]==0:
        return ram[start:start+size]

def check(ram):
    titles=load(WORK/'glossary/terms.json')['questTitles']
    source=slot(10944).decode('cp932')
    quests=re.findall(r'(?m)^\s*(qu\d+)\s+"([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*([\d, ]+);',source)
    assert len(quests)==len(titles)==9
    # Each record has three string objects followed by the three hint IDs.
    found={}
    for code,jp,start,end,ids in quests:
        hints=struct.pack('<III',*map(int,ids.split(',')))
        for m in re.finditer(re.escape(hints),ram):
            p=m.start()-40
            # Table pointers vary with the quest. Both condition keys and
            # the ordered hint triple identify each record independently.
            if p<0 or p%4:
                continue
            if [string_at(ram,p+n) for n in (16,28)]!=[x.encode('cp932') for x in (start,end)]:
                continue
            value=string_at(ram,p+4)
            assert value==titles[jp].replace(' ',chr(DBX_SPACE)).encode('ascii'),(code,hex(p),value)
            found[code]=hex(p)
    assert len(found)==9,found
    msg=load(TR/'myth-hints.en.json')['ee:280db0'].encode('ascii')+b'\0'
    assert ram.startswith(msg,0x380cb0)
    print('Verified mission message at 0x380cb0, nine titles, 18 condition strings and 27 hint IDs',found)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state')
    with zipfile.ZipFile(parser.parse_args().state) as z:
        check(z.read('eeMemory.bin'))
