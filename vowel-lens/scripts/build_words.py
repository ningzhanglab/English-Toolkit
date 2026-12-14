"""生成 words.json：网页用的词库（美音拆音 + 中文释义 + 英音参考 + 词频）。

数据来源（都固定到具体版本，保证结果可重现）：
  CMU 发音词典 cmudict.dict  https://github.com/cmusphinx/cmudict  提交 74790861f652b15e4ac49015a90074ad62a27690
      sha256 81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22
  ECDICT ecdict.csv           https://github.com/skywind3000/ECDICT  提交 39cfb9672c0906b63569e0453c2e6abfb9ab182a
      sha256 d1ecbdf9ee2b920afb6f430ca6b6bb9f559588cf0dff86e04bd255f9390843cc
两个原始文件很大（ecdict.csv 约 66 MB），不放进仓库。

用法（在 vowel-lens/ 目录下运行，只用 Python 标准库）：
    curl -L -o /tmp/cmudict.dict https://raw.githubusercontent.com/cmusphinx/cmudict/74790861f652b15e4ac49015a90074ad62a27690/cmudict.dict
    curl -L -o /tmp/ecdict.csv   https://raw.githubusercontent.com/skywind3000/ECDICT/39cfb9672c0906b63569e0453c2e6abfb9ab182a/ecdict.csv
    python3 scripts/build_words.py /tmp/cmudict.dict /tmp/ecdict.csv words.json

收词规则：同时出现在两个词典里，并且是常用词（ECDICT 词频或 BNC 排名在 3 万以内，或带考试标签、
牛津 3000 / 柯林斯星级）；再补上这些词的常见变形（过去式、复数等）。
每个词保存：[中文释义（最多两行）, 英音参考音标, CMU 读音（最多两种）, 词频排名]。
"""
import csv,json,re,sys
csv.field_size_limit(10**9)
cmu={}
for line in open(sys.argv[1],encoding='utf8'):
    line=line.split('#')[0].strip()
    if not line: continue
    w,*ph=line.split()
    base=re.sub(r'\(\d+\)$','',w)
    if not re.fullmatch(r"[a-z][a-z'\-]*",base): continue
    cmu.setdefault(base,[])
    if len(cmu[base])<2: cmu[base].append(' '.join(ph))
def clean(t):
    lines=[l.strip() for l in t.replace('\\n','\n').split('\n') if l.strip() and not l.startswith('[网络]')]
    out=[];n=0
    for l in lines[:2]:
        if len(l)>48: l=l[:48]+'…'
        out.append(l)
    return '\n'.join(out)
rows={};inf={}
for r in csv.DictReader(open(sys.argv[2],encoding='utf8')):
    w=r['word']
    if w!=w.lower() or w not in cmu: continue
    frq=int(r['frq'] or 0);bnc=int(r['bnc'] or 0)
    keep=(0<frq<=30000) or (0<bnc<=30000) or r['tag'] or r['oxford'] or (r['collins'] and r['collins']!='0')
    tr=clean(r['translation'])
    if not tr: continue
    rows[w]=dict(tr=tr,uk=r['phonetic'],keep=bool(keep),rank=min([x for x in (frq,bnc) if x>0] or [99999]))
    if keep and r['exchange']:
        for part in r['exchange'].split('/'):
            if ':' in part:
                k,v=part.split(':',1)
                if k in 'pdi3rt' and v and v!=w: inf.setdefault(v,(w,k))
names={'p':'过去式','d':'过去分词','i':'现在分词','3':'第三人称单数','r':'比较级','t':'最高级'}
out={}
for w,d in rows.items():
    if d['keep']: out[w]=[d['tr'],d['uk'],cmu[w],d['rank']]
for v,(lem,k) in inf.items():
    if v in out or v not in cmu or lem not in out: continue
    out[v]=[f"{lem} 的{names[k]}\n"+out[lem][0].split('\n')[0],'',cmu[v],99999]
# add plurals: words ending s in cmu whose stem in out
for w in cmu:
    if w in out: continue
    for stem in (w[:-1] if w.endswith('s') else None, w[:-2] if w.endswith('es') else None):
        if stem and stem in out and out[stem][3]<99999:
            out[w]=[f"{stem} 的复数/变形\n"+out[stem][0].split('\n')[0],'',cmu[w],99999];break
json.dump({w:v[:4] for w,v in sorted(out.items())},open(sys.argv[3],'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(out))
