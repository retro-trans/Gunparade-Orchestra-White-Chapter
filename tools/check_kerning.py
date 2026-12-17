"""Check the installed pair table, hook and approved biography line widths."""
from build import OUT,EXE,TR,load,readat,font,SRC,struct
from addresses import EE_FILE_BIAS
import kerning

def main():
    elf=bytearray((SRC/'SCPS_151.04').read_bytes())
    parts=kerning.install(elf)
    with OUT.open('rb') as f:
        for addr,n in [(kerning.SITE,8)]+[(a,len(v)) for a,v in parts.items()]:
            p=addr-EE_FILE_BIAS
            assert readat(f,EXE+p,n)==elf[p:p+n]
    table=struct.unpack('3712b',kerning.pairs())
    def shift(a,b):
        if not (65<=ord(a)<=122 and 65<=ord(b)<=122):return 0
        return table[(ord(a)-65)*64+ord(b)-65]
    def delta(s):return sum(map(shift,s,s[1:]))
    assert list(map(shift,'grandmother','randmother'))==[0,-1,0,-1,2,1,-1,0,-1,0]
    w=font(9129)[1]
    bios=load(TR/'bios.en.json')
    for key,target in zip(('002c22','002c41','002c66'),(397,354,393)):
        s=bios['11022:'+key]
        assert sum(w[ord(c)-32] for c in s)+delta(s)==target
    count=0
    for path in TR.glob('*.en.json'):
        for v in load(path).values():
            if not isinstance(v,str):continue
            for s in v.splitlines():
                if not s.isascii() or not s.isprintable():continue
                width=sum(w[ord(c)-32] for c in s)
                end=width+delta(s)
                assert not any(width<=cap<end for cap in (452,526,550)),(path,width,end)
                count+=1
    print('Spacing verified, scanned',count,'printable lines')

if __name__=='__main__':main()
