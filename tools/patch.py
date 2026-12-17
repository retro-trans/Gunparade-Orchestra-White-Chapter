"""Generate a new local xdelta and stream-verify it. No ISO or patch deletion."""
from gpo import *
import subprocess
from build import OUT,VERSION
XD=WORK/'bin/xdelta3.exe'
def digest(src):
    with src.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(path,target):
    with subprocess.Popen([XD,'-d','-c','-s',original(),path],stdout=subprocess.PIPE) as p:
        checksum=hashlib.file_digest(p.stdout,'sha256').hexdigest()
        if p.wait():raise RuntimeError('Decode failed')
    if checksum!=digest(target):raise ValueError('Decoded ISO mismatch')
    print('Verified',target.name,checksum,flush=True)
    return checksum
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    patch=OUT.with_suffix('.xdelta')
    assert original().stat().st_size==OUT.stat().st_size
    staged=patch.with_suffix('.xdelta.partial')
    cmd=[XD,'-e','-1','-s',original(),OUT,staged]
    print(subprocess.list2cmdline(cmd),flush=True)
    if args.write:
        for path in (patch,staged):
            if path.exists():raise FileExistsError(path)
        subprocess.run(cmd,check=True)
        verify(staged,OUT)
        staged.rename(patch)
    elif args.verify:verify(patch,OUT)
