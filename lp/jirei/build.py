#!/usr/bin/env python3
"""例文ページを原稿(資料/ai_shueki/解説ページ_原稿_2026-12-29.md)から作る"""
import re,html,os,sys
R=os.path.dirname(os.path.abspath(__file__)); DATE='2026-12-29'
src=open(os.path.join(R,'../../資料/ai_shueki/解説ページ_原稿_2026-12-29.md'),encoding='utf-8').read()
body=src.split('---（ここから本文）---')[1].split('---（ここまで本文）---')[0]
def inl(s):
    s=html.escape(s,quote=False); return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
out=[];lines=body.strip().split('\n');i=0;n=0;letter=False
while i<len(lines):
    l=lines[i]
    if not l.strip(): i+=1;continue
    if l.startswith('# '): i+=1;continue
    if l.strip()=='---': i+=1;continue
    if l.startswith('【ボタン】'):
        t='無料ツールで、自社の文章を作る' ; out.append(f'<p class="btnrow"><a class="btn" href="/jirei/">{t}</a></p>');i+=1;continue
    m=re.match(r'(#{2,3}) (.+)',l)
    if m:
        k=len(m[1]);t=m[2];ident=''
        e=re.match(r'例文(\d)',t)
        if e: ident=f' id="rei{e[1]}"'
        letter='お客様に掲載' in t
        out.append(f'<h{k}{ident}>{inl(t)}</h{k}>');i+=1;continue
    if l.startswith('>'):
        q=[]
        while i<len(lines) and lines[i].startswith('>'): q.append(lines[i][1:].strip());i+=1
        ps='\n'.join(q).split('\n\n');h=''
        for j,p in enumerate(ps):
            p=p.strip()
            if not p: continue
            tt=re.fullmatch(r'\*\*(.+)\*\*',p)
            h+=f'<p class="qt">{inl(tt[1])}</p>' if tt else '<p>'+inl(p).replace('\n','<br>')+'</p>'
        out.append(f'<figure><figcaption>{"文例" if letter else "架空の例"}</figcaption><blockquote>{h}</blockquote></figure>');continue
    if re.match(r'\d\. ',l) or l.startswith('- '):
        o='ol' if l[0].isdigit() else 'ul';h=''
        while i<len(lines) and re.match(r'(\d\.|-) ',lines[i]): h+='<li>'+inl(re.sub(r'^(\d\.|-) ','',lines[i]))+'</li>';i+=1
        out.append(f'<{o}>{h}</{o}>');continue
    l=l.replace('【公開日を入れる】','2026年12月29日')
    cls=' class="look"' if l.startswith('**まねする所') else ''
    out.append(f'<p{cls}>{inl(l)}</p>');i+=1
art='\n'.join(out)
toc='<nav class="toc" aria-label="例文の一覧"><b>例文の一覧</b><ul>'+''.join(f'<li><a href="#rei{k}">{t}</a></li>' for k,t in enumerate(['外壁塗装（基本の形）','浴室（金額を出さない形）','キッチン（感想がない形）','トイレ（短い形）','内窓（結果がまだわからない形）','和室から洋室へ（写真が1枚の形）'],1))+'</ul></nav>'
art=art.replace('<h2>例文の形は',toc+'\n<h2>例文の形は',1)
douga='''<aside class="douga"><img src="/jirei/media/poster.jpg" width="720" height="1280" alt="キッチンの施工事例をアニメにした動画の一場面" loading="lazy"><div><h2>書いた事例は、15秒の動画にもできます</h2><p>工事の写真と、困りごと・工事の中身をもとに、AIでアニメ動画を作ります。1本9,800円（税込）。やり取りはメールだけです。</p><p><a class="btn" href="/jirei/douga/">見本の動画を見る</a></p></div></aside>'''
art=art.replace('<h2>よくある質問',douga+'\n<h2>よくある質問',1)
g='\n<p>外壁塗装だけの例文は、<a href="/jirei/gaiheki/">外壁塗装の施工事例の書き方と例文5つ</a>にもあります。</p>\n<h2 id="rei2">'
assert art.count('\n<h2 id="rei2">')==1;art=art.replace('\n<h2 id="rei2">',g)
g='\n<p>キッチンだけの例文は、<a href="/jirei/kitchen/">キッチンリフォームの施工事例の書き方と例文5つ</a>にもあります。</p>\n<h2 id="rei4">'
assert art.count('\n<h2 id="rei4">')==1;art=art.replace('\n<h2 id="rei4">',g)
g='\n<p>LINEで送る短い文や、紙の承諾書の形は、<a href="/jirei/kyoka/">写真掲載の承諾書と依頼文の例</a>にあります。</p>\n<aside class="douga">'
assert art.count('\n<aside class="douga">')==1;art=art.replace('\n<aside class="douga">',g)
T=open(os.path.join(R,'reibun/_template.html'),encoding='utf-8').read().replace('{{ART}}',art).replace('{{DATE}}',DATE).replace('{{MOD}}','2027-01-02')
assert '【' not in art and '＊' not in art, re.findall('【[^】]*】',art)
open(os.path.join(R,'reibun/index.html'),'w',encoding='utf-8').write(T);print('reibun ok',len(T))
