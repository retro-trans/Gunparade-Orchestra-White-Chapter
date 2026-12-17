"""Test caption rendering with a disposable biography background alias."""
import argparse
import hashlib
import shutil,zipfile,struct
from build import DATA,OUT,SRC,VERSION,WORK,archive,load,payload,readat,unpack,TABLE

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--state',required=True)
    args=parser.parse_args()
    assert VERSION in ('0.1.51','0.1.52')
    target=SRC/f'popup-preview-{VERSION}.iso'
    meta=load(WORK/'ui'/f'build-{VERSION}.json')['files']
    with OUT.open('rb') as f:
        entries=archive(f)
        table=readat(f,TABLE,474256)
        def member(i):
            x=entries[i]
            data=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert hashlib.sha256(data).hexdigest()==meta[str(i)]['sha256']
            return data
        bio=member(11022)
        folder=member(11024)
        assert entries[326].name=='D05_CUT.TM2'
    start=bio[:bio.index(b'goto [')]
    back=b'blackfade 127,0\r\nimage d-04/d04_bg.tm2\r\nblackfade 0,8\r\n'
    page=folder[folder.index(b'showpopup'):folder.index(b'lipsync')]
    assert b'fallen personnel bulletin' in page.lower()
    from build import TR
    text,=load(TR/'graphics/folder-caption.en.json')
    body=start+back+b'wait 60\r\n\t'+text.encode('ascii')+b'\r\n\r\nquit\r\n'
    gap=len(bio)-len(body)
    assert gap>0
    data=body+b';\r\n'*(gap//3)+b' '*(gap%3)
    x=entries[11022]
    raw=payload(x,data)
    assert len(data)==x.length and len(raw)==x.stored and unpack(raw,x)==data
    print(target,len(body),len(raw))
    if not args.write:return
    if target.exists():
        assert not target.samefile(OUT) and target.stat().st_nlink==1
        with target.open('rb') as f:
            assert readat(f,TABLE,len(table))==table
            prior=unpack(readat(f,DATA+x.offset,x.stored),x)
            assert prior.startswith(start+back) and b'fallen personnel bulletin' in prior.lower()
    else:
        with OUT.open('rb') as src,target.open('xb') as dest:
            shutil.copyfileobj(src,dest,4*1024*1024)
    with target.open('r+b') as dest:
        dest.seek(DATA+x.offset)
        dest.write(raw)
    assert target.stat().st_size==OUT.stat().st_size
    with target.open('rb') as f:
        assert unpack(readat(f,DATA+x.offset,x.stored),x)==data
    state=WORK/'emulator/states'/args.state
    assert state.parent==WORK/'emulator/states' and state.name.startswith('v0151_preview_date3_')
    with zipfile.ZipFile(state) as z:
        ram=bytearray(z.read('eeMemory.bin'))
        old=load(WORK/'ui/build-0.1.51.json')['files']
        assert old.keys()==meta.keys()
        assert {k for k in old if old[k]!=meta[k]}<={'11020','11024'}
        original_table=bytearray(table)
        for i in (11020,11024):
            struct.pack_into('<I',original_table,entries[i].toc+12,old[str(i)]['length'])
        assert ram.count(original_table)==1 and b'loadpopup d05_cut' not in ram
        base=ram.index(original_table)
        ram[base:base+len(table)]=table
        off=base+entries[11023].toc+6
        pos=entries[326].toc+6
        ram[off:off+14]=table[pos:pos+14]
        dest=target.with_suffix('.326.p2s')
        if dest.exists():
            with zipfile.ZipFile(dest) as test:
                assert test.read('eeMemory.bin')==ram
            return
        with zipfile.ZipFile(dest,'x') as out:
            for e in z.infolist():
                out.writestr(e,ram if e.filename=='eeMemory.bin' else z.read(e))
        print(dest)

if __name__=='__main__':main()
