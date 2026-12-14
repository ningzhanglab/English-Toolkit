"""把手册 handbook/vowel-handbook-v3.tex 转成网页版，嵌入 index.html。

用法（在 vowel-lens/ 目录下运行）：
    python3 scripts/build_handbook.py

脚本只替换 index.html 里 <!-- handbook:start --> 和 <!-- handbook:end --> 之间的内容。
网页版相对 PDF 版的改动都在这里：去掉封面和带页码的目录、去掉面向 v2 读者的说明、
把第 17–18 章（练习与答案）换成指向网页练习区的按钮。手册内容本身请改 .tex 源文件。
只用 Python 标准库，适用于这份手册用到的少量 LaTeX 写法，不是通用的 LaTeX 转换器。
"""
import re,sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
TEX=os.path.join(HERE,'..','handbook','vowel-handbook-v3.tex')
HTML=os.path.join(HERE,'..','index.html')
src=open(TEX,encoding='utf8').read()
body=src.split(r'\begin{document}')[1].split(r'\end{document}')[0]
# drop title page + TOC (until chapter 1)
body=body[body.index(r'\chapsec{1.'):]
# 网页版专用的删改
body=body.replace('v2 多次说“先找重音”，但没有给出方法。','')
body=body.replace('前 20 个沿用 v2，后 10 个是 v3 新增，覆盖弱读、词尾和高频例外。','从规则词到弱读、词尾和高频例外。')
# cut ch17 & ch18 -> pointer
a=body.index(r'\chapsec{17.');b=body.index(r'\chapsec{19.')
body=body[:a]+r'\chapsec{17. 分级练习：105 个词}{\label{ch:17}}{x}'+'\n@@PRAC@@\n'+body[b:]

def arg(s,i):
    # s[i]=='{' -> return (content,end)
    assert s[i]=='{',s[i:i+30]
    d=0
    for j in range(i,len(s)):
        if s[j]=='{':d+=1
        elif s[j]=='}':
            d-=1
            if d==0:return s[i+1:j],j+1
    raise Exception('unbalanced')
def inline(t):
    t=t.replace(r'\newline\hspace*{0pt}','<br>').replace(r'\newline','<br>')
    out='';i=0
    while i<len(t):
        m=re.match(r'\\(ipaf|ipa|textbf|mbox)\{',t[i:])
        if m:
            c,e=arg(t,i+len(m.group(0))-1)
            inner=inline(c)
            out+={'ipa':f'<span class="ipa">{inner}</span>','ipaf':f'<span class="ipa">{inner}</span>','textbf':f'<b>{inner}</b>','mbox':inner}[m.group(1)]
            i=e;continue
        out+=t[i];i+=1
    out=out.replace(r'\_','_').replace(r'\%','%').replace(r'\#','#').replace(r'\&','&amp;').replace(r'\ ',' ')
    out=re.sub(r'\\(small|footnotesize|large|Large|par|noindent|sloppy)\b','',out)
    out=out.replace('{}','')
    return out.strip()

def table(t):
    t=re.sub(r'\\endfirsthead.*?\\endhead','',t,flags=re.S)
    rows=[r.strip() for r in re.split(r'\\\\\s*\\hline',t)]
    trs=[]
    for r in rows:
        r=r.replace(r'\hline','').strip()
        if not r:continue
        head=r'\rowcolor{tblhead}' in r
        r=r.replace(r'\rowcolor{tblhead}','')
        cells=[inline(c) for c in re.split(r'(?<!\\)&',r)]
        trs.append((head,cells))
    h=''.join(f'<th>{c}</th>' for c in trs[0][1]) if trs and trs[0][0] else ''
    bodyrows=trs[1:] if h else trs
    # rowspan-like empty first cells: keep
    return f'<div class="tw"><table class="stack">{"<thead><tr>"+h+"</tr></thead>" if h else ""}<tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in cs)+'</tr>' for _,cs in bodyrows)+'</tbody></table></div>'

out=[];i=0;s=body
chap=None
def para(txt):
    txt=txt.strip()
    if not txt:return ''
    return ''.join(f'<p>{inline(p)}</p>' for p in re.split(r'\n\s*\n',txt) if inline(p))
