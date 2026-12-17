"""Preview reviewed English in the Initial Cast panel. Start on Ami."""
from debug import *
# Static for the documented cold-boot route. Abort on any mismatch.
AMI='横山　亜美'.encode('cp932')
SARA='石田　咲良'.encode('cp932')
def checked(link,old):
    if link.read(CAST_NAME,10)!=AMI:raise RuntimeError('Expected Ami in Initial Cast')
    for addr,ptr in PROFILES.items():
        if link.read(addr-8,12)!=struct.pack('<III',0x121,len(old),ptr) or link.read(ptr,len(old)+1)!=old+b'\0':
            raise RuntimeError('Profile data changed. Load the documented Ami state.')
def put(link,old,new):
    checked(link,old)
    cmds=[]
    for addr,ptr in PROFILES.items():
        for i,c in enumerate((new+b'\0').ljust(max(len(old),len(new))+1,b'\0')):
            cmds.append(struct.pack('<BIB',4,ptr+i,c))
        cmds.append(packet(6,addr-4,len(new)))
    link.cmd(b''.join(cmds))
def main():
    global CAST_NAME, PROFILES
    p=argparse.ArgumentParser()
    p.add_argument('ids',nargs='+')
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    translations={k:v for x in TR.glob('*.en.json') for k,v in load(x).items()}
    old=translations['11247:000464'].encode('ascii')
    text='\\n'.join(translations[k].strip('<>').removesuffix('▽') for k in args.ids)
    lines=text.split('\\n')
    metrics=load(WORK/'ui'/f'build-{VERSION}.json')['metrics'][1]
    if len(lines)>3 or not all(' '<=c<='~' and c not in '%<>' for c in text):raise ValueError('Plain text only, up to three lines')
    widths=[sum(metrics[ord(c)-32] for c in line) for line in lines]
    if max(widths)>550 or len(text)>len(old):raise ValueError('Preview would overflow')
    print(widths,text)
    link=Link()
    link.check()
    # Layouts observed across cold boots. Verify the selection and all
    # three string descriptors and payloads before permitting a data swap.
    offsets=[d for d in CAST_SHIFTS if link.read(CAST_NAME+d,10)==AMI]
    if not offsets and link.read(0x18978f1,10)==AMI:
        # Alternate allocation observed on 0.1.85. Descriptors moved independently.
        CAST_NAME=0x18978f1
        PROFILES={0x18e1d78:0x18e0a00,0x18e4618:0x18e1590,0x18e7308:0x18e7590}
    else:
        if len(offsets)!=1:raise RuntimeError('Expected a unique Ami selection in Initial Cast')
        shift=offsets[0]
        CAST_NAME+=shift
        PROFILES={k+shift:v+shift for k,v in PROFILES.items()}
    checked(link,old)
    if not args.apply:return
    new=text.encode('ascii')
    put(link,old,new)
    try:
        link.press('left',5)
        time.sleep(.7)
        if link.read(CAST_NAME,10)!=SARA:raise RuntimeError('Unexpected cast selection')
        link.save('preview_'+args.ids[0].replace(':','_'))
    finally:
        if link.read(CAST_NAME,10)==SARA:
            link.press('right',5)
            time.sleep(.7)
        put(link,new,old)
        checked(link,old)
if __name__=='__main__':main()
