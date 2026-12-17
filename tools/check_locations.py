"""Check parsed BG.DBX names and labels in a cold boot PCSX2 state. Read only."""
import argparse
import re
import struct
import zipfile
from font import DBX_SPACE, TR, load, slot

def check(ram):
    def label(p):
        # The name starts 4 bytes into the object. Short strings are inline.
        if p+12>len(ram):return
        tag=ram[p]
        if not tag&1:
            if tag<=20:return ram[p+1:p+1+tag//2]
            return
        size,k=struct.unpack_from('<II',ram,p+4)
        if size<256 and k+size<len(ram):return ram[k:k+size]
    src=slot(283)
    matched=[]
    failed=[]
    for key,s in load(TR/'locations.en.json').items():
        if not key.startswith('00283:'):continue
        p=int(key.split(':')[1],16)
        block=src[src.rindex(b'{',0,p):src.index(b'}',p)]
        name=re.search(rb'\bname\s+([^\s#]+)',block)[1]
        needle=bytes([2*len(name)])+name+b'\0'
        # Restrict to the actual background object via its directory. The
        # field next to the label is a parent name for several subareas.
        vals=[]
        for m in re.finditer(re.escape(needle),ram):
            i=m.start()
            if (i%4==0 and ram[i-4:i]==struct.pack('<I',0x36bfc0)
                    and (label(i+12) or b'').startswith(b'data/')):
                vals.append(label(i+0xc0))
        expected=s.replace(' ',chr(DBX_SPACE)).encode('ascii')
        if vals and all(v==expected for v in vals):matched.append(key)
        else:failed.append((key,s,name,vals[:3]))
    print(len(matched),'matching location labels,',len(failed),'mismatches',failed[:4])
    if failed or not matched:raise SystemExit(1)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state')
    with zipfile.ZipFile(parser.parse_args().state) as z:check(z.read('eeMemory.bin'))