buf=''
pos=0
pat=re.compile(r'\\chapsec\{|\\subsec\{|\\begin\{(tabular|longtable)\}|\\begin\{callout\}|\\begin\{(itemize|enumerate)\}|@@PRAC@@')
html_parts=[]
def clean(x):
    x=re.sub(r'\\needspace\{[^}]*\}|\\vspace\{[^}]*\}|\\clearpage|\\par\b|\\noindent|\\arrayrulecolor\{[^}]*\}|\\rowcolors\{[^}]*\}\{[^}]*\}\{[^}]*\}|\\phantomsection','',x)
    x=re.sub(r'\{\\(footnotesize|small)\s*','',x)  # opening of size groups
    x=re.sub(r'\}\s*$','',x.strip()) if x.strip()=='}' else x
    return x
while True:
    m=pat.search(s,pos)
    seg=s[pos:m.start() if m else len(s)]
    seg=clean(seg)
    seg=re.sub(r'^[\s}]+$','',seg)
    seg='\n'.join(l for l in seg.split('\n') if l.strip() not in ('}','{'))
    html_parts.append(para(seg))
    if not m:break
    g=m.group(0)
    if g.startswith(r'\chapsec'):
        t,e=arg(s,m.end()-1);lab,e=arg(s,e);_,e=arg(s,e)
        cid=re.search(r'ch:(\w+)',lab).group(1)
        html_parts.append(('</div></details>' if chap else '')+f'<details class="hbc" id="hb-{cid}"><summary>{inline(t)}</summary><div class="hbb">')
        chap=cid;pos=e
    elif g.startswith(r'\subsec'):
        t,e=arg(s,m.end()-1)
        num=re.match(r'([\d.]+)',t)
        sid=f' id="hb-{num.group(1)}"' if num else ''
        html_parts.append(f'<h4{sid}>{inline(t)}</h4>');pos=e
    elif g=='@@PRAC@@':
        html_parts.append('<p>105 个练习词和答案在网页的“练习”页里，可以边练边看答案。</p><p><button class="play" data-view="practice">去练习</button></p>');pos=m.end()
    elif m.group(1):
        env=m.group(1);e=s.index(r'\end{'+env+'}',m.end())
        spec,st=arg(s,m.end()-0) if s[m.end()]=='{' else ('',m.end())
        html_parts.append(table(s[st:e]));pos=e+len(r'\end{'+env+'}')
    elif g.startswith(r'\begin{callout}'):
        col,e=arg(s,m.end());t,e=arg(s,e);end=s.index(r'\end{callout}',e)
        html_parts.append(f'<aside class="co {col}"><b>{inline(t)}</b><div>{inline(s[e:end])}</div></aside>');pos=end+len(r'\end{callout}')
    else:
        env=m.group(2);end=s.index(r'\end{'+env+'}',m.end())
        inner=s[m.end():end];inner=re.sub(r'^\[[^\]]*\]','',inner.strip())
        items=[inline(x) for x in inner.split(r'\item')[1:]]
        tag='ul' if env=='itemize' else 'ol'
        html_parts.append(f'<{tag}>'+''.join(f'<li>{x}</li>' for x in items)+f'</{tag}>');pos=end+len(r'\end{'+env+'}')
html_parts.append('</div></details>')
res='\n'.join(p for p in html_parts if p)
res=re.sub(r'<p>\s*\}?\s*</p>','',res)
res=res.replace('<summary>17. 分级练习：105 个词','<summary>17–18. 分级练习与答案')
res=re.sub(r'<details class="hbc" id="([^"]+)"><summary>(.*?)</summary><div class="hbb">',r'<section class="hbc" id="\1"><h3>\2</h3><div class="hbb">',res)
res=res.replace('</div></details>','</div></section>')
left=set(re.findall(r'\\[a-zA-Z]+',res))
if left:sys.exit('未转换的 LaTeX 命令：'+' '.join(sorted(left)))
page=open(HTML,encoding='utf8').read()
a,b='<!-- handbook:start -->','<!-- handbook:end -->'
i,j=page.index(a)+len(a),page.index(b)
page=page[:i]+'\n'+res+'\n'+page[j:]
open(HTML,'w',encoding='utf8').write(page)
print('handbook: %d 个章节已写入 index.html'%res.count('class="hbc"'))
