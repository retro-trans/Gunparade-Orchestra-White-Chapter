"""White Chapter icon metadata and indexed pet names."""
from addresses import EE_FILE_BIAS
from free_ui import string, u32

TITLE = 0x273190
HEADER = TITLE - 192
TABLE = 0x274460

def install(elf, title):
    assert elf[HEADER:HEADER+8] == b'PS2D\0\0\x1a\0'
    assert elf[TITLE+68:TITLE+76] == b'gpo.ico\0'
    first, second = title.split(' ', 1)
    assert title.isascii() and title.isprintable()
    assert all(0 < len(line) <= 16 for line in (first, second))
    wide = ''.join(chr(ord(c)+0xfee0) if c != ' ' else '\u3000' for c in first+second)
    elf[HEADER+6:HEADER+8] = (2*len(first)).to_bytes(2,'little')
    elf[TITLE:TITLE+68] = wide.encode('cp932').ljust(68,b'\0')

def verify(src, elf, labels):
    from unicodedata import normalize
    assert len(src)==len(elf) and len(labels)==22
    split = int.from_bytes(elf[HEADER+6:HEADER+8],'little')
    raw = string(elf,TITLE)
    assert normalize('NFKC',raw[:split].decode('cp932')+' '+raw[split:].decode('cp932')) == labels['ee:273190']
    assert elf[HEADER:HEADER+6]==src[HEADER:HEADER+6]
    assert elf[HEADER+8:TITLE]==src[HEADER+8:TITLE]
    assert elf[TITLE+len(raw):TITLE+68]==bytes(68-len(raw))
    assert elf[TITLE+68:HEADER+964]==src[TITLE+68:HEADER+964]
    assert elf[TABLE:TABLE+84]==src[TABLE:TABLE+84]
    for i in range(21):
        p = u32(src,TABLE+4*i)-EE_FILE_BIAS
        assert string(elf,p)==labels[f'ee:{p:06x}'].encode('ascii')

def audit(rows,labels):
    from build import SRC
    src=(SRC/'SCPS_151.04').read_bytes()
    elf=bytearray(src)
    assert u32(src,0x173624)==0x2a630014
    assert u32(src,0x173638)==0xae330008
    assert u32(src,0x173c20)==0xae230014
    for key,en in labels.items():
        p=rows[key]['offset']
        old=string(src,p)
        assert old==rows[key]['jp'].encode('cp932')
        if p==TITLE:
            install(elf,en)
            continue
        n=max(len(old),len(en))+1
        assert p+n<=0x299928 and not any(src[p+len(old):p+n])
        elf[p:p+n]=en.encode('ascii').ljust(n,b'\0')
    verify(src,elf,labels)
