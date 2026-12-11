# 伊佐愛林有限会社 見本サイト（turtle ad 2026-12）5ページを書き出す
# 使い方: python3 tools/build.py  → site/*.html を作り直す（css/js は site/css, site/js を直接編集）
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'site')
V = '2'
TEL = '0995-22-6369'
TELL = 'tel:0995226369'
FAX = '0995-28-0288'
KTEL = '0995-56-8212'
KTELL = 'tel:0995568212'

I_TEL = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/></svg>'
I_MAIL = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
I_LEAF = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 20c0-9 6-15 16-16-1 10-7 16-16 16Z"/><path d="M4 20 13 11"/></svg>'
NOTE = '<span class="img-note">※イメージ</span>'

PAGES = [('index.html', 'トップ', 'TOP'), ('business.html', '事業内容', 'OUR WORK'),
         ('partner.html', 'サステナブルパートナー', 'PARTNER'), ('recruit.html', '採用情報', 'RECRUIT'),
         ('company.html', '会社概要', 'COMPANY')]


def ln(*parts):
    return ''.join('<span class="ln"><span>%s</span></span>' % p for p in parts)


def fig(src, alt='', stock=True, cls='', attrs='', w=1600, h=1067, lazy=True, pos=''):
    st = ' style="object-position:%s"' % pos if pos else ''
    return '<div class="fig %s" %s><img src="img/%s" alt="%s" width="%d" height="%d"%s%s>%s</div>' % (
        cls, attrs, src, alt, w, h, ' loading="lazy"' if lazy else '', st, NOTE if stock else '')


def btn(href, label, cls='', icon=''):
    return '<a class="btn %s" href="%s">%s<span>%s</span><i aria-hidden="true"></i></a>' % (cls, href, icon, label)


def marquee(words, cls='', d='l', speed=40):
    items = ''.join('<span class="marquee__item">%s</span>' % w for w in words)
    return '<div class="marquee %s" data-dir="%s" data-speed="%d" aria-hidden="true"><div class="marquee__track">%s</div></div>' % (cls, d, speed, items)


def eyebrow(en, jp=''):
    return '<p class="eyebrow"><span>%s</span>%s</p>' % (en, ('<small>%s</small>' % jp) if jp else '')


def head(title, desc, body_cls=''):
    return f'''<!doctype html>
<html lang="ja">
<head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-GMV9JL9JLK"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-GMV9JL9JLK');</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0c1812">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="img/favicon.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css?v={V}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{body_cls}">
<a class="sr" href="#main">本文へ</a>
<div class="prog" aria-hidden="true"></div>
<div class="loader" aria-hidden="true">
  <div class="loader__p loader__p--l"></div><div class="loader__p loader__p--r"></div>
  <div class="loader__c">
    <svg class="loader__ring" viewBox="0 0 120 120"><circle cx="60" cy="60" r="56"/><circle cx="60" cy="60" r="44"/><circle cx="60" cy="60" r="31"/><circle cx="60" cy="60" r="18"/></svg>
    <p class="loader__pro">山のプロフェッショナル</p>
    <img class="loader__logo" src="img/logo-white.png" alt="" width="1381" height="177">
    <p class="loader__en">ISA AIRIN</p>
  </div>
</div>
'''


def header(cur):
    links = ''.join('<a href="%s"%s><small>%s</small>%s</a>' % (f, ' aria-current="page"' if f == cur else '', en, jp) for f, jp, en in PAGES)
    return f'''<header class="hd">
  <div class="hd__in">
    <a class="logo" href="index.html" aria-label="伊佐愛林有限会社 トップへ">
      <span class="logo__pro">山のプロフェッショナル</span>
      <img src="img/logo-white.png" alt="伊佐愛林有限会社" width="1381" height="177">
    </a>
    <nav class="nav" id="nav" aria-label="メインメニュー">
      <div class="nav__list">{links}</div>
      <div class="nav__sub">
        <a class="nav__tel" href="{TELL}">{I_TEL}<span><small>お電話でのご相談</small>{TEL}</span></a>
        <a class="nav__cta" href="company.html#contact">山のご相談</a>
      </div>
      <p class="nav__ghost" aria-hidden="true">ISA AIRIN</p>
    </nav>
    <a class="hd__tel" href="{TELL}" aria-label="電話をかける {TEL}">{I_TEL}</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav"><span class="sr">メニューを開く</span><i></i><i></i><b>MENU</b></button>
  </div>
</header>
<main id="main">
'''


def contact_band():
    return f'''<section class="cta" aria-labelledby="cta-h">
  <div class="cta__bg" data-para="8"><img src="img/px-dawn-valley.jpg" alt="" width="1800" height="1200" loading="lazy"></div>
  <span class="img-note">※イメージ</span>
  <div class="wrap cta__in">
    {eyebrow('CONTACT', 'お問い合わせ')}
    <h2 class="cta__t" id="cta-h" data-lines>{ln('山に関するお悩み・ご相談は、', '伊佐愛林まで。')}</h2>
    <p class="cta__d" data-up>山の管理、立木の買取、除草のご依頼、採用・協力会社のお問い合わせも。お気軽にどうぞ。</p>
    <div class="cta__btns" data-up>
      <a class="cta__tel" href="{TELL}">{I_TEL}<span><small>電話で相談する</small><b>{TEL}</b></span></a>
      <a class="cta__form" href="company.html#contact">{I_MAIL}<span><small>入力して送るだけ</small><b>フォームで問い合わせる</b></span></a>
    </div>
  </div>
</section>
'''


