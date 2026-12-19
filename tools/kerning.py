"""24px text box pair adjustments in native pixels."""
from addresses import EE_FILE_BIAS
import struct
SITE=0x2130f0
HOOK=0x39d8b8-54*68+16
TABLE=0x39d8b8-50*68+34
def pairs():
    from ui_font import alphabet
    import numpy as np
    import string
    g={c:np.array(t,float)/15 for c,t in alphabet().items() if c in string.ascii_letters}
    def edge(t):
        return np.maximum(0,1-np.cumsum(t[8:21],axis=1)).sum(axis=1)
    table=bytearray(58*64)
    for c,a in g.items():
        for r,b in g.items():
            gap=-1.5*np.log(np.mean(np.exp(-(edge(a[:,::-1])+edge(b))/1.5)))
            k=-1 if c+r=='ot' else max(-3,min(2,round(3.25-gap)))
            while k<0 and np.any((a[:,k-1:]>65/255)&(b[:,:1-k]>65/255)):
                k+=1
            table[(ord(c)-65)*64+ord(r)-65]=k&255
    return bytes(table)

def install(elf):
    def jump(x):return 0x08000000|(x>>2)
    # s6 and s1 hold the current and following unsigned bytes.
    # Keep the normal advance in the jump delay slot, then gate on 24px.
    p=SITE-EE_FILE_BIAS
    assert struct.unpack_from('<II',elf,p)==(0x1000ffad,0x0283a021)
    struct.pack_into('<I',elf,p,jump(HOOK))
    # Three blocks in the tails of static 64-byte texture names. Preserve
    # each NUL terminator and the width/height at offsets 64 and 66.
    done=HOOK+136+24
    def skip(n):return (done-HOOK-4*n-4)//4
    blocks=[
        [0x8ea40038,0x24030018,0x14830000|skip(2),0x26c4ffbf,
         0x2c83003a,0x10600000|skip(5),0x2623ffbf,
         0x2c62003a,0x10400000|skip(8),0,jump(HOOK+68),0],
        # row*68 + column//2.
        [0x00041080,0x00042180,0x00822021,0x00031042,
         0x00822021,0x3c02003a,0x00822021,0x90840000|(TABLE&65535),
         0x30630001,jump(HOOK+136),0x00031880],
        [0x00642006,0x3084000f,0x2484fffc,0x0284a021,0,0,
         jump(0x212fa8),0]]
    parts={HOOK+68*j:struct.pack('<%dI'%len(b),*b) for j,b in enumerate(blocks)}
    t=pairs()
    for j in range(58):
        row=struct.unpack_from('58b',t,j*64)
        parts[TABLE+68*j]=bytes((a+4)|((b+4)<<4) for a,b in zip(row[::2],row[1::2]))
    for addr,data in parts.items():
        p=addr-EE_FILE_BIAS
        assert not any(elf[p-1:p+len(data)])
        elf[p:p+len(data)]=data
    return parts
