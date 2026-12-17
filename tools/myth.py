"""Localized Myth cutscenes. Keep script operands in their native spelling."""
import re
from gpo import WORK,load
from font import DBX_SPACE

DEMOS={11064,11065,11066,11067,11069,11070,11071}
ENDINGS={11069:7,11071:4}
OPERANDS={'[player]':'[主人公]','{quest}':'{探し物,0}'}

def render(source,text):
    assert not source.startswith(('goto ',':','bustup','blackfade','【[')),source
    assert '\r' not in text and '\n' not in text
    if source.startswith('【'):
        assert source.endswith('】') and re.fullmatch(r'@[A-Za-z. -]+',text)
        return '【'+text[1:]+'】'
    assert not text.startswith(('@',';',':'))
    for key,native in OPERANDS.items():
        assert source.count(native)==text.count(key),(source,text)
        text=text.replace(key,native)
    assert re.findall(r'\[.*?\]|\{.*?\}',source)==re.findall(r'\[.*?\]|\{.*?\}',text)
    return text

def expanded(text):
    return text.replace('[player]',chr(0x3000)*7).replace('{quest}',chr(0x3000)*6)

def engine_title(en):
    # The ending interpreter treats a space as the end of a goto operand.
    assert en.isascii() and chr(DBX_SPACE) not in en
    key=en.replace(' ',chr(DBX_SPACE))
    assert key.split()==[key]
    return key

def link_endings(i,script):
    # Like the eight relative/partner labels in the original, adjacent labels
    # lead to the same passage. Keep the native label for older saves.
    assert script.count('goto {探し物,0}'.encode('cp932'))==1
    titles=load(WORK/'glossary/terms.json')['questTitles']
    n=0
    for jp,en in titles.items():
        label=b'\n:'+jp.encode('cp932')+b'\r\n'
        if label not in script:continue
        alias=b':'+engine_title(en).encode('ascii')+b'\r\n'
        assert script.count(label)==1 and alias not in script
        script=script.replace(label,label+alias)
        n+=1
    assert n==ENDINGS[i],(i,n)
    return script