def footer(cur):
    nav = ''.join('<a href="%s">%s</a>' % (f, jp) for f, jp, en in PAGES) + '<a href="company.html#contact">お問い合わせ</a>'
    return f'''</main>
<footer class="ft">
  <div class="wrap">
    <div class="ft__g">
      <div class="ft__brand">
        <p class="ft__pro">山のプロフェッショナル</p>
        <img class="ft__logo" src="img/logo-white.png" alt="伊佐愛林有限会社" width="1381" height="177" loading="lazy">
        <p class="ft__copy-l">「伐ったら植える」。<br>伊佐の山を、次の世代へ。</p>
      </div>
      <div class="ft__bases">
        <div class="ft__base">
          <p class="ft__bn">本社</p>
          <p>〒895-2526<br>鹿児島県伊佐市大口宮人502-188</p>
          <p class="ft__tels"><a href="{TELL}">TEL {TEL}</a><span>FAX {FAX}</span></p>
        </div>
        <div class="ft__base">
          <p class="ft__bn">霧島営業所</p>
          <p>〒899-4203<br>鹿児島県霧島市霧島大窪785-425</p>
          <p class="ft__tels"><a href="{KTELL}">TEL {KTEL}</a></p>
        </div>
      </div>
      <nav class="ft__nav" aria-label="フッターメニュー">{nav}</nav>
    </div>
    <div class="ft__copy"><span>&copy; ISA AIRIN Co., Ltd.</span><span>見本サイト（制作：turtle ad）</span></div>
  </div>
  <p class="ft__ghost" aria-hidden="true">ISA AIRIN</p>
</footer>
<nav class="fixbar" aria-label="すぐに連絡">
  <a class="fixbar__tel" href="{TELL}">{I_TEL}<span>電話する</span></a>
  <a class="fixbar__cta" href="company.html#contact">{I_LEAF}<span>山のご相談</span></a>
  <a class="fixbar__rec" href="recruit.html"><span>採用情報</span></a>
</nav>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js"></script>
<script src="js/main.js?v={V}"></script>
</body>
</html>
'''


def page(fn, title, desc, body, body_cls=''):
    html = head(title, desc, body_cls) + header(fn) + body + (contact_band() if fn not in ('company.html', 'recruit.html') else '') + footer(fn)
    with open(os.path.join(OUT, fn), 'w') as f:
        f.write(html)


def phero(en, jp, lead, img, alt, crumb, stock=True, pos='50% 50%', extra=''):
    return f'''<section class="phero" aria-labelledby="ph">
  <div class="phero__img"><img src="img/{img}" alt="{alt}" width="1600" height="1067" style="object-position:{pos}">{NOTE if stock else ''}</div>
  <div class="wrap phero__in">
    <p class="crumb"><a href="index.html">トップ</a><span aria-hidden="true">/</span><span>{crumb}</span></p>
    <p class="phero__en" aria-hidden="true">{ln(en)}</p>
    <h1 class="phero__jp" id="ph">{jp}</h1>
    <p class="phero__lead">{lead}</p>
    {extra}
  </div>
</section>
'''


def flow(steps, note=''):
    items = ''.join('<li><span class="flow__n">%02d</span><span class="flow__t">%s</span></li>' % (i + 1, s) for i, s in enumerate(steps))
    return '<div class="flow" data-up><p class="flow__h">FLOW <small>作業の流れ</small></p><ol>%s</ol>%s</div>' % (items, ('<p class="note">%s</p>' % note) if note else '')


def faq(items, pre):
    out = []
    for i, (q, a) in enumerate(items):
        out.append(f'<div class="faq__i" data-up><h3><button class="faq__q" aria-controls="{pre}{i}"><span class="faq__qm" aria-hidden="true">Q</span><span>{q}</span><i aria-hidden="true"></i></button></h3><div class="faq__a" id="{pre}{i}"><div><span class="faq__am" aria-hidden="true">A</span><p>{a}</p></div></div></div>')
    return '<div class="faq">%s</div>' % ''.join(out)


SDGS_BADGE = '<div class="sdgs-badge" aria-label="伊佐愛林 × SDGs"><span>伊佐愛林</span><b>×</b><span class="en">SDGs</span></div>'

# ======================= index =======================
CYCLE = [('伐', '伐る', 'HARVEST', '育った木を伐り、丸太として出荷する'),
         ('整', '整える', 'PREPARE', '伐ったあとの山を、植えられる状態に整える'),
         ('植', '植える', 'PLANT', '苗木を一本ずつ植え付ける'),
         ('育', '育てる', 'GROW', '下刈りなどで、苗木が育つまで手をかける'),
         ('巡', 'また、伐る', 'HARVEST AGAIN', '育った森が、次の世代の財産になる')]


def cycle_svg():
    import math
    nodes = []
    for i, (k, jp, en, d) in enumerate(CYCLE):
        a = math.radians(-90 + i * 72)
        x, y = 200 + 150 * math.cos(a), 200 + 150 * math.sin(a)
        nodes.append(f'<g class="cyc__node" data-i="{i}" transform="translate({x:.1f} {y:.1f})"><circle r="38"/><text class="k" y="2">{k if i < 4 else "伐"}</text><text class="n" y="-46">{i + 1:02d}</text></g>')
    return f'''<svg class="cyc__svg" viewBox="0 0 400 400" role="img" aria-label="伐る、整える、植える、育てる、また伐る、の5段階がめぐる図">
  <defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>
  <circle class="cyc__track" cx="200" cy="200" r="150"/>
  <circle class="cyc__arc" cx="200" cy="200" r="150" pathLength="100" transform="rotate(-90 200 200)"/>
  <g class="cyc__center"><text class="c1" x="200" y="182">伊佐愛林</text><text class="c2" x="200" y="214">×</text><text class="c3" x="200" y="246">SDGs</text></g>
  {''.join(nodes)}
</svg>'''


cycle_steps = ''.join(f'''<li class="cyc__step" data-i="{i}"><span class="cyc__no">{i + 1:02d}</span><div><p class="cyc__en">{en}</p><h3 class="cyc__jp">{jp}</h3><p class="cyc__d">{d}</p></div></li>''' for i, (k, jp, en, d) in enumerate(CYCLE))

