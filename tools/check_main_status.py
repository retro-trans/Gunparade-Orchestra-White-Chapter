"""Link the ten main status help captures to installed and resident English text."""
import re
from zipfile import ZipFile
from build import WORK,TR,OUT,archive,readat,DATA,unpack,load,dump

def main():
    with OUT.open('rb') as disc:
        entry=archive(disc)[9310]
        data=unpack(readat(disc,DATA+entry.offset,entry.stored),entry)
    rows=dict(re.findall(rb'h\d+\s+"([^"]+)"\s*,\s*"([^"]*)"',data))
    export=load(TR/'status-help.en.json')
    ui=WORK/'ui'
    def capture(tag):
        path,=(ui/'runs').glob('v0172_'+tag+'_*/screen.png')
        return path.relative_to(ui).as_posix()
    result=dict(version='0.1.72',panel_xywh=[310,133,310,291],tabs={},help=[])
    for label,tag in zip(['Main','Sub','Skills','Medals','Items'],['statsmain','statssub','statsprev','statsprev2','statsprev3']):
        result['tabs'][label]=capture(tag)
    ids=list(export)
    for j,title in enumerate(['Stamina','Energy','Morale','Athletics','Military Affairs','World Affairs','Gossip','History','Charm','Dexterity','Stamina']):
        key=next(k for k in ids if export[k]==title)
        body=ids[ids.index(key)+1]
        text=rows[title.encode()].replace(b'\\n',b'\n')
        assert text.replace(b'\n',b' ').decode()==export[body].replace('\\n',' ').replace('\n',' ')
        tag='staminafull' if not j else 'mainhelp'+str(j+1)
        path=capture(tag)
        state=WORK/'emulator/states'/(path.split('/')[1]+'.p2s')
        with ZipFile(state) as z:
            ram=z.read('eeMemory.bin')
        assert text.replace(b'\n',b'') in ram,tag
        result['help'].append(dict(title=title,body=body,screen=path))
    dump(ui/'main-status-0.1.72.json',result)
    print('Verified 10 help bodies and wraparound, indexed 5 tabs')
if __name__=='__main__':
    main()
