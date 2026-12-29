#!/usr/bin/env python3
"""伊佐・湧水 5社のホームページ案内（B案・見本はいかがでしたでしょうか版）。
写真(photo.jpg)・スマホ画面(demo_sp.*)は各社フォルダに置いてから実行。HTMLとQRを作る。"""
import os, re, qrcode
from qrcode.constants import ERROR_CORRECT_M
D=os.path.dirname(os.path.abspath(__file__))
LEAD='以前お届けしたホームページの見本、<br>いかがでしたでしょうか。<br>得意のSEO・MEO・AIO対策はもちろん、<br>多くの方に見ていただけるよう、<br>質の高いホームページをお作りします。<br>これを機会に、ぜひホームページを<br>お作りいただけますと幸いです。'
base=open(f'{D}/杉優鹿児島/index.html',encoding='utf-8').read()
NEW={
 '正徳林業':dict(full='株式会社正徳林業',slug='shotoku',kw='さつま町 林業',meo='近くの林業会社',color='#22382b',pos='88% center'),
 '嘉和山業':dict(full='株式会社嘉和山業',slug='kiwa',kw='曽於 林業',meo='近くの林業会社',color='#9c430c',pos='58% center'),
}
def qr(url,out):
    q=qrcode.QRCode(error_correction=ERROR_CORRECT_M,box_size=16,border=4);q.add_data(url);q.make(fit=True)
    q.make_image().save(out)
for n,c in NEW.items():
    t=base
    for a,b in [('株式会社杉優鹿児島',c['full']),('杉優鹿児島 様',n+' 様'),('湧水町 山林買い取り',c['kw']),('近くの山林買取り',c['meo']),
                ('--green:#0f4a2e',f"--green:{c['color']}"),('photo.jpg) 58% center',f"photo.jpg) {c['pos']}")]:
        assert a in t,(n,a); t=t.replace(a,b)
    assert '杉優' not in t and '湧水' not in t
    open(f'{D}/{n}/index.html','w',encoding='utf-8').write(t)
    qr(f"https://www.turtle-ad.com/demo/{c['slug']}/",f'{D}/{n}/qr_demo.png')
    qr(f"https://www.turtle-ad.com/demo/{c['slug']}/line/",f'{D}/{n}/qr_line.png')
for n in ['正徳林業','嘉和山業','杉優鹿児島','リビング亀沢','髙山自動車板金塗装']:
    p=f'{D}/{n}/index.html';t=open(p,encoding='utf-8').read()
    t=re.sub(r'(<p class="lead">).*?(</p>)',lambda m:m[1]+LEAD+m[2],t,flags=re.S);assert LEAD in t
    t=t.replace('<em>こちらから</em><br>','<em>こちらから</em>')
    if n=='リビング亀沢':   # 代表決定：しっかりプランでご案内済み → 札を「しっかり」に
        tag='        <div class="tag">おすすめ｜見本はこのプラン</div>\n'
        if t.index(tag)<t.index('しっかり</div>') and t.index(tag)<t.index('スタンダード</div>'):
            t=t.replace(tag,'').replace('class="plan std"','class="plan TMP"').replace('class="plan big">\n','class="plan std">\n'+tag).replace('class="plan TMP"','class="plan big"')
    t=re.sub(r'(お申込み期限 <strong>).*?(</strong>)',r'\g<1>1月31日まで\2',t);assert '1月31日まで' in t   # 2026-12-30 代表決定
    css='/* 文章7行版 */ .letter p.lead{ line-height:1.46 !important; } .qrbox{ padding-top:156px !important; } .qrbox .go{ font-size:18px !important; white-space:nowrap; letter-spacing:.02em !important; }\n</style>'
    t=re.sub(r'/\* 文章7行版 \*/[^\n]*\n','',t); t=t.replace('</style>',css,1) if '</style>' in t else t.replace('</head>',css+'\n</head>',1)
    open(p,'w',encoding='utf-8').write(t)
