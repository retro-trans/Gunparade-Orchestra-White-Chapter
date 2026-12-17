"""Rendering for terminal screens and story scripts after GT."""
import re
import myth
from gpo import TR,WORK,load

def folder_text(version):
    if version=='0.1.51':
        return 'The folder reads "Fallen Personnel Bulletin."'
    text,=load(TR/'graphics/folder-caption.en.json')
    return text

def folder_caption(scene,small,large,version):
    """Use an unvoiced narration page after the timed D-05 folder close-up."""
    spec=load(WORK/'ui/folder-caption-terms.json')
    assert (spec['texture'],spec['script'])==(326,11024)
    text=folder_text(version)
    assert text.isascii() and text.isprintable() and text.strip()==text
    for widths in (small,large):
        assert 0<sum(widths[ord(c)-32] for c in text)<=480
    anchor=b'showpopup 20\r\nwait 60\r\n'+spec['anchor'].encode('ascii')+b'\r\n\r\n'
    assert scene.count(b'loadpopup d05_cut')==1
    assert scene.count(anchor+b'lipsync 0')==1
    page=b'\t'+text.encode('ascii')+b'\r\n\r\n'
    return scene.replace(anchor,anchor+page)

TERMINALS = {10971,11013,11015,11017}
SCENES = {10966,10969,11024,11050,11054,11058,11060,11117}
MEMBERS = TERMINALS | SCENES

def render(key, source, text):
    member = int(key[:5])
    assert member in MEMBERS and not re.search(r'[\r\n\t]',text),key
    if member in TERMINALS:
        assert re.findall(r'\|+',source)==re.findall(r'\|+',text),key
        assert source.count('%s')==text.count('%s') and '~' not in text,key
        if key=='10971:00000b':
            assert text.startswith('||Omega ')
            return text.replace('Omega','Ω',1)
        if key=='11015:0001b7':
            assert text.startswith('omega:\\>omega ')
            return text.replace('omega','ω')
        return text
    if source.startswith('【'):
        return myth.render(source,text)
    token = {11050:'{戦死者,0}',11060:'{軍事裁判,0}'}.get(member)
    if token:
        assert source.count(token)==text.count('{name}'),key
        text=text.replace('{name}',token)
    assert re.findall(r'\{.*?\}',source)==re.findall(r'\{.*?\}',text),key
    assert text.count('~')<=2 and ('~' not in text or token),key
    assert all(line and line==line.strip() for line in text.split('~')),key
    return text.replace('~','\r\n\t')

def preview(rendered):
    text = re.sub(r'\{(?:戦死者|軍事裁判),0\}',chr(0x3000)*7,rendered)
    return text.replace('\r\n\t','\n').replace('|','').replace('%s','88888')
