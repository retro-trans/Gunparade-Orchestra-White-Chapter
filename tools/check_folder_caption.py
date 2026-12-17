"""Verify that the only change to D-05 since 0.1.50 is one narration page."""
import hashlib
from build import OUT,archive,DATA,readat,unpack,load,WORK,VERSION,late_text

def main():
    with OUT.open('rb') as f:
        x=archive(f)[11024]
        assert x.name=='D-05.TXT' and x.stored==2048 and not x.blocks
        script=unpack(readat(f,DATA+x.offset,x.stored),x)
    text=late_text.folder_text(VERSION)
    page=b'\t'+text.encode('ascii')+b'\r\n\r\n'
    assert script.count(page)==1
    left,right=script.split(page)
    assert left.endswith(b'showpopup 20\r\nwait 60\r\nhidepopup 20\r\n\r\n')
    assert right.startswith(b'lipsync 0\r\nbustup ') and b'Clerk' in right
    old=load(WORK/'ui/build-0.1.50.json')['files']['11024']
    assert hashlib.sha256(left+right).hexdigest()==old['sha256']
    print('D-05 verified against 0.1.50, one narration page added')

if __name__=='__main__':main()
