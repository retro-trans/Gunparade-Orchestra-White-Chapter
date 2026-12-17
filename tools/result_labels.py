"""Display aliases for the English parameter-result window only."""
import hashlib,struct
from addresses import EE_FILE_BIAS

START,END=0x1734f4,0x173654
KEYS=tuple(f'ee:{p:06x}' for p in (0x281738,0x281740,0x281748,0x281750,0x281760,
           0x281770,0x281780,0x281790,0x281798,0x2817b8))
TABLE=END-4-16*len(KEYS)
EXTRA=('ee:2817a0','ee:281808')
BASE=0x381610
COMPACT=END-4-14*(len(KEYS)+len(EXTRA))
EVENT=('ee:2817e8','ee:2817f8','ee:281ab8','ee:281a28','ee:281a78')
TAIL=END-156
HEAD=0x37ad80-85
def routine(compact=False,event=False):
    # Keep the original three sources in s2/s1/s0 for the subsequent
    # calculations. The three display string objects occupy 12 bytes in
    # 16-byte stack slots. Use the fourth words as local source pointers.
    code=[]
    labels={}
    branches=[]
    def emit(*words):code.extend(words)
    def label(name):labels[name]=len(code)
    def branch(op,name,delay):
        branches.append((len(code),name))
        emit(op,delay)
    def jal(addr):return 0x0c000000|(addr>>2)
    emit(0xafb20114,0xafb10104,0xafb000f4,0x27b50108) # s5 = first destination
    label('item')
    table=TAIL if event else COMPACT if compact else TABLE
    if event:emit(0x3c170037,0x36f70000|(HEAD&65535))
    else:emit(0x3c170017,0x26f70000|(table&65535))
    label('search')
    emit(0x82e50000 if event else 0x92e50000 if compact else 0x96e50000)
    branch(0x10a00000,'fallback',0x3c040038)          # sentinel
    if event:branch(0x04a00000,'tail',0x000528c0) # signed marker, scaled key
    if compact:emit(0x24a50000|(0x1600 if event else BASE&65535))
    emit(0x00852821,jal(0x13b690),0x8ea4000c)         # compare original with key
    branch(0x14400000,'search',0x26f7000e if compact else 0x26f70010)
    emit(0x26e5fff3 if compact else 0x26e5fff2,jal(0x13b580),0x02a02021)
    if event:branch(0x10000000,'advance',0x27a200e8)
    else:branch(0x10000000,'next',0)
    label('fallback')
    emit(0xaea00000,0xaea00004,0xaea00008,0x8ea5000c,
         jal(0x13b700),0x02a02021)                    # preserve unknown name
    label('length')
    emit(0x92a20000,0x30430001)
    branch(0x10600000,'short',0x00021042)            # inline size in high 7 bits
    emit(0x8ea20004)
    label('short')
    branch(0x10400000,'next',0x2c43000c)             # absent optional slot
    branch(0x10600000,'next',0x3c050038)
    emit(0x24a54b30,jal(0x15bc90),0x02a02021)         # retain CP932 space padding
    branch(0x10000000,'length',0)
    label('next')
    if compact:
        emit(0x27a200e8)
        label('advance')
        branch(0x16a20000,'item',0x26b5fff0)  # compare before decrement
    else:
        emit(0x26b5fff0,0x27a200d8)
        branch(0x16a20000,'item',0)
    emit(0x08000000|(END>>2))
    if event:
        label('tail')
        emit(0x3c170017)
        branch(0x10000000,'search',0x26f70000|(TAIL&65535))
    else:emit(0)
    for i,name in branches:code[i]|=(labels[name]-i-1)&65535
    blob=struct.pack('<%dI'%len(code),*code)
    assert len(blob)<=table-START,(len(blob),table-START)
    return blob.ljust(table-START,b'\0')
def install(elf,aliases):
    event=bool(set(EVENT)&aliases.keys())
    compact=bool(set(EXTRA)&aliases.keys())
    keys=KEYS+EXTRA+EVENT if event else KEYS+EXTRA if compact else KEYS
    assert set(aliases)==set(keys)
    p=START-EE_FILE_BIAS
    assert hashlib.sha256(elf[p:p+END-START]).hexdigest()=='b78f9e365be8106e7e0057f60d46d52082d3c9d31695925419eacbe68fac8ebd'
    data=bytearray(routine(compact,event))
    if event:
        from display_names import check_space
        check_space(elf)
        # Atlas row 37, x=374..511, then 16 bytes of row 38.
        # Both sets of glyphs end at or before exclusive y=37.
        for ptr,count,fmt in [(0x37cb30,94,'<HHBBBBH'),(0x37c770,96,'<5H')]:
            for i in range(count):
                x,y,w,h=struct.unpack_from(fmt,elf,ptr-EE_FILE_BIAS+10*i)[:4]
                assert y+h<37 or x+w<=373
        h=HEAD-EE_FILE_BIAS
        assert not any(elf[h:h+85])
        elf[h:h+85]=event_records(keys[:6],aliases)+b'\xff'
        elf[p:p+END-START]=data+event_records(keys[6:],aliases)+bytes(2)
        return
    for k in keys:
        label=aliases[k].encode('ascii')
        assert 0<len(label)<=12
        addr=int(k.split(':')[1],16)+EE_FILE_BIAS
        assert addr>>16==0x38
        if compact:
            assert 0<addr-BASE<256
            data+=struct.pack('<B12sx',addr-BASE,label.ljust(12))
        else:
            data+=struct.pack('<H12sxx',addr&65535,label.ljust(12))
    data+=bytes(4)
    assert len(data)==END-START
    elf[p:p+len(data)]=data

def event_records(keys,aliases):
    data=bytearray()
    for key in keys:
        delta=int(key[3:],16)+EE_FILE_BIAS-0x381600
        label=aliases[key].encode('ascii')
        assert 0<delta<1024 and delta%8==0 and 0<len(label)<=12
        data+=struct.pack('<B12sx',delta//8,label.ljust(12))
    return data

def verify(original,elf,aliases):
    if set(EVENT)&aliases.keys():
        expected=bytearray(original)
        install(expected,aliases)
        for a,b in [(HEAD,HEAD+85),(START,END)]:
            assert elf[a-EE_FILE_BIAS:b-EE_FILE_BIAS]==expected[a-EE_FILE_BIAS:b-EE_FILE_BIAS]
        for key in aliases:
            p=int(key[3:],16)
            assert elf[p:p+16]==original[p:p+16]
        return
    compact=len(aliases)==12
    table,stride,base,size=(COMPACT,14,BASE,1) if compact else (TABLE,16,0x380000,2)
    start=START-EE_FILE_BIAS
    assert elf[start:table-EE_FILE_BIAS]==routine(compact)
    checked=set()
    for addr in range(table,END-4,stride):
        p=addr-EE_FILE_BIAS
        pos=base+int.from_bytes(elf[p:p+size],'little')-EE_FILE_BIAS
        key=f'ee:{pos:06x}'
        assert key in aliases and key not in checked
        assert elf[pos:pos+16]==original[pos:pos+16]
        assert elf[p+size:p+stride]==aliases[key].encode().ljust(12)+bytes(stride-size-12)
        checked.add(key)
    assert checked==aliases.keys() and elf[END-4-EE_FILE_BIAS:END-EE_FILE_BIAS]==bytes(4)