index = f'''<section class="hero" aria-label="トップ">
  <div class="hero__bg"><img src="img/worker-forest-h.jpg" alt="ヘルメット姿の伊佐愛林の社員が、刈払機を持って植林地の下刈りをしている" width="1800" height="1200"></div>
  <div class="hero__body wrap">
    <p class="hero__en">YOUR SUSTAINABLE PARTNER</p>
    <h1 class="hero__title">{ln('あなたの', '「サステナブル', 'パートナー」。')}</h1>
    <p class="hero__sub">「伐ったら植える」。<br>先人が育てた伊佐の山を、<br class="sp">受け継ぎ、守り、次の世代へ。</p>
    <div class="btns hero__btns">{btn('company.html#contact', '山のご相談はこちら', 'btn--red')}{btn('recruit.html', '採用情報を見る', 'btn--glass')}</div>
  </div>
  <div class="hero__badge" aria-hidden="true"><svg viewBox="0 0 120 120"><defs><path id="hb" d="M60,60 m-47,0 a47,47 0 1,1 94,0 a47,47 0 1,1 -94,0"/></defs><text><textPath href="#hb">SUSTAINABLE PARTNER ・ ISA AIRIN ・ SINCE 1978 ・</textPath></text></svg><b>伊佐愛林<br><i>×</i><br>SDGs</b></div>
  <p class="hero__real">実際の現場写真</p>
  <p class="hero__scroll" aria-hidden="true"><i></i>SCROLL</p>
</section>

{marquee(['伐る', 'HARVEST', '植える', 'PLANT', '守る', 'PROTECT', 'FOREST CYCLE'], 'marquee--band', speed=46)}

<section class="sec nums-sec" aria-labelledby="num-h">
  <div class="nums-sec__bg" aria-hidden="true"><img src="img/px-bark.jpg" alt="" width="1600" height="1067" loading="lazy"></div>
  <div class="wrap">
    {eyebrow('ISA AIRIN IN NUMBERS', '数字で見る伊佐愛林')}
    <h2 class="sr" id="num-h">数字で見る伊佐愛林</h2>
    <div class="nums">
      <div class="num"><p class="num__v"><span data-count="1978" data-from="1900">1978</span></p><p class="num__l">設立<small>（昭和53年）</small></p></div>
      <div class="num"><p class="num__v"><span data-count="19">19</span><small>名</small></p><p class="num__l">従業員<small>（令和6年10月現在）</small></p></div>
      <div class="num"><p class="num__v"><small>約</small><span data-count="80">80</span><small>人</small></p><p class="num__l">造林の体制<small>（協力会社さまを含む）</small></p></div>
      <div class="num"><p class="num__v"><span data-count="2">2</span><small>市に拠点</small></p><p class="num__l">伊佐市（本社）<br>霧島市（霧島営業所）</p></div>
    </div>
  </div>
</section>

<section class="sec about" aria-labelledby="ab-h">
  <p class="ghost" aria-hidden="true">ISA FOREST</p>
  <div class="wrap about__g">
    <div class="about__txt">
      {eyebrow('ABOUT US', 'わたしたちについて')}
      <h2 class="h2" id="ab-h" data-lines>{ln('鹿児島の最北、', '伊佐の山と', 'ともに。')}</h2>
      <div class="lead" data-up>
        <p>伊佐愛林は、鹿児島の最北の町・伊佐市で、先人たちが作った美しい山々を受け継ぎ、守り、育てる会社です。</p>
        <p>木を伐り、また植える。この「森の循環」を、地域の山林所有者さまとともに回し続けています。</p>
      </div>
      <div class="btns" data-up>{btn('company.html', '会社概要を見る', 'btn--dark')}</div>
    </div>
    <div class="about__pics">
      {fig('px-cedar-slope.jpg', '斜面に育つ杉の森', True, 'about__p1', 'data-reveal', 800, 1200)}
      <div class="about__p2" data-reveal="r"><img src="img/logyard-aerial-small.jpg" alt="伊佐愛林の土場を上空から写した写真。丸太が並んでいる" width="512" height="288" loading="lazy"><span class="real-tag">実際の土場</span></div>
      <p class="about__vt" aria-hidden="true">伐ったら植える</p>
    </div>
  </div>
</section>

<section class="sec sec--ink pillars" aria-labelledby="pl-h">
  <div class="wrap">
    {eyebrow('OUR WORK', '事業の3本柱')}
    <h2 class="h2 h2--xl" id="pl-h" data-lines>{ln('伐る。', '植える。', '守る。')}</h2>
  </div>
  <div class="pl">
    <a class="pl__card" href="business.html#harvest" data-up>
      {fig('px-log-ends.jpg', '', False, 'pl__bg', 'data-para="6"', 1400, 787)}{NOTE}
      <span class="pl__k" aria-hidden="true">伐</span>
      <div class="pl__in"><p class="pl__no">01 <span>HARVEST</span></p><h3 class="pl__t">伐る</h3><p class="pl__d">育った木を伐り、丸太として世に送り出す「素材生産」。立木の買取もご相談ください。</p><span class="pl__more">くわしく見る<i aria-hidden="true"></i></span></div>
    </a>
    <a class="pl__card" href="business.html#plant" data-up>
      {fig('px-seedling.jpg', '', False, 'pl__bg', 'data-para="6"', 1200, 1800)}{NOTE}
      <span class="pl__k" aria-hidden="true">植</span>
      <div class="pl__in"><p class="pl__no">02 <span>PLANT</span></p><h3 class="pl__t">植える</h3><p class="pl__d">伐ったあとの山に苗木を植え、下刈りで育てる「造林」。素材生産とならぶ、私たちの事業の核です。</p><span class="pl__more">くわしく見る<i aria-hidden="true"></i></span></div>
    </a>
    <a class="pl__card" href="business.html#protect" data-up>
      {fig('px-forest-rays.jpg', '', False, 'pl__bg', 'data-para="6"', 1400, 933)}{NOTE}
      <span class="pl__k" aria-hidden="true">守</span>
      <div class="pl__in"><p class="pl__no">03 <span>PROTECT</span></p><h3 class="pl__t">守る</h3><p class="pl__d">山林の管理のお手伝いから、太陽光発電所などの除草まで。手の届きにくい場所を守ります。</p><span class="pl__more">くわしく見る<i aria-hidden="true"></i></span></div>
    </a>
  </div>
</section>

<section class="sec cyc" aria-labelledby="cy-h">
  <div class="wrap">
    <div class="cyc__head">
      {eyebrow('FOREST CYCLE', '森の循環')}
      <h2 class="h2" id="cy-h" data-lines>{ln('「伐ったら植える」。', '森は、めぐる。')}</h2>
      <p class="lead" data-up>木を伐って終わり、にはしません。<br>伐った山に、次の森を育てます。</p>
    </div>
    <div class="cyc__g">
      <div class="cyc__fig">{cycle_svg()}</div>
      <ol class="cyc__steps">{cycle_steps}</ol>
    </div>
  </div>
</section>

<section class="owner" aria-labelledby="ow-h">
  <div class="owner__pic">{fig('px-fog-mountain.jpg', '霧のかかる山の森', True, '', 'data-reveal="l"', 1800, 1200)}</div>
  <div class="owner__txt">
    {eyebrow('FOR FOREST OWNERS', '山林所有者さまへ')}
    <h2 class="h2" id="ow-h" data-lines>{ln('その山、どうするか。', '一緒に考えます。')}</h2>
    <ul class="worries" data-up>
      <li>相続した山が<br>どこにあるか分からない</li>
      <li>手入れが<br>できていない</li>
      <li>木を売れるのか<br>知りたい</li>
    </ul>
    <p class="lead" data-up>山に関するお悩みは、山のプロにご相談ください。立木の買取から、伐ったあとの植え付け、その後の管理まで、山林所有者さまのサステナブルパートナーとしてお手伝いします。</p>
    <div class="btns" data-up>{btn('partner.html', '山のご相談はこちら', 'btn--red')}</div>
  </div>
</section>

<section class="recin" aria-labelledby="rc-h">
  <div class="recin__bg" data-para="10"><img src="img/worker-forest-h.jpg" alt="" width="1800" height="1200" loading="lazy"></div>
  <p class="recin__word" aria-hidden="true">RECRUIT</p>
  <div class="wrap recin__in">
    {eyebrow('RECRUIT', '採用情報')}
    <h2 class="recin__t" id="rc-h" data-lines>{ln('山で働く、', 'という生き方。')}</h2>
    <p class="recin__d" data-up>林内作業者を募集しています。年齢不問、経験がなくても大丈夫。伊佐の山で、手に職をつけませんか。</p>
    <ul class="tags" data-up><li>未経験歓迎</li><li>年齢不問</li><li>日曜・祝日休み</li><li>社会保険完備</li></ul>
    <div class="btns" data-up>{btn('recruit.html', '採用情報を見る', 'btn--light')}</div>
  </div>
  <p class="hero__real">実際の現場写真</p>
</section>

<section class="sec news" id="news" aria-labelledby="nw-h">
  <div class="wrap news__g">
    <div>
      {eyebrow('NEWS', 'お知らせ')}
      <h2 class="h2" id="nw-h" data-lines>{ln('お知らせ')}</h2>
      <a class="more" href="#news">お知らせ一覧へ <i aria-hidden="true">→</i></a>
    </div>
    <ul class="news__list">
      <li data-up><a href="#news"><time datetime="2026-10-02">2026.10.02</time><span class="news__cat">Kのひとりごと</span><span class="news__t">秋の入社式</span><i aria-hidden="true">→</i></a></li>
      <li data-up><a href="#news"><time datetime="2026-02-27">2026.02.27</time><span class="news__cat">お知らせ</span><span class="news__t">「まだ使える」を「誰かの力に」</span><i aria-hidden="true">→</i></a></li>
      <li data-up><a href="#news"><time datetime="2026-02-10">2026.02.10</time><span class="news__cat">お知らせ</span><span class="news__t">森林・林業振興大会</span><i aria-hidden="true">→</i></a></li>
    </ul>
  </div>
</section>
'''

