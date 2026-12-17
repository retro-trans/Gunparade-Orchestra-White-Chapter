"""Local translation memory for review only. No writes to the build inputs."""
from gpo import *
import os,sys,re,unicodedata,time
TOK=re.compile(r'(%[0-9]{3}[A-Za-z]|%[-+0-9.]*[a-zA-Z%]|<[\w.-]+>|[<>▽▼△▲◆■●○★☆※]|\\[a-zA-Z]|\r\n|\n|\r|\t|\u3000+)'.replace(r'[\w.-]',r'[a-zA-Z0-9_.-]'))
LANG=re.compile('[ぁ-ヿ一-龠ｦ-ﾝ]')
def pieces(s):
    return TOK.split(s)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--cpu',action='store_true')
    args=parser.parse_args()
    sys.path.insert(0,str(WORK/'bin/python'))
    os.environ['PATH']=str(WORK/'bin')+os.pathsep+os.environ['PATH']
    import sentencepiece as sp,ctranslate2 as ct
    md=WORK/'models'
    tok=sp.SentencePieceProcessor(model_file=str(md/'spm.ja.nopretok.model'))
    decoder=sp.SentencePieceProcessor(model_file=str(md/'spm.en.nopretok.model'))
    model=ct.Translator(str(md),device='cpu' if args.cpu else 'cuda',compute_type='int8' if args.cpu else 'int8_float16',intra_threads=6)
    rows=load(SRC/'rows.json')
    cache=TR/'memory.jsonl'
    memo={}
    if cache.exists():
        for line in cache.read_text(encoding='utf8').splitlines():
            if line:memo.update([json.loads(line)])
    keys=sorted({s for r in rows for s in pieces(r['jp'])[::2] if LANG.search(s) and s not in memo},key=lambda s:(len(s),s))
    if not args.write:keys=keys[len(keys)//2:len(keys)//2+12]
    print('pending',len(keys),flush=True)
    start=time.monotonic()
    for i in range(0,len(keys),512):
        batch=keys[i:i+512]
        inp=tok.encode(batch,out_type=str)
        result=model.translate_batch(inp,max_batch_size=96,beam_size=2,max_decoding_length=min(160,20+max(map(len,inp))*2),repetition_penalty=1.08)
        values=[decoder.decode(r.hypotheses[0]).strip() for r in result]
        memo.update(zip(batch,values))
        if args.write:
            with cache.open('a',encoding='utf8') as f:
                for pair in zip(batch,values):print(json.dumps(pair,ensure_ascii=False),file=f)
        if i%4096==0:print(i+len(batch),round(time.monotonic()-start,1),ascii(values[:3]),flush=True)
        if not args.write:
            for s,v in zip(batch,values):print(ascii(s),ascii(v))
    if not args.write:return
    out=[]
    for r in rows:
        parts=pieces(r['jp'])
        en=''.join(s if j%2 else memo.get(s,unicodedata.normalize('NFKC',s)) for j,s in enumerate(parts))
        status='draft'
        if not en.strip() or LANG.search(en) or TOK.findall(en)!=TOK.findall(r['jp']):status='check'
        out.append(dict(id=r['id'],en=en,status=status))
    dump(TR/'draft.json',out)
    print('draft rows',len(out),'flagged',sum(x['status']=='check' for x in out))
if __name__=='__main__':main()
