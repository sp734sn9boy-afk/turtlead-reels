#!/usr/bin/env python3
"""_data/*.json から、施工事例・お客様の声・価格表・現場ブログ・チラシ・イベントのページを作る。
使い方: python3 _build/build.py
・ヘッダー/フッター/head はデザイン係の _parts/*.html を毎回読み込む（{{ROOT}} は下層で ../ に置き換え）
・トップ index.html の <!--LATEST_CHIRASHI--> 〜 <!--/LATEST_CHIRASHI--> の間を最新チラシで書き換える
標準ライブラリだけで動く。"""
import os, re, json, html, datetime, glob

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, '..'))
DATA = os.path.join(SITE, '_data')
PARTS = os.path.join(SITE, '_parts')
BASE = 'https://www.livingkamezawa.com'
TODAY = datetime.date.today()
DEMO_NOTE = 'このサイトは合同会社turtle adが作成したリニューアルの見本です'


def J(name):
    return json.load(open(os.path.join(DATA, name + '.json'), encoding='utf-8'))


def part(name):
    p = os.path.join(PARTS, name + '.html')
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


def e(s):
    return html.escape(s or '', quote=True)


def br(s):
    return e(s).replace('\n', '<br>')


def paras(s):
    out = []
    for chunk in re.split(r'\n{2,}', (s or '').strip()):
        if chunk.strip():
            out.append('<p>%s</p>' % br(chunk.strip()))
    return '\n'.join(out)


def short(s, n=70):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s if len(s) <= n else s[:n].rstrip() + '…'


def img(src, alt='', cls='', extra='', zoom=False):
    if not src:
        return ''
    t = '<img src="%s" alt="%s" loading="lazy" decoding="async"%s%s>' % (e(src), e(alt), (' class="%s"' % cls) if cls else '', extra)
    if zoom:
        t = '<a class="g-zoom" href="%s" data-zoom aria-label="%s を拡大">%s</a>' % (e(src), e(alt or '写真'), t)
    return t


# ---------------- 共通のページの外側 ----------------
ZOOM_JS = """<dialog class="g-lb" id="g-lb" aria-label="拡大表示"><button type="button" class="g-lb-x" aria-label="閉じる">閉じる ×</button><img alt=""></dialog>
<script>(function(){var d=document.getElementById('g-lb');if(!d||!d.showModal)return;var im=d.querySelector('img');
document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('[data-zoom]');if(a){ev.preventDefault();im.src=a.getAttribute('href');var i=a.querySelector('img');im.alt=i?i.alt:'';d.showModal();}
else if(ev.target===d||ev.target.closest('.g-lb-x')){d.close();}});})();</script>"""


def page(root, title, desc, body, extra_js=''):
    head = part('head').replace('{{TITLE}}', e(title)).replace('{{DESC}}', e(desc))
    head = head.replace('</head>', '<link rel="stylesheet" href="{{ROOT}}css/list.css?v=1216b">\n</head>', 1)
    if 'noindex' not in head:
        head = head.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n</head>', 1)
    foot = part('closing') + '\n' + part('footer')
    if DEMO_NOTE not in foot:
        foot += '\n<p class="g-demo">%s</p>' % DEMO_NOTE
    doc = head + '\n' + part('header') + '\n<main id="main" class="g-main">\n' + body + '\n</main>\n' + foot + '\n' + ZOOM_JS + extra_js + '\n</body>\n</html>\n'
    return doc.replace('{{ROOT}}', root)