# ======================= business =======================
SVC = [
    ('harvest', '01', 'TIMBER PRODUCTION', '素材生産', ['育った森を、', '価値に変える。'], 'px-log-ends.jpg', '積み上げられた丸太の切り口', 1400, 787,
     '<p>先人が植え、育ててきた木を伐り出し、丸太として出荷します。</p><p>「素材と造林、この2つを核にして事業を進める」。伐ることは、次の森づくりの始まりです。</p>',
     ['現地の確認', '伐採の計画・ご説明', '伐採・搬出', '出荷', '植え付けのご提案へ'], ''),
    ('plant', '02', 'REFORESTATION', '造林・下刈り', ['伐ったら、', '植える。'], 'px-planting.jpg', '土に苗木を植える手元', 751, 1000,
     '<p>伐ったあとの山に苗木を植え、下刈りなどで手をかけて育てます。</p><p>造林を担う事業者も、働く人も少なくなっているいま、伊佐愛林は協力会社さまと力を合わせ、約80人体制で造林に取り組んでいます。</p>',
     ['植え付けの準備（地拵え）', '苗木の植え付け', '下刈り<small>（苗木のまわりの草を刈る）</small>', '生育の見守り'], ''),
    ('protect', '03', 'FOREST MANAGEMENT', '山林管理・立木買取', ['山のお悩み、', 'まるごと相談。'], 'px-fog-mountain.jpg', '霧のかかる山', 1800, 1200,
     '<p>手入れが行き届かない山、使い道に迷っている山の管理をお手伝いします。</p><p>立木（山に立ったままの木）の買取もご相談ください。山林所有者さまのサステナブルパートナーとして、山の持続的な管理にご協力いたします。</p>',
     ['お電話・フォームでご相談', '現地の確認', '管理・買取のご提案', 'ご納得いただいてから作業'], ''),
    ('weeding', '04', 'WEEDING', '除草（太陽光発電所など）', ['太陽光発電所などの', '除草も、お任せください。'], 'px-solar.jpg', '草地に並ぶ太陽光パネル', 1800, 1012,
     '<p>草刈りの道具と体力は、山で鍛えた私たちの得意分野。太陽光発電所などの除草作業を請け負います。</p>',
     ['ご相談・現地の確認', 'お見積もり', '除草作業', '完了のご報告'], ''),
]

svc_html = ''
for i, (sid, no, en, jp, h, img, alt, w, hh, body, steps, note) in enumerate(SVC):
    svc_html += f'''<section class="sec svc {'svc--rev' if i % 2 else ''} {'sec--kinari2' if i % 2 else ''}" id="{sid}" aria-labelledby="{sid}-h">
  <p class="svc__no" aria-hidden="true">{no}</p>
  <div class="wrap svc__g">
    <div class="svc__pic">{fig(img, alt, True, '', 'data-reveal="%s"' % ('r' if i % 2 else 'l'), w, hh)}</div>
    <div class="svc__txt">
      {eyebrow(en, jp)}
      <h2 class="h2" id="{sid}-h" data-lines>{ln(*h)}</h2>
      <div class="body" data-up>{body}</div>
      {flow(steps, note)}
    </div>
  </div>
</section>
'''

