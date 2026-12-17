"""SCPS-15104 even pixel advances for the two packed 4bpp ASCII sheets."""
from gpo import *
from addresses import *
from collections import defaultdict
def slot(i):
    return next((SRC/'files').glob(f'{i:05}_*')).read_bytes()
# DBX treats ASCII spaces as field separators. The grave accent is reserved
# for a nonbreaking space in display labels on the two English font sheets.
DBX_SPACE=0x60
def straight_quote(ch,count):
    """Neutral marks for both ends of a quotation in the ASCII renderer."""
    assert ch in (18,24) and count in (1,2)
    if ch==18:
        stem=[[2,4,2]]+[[9,15,9]]*4+[[3,6,3]]
        gap=[0]
    else:
        stem=[[3,6,3]]+[[12,15,12]]*5+[[4,8,4]]
        gap=[0,0]
    return [row+gap+row if count==2 else row for row in stem]

def font(i,levels=16,*,neutral_quotes=False):
    sheet=bytearray(slot(i))
    w,h=struct.unpack_from('<HH',sheet,36)
    cw,ch=w//16,h//6
    assert (cw,ch) in ((10,18),(12,24)) and len(sheet)==128+w*h//2
    widths=[]
    for n in range(96):
        start=(n//16*ch*w+n%16*cw)//2+64
        lines=[]
        for y in range(ch):
            p=start+y*w//2
            lines.append([(sheet[p+x//2]>>(4*(x%2)))&15 for x in range(cw)])
        if n+32==DBX_SPACE:lines=[[0]*cw for _ in range(ch)]
        ink=[x for line in lines for x,v in enumerate(line) if v]
        left=min(ink,default=0)
        advance=min(cw,((max(ink)-left+3)//2)*2) if ink else (6 if ch==24 else 4)
        widths.append(advance)
        if neutral_quotes and chr(n+32) in ("'",'"'):
            marks=straight_quote(ch,2 if n==2 else 1)
            assert len(marks[0])<advance
            lines=[r+[0]*(cw-len(r)) for r in marks]+[[0]*cw for _ in range(ch-len(marks))]
            left=0
        for y,line in enumerate(lines):
            p=start+y*w//2
            line=[round(round(v*(levels-1)/15)*15/(levels-1)) for v in line[left:]+[0]*left]
            sheet[p:p+cw//2]=bytes(a+(b<<4) for a,b in zip(line[::2],line[1::2]))
    assert widths[DBX_SPACE-32]==widths[0]
    return bytes(sheet),widths
def compress(data):
    # LZSS window starts 259 bytes before wrap. Permit overlapping matches.
    assert 0<len(data)<=65536
    out=bytearray()
    chains=defaultdict(list)
    i=0
    while i<len(data):
        j=len(out)
        out.append(0)
        for bit in range(8):
            if i>=len(data):break
            best=0
            for a in reversed(chains[data[i:i+4]][-128:]):
                n=4
                while n<259 and i+n<len(data) and data[i+n]==data[a+n]:n+=1
                if n>best:best,start=n,a
                if n==259:break
            if best:
                out.extend(struct.pack('<HB',(start-259)&65535,best-4))
            else:
                out[j]|=1<<bit
                out.append(data[i])
                best=1
            for a in range(i,i+best):
                if a+4<=len(data):chains[data[a:a+4]].append(a)
            i+=best
    return bytes(out)

def compress_best(data,*,chain_limit=None):
    """Minimum bit count for a GPOPACK1 block, including token flags.

    Each token costs one flag bit, with padding in only the last group.
    An earlier match of length n also offers every length from 4 to n.
    """
    n=len(data)
    assert 0<n<=65536
    chains=defaultdict(list)
    matches=[]
    for i in range(n):
        best=0
        start=None
        cap=min(259,n-i)
        if cap>=4:
            chain=chains[data[i:i+4]]
            for a in reversed(chain if chain_limit is None else chain[-chain_limit:]):
                if best and data[a+best]!=data[i+best]:continue
                k=4
                while k<cap and data[a+k]==data[i+k]:k+=1
                if k>best:start,best=a,k
                if k==cap:break
            chain.append(i)
        matches.append((best,start))
    costs=[0]*(n+1)
    lens=[1]*n
    for i in range(n-1,-1,-1):
        costs[i]=9+costs[i+1]
        k=matches[i][0]
        if not k:continue
        options=costs[i+4:i+k+1]
        least=min(options)
        if 25+least<costs[i]:
            lens[i]=4+options.index(least)
            costs[i]=25+least
    i=0
    out=bytearray()
    while i<n:
        flag=len(out)
        out.append(0)
        for bit in range(8):
            length=lens[i]
            if length==1:
                out[flag]|=1<<bit
                out.append(data[i])
            else:
                out.extend(struct.pack('<HB',(matches[i][1]-259)&65535,length-4))
            i+=length
            if i==n:break
    assert len(out)==(costs[0]+7)//8
    return bytes(out)
def jump(addr):return 0x08000000|(addr>>2)
def code(elf,w18,w24,debug=False):
    pristine=(SRC/'SCPS_151.04').read_bytes()
    def put(addr,*words):
        p=addr-EE_FILE_BIAS
        v=struct.pack('<%dI'%len(words),*words)
        assert elf[p:p+len(v)]==pristine[p:p+len(v)]
        elf[p:p+len(v)]=v
    # Replace fallback fill unrolling by a counted loop. s2 = cell width,
    # s1 = height. For invalid inputs a1==8 means blank, else 0xf0.
    put(FALLBACK,0x24020008,0x14a20002,0x241300f0,0x24130000,
        0x02512818,0x26070056,0xa0f30000,0x24a5ffff,0x14a0fffd,0x24e70001,
        jump(0x1a1dac),0xa2120054)
    # Only the successful ASCII path reaches 1a1ddc. Original bitmap stride
    # stays 9/12 bytes. Select low nibble for 18 and high nibble for 24.
    put(ASCII_SITE,jump(WIDTH),0)
    put(WIDTH,0x8e020194,0x3c03001a,0x00621821,0x90620000|(METRICS-32)&65535,
        0x24030018,0x16230002,0,0x00021102,0x3052000f,jump(0x1a1da8),0)
    table=bytes(a|(b<<4) for a,b in zip(w18,w24))
    put(METRICS,*struct.unpack('<24I',table))
    # 2630a0 preserves the glyph pointer in v0. Return its width in a1.
    # The source X advances in fixed atlas slots. Destination X uses the width.
    put(SECONDARY_WIDTH,0x90450000)
    put(SECONDARY_SAVE,0)
    put(SECONDARY_LOAD,0x97a300c8)
    # TextBox destination cursor uses the last sprite width, independent
    # of the source rectangle. Spaces don't emit a rectangle.
    put(BOX_CURSOR,0x8ea40014,0x8ea30018,0x00042100,0x00641821,0x9463fff8)
    put(BOX_SPACE,0x10000003,0x00041883)
    # Animated dialogue uses a separate wrapper with eight callers. Tail-call
    # the emitter with the original X on a new line, otherwise reuse the last
    # sprite's destination X + width. Keep the byte cursor and source UVs intact.
    def relative(pc,to):
        delta=to-pc-4
        assert delta%4==0 and -32768<=delta//4<=32767
        return (delta//4)&65535
    assert WIDTH+11*4==EVENT_ADVANCE and EVENT_ADVANCE+6*4<=METRICS
    put(EVENT_DISPATCH,0x8c840060,0x8c830014,
        0x10600000|relative(EVENT_DISPATCH+8,EVENT_ADVANCE+16),0x8c820018,
        0x00031900,0x00431021,jump(EVENT_ADVANCE),0x8443fff6)
    put(EVENT_ADVANCE,0x14660003,0x8443fff4,0x9442fff8,0x00622821,
        jump(EMIT_GLYPH),0)
    # The reveal effect overwrites X after drawing. Only center the first
    # glyph. All later positions already incorporate that first offset.
    put(EVENT_CENTER,0x16400000|relative(EVENT_CENTER,EVENT_FADE),0,0,0,0,0x00803021)
    put(EVENT_LEFT,jump(EVENT_FADE),0)
    if debug:
        # Fold positive-only atlas index arithmetic into 11 instructions.
        # a0=stride, v1=byte offset, a2=sheet. Original code resumes at 1a1c18.
        put(ATLAS,0x001220c0,0x24a3ffe0,0x00031102,0x00511018,
            0x00441818,0x00c33021,0x30a2000f,0x00521018,0x00021042,jump(0x1a1c18),0x00c21021)
        put(PAD_SITE,jump(PAD),0x00e63027)
        # t0/t1 are overwritten by pad code. Count polls, record pad pointer.
        put(PAD,0x3c08001a,0x95091c10,0x00c93025,0xad041c14,0x8d091c0c,
            0x25290001,0xad091c0c,jump(0x2eacec),0xa4860000)
        put(CONTROL,0,0)
        put(POLL,0)
if __name__=='__main__':
    for i in (9128,9129):
        for levels in (16,8,5,4):
            d,w=font(i,levels)
            print(i,levels,len(compress(d))+16,{c:w[ord(c)-32] for c in 'i.Wl Aa'})
