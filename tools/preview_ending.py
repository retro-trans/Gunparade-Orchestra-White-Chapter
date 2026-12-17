"""Route the biography scene to a localized ending on a disposable test ISO."""
import argparse
import hashlib
import shutil
from build import DATA,OUT,SRC,VERSION,WORK,archive,load,myth,payload,readat,unpack

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',choices=tuple(myth.ENDINGS),type=int,default=11069)
    parser.add_argument('--title',default='a Genju foe')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    target=SRC/'ending-test.iso'
    meta=load(WORK/'ui'/f'build-{VERSION}.json')
    with OUT.open('rb') as f:
        entries=archive(f)
        def member(i):
            x=entries[i]
            d=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(d).hexdigest()==meta['files'][str(i)]['sha256']
            return d
        bio=member(11022)
        end=member(args.scene)
    assert args.title in load(WORK/'glossary/terms.json')['questTitles'].values()
    label=myth.engine_title(args.title).encode('ascii')
    assert end.count(b'\n:'+label+b'\r\n')==1
    # A fixed operand exercises label parsing without requiring a story unlock.
    # Retain the full label list, including 'a hero' before 'a Genju foe'.
    jump='goto {探し物,0}'.encode('cp932')
    assert end.count(jump)==1
    body=end[end.index(b'image black'):].replace(jump,b'blackfade 0,8\r\ngoto '+label)
    test=bio[:bio.index(b'goto [')]+body
    # Match the exact original decoded length so the calendar capture's
    # cached resource table also applies. Padding lies after the quit command.
    gap=len(bio)-len(test)
    assert gap>0 and b'\r\nquit' in test
    test+=(b';\r\n'*(gap//3))+b' '*(gap%3)
    slot=entries[11022]
    packed=payload(slot,test)
    assert len(test)==slot.length and len(packed)==slot.stored and unpack(packed,slot)==test
    print('Preview',VERSION,slot.name,'<-',entries[args.scene].name,args.title,
          len(test),'decoded bytes',len(packed),'stored',target)
    print(test[:190])
    if args.write:
        with OUT.open('rb') as f,target.open('xb') as dest:
            shutil.copyfileobj(f,dest,4*1024*1024)
            dest.seek(DATA+slot.offset)
            dest.write(packed)
        assert OUT.stat().st_size==target.stat().st_size
        with target.open('rb') as f:
            assert unpack(readat(f,DATA+slot.offset,slot.stored),slot)==test
        print('Verified diagnostic biography override',target)

if __name__=='__main__':main()