FAQ_OWN = [
    ('自分の山がどこにあるか、はっきり分かりません。相談できますか？', 'はい、ご相談ください。分かる範囲の情報をお聞きしたうえで、どう進めるかご一緒に考えます。'),
    ('山の木が売れるかどうか、見てもらえますか？', '現地を確認したうえで、立木の買取などをご提案します。まずはお電話ください。'),
    ('伐ったあとの山は、どうなりますか？', '私たちは「伐ったら植える」を大切にしています。伐ったあとの植え付けや、その後の管理もご相談いただけます。'),
    ('伊佐市以外の山でも頼めますか？', '伊佐市の本社と霧島市の営業所を拠点にしています。対応できる地域は、お気軽にお問い合わせください。'),
    ('相談だけでも大丈夫ですか？', 'もちろんです。山に関するお悩み・ご相談は、ぜひ伊佐愛林まで。'),
]

business = phero('OUR WORK', '事業内容', '森林に係る全ての事業に対応いたします。<br>木を伐る、植える、育てる、守る。<br>山のことなら、伊佐愛林にお任せください。',
                 'px-cedar-slope.jpg', '斜面に育つ杉の森', '事業内容', True, '50% 40%') + f'''
<nav class="jump" aria-label="ページ内メニュー"><div class="wrap jump__in">
  <a href="#harvest"><b>01</b>素材生産</a><a href="#plant"><b>02</b>造林・下刈り</a><a href="#protect"><b>03</b>山林管理・立木買取</a><a href="#weeding"><b>04</b>除草</a>
</div></nav>
{svc_html}
{marquee(['FOREST', 'HARVEST', 'PLANT', 'GROW', 'PROTECT'], 'marquee--ghost', speed=50)}
<section class="sec" id="faq" aria-labelledby="fq-h">
  <div class="wrap faq-g">
    <div>
      {eyebrow('FAQ', '山林所有者さま向け')}
      <h2 class="h2" id="fq-h" data-lines>{ln('よくある質問')}</h2>
    </div>
    {faq(FAQ_OWN, 'fo')}
  </div>
</section>
'''

# ======================= partner =======================
partner = phero('SUSTAINABLE PARTNER', 'あなたの「サステナブルパートナー」', 'サステナブルパートナーとは、「持続的に」協力しあうパートナーのこと。山林所有者さまとも、協力会社さまとも、長く続く関係を大切にしています。',
                'px-forest-rays.jpg', '光の差し込む森', 'サステナブルパートナー', True, '50% 60%', SDGS_BADGE) + f'''
<section class="sec sdgs" aria-labelledby="sd-h">
  <p class="ghost" aria-hidden="true">SUSTAINABLE</p>
  <div class="wrap">
    <div class="sdgs__g">
      <div>
        {eyebrow('OUR SDGs', 'SDGsの考え方')}
        <h2 class="h2" id="sd-h" data-lines>{ln('「伐ったら植える」は、', 'いちばん身近な', 'SDGs。')}</h2>
      </div>
      <div class="lead" data-up>
        <p>SDGsとは、大事な地球と命を守り続けるための「持続可能な開発目標」のこと。</p>
        <p>伊佐愛林は、「伐ったら植える」森林の循環利用に取り組み続けるSDGsな会社です。</p>
        <p>森林という財産を守り育て、次の世代へバトンタッチしていく。それが、私たちの考えるサステナブルです。</p>
      </div>
    </div>
    <p class="sub-h" data-up>地域とともに</p>
    <div class="cards3">
      <div class="card3" data-up><span class="card3__k" aria-hidden="true">循</span><p class="card3__en">FOREST CYCLE</p><h3>森の循環</h3><p>伐って、植えて、育てる。森の循環利用。</p></div>
      <div class="card3" data-up><span class="card3__k" aria-hidden="true">福</span><p class="card3__en">FORESTRY × WELFARE</p><h3>林福連携</h3><p>植え付けの時期に、障がい者雇用に向けた取り組みを行っています。</p></div>
      <div class="card3" data-up><span class="card3__k" aria-hidden="true">環</span><p class="card3__en">REUSE</p><h3>リユース活動</h3><p>引っ越しなどで不要になった電化製品・家具を回収し、必要としている方へお渡しする活動を始めました。</p></div>
    </div>
  </div>
</section>

<section class="owner owner--rev" aria-labelledby="po-h">
  <div class="owner__pic">{fig('px-seedling.jpg', '手のひらにのせた苗木', True, '', 'data-reveal="r"', 1200, 1800)}</div>
  <div class="owner__txt">
    {eyebrow('FOR FOREST OWNERS', '山林所有者さまへ')}
    <h2 class="h2" id="po-h" data-lines>{ln('山を持つ方の、', '長いパートナーに。')}</h2>
    <div class="lead" data-up>
      <p>山は、何十年という時間で育つ財産です。だからこそ、その場かぎりではなく、長く一緒に考えられる相手が必要です。</p>
      <p>伊佐愛林は、山林所有者さまのサステナブルパートナーとして、山の持続的な管理にご協力いたします。</p>
    </div>
    <p class="sub-h sub-h--s" data-up>できること</p>
    <ul class="checks" data-up><li>立木の買取のご相談</li><li>伐採（素材生産）</li><li>伐ったあとの植え付け・下刈り</li><li>山林の管理のお手伝い</li></ul>
    <div class="btns" data-up>{btn('company.html#contact', '山のご相談はこちら', 'btn--red')}</div>
  </div>
</section>

<section class="sec sec--ink pcw" aria-labelledby="pc-h">
  <div class="pcw__bg" data-para="8"><img src="img/px-planting.jpg" alt="" width="751" height="1000" loading="lazy"></div>
  <span class="img-note">※イメージ</span>
  <div class="wrap pcw__in">
    {eyebrow('PARTNER COMPANIES WANTED', '協力会社さま募集')}
    <h2 class="h2" id="pc-h" data-lines>{ln('一緒に山を守る、', '協力会社さまを', '募集しています。')}</h2>
    <div class="pcw__g">
      <div class="lead" data-up>
        <p>造林を担う事業者も、働く人も、なかなか増えないのが林業のいま。</p>
        <p>伊佐愛林は「サステナブルパートナー」の仕組みを整え、協力会社さまと力を合わせて、造林事業を約80人体制で展開できるようになりました。</p>
        <p>山の管理を共に行うサステナブルパートナー（協力会社）さまを、引き続き募集しております。</p>
      </div>
      <div class="pcw__box" data-up>
        <p class="pcw__bl">募集する内容</p>
        <p class="pcw__bv">造林・下刈りなどの山の作業</p>
        <a class="pcw__tel" href="{TELL}">{I_TEL}<span><small>協力会社のお問い合わせ</small>{TEL}</span></a>
        {btn('company.html#contact', 'フォームで問い合わせる', 'btn--light')}
      </div>
    </div>
  </div>
</section>
'''

