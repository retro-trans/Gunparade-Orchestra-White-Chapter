"""Portable PCSX2 controller and offline .p2s inspector for SCPS-15104."""
import socket,time,subprocess,sys,os,zipfile,datetime,shutil,re
from build import OUT,VERSION
from font import *
sys.path.insert(0,str(WORK/'bin/python'))
import psutil
EMU=WORK/'emulator/pcsx2'
APP=EMU/'pcsx2-qt.exe'
PORT=int(os.environ.get('GPO_PINE_PORT','28514'))
STATES=WORK/'emulator/states'
BUTTONS=dict(select=0x100,start=0x800,up=0x1000,right=0x2000,down=0x4000,left=0x8000,
             l2=1,r2=2,l1=4,r1=8,triangle=16,circle=32,cross=64,square=128)
def own():
    return [p for p in psutil.process_iter(['name','exe']) if p.info['exe'] and Path(p.info['exe'])==APP]
def stop():
    for p in own():
        if Path(p.exe())==APP:
            p.terminate()
            p.wait(15)
def start(iso,state=None):
    if own():raise RuntimeError('Stop project PCSX2 before starting again')
    with socket.socket() as s:s.bind(('127.0.0.1',PORT))
    config=EMU/'inis/PCSX2.ini'
    ini=config.read_text(encoding='utf-8-sig')
    for key,value in dict(OutputVolume=0,FastForwardVolume=0,StandardVolume=0,OutputMuted='true',
                          EnablePINE='true',PINESlot=PORT,PauseOnFocusLoss='false').items():
        ini,count=re.subn('(?m)^'+key+r' *=.*$',f'{key} = {value}',ini)
        if count!=1:raise ValueError('Bad config '+key)
    config.write_text(ini,encoding='utf8')
    args=['-statefile',str(state.resolve(strict=True))] if state else ['-fastboot']
    subprocess.Popen([str(APP),'-batch','-nofullscreen',*args,'--',str(iso.resolve(strict=True))],
        cwd=EMU,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
        creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP)
def packet(op,*values):
    return struct.pack('<B'+'I'*len(values),op,*values)