def write(rel, doc):
    p = os.path.join(SITE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(doc)
    return rel


def ghead(en, jp, lead='', count=None, unit='', crumbs=()):
    c = ' <span>/</span> '.join(['<a href="{{ROOT}}index.html">トップ</a>'] + [('<a href="%s">%s</a>' % (h, e(t))) if h else e(t) for t, h in crumbs])
    num = ('<p class="g-count"><b>%d</b><small>%s</small></p>' % (count, e(unit))) if count is not None else ''
    return ('<header class="g-head"><div class="wrap">\n<nav class="g-crumb" aria-label="現在地">%s</nav>\n'
            '<div class="g-head-row"><div><p class="g-en">%s</p><h1 class="g-h1">%s</h1>%s</div>%s</div>\n</div></header>') % (
        c, e(en), e(jp), ('<p class="g-lead">%s</p>' % br(lead)) if lead else '', num)


# ---------------- 元のURL → 作ったページ ----------------
LINKMAP = {}


def link_for(url, root):
    p = url[len(BASE):] if url.startswith(BASE) else url
    p = re.sub(r'index\.html$', '', p)
    t = LINKMAP.get(p) or LINKMAP.get(p.rstrip('/') + '/')
    return (root + t) if t else None


def blocks_html(blocks, root, title):
    out, n = [], 0
    for b in blocks:
        t = b['t']
        if t == 'h':
            out.append('<h2 class="g-bh">%s</h2>' % br(b['text']))
        elif t == 'p':
            out.append('<p>%s</p>' % br(b['text']))
        elif t == 'img':
            n += 1
            cap = b.get('cap', '')
            out.append('<figure class="g-fig">%s%s</figure>' % (img(b['src'], cap or '%s 写真%d' % (title, n), zoom=True),
                                                                 ('<figcaption>%s</figcaption>' % br(cap)) if cap else ''))
        elif t == 'kv':
            out.append('<dl class="g-kv"><dt>%s</dt><dd>%s</dd></dl>' % (br(b['k']), br(b['v'])))
        elif t == 'rel':
            h = link_for(b['href'], root)
            if h:
                out.append('<p><a class="link" href="%s">%s</a></p>' % (h, e(b.get('text') or '関連ページ')))
    return '\n'.join(out)


# ---------------- 施工事例 ----------------
def build_works(W, voice_items):
    cats = W['categories']
    catname = {c['slug']: c['name'] for c in cats}
    items = W['items']
    N = len(items)
    for i, it in enumerate(items):
        it['_no'] = N - i
    for it in items:
        LINKMAP[it['url'][len(BASE):]] = 'works/%s.html' % it['id']
    made = []
    # 一覧
    cnt = {c['slug']: sum(1 for it in items if c['slug'] in it['cats']) for c in cats}
    chips = ['<button type="button" class="g-chip" data-f="all" aria-pressed="true"><span>All</span>すべて<i>%d</i></button>' % N]
    for k, c in enumerate(cats, 1):
        if cnt[c['slug']]:
            chips.append('<button type="button" class="g-chip" data-f="%s" aria-pressed="false"><span>%02d</span>%s<i>%d</i></button>' % (
                c['slug'], k, e(c['name']), cnt[c['slug']]))
    cards = []
    for it in items:
        meta = ' ・ '.join(x for x in [it['area'], it['period'] and '工期 ' + it['period'], it['cost'] and '費用 ' + it['cost']] if x)
        cn = '・'.join(catname.get(c, '') for c in it['cats']) or it['category']
        cards.append(
            '<article class="g-card" data-cats="%s"><a href="%s.html">\n<div class="g-ph">%s</div>\n'
            '<div class="g-card-tx"><p class="g-no"><em>No.</em>%03d<span>%s</span></p><h2>%s</h2>%s%s</div></a></article>' % (
                ' '.join(it['cats']), it['id'], img(it['thumb'] or it['cover'], it['title']), it['_no'], e(cn), e(it['title']),
                ('<p class="g-catch">%s</p>' % e(it['catch'])) if it['catch'] else '', ('<p class="g-meta">%s</p>' % e(meta)) if meta else ''))
    body = ghead('Works', '施工事例', '湧水町・伊佐市・霧島市・姶良市・えびの市を中心に、これまで手がけた工事をご紹介します。', N, '件の事例',
                 [('施工事例', None)])
    body += ('\n<section class="wrap g-sec"><div class="g-chips" role="group" aria-label="工事の種類で絞り込む">%s</div>\n'
             '<p class="g-shown" aria-live="polite"></p>\n<div class="g-mag" id="g-list">\n%s\n</div></section>') % ('\n'.join(chips), '\n'.join(cards))
    js = """<script>(function(){var list=document.getElementById('g-list');if(!list)return;var cards=[].slice.call(list.children);
var chips=[].slice.call(document.querySelectorAll('.g-chip'));var shown=document.querySelector('.g-shown');
var pat=['xl','m','m','s','s','s','m','m','s','s','s'];
function apply(f){var k=0;cards.forEach(function(c){var on=f==='all'||(' '+c.dataset.cats+' ').indexOf(' '+f+' ')>=0;c.hidden=!on;c.classList.remove('xl','m','s');if(on){c.classList.add(pat[k%pat.length]);k++;}});
chips.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===f?'true':'false');});if(shown)shown.textContent=k+'件を表示しています';}
chips.forEach(function(b){b.addEventListener('click',function(){apply(b.dataset.f);history.replaceState(null,'',b.dataset.f==='all'?location.pathname:'#'+b.dataset.f);});});
var h=location.hash.slice(1);apply(chips.some(function(b){return b.dataset.f===h;})?h:'all');})();</script>"""
    made.append(write('works/index.html', page('../', '施工事例', 'リビング亀沢の施工事例%d件。浴室・キッチン・トイレ・外壁屋根・全面リフォームなど。' % N, body, js)))
    # 声へのリンク（声→事例 の逆引き）
    v_by_work = {}
    for v in voice_items:
        for r in v['related_works']:
            v_by_work.setdefault(re.sub(r'index\.html$', '', r[len(BASE):]), []).append(v)
    for i, it in enumerate(items):
        made.append(write('works/%s.html' % it['id'], page('../', it['title'], short(' '.join(it['demand'] + it['proposal']) or it['title'], 110),
                                                          work_detail(it, items, i, catname, v_by_work.get(it['url'][len(BASE):], [])))))
    return made


KIND_EN = {'before': 'Before', 'during': 'Process', 'after': 'After', '': 'Photo'}
KIND_JP = {'before': '施工前', 'during': '施工中', 'after': '施工後', '': ''}


def work_detail(it, items, i, catname, voices):
    root = '../'
    cn = '・'.join(catname.get(c, '') for c in it['cats']) or it['category']
    facts = [(k, v) for k, v in [('エリア', it['area']), ('工期', it['period']), ('費用', it['cost'])] if v]
    s = [ghead('Case No.%03d' % it['_no'], it['title'], '', None, '', [('施工事例', 'index.html'), (it['title'], None)])]
    s.append('<div class="wrap"><p class="g-tags">%s</p></div>' % ''.join('<a href="index.html#%s">%s</a>' % (c, e(catname.get(c, c))) for c in it['cats']))
    if facts:
        s.append('<div class="wrap"><dl class="g-facts">%s</dl></div>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (e(k), br(v)) for k, v in facts))
    secs = [dict(x) for x in it['sections']]
    # 先頭の見出しなし写真1枚＝トップ写真
    hero = ''
    if secs and not secs[0]['heading'] and len([b for b in secs[0]['items'] if b['t'] == 'img']) == 1 and len(secs) > 1:
        hb = [b for b in secs[0]['items'] if b['t'] == 'img'][0]
        hero = hb['src']
        secs[0] = dict(secs[0], items=[b for b in secs[0]['items'] if b is not hb])
    hero = hero or it['cover']
    if hero:
        s.append('<figure class="wrap g-cover">%s</figure>' % img(hero, it['title'] + ' 完成写真', zoom=True))
    # データ表・ご要望・ご提案
    side = []
    if it['data']:
        side.append('<div class="g-data"><p class="g-lab"><em>Data</em>施工事例データ</p><table class="g-spec">%s</table></div>' %
                    ''.join('<tr><th>%s</th><td>%s</td></tr>' % (br(k), br(v)) for k, v in it['data']))
    q = []
    for d in it['demand']:
        q.append('<blockquote class="g-q"><p class="g-lab"><em>Request</em>お客様のご要望</p>%s</blockquote>' % paras(d))
    for d in it['proposal']:
        q.append('<blockquote class="g-q is-pro"><p class="g-lab"><em>Proposal</em>ご提案内容</p>%s</blockquote>' % paras(d))
    if side or q:
        s.append('<section class="wrap g-two%s">%s%s</section>' % ('' if (side and q) else ' is-solo', ''.join(side), ('<div>%s</div>' % ''.join(q)) if q else ''))
    # 写真の章
    n, k = 0, 0
    for sec in secs:
        bl = sec['items']
        if not bl and not sec['heading']:
            continue
        k += 1
        imgs = [b for b in bl if b['t'] == 'img']
        kinds = {b.get('kind') for b in imgs}
        head = sec['heading'] or KIND_JP.get(sec['kind'], '') or '写真'
        s.append('<section class="wrap g-chap"><header class="g-chap-h"><span class="g-chap-no">%02d</span><p class="g-en-s">%s</p><h2>%s</h2></header>' % (
            k, KIND_EN.get(sec['kind'], 'Photo'), br(head)))
        if 'before' in kinds and 'after' in kinds:
            # 新しい形：工事後と工事前が組になっている
            pairs, cur = [], {}
            for b in bl:
                if b['t'] != 'img':
                    continue
                kd = b.get('kind') or 'after'
                if kd in cur:
                    pairs.append(cur); cur = {}
                cur[kd] = b
            if cur:
                pairs.append(cur)
            for pi, pr in enumerate(pairs, 1):
                cells = []
                for kd in ('before', 'after'):
                    if kd in pr:
                        n += 1
                        b = pr[kd]
                        cells.append('<figure class="g-fig is-%s"><span class="g-badge">%s</span>%s%s</figure>' % (
                            kd, 'Before 工事前' if kd == 'before' else 'After 工事後', img(b['src'], '%s %s %d' % (it['title'], KIND_JP[kd], pi), zoom=True),
                            ('<figcaption>%s</figcaption>' % br(b['cap'])) if b.get('cap') else ''))
                s.append('<div class="g-pair">%s</div>' % ''.join(cells))
            rest = [b for b in bl if b['t'] != 'img']
            if rest:
                s.append('<div class="g-text">%s</div>' % blocks_html(rest, root, it['title']))
        else:
            grid, txts = [], []
            for b in bl:
                if b['t'] == 'img':
                    n += 1
                    cap = b.get('cap', '')
                    grid.append('<figure class="g-fig">%s%s</figure>' % (img(b['src'], cap.split('\n')[0][:40] if cap else '%s 写真%d' % (it['title'], n), zoom=True),
                                                                         ('<figcaption>%s</figcaption>' % br(cap)) if cap else ''))
                else:
                    if grid:
                        s.append('<div class="g-grid%s">%s</div>' % (' is-one' if len(grid) == 1 else '', ''.join(grid))); grid = []
                    s.append('<div class="g-text">%s</div>' % blocks_html([b], root, it['title']))
            if grid:
                s.append('<div class="g-grid%s">%s</div>' % (' is-one' if len(grid) == 1 else '', ''.join(grid)))
        s.append('</section>')
    if voices:
        vv = voices[0]
        s.append('<section class="wrap g-chap"><a class="g-vlink" href="../voice/%s.html"><span class="g-en-s">Voice</span><b>%s</b><span>%s</span></a></section>' % (
            vv['id'], e(vv['title']), e(short(' '.join(vv['text']), 60))))
    s.append('<p class="wrap g-src">元のページ：<a href="%s" rel="nofollow">%s</a></p>' % (e(it['url']), e(it['url'])))
    s.append(prevnext([(x['id'] + '.html', x['title']) for x in items], i, 'index.html', '施工事例の一覧へ'))
    return '\n'.join(s)


def prevnext(lst, i, back, backlabel):
    pv = lst[i - 1] if i > 0 else None
    nx = lst[i + 1] if i + 1 < len(lst) else None
    a = '<a class="g-pn-a is-prev" href="%s"><small>前へ</small><span>%s</span></a>' % (pv[0], e(pv[1])) if pv else '<span></span>'
    b = '<a class="g-pn-a is-next" href="%s"><small>次へ</small><span>%s</span></a>' % (nx[0], e(nx[1])) if nx else '<span></span>'
    return '<nav class="wrap g-pn" aria-label="前後のページ">%s<a class="g-pn-back" href="%s">%s</a>%s</nav>' % (a, back, e(backlabel), b)


# ---------------- お客様の声 ----------------
def build_voice(V):
    made = []
    for v in V:
        LINKMAP[v['url'][len(BASE):]] = 'voice/%s.html' % v['id']
    cards = []
    for i, v in enumerate(V, 1):
        cards.append('<article class="g-vc"><a href="%s.html"><div class="g-ph">%s</div><div><p class="g-no"><em>Voice</em>%02d</p>'
                     '<p class="g-vq">%s</p><p class="g-meta">%s</p></div></a></article>' % (
                         v['id'], img(v['thumb'], v['title']), i, e(short(' '.join(v['text']), 64)), e(v['title'])))
    body = ghead('Voice', 'お客様の声', '工事を終えたお客様から、アンケートでいただいた言葉をそのまま掲載しています。', len(V), '件の声', [('お客様の声', None)])
    body += '\n<section class="wrap g-sec"><div class="g-vgrid">%s</div></section>' % '\n'.join(cards)
    made.append(write('voice/index.html', page('../', 'お客様の声', 'リビング亀沢でリフォームされたお客様の声 %d件。' % len(V), body)))
    for i, v in enumerate(V):
        s = [ghead('Voice No.%02d' % (i + 1), v['title'], '', None, '', [('お客様の声', 'index.html'), (v['title'], None)])]
        ph = ''.join('<figure class="g-fig">%s</figure>' % img(p['src'], v['title'] + ' アンケート', zoom=True) for p in v['photos'])
        tx = ''.join('<h2 class="g-bh">%s</h2>' % br(h) for h in v['headings']) + ''.join(paras(t) for t in v['text'])
        s.append('<section class="wrap g-voice"><div class="g-voice-ph">%s</div><div class="g-voice-tx"><span class="g-qm" aria-hidden="true">“</span>%s'
                 '<p class="g-sign">%s</p></div></section>' % (ph, tx, e(' '.join(x for x in [v['area'], v['name']] if x))))
        rel = [link_for(r, '../') for r in v['related_works']]
        rel = [r for r in rel if r]
        if rel:
            s.append('<p class="wrap g-sec-s"><a class="link" href="%s">この方の施工事例を見る</a></p>' % rel[0])
        s.append('<p class="wrap g-src">元のページ：<a href="%s" rel="nofollow">%s</a></p>' % (e(v['url']), e(v['url'])))
        s.append(prevnext([(x['id'] + '.html', x['title']) for x in V], i, 'index.html', 'お客様の声の一覧へ'))
        made.append(write('voice/%s.html' % v['id'], page('../', v['title'], short(' '.join(v['text']), 110), '\n'.join(s))))
    return made


# ---------------- 価格表 ----------------
def build_menu(M):
    made = []
    items = M['items']
    for it in items:
        LINKMAP[it['url'][len(BASE):]] = 'menu/%s.html' % it['id']
    for c in M['categories']:
        LINKMAP['/menu/%s/' % c['slug']] = 'menu/index.html'
    blocks = []
    for k, c in enumerate(M['categories'], 1):
        rows = []
        for it in [x for x in items if x['category'] == c['slug']]:
            rows.append('<li><a href="%s.html"><span class="g-mi-ph">%s</span><span class="g-mi-name">%s</span>'
                        '<span class="g-mi-price"><small>%s</small><b>%s</b><small>%s</small></span></a></li>' % (
                            it['id'], img(it['image'], it['name']), e(it['name']), e(it['price_label']), e(it['price']), e(it['tax'])))
        blocks.append('<section class="g-mcat" id="%s"><header class="g-mcat-h"><span class="g-chap-no">%02d</span><h2>%s</h2>'
                      '<p class="g-from"><b>%s</b><small>%s</small></p></header><ul class="g-mlist">%s</ul></section>' % (
                          c['slug'], k, e(c['name']), e(c['from_price']), e(c['tax']), ''.join(rows)))
    body = ghead('Price', 'リフォーム価格表', M.get('intro', ''), len(items), '商品', [('リフォーム価格表', None)])
    body += '\n<div class="wrap g-sec"><nav class="g-chips is-static" aria-label="種類">%s</nav>%s</div>' % (
        ''.join('<a class="g-chip" href="#%s"><span>%02d</span>%s</a>' % (c['slug'], k, e(c['name'])) for k, c in enumerate(M['categories'], 1)), ''.join(blocks))
    made.append(write('menu/index.html', page('../', 'リフォーム価格表', '給湯器・キッチン・浴室・トイレのリフォーム価格表。', body)))
    for i, it in enumerate(items):
        s = [ghead(it['category_name'], it['title'], '', None, '', [('リフォーム価格表', 'index.html'), (it['category_name'], 'index.html#' + it['category']), (it['title'], None)])]
        fl = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (br(k), br(v)) for k, v in it['fields'])
        inc = ''
        if it['includes']:
            inc = '<p class="g-inc-n">%s</p><ul class="g-inc">%s</ul>' % (e(it['includes_note']), ''.join('<li>%s</li>' % e(x) for x in it['includes']))
        s.append('<section class="wrap g-prod"><figure class="g-prod-ph">%s</figure><div>'
                 '<div class="g-price"><p class="g-lab"><em>Special price</em>%s</p><p class="g-price-n"><b>%s</b><small>%s</small></p>%s%s</div>'
                 '<dl class="g-fields">%s</dl></div></section>' % (
                     img(it['image'], it['name'], zoom=True), e(it['price_label']), e(it['price']), e(it['tax']),
                     ('<p class="g-period">%s</p>' % e(it['period'])) if it['period'] else '', inc, fl))
        s.append('<p class="wrap g-src">元のページ：<a href="%s" rel="nofollow">%s</a></p>' % (e(it['url']), e(it['url'])))
        s.append(prevnext([(x['id'] + '.html', x['title']) for x in items], i, 'index.html', '価格表の一覧へ'))
        made.append(write('menu/%s.html' % it['id'], page('../', it['title'] + '（価格表）', '%s %s %s%s' % (it['category_name'], it['title'], it['price'], it['tax']), '\n'.join(s))))
    return made


# ---------------- 現場ブログ ----------------
def build_blog(B):
    made = []
    for b in B:
        LINKMAP[b['url'][len(BASE):]] = 'blog/%s.html' % b['id']
    rows = []
    for b in B:
        y, m, d = (b['date'].split('-') + ['', '', ''])[:3]
        rows.append('<li><a href="%s.html"><time datetime="%s"><b>%s.%s</b><small>%s</small></time><span class="g-bt">%s</span><span class="g-ph">%s</span></a></li>' % (
            b['id'], e(b['date']), e(m), e(d), e(y), e(b['title']), img(b['thumb'], b['title'])))
    body = ghead('Journal', '現場ブログ', 'ショールームや現場の日々、お知らせをつづっています。', len(B), '件の記事', [('現場ブログ', None)])
    body += '\n<section class="wrap g-sec"><ul class="g-blist">%s</ul></section>' % ''.join(rows)
    made.append(write('blog/index.html', page('../', '現場ブログ', 'リビング亀沢の現場ブログ。', body)))
    for i, b in enumerate(B):
        s = [ghead(b['date'].replace('-', '.'), b['title'], '', None, '', [('現場ブログ', 'index.html'), (b['title'], None)])]
        if b.get('theme'):
            s.append('<div class="wrap"><p class="g-tags"><span>テーマ：%s</span></p></div>' % e(b['theme']))
        s.append('<article class="wrap g-article">%s</article>' % blocks_html(b['blocks'], '../', b['title']))
        s.append('<p class="wrap g-src">元のページ：<a href="%s" rel="nofollow">%s</a></p>' % (e(b['url']), e(b['url'])))
        s.append(prevnext([(x['id'] + '.html', x['title']) for x in B], i, 'index.html', '記事の一覧へ'))
        made.append(write('blog/%s.html' % b['id'], page('../', b['title'], short(' '.join(x.get('text', '') for x in b['blocks'] if x['t'] == 'p'), 110) or b['title'], '\n'.join(s))))
    return made


# ---------------- チラシ ----------------
def sheet_html(sh, title, big=False):
    lab = '%s（%s）' % (title, sh['side']) if sh['side'] else title
    t = '<figure class="g-sheet">%s<figcaption><span class="g-side">%s</span>%s</figcaption></figure>' % (
        img(sh['image'], lab, zoom=True), e(sh['side'] and ('表' if sh['side'] == '表' else '裏') or 'チラシ'), '<small>タップで拡大</small>')
    return t


def build_chirashi(C):
    items = C['items']
    made = []
    if not items:
        return made
    latest = items[0]
    s = [ghead('Leaflet', '最新チラシ情報', '毎月の折込チラシをこちらでもご覧いただけます。画像をタップすると大きく表示します。', None, '', [('最新チラシ情報', None)])]
    s.append('<section class="wrap g-latest"><header class="g-chap-h"><span class="g-chap-no">%s</span><p class="g-en-s">Latest</p><h2>%s</h2></header>' % (
        e('%d.%02d' % (latest['year'], latest['month'])) if latest.get('year') else 'New', e(latest['title'])))
    s.append('<div class="g-sheets">%s</div>' % ''.join(sheet_html(sh, latest['title'], True) for sh in latest['sheets']))
    txt = ''
    for sh in latest['sheets']:
        if sh['heading'] or sh['text']:
            txt += '<div><p class="g-lab"><em>%s</em></p>%s%s</div>' % (e('Front' if sh['side'] == '表' else 'Back' if sh['side'] == '裏' else 'Note'),
                                                                     ('<h3>%s</h3>' % br(sh['heading'])) if sh['heading'] else '', paras(sh['text']))
    if txt:
        s.append('<div class="g-sheet-tx">%s</div>' % txt)
    s.append('</section>')
    # 過去のチラシ（年ごと）
    past = items[1:]
    years = []
    for it in past:
        y = it.get('year') or 0
        if not years or years[-1][0] != y:
            years.append((y, []))
        years[-1][1].append(it)
    s.append('<section class="wrap g-sec"><header class="g-chap-h"><p class="g-en-s">Archive</p><h2>過去のチラシ</h2></header>')
    for y, lst in years:
        s.append('<div class="g-year"><p class="g-year-n">%s</p><div class="g-past">%s</div></div>' % (
            e(str(y)) if y else 'それ以前',
            ''.join('<article class="g-pc"><div class="g-pc-im">%s</div><h3>%s</h3>%s</article>' % (
                ''.join(img(sh['image'], '%s %s' % (it['title'], sh['side']), zoom=True) for sh in it['sheets']), e(it['title']),
                ''.join('<p class="g-pc-t">%s</p>' % e(sh['heading']) for sh in it['sheets'] if sh['heading'])) for it in lst)))
    s.append('</section>')
    made.append(write('chirashi/index.html', page('../', '最新チラシ情報', '%s。リビング亀沢の最新チラシと過去のチラシ。' % latest['title'], '\n'.join(s))))
    LINKMAP['/chirashi/'] = 'chirashi/index.html'
    return made


def latest_snippet(C):
    """トップページの「最新チラシ」に入れるHTML（トップは list.css を読まないので最低限の見た目をここに書く）"""
    if not C['items']:
        return ''
    it = C['items'][0]
    ims = ''.join('<a href="chirashi/index.html" class="lc-im"><img src="%s" alt="%s" loading="lazy" decoding="async"><span>%s</span></a>' % (
        e(sh['image']), e('%s（%s）' % (it['title'], sh['side']) if sh['side'] else it['title']), e(sh['side'] or 'チラシ')) for sh in it['sheets'])
    ym = ('%d.%02d' % (it['year'], it['month'])) if it.get('year') else ''
    return ('<div class="lc" data-built="build.py">'
            '<style>.lc{display:grid;gap:18px}.lc-top{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}'
            '.lc-top b{font-family:var(--latin);font-style:italic;font-weight:400;font-size:clamp(30px,4vw,48px);color:var(--brass-d)}'
            '.lc-top span{font-family:var(--serif);font-size:clamp(18px,2vw,24px);letter-spacing:.08em}'
            '.lc-ims{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}'
            '.lc-im{position:relative;display:block;border:1px solid var(--sand);background:#fff;padding:8px}.lc-im img{width:100%%;aspect-ratio:3/4;object-fit:cover;object-position:top}'
            '.lc-im span{position:absolute;left:8px;top:8px;background:var(--ink);color:var(--paper);font-size:13px;padding:2px 10px}</style>'
            '<p class="lc-top"><b>%s</b><span>%s</span></p><div class="lc-ims">%s</div>'
            '<p><a class="link" href="chirashi/index.html">チラシを大きく見る</a></p></div>') % (e(ym), e(it['title']), ims)


def update_top(C):
    p = os.path.join(SITE, 'index.html')
    if not os.path.exists(p):
        return False
    s = open(p, encoding='utf-8').read()
    a, b = '<!--LATEST_CHIRASHI-->', '<!--/LATEST_CHIRASHI-->'
    if a not in s or b not in s:
        return False
    i, j = s.index(a) + len(a), s.index(b)
    new = s[:i] + '\n' + latest_snippet(C) + '\n' + s[j:]
    if new != s:
        open(p, 'w', encoding='utf-8').write(new)
    return True


# ---------------- イベント ----------------
def ended(ev):
    if ev.get('end'):
        try:
            return datetime.date.fromisoformat(ev['end']) < TODAY
        except ValueError:
            pass
    return bool(ev.get('ended_on_site'))


def build_events(E):
    E = sorted(E, key=lambda x: x.get('end', ''), reverse=True)
    s = [ghead('Events', 'イベント情報', 'ショールームでの相談会や見学会のお知らせです。', None, '', [('イベント情報', None)])]
    up = [x for x in E if not ended(x)]
    if not up:
        s.append('<p class="wrap g-none">ただいま開催予定のイベントはありません。次回のお知らせをお待ちください。</p>')
    s.append('<section class="wrap g-sec g-evs">')
    for ev in E:
        fin = ended(ev)
        info = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (br(k), br(v)) for k, v in ev['info'] if k != 'イベント名')
        s.append('<article class="g-ev%s"><div class="g-ev-im">%s</div><div class="g-ev-tx"><p class="g-status">%s</p><h2>%s</h2><dl class="g-fields">%s</dl>%s</div></article>' % (
            ' is-fin' if fin else '', img(ev['image'], ev['title'], zoom=True), '終了しました' if fin else '開催予定', e(ev['title']), info,
            ('<div class="g-ev-body">%s</div>' % blocks_html([b for b in ev['body'] if not (b['t'] == 'img' and b['src'] == ev['image'])], '../', ev['title'])) if ev['body'] and not fin else ''))
    s.append('</section>')
    LINKMAP['/events/'] = 'events/index.html'
    return [write('events/index.html', page('../', 'イベント情報', 'リビング亀沢のイベント・相談会のお知らせ。', '\n'.join(s)))]