# ======================= recruit =======================
DAY = [('8:00', '集合・朝礼。その日の作業と安全の確認'), ('8:30', '現場へ移動・作業開始'), ('10:00', '休憩'),
       ('12:00', '昼休み（山で食べるお弁当は格別です）'), ('13:00', '午後の作業'), ('15:00', '休憩'),
       ('16:30', '片付け・会社へ戻る'), ('17:00', '終業')]
day_html = ''.join(f'<li data-up><time>{t}</time><p>{d}</p></li>' for t, d in DAY)

GROW = [('はじめの1か月', '安全のルール、道具の名前、山での動き方を覚える。先輩について作業をスタート'),
        ('3か月ごろ', '植え付け・下刈りなど、任される作業が増える'),
        ('1年ごろ', '季節ごとの仕事をひととおり経験。自分で段取りできる場面が増える'),
        ('3年〜', '経験を積み、資格を取って、現場を引っぱる存在へ（経験3年以上・各種資格保有で給与アップ）')]
grow_html = ''.join(f'<li data-up><span class="gr__n">STEP {i + 1:02d}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(GROW))

FAQ_REC = [
    ('林業はまったくの未経験です。大丈夫ですか？', '大丈夫です。未経験の方も歓迎しています。最初は先輩について、安全のルールから覚えていただきます。'),
    ('年齢制限はありますか？', '年齢は問いません。体力に自信がある方なら歓迎します。'),
    ('雨の日はどうなりますか？', '天候によって作業や休日が変わることがあります。くわしくは面接でご説明します。'),
    ('必要な資格や免許はありますか？', '応募の時点で資格がなくても大丈夫です。経験と資格を積むと、給与にも反映されます。免許の有無・通勤方法は面接でご相談ください。'),
    ('見学や、話を聞くだけでもいいですか？', 'まずはお電話でお気軽にご相談ください。'),
]

recruit = f'''<section class="rhero" aria-labelledby="rh">
  <div class="rhero__bg"><img src="img/worker-forest-h.jpg" alt="植林地で下刈りをする伊佐愛林の社員" width="1800" height="1200"></div>
  <p class="rhero__word" aria-hidden="true">RECRUIT</p>
  <div class="wrap rhero__in">
    <p class="crumb"><a href="index.html">トップ</a><span aria-hidden="true">/</span><span>採用情報</span></p>
    <p class="hero__en">RECRUIT</p>
    <h1 class="rhero__t" id="rh">{ln('山で働く。', '森を未来に', 'つなぐ。')}</h1>
    <p class="rhero__s">林内作業者を募集しています。<br>未経験歓迎、年齢不問。<br>伊佐の山で、一生ものの仕事を。</p>
    <ul class="tags tags--hero"><li>未経験歓迎</li><li>年齢不問</li><li>日曜・祝日休み</li><li>社会保険完備</li></ul>
    <div class="btns rhero__btns">{btn(TELL, '電話で応募する', 'btn--red', I_TEL)}{btn('#req', '募集要項を見る', 'btn--glass')}</div>
  </div>
  <p class="hero__real">実際の現場写真</p>
</section>

<section class="sec msg" aria-labelledby="ms-h">
  <p class="ghost" aria-hidden="true">50 YEARS</p>
  <div class="wrap msg__g">
    <div>
      {eyebrow('MESSAGE', 'メッセージ')}
      <h2 class="h2" id="ms-h" data-lines>{ln('あなたが植えた木が、', '50年後の森になる。')}</h2>
    </div>
    <div class="lead" data-up>
      <p>林業は、木を伐るだけの仕事ではありません。伐ったら植え、育て、次の世代へ森を手渡す仕事です。</p>
      <p>造林を担う人は、全国的にもなかなか増えていません。だからこそ、あなたの力が必要です。</p>
      <p>経験は問いません。必要なのは、体力と「やってみたい」という気持ち。</p>
      <p><strong>伊佐の山で、私たちと一緒に働きませんか。</strong></p>
    </div>
  </div>
  <div class="msg__pic wrap">{fig('px-sunrays.jpg', '木々の間から差し込む朝の光', True, '', 'data-reveal', 1600, 1066)}</div>
</section>

<section class="sec sec--ink day" aria-labelledby="dy-h">
  <div class="wrap day__g">
    <div class="day__head">
      {eyebrow('A DAY IN THE FOREST', '1日の流れ')}
      <h2 class="h2" id="dy-h" data-lines>{ln('1日の流れ')}</h2>
      <p class="note">※一例です。季節・天候・現場によって変わります（早出・早上がりあり）。</p>
      <div class="day__sun" aria-hidden="true"><span>8:00</span><i></i><span>17:00</span></div>
    </div>
    <ol class="day__list">{day_html}</ol>
  </div>
</section>

<section class="sec growth" aria-labelledby="gr-h">
  <div class="wrap">
    {eyebrow('GROWTH', '成長の流れ')}
    <h2 class="h2" id="gr-h" data-lines>{ln('未経験から、', '山のプロへ。')}</h2>
    <p class="note">※一般的な育ち方の例です。実際の流れは人によって異なります。</p>
    <div class="gr-w"><span class="gr__line" aria-hidden="true"><i></i></span><ol class="gr">{grow_html}</ol></div>
  </div>
</section>

<section class="sec sec--kinari2" id="req" aria-labelledby="rq-h">
  <div class="wrap req-g">
    <div>
      {eyebrow('REQUIREMENTS', '募集要項')}
      <h2 class="h2" id="rq-h" data-lines>{ln('募集要項')}</h2>
    </div>
    <table class="tbl" data-up>
      <tr><th>職種</th><td><strong class="big">林内作業者</strong></td></tr>
      <tr><th>応募資格</th><td>年齢不問（体力に自信がある方）<br>未経験歓迎</td></tr>
      <tr><th>勤務地</th><td>鹿児島県内・伊佐市周辺</td></tr>
      <tr><th>給与</th><td><p class="pay"><span>未経験</span><b>月給200,000円〜250,000円</b></p><p class="pay"><span>林業経験3年以上かつ各種資格保有</span><b>月給250,000円〜350,000円</b></p><p class="note">※最新の条件は面接でご説明します</p></td></tr>
      <tr><th>勤務時間</th><td>8:00〜17:00（季節・天候により早出・早上がりあり）</td></tr>
      <tr><th>休日</th><td>日曜・祝日、夏期休暇、年末年始<br>年間休日105日（天候により変更あり）</td></tr>
      <tr><th>福利厚生</th><td><ul class="dots"><li>社会保険完備</li><li>退職金（中退共＋社内独自制度）</li><li>通勤手当（距離に応じて）</li><li>超過勤務手当・現場代理人手当など</li></ul></td></tr>
    </table>
  </div>
</section>

<section class="sec" aria-labelledby="rf-h">
  <div class="wrap faq-g">
    <div>
      {eyebrow('FAQ', 'よくある質問')}
      <h2 class="h2" id="rf-h" data-lines>{ln('よくある質問')}</h2>
    </div>
    {faq(FAQ_REC, 'fr')}
  </div>
</section>

<section class="sec sec--ink apply" id="apply" aria-labelledby="ap-h">
  <div class="wrap">
    {eyebrow('HOW TO APPLY', '応募の流れ')}
    <h2 class="h2" id="ap-h" data-lines>{ln('応募の流れ')}</h2>
    <p class="lead" data-up>まずはお気軽にご連絡ください。「ホームページを見た」とお伝えいただくとスムーズです。</p>
    <ol class="apply__steps">
      <li data-up><span class="apply__n">01</span><h3>お電話またはフォームで応募</h3><p>{TEL} ／ 応募フォーム（お名前・電話番号・年齢・ご質問）</p></li>
      <li data-up><span class="apply__n">02</span><h3>面接</h3><p>仕事の内容や条件を、くわしくご説明します</p></li>
      <li data-up><span class="apply__n">03</span><h3>採用・入社</h3><p>伊佐の山で、一緒に働きましょう</p></li>
    </ol>
    <div class="apply__g">
      <a class="apply__tel" href="{TELL}" data-up>{I_TEL}<span><small>電話で応募する</small><b>{TEL}</b></span></a>
      <form class="form" id="form" action="#" method="post" data-sample data-up>
        <p class="form__h">フォームで応募する</p>
        <p class="form__sample">※見本のため、送信しても届きません。</p>
        <label><span class="form__lb">お名前<em>必須</em></span><input type="text" name="name" autocomplete="name" required></label>
        <label><span class="form__lb">電話番号<em>必須</em></span><input type="tel" name="tel" autocomplete="tel" inputmode="tel" required></label>
        <label><span class="form__lb">年齢</span><input type="text" name="age" inputmode="numeric"></label>
        <label><span class="form__lb">ご質問など</span><textarea name="msg" rows="4"></textarea></label>
        <button class="btn btn--red form__btn" type="submit"><span>この内容で応募する</span><i aria-hidden="true"></i></button>
        <p class="form__msg" tabindex="-1" role="status">見本のため送信されません</p>
      </form>
    </div>
  </div>
</section>
'''

# ======================= company =======================
MAP1 = 'https://maps.google.com/maps?q=%E9%B9%BF%E5%85%90%E5%B3%B6%E7%9C%8C%E4%BC%8A%E4%BD%90%E5%B8%82%E5%A4%A7%E5%8F%A3%E5%AE%AE%E4%BA%BA502-188&z=15&output=embed'
MAP2 = 'https://maps.google.com/maps?q=%E9%B9%BF%E5%85%90%E5%B3%B6%E7%9C%8C%E9%9C%A7%E5%B3%B6%E5%B8%82%E9%9C%A7%E5%B3%B6%E5%A4%A7%E7%AA%AA785-425&z=14&output=embed'

company = phero('COMPANY', '会社概要', '1978年の設立以来、鹿児島の最北の町・伊佐市で、山とともに。',
                'px-bark.jpg', '杉の木の幹', '会社概要', True, '50% 50%') + f'''
<section class="sec ceo" aria-labelledby="ce-h">
  <div class="wrap ceo__g">
    <div class="ceo__pic">
      <div class="ceo__ph" data-reveal><img src="img/px-sunrays.jpg" alt="" width="1600" height="1066" loading="lazy"><span class="ceo__phl">代表のお写真が入ります</span></div>
    </div>
    <div class="ceo__txt">
      {eyebrow('MESSAGE', '代表あいさつ')}
      <h2 class="h2" id="ce-h" data-lines>{ln('森林という財産を、', '守り育て、', '次の世代へ。')}</h2>
      <div class="body" data-up>
        <p>伊佐愛林は1978年の設立以来、鹿児島の最北の町・伊佐市で、山とともに歩んでまいりました。</p>
        <p>先人たちが作った美しい山々を受け継ぎ、守り、育てる。そして、森林という財産を次の世代へバトンタッチしていく。それが私たちの役目だと考えています。</p>
        <p>造林を担う事業者も、働く人も少なくなるなか、私たちは「サステナブルパートナー」の仕組みを整え、素材と造林、この2つを核に事業を進めています。</p>
        <p>「伐ったら植える」。この当たり前を、これからも地域の皆さまとともに続けてまいります。</p>
      </div>
      <p class="ceo__sig" data-up><small>代表取締役</small>今吉 光一</p>
      <p class="note">※文章は見本です</p>
    </div>
  </div>
</section>

<section class="sec sec--kinari2" aria-labelledby="pf-h">
  <div class="wrap req-g">
    <div>
      {eyebrow('PROFILE', '会社概要')}
      <h2 class="h2" id="pf-h" data-lines>{ln('会社概要')}</h2>
    </div>
    <table class="tbl" data-up>
      <tr><th>会社名</th><td>伊佐愛林有限会社</td></tr>
      <tr><th>代表者</th><td>代表取締役 今吉 光一</td></tr>
      <tr><th>設立</th><td>1978年（昭和53年）</td></tr>
      <tr><th>資本金</th><td>400万円</td></tr>
      <tr><th>従業員数</th><td>19名（令和6年10月現在）／取締役 4名</td></tr>
      <tr><th>事業内容</th><td>森林に係る全ての事業<br><small class="muted">素材生産、造林、山林の管理・立木の買取、太陽光発電所などの除草</small></td></tr>
      <tr><th>登録</th><td>鹿児島県 林業事業体 登録 第26号</td></tr>
      <tr><th>本社</th><td>〒895-2526 鹿児島県伊佐市大口宮人502-188<br><a href="{TELL}">TEL {TEL}</a> / FAX {FAX}</td></tr>
      <tr><th>霧島営業所</th><td>〒899-4203 鹿児島県霧島市霧島大窪785-425<br><a href="{KTELL}">TEL {KTEL}</a></td></tr>
      <tr><th>取引銀行</th><td>鹿児島銀行、鹿児島信用金庫、南日本銀行</td></tr>
    </table>
  </div>
</section>

<section class="sec access" id="access" aria-labelledby="ac-h">
  <div class="wrap">
    {eyebrow('ACCESS', '拠点・アクセス')}
    <h2 class="h2" id="ac-h" data-lines>{ln('拠点・アクセス')}</h2>
    <div class="access__g">
      <div class="base" data-up>
        <div class="base__map"><iframe src="{MAP1}" title="伊佐愛林 本社の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <div class="base__in">
          <p class="base__tag">HEAD OFFICE</p>
          <h3>本社</h3>
          <p>〒895-2526<br>鹿児島県伊佐市大口宮人502-188</p>
          <p class="base__tels"><a href="{TELL}">{I_TEL}TEL {TEL}</a><span>FAX {FAX}</span></p>
          <ul class="dots"><li>県立北薩病院のとなりです。</li><li>車でお越しの方：九州自動車道 栗野ICから伊佐市（旧大口）方面へ約20km</li></ul>
        </div>
      </div>
      <div class="base" data-up>
        <div class="base__map"><iframe src="{MAP2}" title="伊佐愛林 霧島営業所の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <div class="base__in">
          <p class="base__tag">KIRISHIMA OFFICE</p>
          <h3>霧島営業所</h3>
          <p>〒899-4203<br>鹿児島県霧島市霧島大窪785-425</p>
          <p class="base__tels"><a href="{KTELL}">{I_TEL}TEL {KTEL}</a></p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--ink contact" id="contact" aria-labelledby="ct-h">
  <div class="wrap contact__g">
    <div>
      {eyebrow('CONTACT FORM', 'お問い合わせ')}
      <h2 class="h2" id="ct-h" data-lines>{ln('お問い合わせ')}</h2>
      <p class="lead" data-up>山の管理、立木の買取、除草のご依頼、協力会社・採用のことなど、お気軽にどうぞ。お急ぎの方はお電話ください。</p>
      <a class="apply__tel" href="{TELL}" data-up>{I_TEL}<span><small>お電話でのご相談</small><b>{TEL}</b></span></a>
    </div>
    <form class="form" action="#" method="post" data-sample data-up>
      <p class="form__sample">※見本のため、送信しても届きません。</p>
      <fieldset class="form__kind"><legend>ご用件<em>必須</em></legend>
        <label><input type="radio" name="kind" checked><span>山のご相談</span></label>
        <label><input type="radio" name="kind"><span>立木の買取</span></label>
        <label><input type="radio" name="kind"><span>除草のご依頼</span></label>
        <label><input type="radio" name="kind"><span>協力会社</span></label>
        <label><input type="radio" name="kind"><span>採用</span></label>
        <label><input type="radio" name="kind"><span>その他</span></label>
      </fieldset>
      <label><span class="form__lb">お名前<em>必須</em></span><input type="text" name="name" autocomplete="name" required></label>
      <label><span class="form__lb">電話番号<em>必須</em></span><input type="tel" name="tel" autocomplete="tel" inputmode="tel" required></label>
      <label><span class="form__lb">メールアドレス</span><input type="email" name="email" autocomplete="email"></label>
      <label><span class="form__lb">山の場所・ご相談内容</span><textarea name="msg" rows="5" placeholder="例）伊佐市○○の山。相続したが場所がよく分からない など"></textarea></label>
      <button class="btn btn--red form__btn" type="submit"><span>この内容で送信する</span><i aria-hidden="true"></i></button>
      <p class="form__msg" tabindex="-1" role="status">見本のため送信されません</p>
    </form>
  </div>
</section>
'''

SITE = '伊佐愛林有限会社｜山のプロフェッショナル（鹿児島県伊佐市）'
page('index.html', SITE, '鹿児島県伊佐市の林業会社・伊佐愛林有限会社。「伐ったら植える」森の循環で、素材生産・造林・山林管理・立木買取・除草を行うあなたのサステナブルパートナーです。', index, 'is-top')
page('business.html', '事業内容｜伊佐愛林有限会社', '素材生産、造林・下刈り、山林管理・立木買取、太陽光発電所などの除草。森林に係る全ての事業に対応します。', business)
page('partner.html', 'サステナブルパートナー｜伊佐愛林有限会社', '山林所有者さま・協力会社さまと「持続的に」協力しあう、伊佐愛林のサステナブルパートナーの取り組み。', partner)
page('recruit.html', '採用情報（林内作業者）｜伊佐愛林有限会社', '林内作業者を募集中。未経験歓迎・年齢不問・日曜祝日休み・社会保険完備。伊佐の山で一生ものの仕事を。', recruit, 'is-rec')
page('company.html', '会社概要・アクセス｜伊佐愛林有限会社', '伊佐愛林有限会社の会社概要・代表あいさつ・本社（伊佐市）と霧島営業所へのアクセス・お問い合わせ。', company)
print('built', OUT)
