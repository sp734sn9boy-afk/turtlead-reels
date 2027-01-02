#!/usr/bin/env python3
"""掲載許可の文例ページ /jirei/kyoka/ を作る。本文は kyoka/_body.html、見た目と頭の部分は reibun/_template.html"""
import re,os
R=os.path.dirname(os.path.abspath(__file__));D='2026-12-31';H='施工事例の写真掲載 承諾書・依頼メールなど文例4つ';U='https://www.turtle-ad.com/jirei/kyoka/'
T=open(R+'/reibun/_template.html',encoding='utf-8').read();art=open(R+'/kyoka/_body.html',encoding='utf-8').read().strip()
def sub(p,r,n=1):
    global T
    T,c=re.subn(p,lambda m:r,T,flags=re.S);assert c==n,(p,c)
sub(r'<title>.*?</title>',f'<title>{H}｜turtle ad</title>')
sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="工事の写真をホームページなどに載せる時の、承諾書とお願いの文例です。紙の承諾書、工事前のメール、工事後のLINE、取り下げの返事の4つ。コピーして、○の所を直して使えます。工務店・リフォーム会社向け。">')
sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="メール、LINE、紙の承諾書、取り下げの返事。コピーして使えます。工務店・リフォーム会社向け。">')
sub(r'<h1>.*?</h1>','<h1><span>施工事例の写真掲載</span><span>承諾書・依頼メールなど</span><span>文例4つ</span></h1>')
assert T.count('施工事例の例文6つ。工事別に、そのまま形をまねできます')==2
T=T.replace('施工事例の例文6つ。工事別に、そのまま形をまねできます',H)
sub(r'</a> ／ 例文</p>','</a> ／ 掲載許可の文例</p>')
sub(r'https://www\.turtle-ad\.com/jirei/reibun/',U,4)
sub(r'"name":"施工事例の例文"','"name":"掲載許可の文例"')
sub(r"_reibun'\)","_kyoka')",2)
sub(r'</style>','.cp{margin:0 0 12px;background:#fff;color:var(--navy);padding:9px 18px}.cp:hover{color:#fff}.cp:focus:not(:hover){color:var(--navy);background:#fff}figure pre{margin:0 0 12px;font:inherit;white-space:pre-wrap;overflow-wrap:anywhere}</style>')
sub(r'</body>','''<script>
document.querySelectorAll('figure').forEach(function(f){var b=document.createElement('button'),t=f.querySelector('pre');b.type='button';b.className='btn cp';b.textContent='この文例をコピー';b.setAttribute('aria-live','polite');f.append(b);
b.addEventListener('click',function(){function ok(){b.textContent='コピーしました';if(!navigator.webdriver)jc('copy_kyoka');setTimeout(function(){b.textContent='この文例をコピー'},2500)}
function sel(){var r=document.createRange(),s=getSelection();r.selectNodeContents(t);s.removeAllRanges();s.addRange(r);var y=false;try{y=document.execCommand('copy')}catch(e){}if(y)ok();else b.textContent='文字を選びました。長押しでコピーしてください'}
if(navigator.clipboard)navigator.clipboard.writeText(t.textContent).then(ok,sel);else sel()})});
</script>
</body>''')
T=T.replace('{{ART}}',art).replace('{{DATE}}',D).replace('{{MOD}}','2027-01-02');assert '{{' not in T
open(R+'/kyoka/index.html','w',encoding='utf-8').write(T);print('kyoka ok',len(T))