def main():
    W, V, M, B, C, E = J('works'), J('voice'), J('menu'), J('blog'), J('chirashi'), J('events')
    # 先にリンク先を登録（声⇔事例の相互リンク用）
    for it in W['items']:
        LINKMAP[it['url'][len(BASE):]] = 'works/%s.html' % it['id']
    for v in V:
        LINKMAP[v['url'][len(BASE):]] = 'voice/%s.html' % v['id']
    LINKMAP.update({'/works/': 'works/index.html', '/voice/': 'voice/index.html', '/menu/': 'menu/index.html', '/blog/': 'blog/index.html',
                    '/chirashi/': 'chirashi/index.html', '/events/': 'events/index.html'})
    # 古い生成ページを消してから作り直す（データから消した分が残らないように）
    for d in ['works', 'voice', 'menu', 'blog', 'chirashi', 'events']:
        for f in glob.glob(os.path.join(SITE, d, '*.html')):
            os.remove(f)
    made = []
    made += build_menu(M)
    made += build_blog(B)
    made += build_chirashi(C)
    made += build_events(E)
    made += build_voice(V)
    made += build_works(W, V)
    top = update_top(C)
    print('作ったページ:', len(made))
    for d in ['works', 'voice', 'menu', 'blog', 'chirashi', 'events']:
        print('  %-9s %d' % (d, sum(1 for m in made if m.startswith(d + '/'))))
    print('トップの最新チラシ:', '更新しました' if top else '目印 <!--LATEST_CHIRASHI--> が無いので未更新')


if __name__ == '__main__':
    main()
