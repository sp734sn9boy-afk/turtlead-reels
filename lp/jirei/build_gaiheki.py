#!/usr/bin/env python3
"""外壁塗装ページを原稿(資料/ai_shueki/外壁塗装ページ_原稿_2026-12-30.md)から作る。見た目と頭の部分は reibun/_template.html を使う"""
import re,html,os
R=os.path.dirname(os.path.abspath(__file__));DATE='2026-12-30'
src=open(os.path.join(R,'../../資料/ai_shueki/外壁塗装ページ_原稿_2026-12-30.md'),encoding='utf-8').read()
title=re.search(r'^- title：(.+)$',src,re.M)[1];desc=re.search(r'^- description：(.+)$',src,re.M)[1]
body=src.split('---（ここから本文）---')[1].split('---（ここまで本文）---')[0].strip().split('\n')
def inl(s):return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(s,quote=False))
def lis(ls):
    o=[]
    for l in ls:
        if l.startswith('- '):o.append([l[2:]])
        else:o[-1].append(l.strip())
    return '<ul>'+''.join('<li>'+'<br>'.join(map(inl,x))+'</li>' for x in o)+'</ul>'
def quote(q):
    h=''
    for p in '\n'.join(q).split('\n\n'):
        p=p.strip()
        if not p:continue
        t=re.fullmatch(r'\*\*(.+)\*\*',p)
        h+=f'<p class="qt">{inl(t[1])}</p>' if t else lis(p.split('\n')) if p.startswith('- ') else '<p>'+inl(p).replace('\n','<br>')+'</p>'
    return f'<figure><figcaption>架空の例</figcaption><blockquote>{h}</blockquote></figure>'
out=[];toc=[];i=0
while i<len(body):
    l=body[i]
    if not l.strip() or l.startswith('# ') or l.strip()=='---':i+=1;continue
    if l.startswith('【ボタン】'):out.append('<p class="btnrow"><a class="btn" href="/jirei/">無料ツールで、自社の文章を作る</a></p>');i+=1;continue
    m=re.match(r'(#{2,3}) (.+)',l)
    if m:
        a='';e=re.match(r'例文(\d)　(.+)',m[2])
        if e:a=f' id="rei{e[1]}"';toc.append(f'<li><a href="#rei{e[1]}">{inl(e[2])}</a></li>')
        k=len(m[1]);out.append(f'<h{k}{a}>{inl(m[2])}</h{k}>');i+=1;continue
    if l.startswith('>'):
        q=[]
        while i<len(body) and body[i].startswith('>'):q.append(body[i][1:].strip());i+=1
        out.append(quote(q));continue
    if l.startswith('- '):
        q=[]
        while i<len(body) and (body[i].startswith('- ') or body[i].startswith('  ')):q.append(body[i]);i+=1
        out.append(lis(q));continue
    s=inl(l).replace('「施工事例の例文6つ」（/jirei/reibun/）','<a href="/jirei/reibun/">施工事例の例文6つ</a>')
    out.append(f'<p>{s}</p>');i+=1
art='\n'.join(out)
art=art.replace('<h2>外壁塗装の事例に書くこと','<nav class="toc" aria-label="例文の一覧"><b>例文の一覧</b><ul>'+''.join(toc)+'</ul></nav>\n<h2>外壁塗装の事例に書くこと',1)
art=art.replace('<h2>よくある質問','<aside class="douga"><img src="/jirei/media/poster.jpg" width="720" height="1280" alt="キッチンの施工事例をアニメにした動画の一場面" loading="lazy"><div><h2>書いた事例は、15秒の動画にもできます</h2><p>工事の写真と、困りごと・工事の中身をもとに、AIでアニメ動画を作ります。1本9,800円（税込）。見本はキッチンの工事です。</p><p><a class="btn" href="/jirei/douga/">見本の動画を見る</a></p></div></aside>\n<h2>よくある質問',1)
T=open(os.path.join(R,'reibun/_template.html'),encoding='utf-8').read()
H='外壁塗装の施工事例の書き方と、例文5つ'
def sub(p,r,n=1):
    global T
    T,c=re.subn(p,lambda m:r,T);assert c==n,(p,c)
sub(r'<title>.*?</title>',f'<title>{title}</title>')
sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">')
sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="題名の直し方と、避けたい言い方も。塗装店・工務店向け。">')
sub(r'<h1>.*?</h1>','<h1><span>外壁塗装の</span><span>施工事例の書き方と、</span><span>例文5つ</span></h1>')
assert T.count('施工事例の例文6つ。工事別に、そのまま形をまねできます')==2
T=T.replace('施工事例の例文6つ。工事別に、そのまま形をまねできます',H)
T=T.replace('</a> ／ 例文</p>','</a> ／ <a href="/jirei/reibun/">例文</a> ／ 外壁塗装</p>').replace("jc('view_reibun')","jc('view_gaiheki')").replace('/jirei/reibun/"><meta property="og:image','/jirei/gaiheki/"><meta property="og:image').replace('<link rel="canonical" href="https://www.turtle-ad.com/jirei/reibun/">','<link rel="canonical" href="https://www.turtle-ad.com/jirei/gaiheki/">').replace('"mainEntityOfPage":"https://www.turtle-ad.com/jirei/reibun/"','"mainEntityOfPage":"https://www.turtle-ad.com/jirei/gaiheki/"')
sub(r'\{"@type":"ListItem","position":3,.*?\}','{"@type":"ListItem","position":3,"name":"施工事例の例文","item":"https://www.turtle-ad.com/jirei/reibun/"},{"@type":"ListItem","position":4,"name":"外壁塗装の施工事例","item":"https://www.turtle-ad.com/jirei/gaiheki/"}')
T=T.replace('{{ART}}',art).replace('{{DATE}}',DATE).replace('{{MOD}}','2026-12-30')
assert '【' not in art and '**' not in T
open(os.path.join(R,'gaiheki/index.html'),'w',encoding='utf-8').write(T);print('gaiheki ok',len(T))
