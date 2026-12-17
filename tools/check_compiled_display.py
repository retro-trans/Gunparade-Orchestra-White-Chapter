"""Read back compiled event display calls and verify the six speaker fixes."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import struct
from build import OUT,DATA,archive,readat,unpack,VERSION,WORK,load,dump
from check_display_text import JAPANESE
from compiled import BANKS,parse,sections,encode

# (member, program, last argument) -> original source token, English label
SITES={
    (10178,79,1250):(685,b'Haruka Yoshida'),
    (10178,79,1328):(685,b'Haruka Yoshida'),
    (10180,79,791):(129,b'Haruka Yoshida'),
    (10180,79,869):(129,b'Haruka Yoshida'),
    (10180,100,780):(51,b'Old Man'),
    (10180,101,1053):(42,b'Clerk')}

def bounds(ts):
    end=[0]*len(ts)
    for j in reversed(range(len(ts))):
        p=j+1
        for _ in range(ts[j].argument):p=end[p]
        end[j]=p
    assert end[0]==len(ts)
    return end

def check(bank,index,ts,counts,seen):
    end=bounds(ts)
    counts['programs']+=1
    counts['tokens']+=len(ts)
    for j,t in enumerate(ts):
        if t.opcode!=105:continue
        if t.value==b'talk':
            counts['talk']+=1
            assert t.argument in (1,2)
            assert all(u.value.isascii() for u in ts[j+1:end[j+1]]),(bank,index,j)
            if t.argument==1:continue
            arg=end[j+1]
            assert ts[arg].opcode==22 and ts[arg].argument==1
            if end[arg]!=arg+2 or ts[arg+1].opcode not in (90,92):
                assert all(u.value.isascii() for u in ts[arg+1:end[arg]]),(bank,index,j)
                counts['speaker_expression']+=1
                continue
            p=arg+1
            counts['speaker_literal']+=1
            key=(bank,index,p)
            label=ts[p].value
            if JAPANESE.search(label.decode('cp932')):
                assert label=='主人公'.encode('cp932'),key
                counts['player_reference']+=1
            if key in SITES:
                origin,expected=SITES[key]
                assert label==expected and ts[p].flags==1 and ts[p].source==p
                assert ts[j-7].value==b'bup_chr' and ts[j-5].source==origin
                seen.add(key)
        elif t.value in (b'caption',b'title',b'print',b'yes_no',b'set_txtchg') or t.value.startswith(b'select'):
            counts['display_calls']+=1
            for p in range(j+1,end[j]):
                u=ts[p]
                if u.opcode not in (90,92) or not JAPANESE.search(u.value.decode('cp932')):continue
                # Character property lookups supply name and numerical results.
                path=[z.value for z in ts[j+1:p] if z.value]
                assert t.value in (b'print',b'set_txtchg') and b'chr' in path
                assert path[-1] in (b'chr',b'param',b'cau_pram',b'best',b'flag'),(bank,index,p)
                counts['property_keys']+=1

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    counts=Counter()
    seen=set()
    baseline=load(WORK/'ui/build-0.1.52.json')['files']
    with OUT.open('rb') as f:
        entries=archive(f)
        for bank,n in BANKS.items():
            x=entries[bank]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            restored=bytearray(data[:4*n])
            for index,a,b in sections(data,bank):
                ts=parse(data[a:b],condition=bank==10181)
                check(bank,index,ts,counts,seen)
                if VERSION=='0.1.53' and bank in (10178,10180):
                    struct.pack_into('<I',restored,4*index,len(restored))
                    for (i,k,p),(origin,_) in SITES.items():
                        if (bank,index)==(i,k):
                            ts[p]=replace(ts[p],flags=129,source=origin,value=ts[origin].value)
                    restored.extend(encode(ts,{}))
            if VERSION=='0.1.53' and bank in (10178,10180):
                assert sha256(restored).hexdigest()==baseline[str(bank)]['sha256'],bank
    assert seen==SITES.keys()
    if args.write:dump(WORK.parent/'docs/compiled-display.json',dict(version=VERSION,counts=dict(counts),sites=sorted(seen)))
    print(dict(counts))

if __name__=='__main__':main()
