"""Verify installed free-mode logs and optionally compare the 0.1.73 changes."""
import argparse
import hashlib
from build import MAIN,OUT,TR,load,readat,original
from free_ui import fixed_slot,string,NOTICES

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--compare-72',action='store_true')
    args=parser.parse_args()
    previous={0xbe980:'Before 10 AM: Scallop Shop, bowling, fine dining\n',
              0xbe9d0:'4 PM+: cafeteria, park, graves\n',
              0xbe9f0:'12 AM+: fast food, scallops, bowling, dining, karaoke\n',
              0xbea60:'Losing: Scallop Shop\n'}
    offset,size=MAIN['OVL_FREE.BIN']
    with original().open('rb') as src:
        base=readat(src,offset,size)
    export=load(TR/'scripts/free-log.en.json')
    assert len(export)==93
    with OUT.open('rb') as f:
        data=readat(f,offset,size)
        for key,value in export.items():
            p=int(key.split(':')[1],16)
            assert key.startswith('free:') and p in NOTICES
            expected=fixed_slot(base,p,value.encode('ascii'))
            assert data[p:p+len(expected)]==expected,key
        print('Verified all 93 free-mode log fields')
        for p in previous:
            name=b'Cemetery' if p==0xbe9d0 else b'Hotateya'
            assert name in string(data,p) and string(data,p).endswith(b'\n')
        if args.compare_72:
            restored=bytearray(data)
            for p,old in previous.items():
                end=p+(len(string(base,p))//8+1)*8
                expected=old.encode().ljust(end-p,b'\0')
                assert data[p:end]!=expected
                restored[p:end]=expected
            count=sum(a!=b for a,b in zip(data,restored))
            # The shorter losing-state message also clears three nonzero
            # bytes beyond the original Japanese string's terminator.
            assert count==87,count
            f.seek(0)
            digest=hashlib.sha256(f.read(offset))
            digest.update(restored)
            f.seek(offset+size)
            for chunk in iter(lambda:f.read(8<<20),b''):
                digest.update(chunk)
            assert digest.hexdigest()=='c466be99d577ba7da4de1bb013578acfd424f39d00486cba9cece14104e08e52'
            print('Restoring 87 bytes reproduced the verified 0.1.72 disc hash')

if __name__=='__main__':
    main()
