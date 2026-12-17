"""Build a local English opening movie, preserving MPEG-PS packet boundaries."""
from gpo import SRC, WORK, original, readat, dump, load, TR
import re, hashlib, subprocess
from pathlib import Path

OFFSETS=(4507648,2387003392)
SIZE=60555268
SHA='da7fa291e08e582f86effec5f9cd465c76cf67221d96538206ae8f67a7419242'
SEQ=b'\0\0\1\xb3'
PIC=b'\0\0\1\0'
GROUP=b'\0\0\1\xb8'
PREFIX=b'\0\0\1'


def video_ranges(data):
    i=0
    while i<len(data):
        assert data[i:i+3]==PREFIX
        code=data[i+3]
        if code==185:
            assert i+4==len(data)
            return
        if code==186:
            i+=14+(data[i+13]&7)
            continue
        end=i+6+int.from_bytes(data[i+4:i+6],'big')
        assert i<end<=len(data)
        if code==224:
            yield i+9+data[i+8],end
        i=end
    raise ValueError('Missing program end')


def chunks(data,token):
    starts=[m.start() for m in re.finditer(token,data)]
    starts[0]=0
    return [data[p:q] for p,q in zip(starts,starts[1:]+[len(data)])]


def encode(src,q,blank=False):
    labels=load(TR/'graphics/extra.en.json')
    first,second=labels['chapterTitles'][0].split()
    sub=labels['chapterSubtitles'][0]
    font=Path('C:/Windows/Fonts/arialbd.ttf')
    assert font.exists()
    def text(s,size,x,y):
        assert re.fullmatch('[a-zA-Z ]+',s)
        return (r"drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':"
                f"text='{s}':fontsize={size}:fontcolor=0x66686c:x={x}-tw/2:y={y}")
    filters=['trim=start_frame=2650:end_frame=2651','setpts=PTS-STARTPTS',
             'loop=loop=191:size=1:start=0','setpts=N*1001/30000/TB',
             'drawbox=x=318:y=55:w=78:h=141:color=0xfdfdfd:t=fill',
             'drawbox=x=266:y=380:w=242:h=30:color=0xfdfdfd:t=fill',
             text(first,25,357,93),text(second,25,357,121),text(sub,19,430,388),
             'fade=out:s=80:n=112','setsar=8/9','setfield=bff']
    if blank:
        filters+=['drawbox=color=white:t=fill','trim=end_frame=16']
    cmd=['ffmpeg','-v','error','-i',str(src),'-vf',','.join(filters),'-an',
         '-c:v','mpeg2video','-q:v',str(q),'-g','16','-bf','2',
         '-flags','+cgop+ildct+ilme','-sc_threshold','1000000000',
         '-aspect','4:3','-f','mpeg2video','pipe:1']
    return [chunks(g,PIC) for g in chunks(subprocess.check_output(cmd),SEQ)]


def replace(data,src):
    ranges=list(video_ranges(data))
    es=b''.join(data[a:b] for a,b in ranges)
    groups=chunks(es,SEQ)
    assert len(groups)==177 and es.count(PIC)==2805
    # On a still, zero-motion predictions repeat the decoded I picture.
    # Verify the resulting 80 identical frames separately after decoding.
    still=encode(src,3,True)[0]
    encodes=[encode(src,q) for q in (3,4,5,6,8,10,12)]
    for j in range(12):
        old=chunks(groups[j-13],PIC)
        assert len(old)==16
        for candidate in encodes:
            frames=candidate[j].copy()
            if j<5:
                frames[1:]=still[1:]
            if len(frames[0])+64<=len(old[0]) and all(len(a)<=len(b) for a,b in zip(frames,old,strict=True)):
                break
        else:
            raise ValueError(f'GOP {j} exceeds original capacity')
        head=bytearray(frames[0])
        # Keep original rate, VBV buffer size and GOP clock. The new encoder
        # uses default matrices, so retain its two matrix flags.
        assert head[4:8]==old[0][4:8] and head[11]&3==0
        head[8:12]=old[0][8:11]+bytes([old[0][11]&252])
        p=head.index(GROUP)
        q=old[0].index(GROUP)
        assert head[p+7]&64 and old[0][q+7]&64
        # The original includes a 64-byte intra matrix. Use MPEG zero stuffing
        # before the display extension so picture starts keep their PES offsets.
        assert q-p==64 and head[p-12:p-8]==old[0][q-12:q-8]==PREFIX+b'\xb5'
        head[p-12:p+8]=bytes(64)+old[0][q-12:q+8]
        frames[0]=bytes(head)
        for a,b in zip(frames,old,strict=True):
            p,q=a.index(PIC)+4,b.index(PIC)+4
            assert int.from_bytes(a[p:p+2],'big')>>3==int.from_bytes(b[q:q+2],'big')>>3
        groups[j-13]=b''.join(a.ljust(len(b),b'\0') for a,b in zip(frames,old,strict=True))
    video=b''.join(groups)
    assert len(video)==len(es)
    out=bytearray(data)
    p=0
    for a,b in ranges:
        out[a:b]=video[p:p+b-a]
        p+=b-a
    assert list(video_ranges(out))==ranges
    return bytes(out)