class Link:
    def __init__(self):
        procs=own()
        if len(procs)!=1 or not any(c.status=='LISTEN' and c.laddr.port==PORT for c in procs[0].net_connections('tcp')):
            raise RuntimeError('No project listener')
        self.s=socket.create_connection(('127.0.0.1',PORT),timeout=10)
        if self.cmd(packet(12))[4:].rstrip(b'\0')!=b'SCPS-15104':raise RuntimeError('Wrong disc')
    def recv(self,n):
        data=bytearray()
        while len(data)<n:
            part=self.s.recv(n-len(data))
            if not part:raise EOFError()
            data.extend(part)
        return data
    def cmd(self,data):
        self.s.sendall(struct.pack('<I',4+len(data))+data)
        n=struct.unpack('<I',self.recv(4))[0]
        if not 5<=n<=1<<20:raise RuntimeError(n)
        r=self.recv(n-4)
        if r[0]:raise RuntimeError('PINE error')
        return bytes(r[1:])
    def read(self,a,n):
        assert 0<=a<=a+n<=EE_SIZE
        first=a&~7
        return b''.join(self.cmd(b''.join(packet(3,x) for x in range(p,min(p+2048,a+n),8)))
                        for p in range(first,a+n,2048))[a-first:a-first+n]
    def check(self):
        if self.read(PAD_SITE,4)!=struct.pack('<I',jump(PAD)):raise RuntimeError('Use the --debug build')
    def state(self):
        self.check()
        return struct.unpack('<III',self.read(POLL,12))
    def press(self,names,frames):
        self.check()
        mask=0
        keys=names.split('+')
        axes=[n for n in keys if n.startswith('ls_')]
        if axes:
            from stick_test import SITE,TEST,stick_mask
            if self.read(SITE,len(TEST))!=TEST:
                raise RuntimeError('Use a separate stick_test.py state for analog input')
            mask=stick_mask(axes)
        for name in keys:
            if name not in axes:mask|=BUTTONS[name]
        try:
            self.cmd(packet(6,CONTROL,mask))
            t=time.monotonic()
            base=self.state()[0]
            while (self.state()[0]-base)&0xffffffff<frames:
                if time.monotonic()-t>15:raise TimeoutError('pad poll stopped')
                time.sleep(.004)
        finally:self.cmd(packet(6,CONTROL,0))
        time.sleep(.15)
    def save(self,name,version=VERSION,*,screen_only=False):
        if not re.fullmatch(r'0\.\d+\.\d+',version):raise ValueError(version)
        if not re.fullmatch('[a-zA-Z0-9_-]+',name):raise ValueError(name)
        base='v'+version.replace('.','')+'_'+name+'_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        dest=STATES/(base+'.p2s')
        def snapshots():
            return (EMU/'sstates').glob('SCPS-15104*.09.p2s')
        previous={p:p.stat().st_mtime_ns for p in snapshots()}
        self.cmd(bytes([9,9]))
        for _ in range(150):
            time.sleep(.1)
            for p in snapshots():
                if p.stat().st_mtime_ns==previous.get(p):continue
                try:
                    with zipfile.ZipFile(p) as z:img=z.read('Screenshot.png')
                except KeyError:
                    raise RuntimeError('The emulator has no frame yet. Wait for the game to render and retry.') from None
                except (OSError,zipfile.BadZipFile):continue
                if not screen_only:shutil.copyfile(p,dest)
                folder=WORK/'ui/runs'/base
                folder.mkdir(parents=True)
                (folder/'screen.png').write_bytes(img)
                print(folder if screen_only else f'{dest} {folder}')
                return folder
        raise TimeoutError('No state file')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['status','start','stop','press','snap','inspect','diff','read','trace','reset'])
    p.add_argument('args',nargs='*')
    p.add_argument('--iso',type=Path,default=OUT)
    p.add_argument('--state',type=Path)
    p.add_argument('--frames',type=int,default=5)
    p.add_argument('--screen-only',action='store_true',help='Do not archive a separate state for this screenshot')
    p.add_argument('--label-version',default=VERSION,help='snapshot version if testing an older build')
    p.add_argument('--at-poll',type=int,help='wait until this absolute poll counter for snap')
    p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    if a.action in ('start','stop','press','snap','reset') and not a.apply:
        print('preview',APP,a.action,a.args,a.iso,PORT,a.label_version,a.at_poll)
        return
    if a.action=='start':return start(a.iso,a.state)
    if a.action=='stop':return stop()
    if a.action in ('inspect','diff'):
        with zipfile.ZipFile(a.args[0]) as z:
            if a.action=='inspect':
                for i in z.infolist():print(i.filename,i.file_size)
                return
            ram=z.read('eeMemory.bin')
        with zipfile.ZipFile(a.args[1]) as z:other=z.read('eeMemory.bin')
        lo,hi=[int(s,0) for s in a.args[2:4]]
        assert 0<=lo<hi<=min(len(ram),len(other))
        for i in range(lo,hi,4):
            if ram[i:i+4]!=other[i:i+4]:print(hex(i),ram[i:i+4].hex(),other[i:i+4].hex())
        return
    if a.action=='status' and not own():return print('stopped')
    link=Link()
    if a.action=='status':print('SCPS-15104',link.cmd(packet(8))[4:],link.state())
    if a.action=='reset':link.check();link.cmd(packet(6,CONTROL,0))
    if a.action=='press':
        for button in a.args:link.press(button,a.frames)
    if a.action=='snap':
        if a.at_poll is not None:
            until=time.monotonic()+600
            while link.state()[0]<a.at_poll:
                if time.monotonic()>until:raise TimeoutError('Missed target poll')
                time.sleep(.03)
        link.save(a.args[0],a.label_version,screen_only=a.screen_only)
    if a.action=='read':print(link.read(*[int(s,0) for s in a.args]).hex(' '))
    if a.action=='trace':
        for i in range(a.frames):
            count,mask,pad=link.state()
            print(count,hex(mask),hex(pad),link.read(pad,22).hex() if pad else '')
            time.sleep(1/60)
if __name__=='__main__':main()
