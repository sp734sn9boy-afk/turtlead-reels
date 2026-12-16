#!/usr/bin/env python3
"""固定ページ（デザイン係A担当）を組み立てる。
使い方: python3 _build/fixed.py
- _build/fixed/<名前>.html … 各ページの本文（<main>の中身）。1行目に <!--title=…|desc=…|nav=…--> を書く。
  本文の中のリンクは {{ROOT}} から書く（このページたちは全部いちばん上の階層なので ROOT は空）。
  <!--noclosing--> と書いたページは、最後の「まずは、話すところから。」を付けない。
- よくある質問・プライバシーポリシー・補助金の詳しいページは、今のサイトのHTMLから本文を取り出して作る（原文のまま）。
- 共通部品は _parts/head.html・header.html・closing.html・footer.html。生成担当（works/ など）も同じ部品を使う。
- index.html の <!--LATEST_CHIRASHI-->〜<!--/LATEST_CHIRASHI--> は生成担当の build.py が毎月差し替える。
  このスクリプトで index.html を作り直すときも、すでにある index.html の目印の中身を引き継ぐ。
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clean as C

SITE = os.path.normpath(os.path.join(HERE, '..'))
SRC = os.path.join(HERE, 'fixed')
FULL = os.path.normpath(os.path.join(SITE, '..', 'livingkamezawa', '_research', 'full'))
PARTS = {n: open(os.path.join(SITE, '_parts', n + '.html'), encoding='utf-8').read() for n in ('head', 'header', 'closing', 'footer')}


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def page(name, title, desc, body, nav=None, top=False, closing=True, root=''):
    head = PARTS['head'].replace('{{TITLE}}', esc(title)).replace('{{DESC}}', esc(desc))
    header = PARTS['header']
    if top:
        head = head.replace('<body class="inner">', '<body class="top">')
        header = header.replace('<header class="hd is-inner">', '<header class="hd">')
        head = head.replace('<title>' + esc(title) + '｜リビング亀沢（見本）</title>', '<title>' + esc(title) + '（見本）</title>')
    # 今いるページに印
    target = '{{ROOT}}' + name + '.html'
    header = header.replace('<a href="%s">' % target, '<a href="%s" aria-current="page">' % target)
    if nav:
        header = header.replace('<a href="{{ROOT}}%s">' % nav, '<a href="{{ROOT}}%s" aria-current="page">' % nav, 1)
    out = head + header + '<main id="main">\n' + body.strip() + '\n' + (PARTS['closing'] if closing else '') + '</main>\n' + PARTS['footer'] + '</body>\n</html>\n'
    return out.replace('{{ROOT}}', root)


def read_src(name):
    s = open(os.path.join(SRC, name + '.html'), encoding='utf-8').read()
    m = re.match(r'\s*<!--(.*?)-->\s*', s, re.S)
    meta = {}
    if m:
        for part in m.group(1).split('|'):
            if '=' in part:
                k, v = part.split('=', 1)
                meta[k.strip()] = v.strip()
        s = s[m.end():]
    return meta, s


def research(name):
    return open(os.path.join(FULL, name + '.html'), encoding='utf-8', errors='replace').read()


# ---------- 今のサイトから本文を作るページ ----------
def tidy_doc(h):
    """取り出したHTMLを .doc の中で読みやすく整える（文言は変えない）"""
    h = re.sub(r'(<br>\s*)+</p>', '</p>', h)
    h = re.sub(r'<p>\s*(<br>\s*)+', '<p>', h)
    h = re.sub(r'^<br>$', '', h, flags=re.M)
    h = re.sub(r'</p>\s*</p>', '</p>', h)
    h = re.sub(r'<table>', '<div class="tbl"><table>', h)
    h = re.sub(r'</table>', '</table></div>', h)
    h = re.sub(r'<img ([^>]*)>', r'<figure class="poster"><img \1></figure>', h)
    # 「point01」→ 小見出し
    h = re.sub(r'<p>point0?(\d)</p>\s*<p>(.*?)</p>', lambda m: '<div class="point"><span class="en">Point %s</span><p class="pt">%s</p></div>' % (m.group(1).zfill(2), m.group(2)), h)
    # お問い合わせボタン
    h = re.sub(r'<p><a href="([^"]*contact\.html[^"]*)">\s*([^<]*?)\s*</a></p>', r'<p><a class="btn" href="\1">\2</a></p>', h)
    h = re.sub(r'<p>([^<]*?)の<br>お問い合わせはこちら</p>', r'<p class="note-l" style="margin-top:34px">\1のお問い合わせはこちら</p>', h)
    h = re.sub(r'\n+', '\n', h)
    return h.strip()


def hojo_detail(src, h1_en):
    s = research(src)
    body = C.clean(C.region(s))
    m = re.match(r'\s*<h2>(.*?)</h2>\s*', body)
    title = m.group(1) if m else ''
    body = body[m.end():] if m else body
    # 最初の大きな画像はページの見出し画像として残す
    body = tidy_doc(body)
    # 「他の補助金事業もみてみる」以降のリンクはページ下の入口カードにまとめる
    k = body.find('他の補助金事業もみてみる')
    if k > 0:
        body = body[:body.rfind('<p', 0, k)]
    # 見出しの順位：h3→h2（.doc の章）、h4→h3
    body = body.replace('<h3', '<h2').replace('</h3>', '</h2>').replace('<h4', '<h3').replace('</h4>', '</h3>')
    return title, body


def hojo_links(cur):
    items = [('hojo.html', '住宅省エネ2026キャンペーン', '3つの事業のまとめ'), ('hojo-mado.html', '先進的窓リノベ2026事業', '窓の断熱リフォーム'),
             ('hojo-mirai.html', 'みらいエコ住宅2026事業', '省エネ改修・新築'), ('hojo-kyuto.html', '給湯省エネ2026事業', '高効率給湯器')]
    li = ''.join('<a class="entry" href="{{ROOT}}%s"><span class="k">Subsidy</span><h3>%s</h3><p>%s</p><span class="go">くわしく見る</span></a>' % (h, t, d) for h, t, d in items if h != cur)
    return '<section class="sec tight paper2" aria-labelledby="hl-h"><div class="wrap"><p class="label">Other subsidies</p><h2 class="h2" id="hl-h" style="margin-bottom:34px">他の補助金事業もみてみる</h2><div class="entries three">%s</div></div></section>' % li


def hojo_intro():
    return ('<div class="box" style="margin-top:30px"><h3>補助金の申請は、リビング亀沢が行います</h3>'
            '<p class="note-l" style="margin:0">補助金の交付申請を含むすべての手続きは、本キャンペーンに登録された住宅省エネ支援事業者が行います。（いずれの事業も消費者自身が申請手続きを行うことはできません）<br>'
            '事務・補助金申請の手続きは、担当スタッフ（田中）がサポートしています。</p>'
            '<p class="bnr-row" style="margin-top:16px"><a class="btn" href="{{ROOT}}contact.html#inquiry">補助金についてお問い合わせ</a><a class="btn" href="tel:0120240608">0120-24-0608</a></p></div>'
            '<p class="asof">※内容は今のホームページ（2026年12月時点）の掲載どおりです。締切は予算上限に応じて公式サイトにて公表されます。</p>')


def build_hojo(name, src, en, desc):
    title, body = hojo_detail(src, en)
    html = ('<section class="ptitle"><div class="wrap"><span class="en">%s</span><h1>%s</h1>%s</div></section>\n'
            '<div class="wrap crumb"><a href="{{ROOT}}index.html">トップ</a>　/　<a href="{{ROOT}}hojo.html">補助金</a>　/　%s</div>\n'
            '<section class="sec tight"><div class="wrap"><article class="doc">%s</article></div></section>\n%s') % (en, title, hojo_intro(), title, body, hojo_links(name + '.html'))
    return page(name, title, desc, html, nav=None)


def build_privacy():
    s = research('privacy')
    body = C.clean(C.region(s))
    body = re.sub(r'^\s*<h2>.*?</h2>', '', body)
    body = tidy_doc(body).replace('<h3', '<h2').replace('</h3>', '</h2>')
    html = ('<section class="ptitle"><div class="wrap"><span class="en">Privacy <b>policy</b></span><h1>プライバシーポリシー</h1></div></section>\n'
            '<div class="wrap crumb"><a href="{{ROOT}}index.html">トップ</a>　/　プライバシーポリシー</div>\n'
            '<section class="sec tight"><div class="wrap"><article class="doc">%s</article></div></section>') % body
    return page('privacy', 'プライバシーポリシー', '有限会社リビング亀沢のプライバシーポリシー（個人情報の取扱い）。', html, closing=False)


def build_qa():
    s = research('qa')
    i = s.find('<div id="pg_qa_01"')
    j = s.find('<div', s.rfind('</dl>') + 5)
    seg = s[i:j]
    cats = re.split(r'<div id="pg_qa_(\d\d)" class="anchor"></div>', seg)
    en = {'01': 'General', '02': 'Roof & Exterior', '03': 'Kitchen & LDK', '04': 'Sanitary', '05': 'Rooms & Storage', '06': 'Entrance & Others', '07': 'Health & Care', '08': 'Cost'}
    toc, out, n = [], [], 0
    for k in range(1, len(cats), 2):
        cid, part = cats[k], cats[k + 1]
        h = re.search(r'<h3>(.*?)</h3>', part).group(1)
        toc.append('<li><a href="#qa%s">%s</a></li>' % (cid, h))
        items = []
        for m in re.finditer(r'<dt[^>]*>(.*?)</dt>\s*<dd>(.*?)</dd>', part, re.S):
            n += 1
            q = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            a = C.clean(m.group(2))
            a = re.sub(r'^<p>|</p>$', '', a.strip())
            items.append('<details><summary><span class="q">Q</span>%s</summary><div class="a"><p>%s</p></div></details>' % (q, a))
        out.append('<section class="qa-cat" id="qa%s" aria-labelledby="qa%s-h"><h2 id="qa%s-h"><em>%s</em>%s</h2><div class="faq">%s</div></section>' % (cid, cid, cid, en.get(cid, ''), h, ''.join(items)))
    html = ('<section class="ptitle"><div class="wrap"><span class="en">Q <b>&amp;</b> A</span><h1>よくある質問</h1>'
            '<p>リフォームについて、よくいただくご質問をまとめました（全%d問）。項目をタップすると答えが開きます。</p>'
            '<ul class="toc">%s</ul></div></section>\n'
            '<div class="wrap crumb"><a href="{{ROOT}}index.html">トップ</a>　/　よくある質問</div>\n'
            '<section class="sec tight" style="padding-top:20px"><div class="wrap" style="max-width:1040px">%s'
            '<p class="note-l" style="margin-top:50px">ここにないご質問も、お電話・LINE・お問い合わせフォームからお気軽にどうぞ。</p></div></section>') % (n, ''.join(toc), ''.join(out))
    return page('qa', 'よくある質問', 'リフォームのよくある質問。リフォーム全般・屋根外装・キッチン・サニタリー・居室・玄関・高齢者配慮・費用。', html)


def carry_latest(new):
    """index.html の最新チラシ部分は、今のファイルの中身を引き継ぐ（生成担当が差し替えた内容を消さない）"""
    path = os.path.join(SITE, 'index.html')
    pat = re.compile(r'<!--LATEST_CHIRASHI-->.*?<!--/LATEST_CHIRASHI-->', re.S)
    if os.path.exists(path):
        old = pat.search(open(path, encoding='utf-8').read())
        if old and pat.search(new) and '--keep-latest' in sys.argv:
            return pat.sub(lambda m: old.group(0), new)
    return new


def main():
    written = []
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith('.html'):
            continue
        name = fn[:-5]
        meta, body = read_src(name)
        closing = '<!--noclosing-->' not in body
        html = page(name, meta.get('title', name), meta.get('desc', ''), body, nav=meta.get('nav'), top=(name == 'index'), closing=closing)
        if name == 'index':
            html = carry_latest(html)
        open(os.path.join(SITE, fn), 'w', encoding='utf-8').write(html)
        written.append(fn)
    extra = {
        'qa.html': build_qa(),
        'privacy.html': build_privacy(),
        'hojo-mado.html': build_hojo('hojo-mado', 'madorenova', 'Window <b>renovation</b>', '先進的窓リノベ2026事業の対象・補助額・必要性能・スケジュール（今のホームページの内容）。'),
        'hojo-mirai.html': build_hojo('hojo-mirai', 'miraieco', 'Mirai <b>eco</b> house', 'みらいエコ住宅2026事業の対象・補助額・スケジュール（今のホームページの内容）。'),
        'hojo-kyuto.html': build_hojo('hojo-kyuto', 'kyutoshoene', 'Water <b>heater</b>', '給湯省エネ2026事業の対象・補助額・スケジュール（今のホームページの内容）。'),
    }
    for fn, html in extra.items():
        open(os.path.join(SITE, fn), 'w', encoding='utf-8').write(html)
        written.append(fn)
    print('書き出し:', ' '.join(written))


if __name__ == '__main__':
    main()