def decoded(path):
    frames=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
                                    '-f','framemd5','-']).splitlines()
    return [line for line in frames if not line.startswith(b'#')]


def timing(path):
    return subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'packet=pts,dts,size,pos,flags:stream=codec_name,width,height,field_order,display_aspect_ratio',
        '-of','compact',str(path)])


def check_fade(path):
    # Sample flat areas clear of the letters and the wing edges.
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
        '-vf','trim=start_frame=2604:end_frame=2796','-pix_fmt','yuv420p',
        '-f','rawvideo','pipe:1'])
    stride=720*480*3//2
    assert len(raw)==192*stride
    samples=[tuple(raw[p+720*y+x] for x,y in ((100,60),(350,60),(100,407),(270,407)))
             for p in range(0,len(raw),stride)]
    assert all(s==(233,)*4 for s in samples[:80])
    errors=[max(abs(a-b) for a,b in zip(row[::2],row[1::2])) for row in samples]
    assert max(errors)<=2 and max(samples[-1])<=20
    return dict(still_luma=233,frames=len(samples),max_sample_difference=max(errors))


def verify(src,out):
    before,after=src.read_bytes(),out.read_bytes()
    assert len(before)==len(after)==SIZE
    assert hashlib.sha256(before).hexdigest()==SHA
    assert list(video_ranges(before))==list(video_ranges(after))
    cursor=0
    for a,b in video_ranges(before):
        assert before[cursor:a]==after[cursor:a]
        cursor=b
    assert before[cursor:]==after[cursor:]
    assert timing(src)==timing(out)
    old,new=decoded(src),decoded(out)
    assert len(old)==len(new)==2805
    assert old[:2604]==new[:2604] and old[2796:]==new[2796:]
    assert len({line.split()[-1] for line in new[2604:2684]})==1
    return dict(frames=len(new),first_frame=2604,end_exclusive=2796,fade=check_fade(out),
                original_sha256=SHA,english_sha256=hashlib.sha256(after).hexdigest(),
                offsets=OFFSETS,size=SIZE,video_packets=len(list(video_ranges(before))))


def patches():
    src=SRC/'demo60.mpg'
    out=SRC/'demo60-en.mpg'
    with original().open('rb') as f:
        data=readat(f,OFFSETS[0],SIZE)
        assert hashlib.sha256(data).hexdigest()==SHA and readat(f,OFFSETS[1],SIZE)==data
    # Provide ffmpeg with an independent input on every build.
    import tempfile
    with tempfile.TemporaryDirectory(dir=SRC) as tmp:
        src=Path(tmp)/src.name
        out=Path(tmp)/out.name
        src.write_bytes(data)
        result=replace(data,src)
        out.write_bytes(result)
        verify(src,out)
    return dict.fromkeys(OFFSETS,result)


if __name__=='__main__':
    from build import OUT,VERSION
    import tempfile
    with OUT.open('rb') as disc, tempfile.TemporaryDirectory(dir=SRC) as tmp:
        data=readat(disc,OFFSETS[0],SIZE)
        assert data==readat(disc,OFFSETS[1],SIZE)
        src,out=Path(tmp)/'source.mpg',Path(tmp)/'installed.mpg'
        with original().open('rb') as f:
            src.write_bytes(readat(f,OFFSETS[0],SIZE))
        out.write_bytes(data)
        report=verify(src,out)
        dump(WORK/'ui/movie-title.json',dict(version=VERSION,**report))
        print(report)
