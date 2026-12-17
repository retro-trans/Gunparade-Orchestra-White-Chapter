"""Localize the nested TIM2 sheets in HANGER.BIN without moving its records."""
import re
import struct
from ui_font import Atlas,validate,slot,load,dump,WORK,TR,LABELS

def generate():
    data=bytearray(slot(10964))
    pos=[m.start() for m in re.finditer(b'TIM2',data)]
    assert len(pos)==46 and pos[0]==80
    sheets={}
    for j,p in enumerate(pos):
        h=p+(128 if data[p+5] else 16)
        end=h+struct.unpack_from('<I',data,h)[0]
        assert end<=(pos+[len(data)])[j+1]
        if j in (1,5,7,11,12,14):
            sheets[j]=Atlas(j,embedded=bytes(data[p:end]))
    t=load(TR/'graphics/hangar-pack.en.json')
    jp=load(WORK/'ui/hangar-pack-terms.json')
    assert {k:len(v) for k,v in t.items()}=={k:len(v) for k,v in jp.items()}
    for i,style in [(1,'white'),(5,'inactive')]:
        for j,s in enumerate(t['roles']):
            sheets[i].put(s,12,24*j+2,34,19,0,style,center=True)
    a=sheets[7]
    for j,(s,w) in enumerate(zip(t['fields'],[55,73,73,90,55,73,54,55,55,55,46,46,109],strict=True)):
        a.put(s,0,20*j,w,20,0)
    for j,(s,w) in enumerate(zip(t['actions'],[38]*6+[54,74,74,38],strict=True)):
        a.put(s,90,20*j,w,20,0)
    assert all(k%a.w<144 for k in a.changed if k//a.w<140)
    for x,w,s in zip([96,158],[42,61],t['cost'],strict=True):
        sheets[11].put(s,x,0,w,22,0)
    labels=load(LABELS)
    assert sheets[12].src==slot(9312) and sheets[14].src==slot(2199)
    for j in range(6):
        sheets[12].put(labels['rank'],0,j*18,27,18,0,'rank')
    labels=load(TR/'graphics/extra.en.json')
    assert labels['roles']==t['roles']
    for j,s in enumerate(labels['hospital'][:3]):
        for y,word in zip([8,30],s.split(),strict=True):
            sheets[14].put(word,j*60+2,y,56,22,0,'hospital',center=True)
    sheets[14].put(labels['hospital'][3],185,17,50,23,0,'dead',center=True)
    for j,a in sheets.items():
        encoded=a.encode()
        validate(a,encoded)
        data[pos[j]:pos[j]+len(encoded)]=encoded
    return bytes(data),sheets

if __name__=='__main__':
    from build import original,archive,payload,unpack
    data,sheets=generate()
    with original().open('rb') as f:x=archive(f)[10964]
    assert unpack(payload(x,data),x)==data
    dump(WORK/'ui/hangar-pack-preview.json',{str(i):a.regions for i,a in sheets.items()})
    print(x.name,len(sheets),sum(len(a.regions) for a in sheets.values()),x.stored)
