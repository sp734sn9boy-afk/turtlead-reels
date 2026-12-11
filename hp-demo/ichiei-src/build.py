# 一栄工務店 見本サイト v2「図面とコンクリート」 5ページを書き出す
# 文章・事実は v1（tools/build.py）と同じ。見た目（部品・クラス）だけ作り直し。
import os
OUT = '/tmp/claude-0/s/092800303297/scratchpad/site2'
V = '1'
TEL = '0995-26-2154'
TELL = 'tel:0995262154'
IG = 'https://www.instagram.com/18.kensetu.m'

ICON_TEL = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/></svg>'
ICON_IG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>'
ICON_ZOOM = '<span class="zoom" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><path d="M16 16l5 5M11 8v6M8 11h6"/></svg></span>'
NOTE = '<span class="img-note">※イメージ</span>'
TOMBO = '<i class="tb tb--tl" aria-hidden="true"></i><i class="tb tb--tr" aria-hidden="true"></i><i class="tb tb--bl" aria-hidden="true"></i><i class="tb tb--br" aria-hidden="true"></i>'

PAGES = [('index.html', 'トップ', 'TOP'), ('service.html', '事業内容', 'SERVICE'), ('works.html', '施工実績', 'WORKS'), ('recruit.html', '採用情報', 'RECRUIT'), ('company.html', '会社概要', 'COMPANY')]


def ln(*parts):
    return ''.join('<span class="ln"><span>%s</span></span>' % p for p in parts)


def lbl(code, en, cls=''):
    """図面の番号枠のような小見出し  [SECTION A] ABOUT ICHIEI"""
    return '<p class="lbl %s"><span class="lbl__code">%s</span><span class="lbl__en">%s</span></p>' % (cls, code, en)


def dim(text='', cls=''):
    """寸法線  |←— text —→|"""
    return '<div class="dim %s" aria-hidden="true"><i class="dim__l"></i>%s</div>' % (cls, '<span class="dim__t">%s</span>' % text if text else '')


def fig(src, alt='', stock=True, cls='', cap='', w=1600, h=1067, reveal='c', lazy=True, tombo=False):
    c = '<figcaption class="fig__cap"><b>%s</b></figcaption>' % cap if cap else ''
    return '<figure class="fig %s" data-reveal="%s"><div class="fig__in"><img src="img/%s" alt="%s" width="%d" height="%d"%s></div>%s%s%s</figure>' % (
        cls, reveal, src, alt, w, h, ' loading="lazy"' if lazy else '', NOTE if stock else '', c, TOMBO if tombo else '')


def btn(href, label, cls='', ext=False):
    e = ' target="_blank" rel="noopener"' if ext else ''
    return '<a class="btn %s" href="%s"%s><span>%s</span><i aria-hidden="true"></i></a>' % (cls, href, e, label)


def ruler(words, d='l'):
    """方眼の目盛りが流れる帯（スクロールで動く）"""
    items = ''.join('<span>%s</span>' % w for w in words) * 2
    return '<div class="ruler" data-dir="%s" aria-hidden="true"><div class="ruler__tick"></div><div class="ruler__txt">%s</div></div>' % (d, items)


def head(title, desc, body_cls=''):
    return f'''<!doctype html>
<html lang="ja">
<head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-GMV9JL9JLK"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-GMV9JL9JLK');</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css?v={V}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{body_cls}">
<a class="sr" href="#main">本文へ</a>
<div class="prog" aria-hidden="true"><i></i></div>
<div class="loader" aria-hidden="true"><div class="loader__in"><svg class="loader__frm" viewBox="0 0 200 120" preserveAspectRatio="none"><rect x="1" y="1" width="198" height="118"/></svg><img class="loader__mark" src="img/mark-ink.png" alt=""><p class="loader__t"><span>DWG.</span> ICHIEI / FORMWORK &amp; CIVIL</p></div></div>
'''


def header(cur):
    links = ''.join('<a href="%s"%s><small>P-%02d</small><span>%s</span><em>%s</em></a>' % (f, ' aria-current="page"' if f == cur else '', i + 1, jp, en) for i, (f, jp, en) in enumerate(PAGES))
    dl = ''.join('<a href="%s"%s>%s</a>' % (f, ' aria-current="page"' if f == cur else '', jp) for f, jp, en in PAGES[1:] if f != 'recruit.html')
    return f'''<header class="hd">
  <div class="hd__in">
    <a class="logo" href="index.html" aria-label="株式会社一栄工務店 トップへ"><img src="img/logo-en-ink.png" alt="株式会社一栄工務店 ICHIEI" width="900" height="196"></a>
    <nav class="hd__nav" aria-label="メインメニュー（パソコン）">{dl}<a class="hd__tel" href="{TELL}"><small>TEL</small>{TEL}</a><a class="hd__rec" href="recruit.html">採用情報<i aria-hidden="true"></i></a></nav>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav"><span class="sr">メニューを開く</span><b>MENU</b><i aria-hidden="true"></i></button>
  </div>
  <nav class="nav" id="nav" aria-label="メインメニュー">
    <div class="nav__in">
      <p class="nav__code">INDEX OF DRAWINGS ― ページ一覧</p>
      <div class="nav__list">{links}</div>
      <div class="nav__sub">
        <a class="nav__tel" href="{TELL}"><small>お電話はこちら</small>{TEL}</a>
        <a class="nav__cta" href="recruit.html">採用情報を見る<i aria-hidden="true"></i></a>
        <a class="nav__ig" href="{IG}" target="_blank" rel="noopener">{ICON_IG}Instagram @18.kensetu.m</a>
      </div>
    </div>
  </nav>
</header>
<main id="main">
'''


def join_band(href='recruit.html', code='RECRUIT ― 採用情報', go='採用情報を見る'):
    return f'''<a class="join" href="{href}">
  <div class="join__grid" aria-hidden="true"></div>
  <div class="wrap join__in">
    <div>
      <p class="join__code">{code}</p>
      <p class="join__t">一緒に、<br class="sp">未来をつくろう。</p>
      <p class="join__d">型枠・土木・現場監督を募集中。<br>未経験OK、女性・若者大歓迎。</p>
    </div>
    <span class="join__go"><span>{go}</span><i aria-hidden="true"></i></span>
  </div>
  <div class="wrap">{dim('JOIN US', 'dim--w join__dim')}</div>
</a>
'''


def footer(cur):
    nav = ''.join('<a href="%s">%s</a>' % (f, jp) for f, jp, en in PAGES) + '<a href="company.html#contact">お問い合わせ</a>'
    return f'''</main>
<footer class="ft">
  <div class="wrap">
    <div class="ft__block">
      <div class="ft__c ft__c--logo">
        <p class="ft__k">COMPANY</p>
        <img class="ft__logo" src="img/logo-full-ink.png" alt="株式会社一栄工務店 ICHIEI" width="900" height="361" loading="lazy">
        <p class="ft__name">株式会社一栄工務店</p>
        <p class="ft__lic">鹿児島県知事許可（般）第015825号</p>
      </div>
      <div class="ft__c">
        <p class="ft__k">OFFICES</p>
        <p class="ft__base"><b>事務所</b>鹿児島県伊佐市菱刈前目2800-2</p>
        <p class="ft__base"><b>伊佐市加工場</b>鹿児島県伊佐市菱刈前目3268-4</p>
        <p class="ft__base"><b>霧島営業所</b>鹿児島県霧島市国分清水3丁目1026-1</p>
      </div>
      <div class="ft__c">
        <p class="ft__k">CONTACT</p>
        <a class="ft__tel" href="{TELL}">TEL {TEL}</a>
        <p class="ft__fax">FAX 0995-26-2157</p>
        <a class="ft__ig" href="{IG}" target="_blank" rel="noopener">{ICON_IG}Instagram @18.kensetu.m</a>
      </div>
      <nav class="ft__c ft__nav" aria-label="フッターメニュー"><p class="ft__k">INDEX</p>{nav}</nav>
      <div class="ft__c ft__c--copy"><span>&copy; ICHIEI Co., Ltd.</span><span>見本サイト（制作：turtle ad）</span><span class="ft__dwg">DWG. ICHIEI-WEB / SCALE 1:1</span></div>
    </div>
  </div>
</footer>
<nav class="fab" aria-label="すぐに連絡">
  <a class="fab__tel" href="{TELL}">{ICON_TEL}<span>電話</span></a>
  <a class="fab__rec" href="recruit.html#apply"><b>採用</b><span>応募</span></a>
</nav>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js"></script>
<script src="js/main.js?v={V}"></script>
</body>
</html>
'''


def page(fn, title, desc, body, body_cls=''):
    html = head(title, desc, body_cls) + header(fn) + body + (join_band() if fn != 'recruit.html' else '') + footer(fn)
    open(os.path.join(OUT, fn), 'w').write(html)


def phero(no, en, jp, lead, img, alt, stock=True, crumb='', w=1600, h=1067):
    return f'''<section class="phero" aria-labelledby="ph">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap phero__g">
    <div class="phero__txt">
      <p class="crumb"><a href="index.html">トップ</a><span aria-hidden="true">/</span><span>{crumb}</span></p>
      <p class="phero__code"><span>DWG. P-{no:02d}</span><span>{en}</span></p>
      <p class="phero__en" aria-hidden="true">{ln(en)}</p>
      <h1 class="phero__jp" id="ph">{jp}</h1>
      <p class="phero__lead">{lead}</p>
    </div>
    <div class="phero__pic">
      {dim(en, 'dim--top')}
      <figure class="fig phero__fig" data-reveal="c"><div class="fig__in"><img src="img/{img}" alt="{alt}" width="{w}" height="{h}"></div>{NOTE if stock else '<span class="real">実際の現場写真</span>'}{TOMBO}</figure>
    </div>
  </div>
</section>
'''


def contact(h2_lines, intro='', side_btns=''):
    return f'''<section class="sec contact" aria-labelledby="ct-h">
  <div class="wrap">
    {lbl('SECTION Z', 'CONTACT')}
    <h2 class="h2" id="ct-h" data-lines>{h2_lines}</h2>
    {intro}
    <div class="contact__g">
      <a class="contact__tel" href="{TELL}" data-up>{TOMBO}<small>お電話でのお問い合わせ</small><b>{TEL}</b><span>FAX 0995-26-2157</span>{dim('TEL', 'contact__dim')}</a>
      <div class="contact__side" data-up>{side_btns}</div>
    </div>
  </div>
</section>
'''


# ======================= index =======================
index = f'''<section class="hero" aria-label="トップ">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="hero__cross" aria-hidden="true"><i class="hero__cx"></i><i class="hero__cy"></i><span class="hero__xy">X 0000 / Y 0000</span></div>
  <div class="wrap hero__g">
    <div class="hero__body">
      <p class="hero__code"><span>DWG. 01</span><span>FORMWORK &amp; CIVIL ENGINEERING</span></p>
      <p class="hero__en">Let's create a bright future together</p>
      <h1 class="hero__title">{ln('最高の仲間たちと', '共に、', '<em>未来</em>を作ろう。')}</h1>
      <p class="hero__sub">伊佐から、地図に残る仕事を。<br>型枠工事と土木工事で、地域のくらしの土台をつくる会社です。</p>
      <div class="btns hero__btns">{btn('recruit.html', '採用情報を見る')}{btn('service.html', '事業内容を見る', 'btn--line')}</div>
    </div>
    <div class="hero__pic">
      {dim('曲面の大型型枠', 'dim--top hero__dimx')}
      {dim('', 'dim--v hero__dimy')}
      <figure class="fig hero__fig"><div class="fig__in"><img src="img/katawaku-curve.jpg" alt="赤い曲面の大型型枠と足場が組まれた一栄工務店の現場" width="1600" height="758"></div><span class="real">実際の現場写真</span>{TOMBO}<figcaption class="fig__cap"><b>図-01</b>曲面の大型型枠</figcaption></figure>
    </div>
  </div>
  <div class="wrap">
    <dl class="tblock hero__tblock">
      <div><dt>工事</dt><dd>型枠工事・土木工事一式</dd></div>
      <div><dt>拠点</dt><dd>鹿児島県伊佐市</dd></div>
      <div><dt>創業</dt><dd>平成26年（2014年）</dd></div>
      <div><dt>許可</dt><dd>鹿児島県知事許可（般）第015825号</dd></div>
    </dl>
  </div>
  <p class="hero__scroll" aria-hidden="true"><span>SCROLL</span><i></i></p>
</section>

<section class="sec intro" aria-labelledby="in-h">
  <div class="wrap intro__g">
    <div>
      {lbl('SECTION A', 'ABOUT ICHIEI')}
      <h2 class="h2" id="in-h" data-lines>{ln('型枠と土木で、', 'まちの<em>土台</em>を', 'つくる。')}</h2>
      <div class="intro__txt lead" data-up>
        <p>公共工事を中心に、型枠工事と土木工事一式を手がけています。</p>
        <p>コンクリート構造物の「かたち」を決める型枠と、くらしを支える土木。どちらも、何十年も地域に残り続ける仕事です。</p>
      </div>
      <div class="btns" style="margin-top:32px" data-up>{btn('service.html', '事業内容を見る')}</div>
    </div>
    <div class="intro__pics">
      {fig('katawaku-curve.jpg', '曲面の大型型枠の現場', False, 'p1', '図-02 型枠', 1600, 758, 'l')}
      {fig('px-rebar-workers.jpg', '鉄筋が組まれた現場', True, 'p2', '図-03 鉄筋', 1600, 1280, 'r')}
      {dim('SECTION A-A', 'dim--v intro__dim')}
    </div>
  </div>
</section>

<section class="sec sec--con" aria-labelledby="num-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap">
    {lbl('SECTION B', 'ICHIEI IN NUMBERS')}
    <h2 class="h2" id="num-h" data-lines>{ln('数字で見る一栄')}</h2>
    <div class="nums">
      <div class="num"><p class="num__en">SINCE</p><p class="num__v"><span data-count="2014" data-from="1990">2014</span></p><p class="num__l">創業（平成26年）</p><i class="num__scale" aria-hidden="true"><i></i></i></div>
      <div class="num"><p class="num__en">MEMBERS</p><p class="num__v"><small>約</small><span data-count="21">21</span><small>名</small></p><p class="num__l">従業員</p><i class="num__scale" aria-hidden="true"><i></i></i></div>
      <div class="num"><p class="num__en">BASES</p><p class="num__v"><span data-count="3">3</span><small>か所</small></p><p class="num__l">拠点（加工場・事務所・霧島営業所）</p><i class="num__scale" aria-hidden="true"><i></i></i></div>
      <div class="num"><p class="num__en">LICENSE</p><p class="num__v num__v--txt">鹿児島県<br>知事許可</p><p class="num__l">（般）第015825号</p><i class="num__scale" aria-hidden="true"><i></i></i></div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="svc-h">
  <div class="wrap">
    {lbl('SECTION C', 'OUR WORK')}
    <h2 class="h2" id="svc-h" data-lines>{ln('型枠と土木で、', 'まちの土台をつくる。')}</h2>
    <p class="lead" data-up>公共工事を中心に、型枠工事と土木工事一式を手がけています。</p>
    <div class="svc">
      <a class="svc__card" href="service.html#formwork" data-up>
        {fig('katawaku-curve.jpg', '', False, '', '', 1600, 758, 'c')}
        <div class="svc__in"><p class="svc__code">DETAIL C-1 ／ FORMWORK</p><h3 class="svc__t">型枠工事</h3><p class="svc__d">コンクリート構造物の「かたち」を決める仕事。曲面の大きな型枠にも取り組んでいます。</p><span class="svc__more">くわしく見る<i aria-hidden="true"></i></span></div>
      </a>
      <a class="svc__card" href="service.html#civil" data-up>
        {fig('px-retaining-wall.jpg', '', True, '', '', 1600, 1067, 'c')}
        <div class="svc__in"><p class="svc__code">DETAIL C-2 ／ CIVIL ENGINEERING</p><h3 class="svc__t">土木工事</h3><p class="svc__d">道路や構造物など、くらしを支える土木工事一式。公共工事を中心に手がけています。</p><span class="svc__more">くわしく見る<i aria-hidden="true"></i></span></div>
      </a>
    </div>
  </div>
</section>

{ruler(['BUILD THE FUTURE', 'FORMWORK', 'CIVIL ENGINEERING', 'ISA, KAGOSHIMA'])}

<section class="sec" aria-labelledby="why-h">
  <div class="wrap">
    {lbl('SECTION D', 'WHY ICHIEI')}
    <h2 class="h2" id="why-h" data-lines>{ln('一栄が選ばれる、', '<em>3つ</em>の理由。')}</h2>
    <div class="why">
      <div class="why__item">
        {fig('px-foundation-form.jpg', '型枠と土木の現場', True, 'why__pic', '', 1600, 1067, 'l', tombo=True)}
        <div class="why__body" data-up><p class="why__no"><span>DETAIL</span><b>D-1</b></p><h3 class="why__t">型枠と土木を、一社で。</h3><p class="why__d">型枠工事と土木工事の両方を自社で手がけています。工程をまたぐ現場でも、話が早く、段取りがスムーズです。</p></div>
      </div>
      <div class="why__item">
        {fig('px-rebar-grid.jpg', '鉄筋が組まれた現場', True, 'why__pic', '', 1600, 1280, 'r', tombo=True)}
        <div class="why__body" data-up><p class="why__no"><span>DETAIL</span><b>D-2</b></p><h3 class="why__t">伊佐・霧島の2拠点と、<br>自社加工場。</h3><p class="why__d">伊佐市の事務所・加工場に加え、霧島市に営業所。型枠の加工を自社で行える体制があります。</p></div>
      </div>
      <div class="why__item">
        {fig('px-pour.jpg', 'コンクリートを手作業でならす現場', True, 'why__pic', '', 1600, 1067, 'l', tombo=True)}
        <div class="why__body" data-up><p class="why__no"><span>DETAIL</span><b>D-3</b></p><h3 class="why__t">勢いのある、若いチーム。</h3><p class="why__d">2014年創業の若い会社です。約21名の仲間が、ひとつひとつの現場に全力で向き合っています。</p></div>
      </div>
    </div>
  </div>
</section>

<section class="bp rec" aria-labelledby="rec-h">
  <div class="bp__grid" aria-hidden="true"></div>
  <div class="wrap rec__g">
    <div>
      <p class="stamp" aria-hidden="true">未経験<br>OK</p>
      {lbl('SECTION E', 'RECRUIT', 'lbl--w')}
      <h2 class="rec__t" id="rec-h" data-lines>{ln('事業拡大につき、', '<em>仲間</em>を', '募集しています。')}</h2>
      <p class="rec__d" data-up>型枠大工・土木作業員・現場監督を募集中。経験がなくても大丈夫。ゼロから一緒に、ものづくりの現場で腕を磨いていきましょう。</p>
      <ul class="tags" data-up><li class="hot">未経験OK</li><li>経験者歓迎</li><li>女性・若者大歓迎</li><li>#土木女子</li></ul>
      <div class="btns" data-up>{btn('recruit.html', '採用情報を見る', 'btn--w')}{btn(TELL, '<small>電話で応募</small>' + TEL, 'btn--wline btn--tel')}</div>
    </div>
    <div class="rec__pic">
      {dim('ダム現場の大規模足場', 'dim--top dim--w')}
      <figure class="fig fig--bp" data-reveal="c"><div class="fig__in"><img src="img/dam-scaffold.jpg" alt="ダムの堤体に組まれた大規模な足場の現場" width="1600" height="758" loading="lazy"></div><span class="real">実際の現場写真</span></figure>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="pt-h">
  <div class="wrap partner">
    <div>
      {lbl('SECTION F', 'PARTNER')}
      <h2 class="h2" id="pt-h" data-lines>{ln('協力業者様も', '募集しています。')}</h2>
    </div>
    <div class="partner__box" data-up>
      <p class="partner__icon"><span>NOTE</span>WANTED PARTNERS</p>
      <p style="margin:14px 0 26px">型枠・土木の現場を一緒に支えていただける協力業者様を募集しています。お気軽にお電話ください。</p>
      <div class="btns">{btn(TELL, '<small>お電話はこちら</small>' + TEL, 'btn--tel')}{btn('company.html#contact', 'お問い合わせ', 'btn--line')}</div>
    </div>
  </div>
</section>
''' + contact(ln('お問い合わせ'), '<p class="contact__intro" data-up>工事のご相談、採用、協力業者様のお問い合わせはこちらから。</p>',
              btn('company.html#contact', 'フォームで問い合わせる', 'btn--ink') + btn(IG, 'Instagramを見る', 'btn--line', True))
page('index.html', '株式会社一栄工務店｜伊佐市の型枠工事・土木工事｜従業員募集中', '鹿児島県伊佐市の株式会社一栄工務店。公共工事を中心に型枠工事・土木工事一式を手がけています。型枠大工・土木作業員・現場監督を募集中。未経験OK。', index, 'is-top')

# ======================= service =======================
service = phero(2, 'SERVICE', '事業内容', '公共工事を中心に、型枠工事と土木工事一式。伊佐市を拠点に、地域のインフラづくりを支えています。', 'katawaku-curve.jpg', '曲面の大型型枠の現場', False, '事業内容', 1600, 758) + f'''
<section class="sec" id="formwork" aria-labelledby="fw-h">
  <div class="wrap feat">
    {fig('px-columns.jpg', 'コンクリートの柱と型枠が並ぶ現場', True, 'feat__pic', '図-01 FORMWORK', 1600, 1067, 'l', tombo=True)}
    <div class="feat__body">
      {lbl('SECTION A', 'FORMWORK')}
      <h2 class="h2" id="fw-h" data-lines>{ln('コンクリートに、', 'かたちを与える。')}</h2>
      <div class="lead" data-up><p>型枠工事は、コンクリートを流し込む「型」をつくる仕事です。型の精度が、そのまま構造物の仕上がりと強さにつながります。</p><p>一栄工務店では、ダムなどの構造物で使われる曲面の大きな型枠にも取り組んでいます。</p></div>
      <ul class="points" data-up><li>曲面・大型の型枠にも対応</li><li>自社加工場で型枠を加工</li><li>公共工事の構造物に対応</li></ul>
    </div>
  </div>
</section>
{ruler(['FORMWORK', 'CIVIL ENGINEERING', 'FACTORY', 'PUBLIC WORKS'])}
<section class="sec sec--con" id="civil" aria-labelledby="cv-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap feat feat--rev">
    {fig('px-excavator.jpg', '重機が動く土木工事の現場', True, 'feat__pic', '図-02 CIVIL', 1600, 1005, 'r', tombo=True)}
    <div class="feat__body">
      {lbl('SECTION B', 'CIVIL ENGINEERING')}
      <h2 class="h2" id="cv-h" data-lines>{ln('くらしの土台を、', '地道に確かに。')}</h2>
      <div class="lead" data-up><p>公共工事を中心に、土木工事一式を手がけています。ふだんは目立たなくても、地域の安全とくらしを支える大切な仕事です。</p><p>型枠工事とあわせて自社で対応できるため、現場の流れを止めずに進められます。</p></div>
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="fa-h">
  <div class="wrap feat">
    {fig('px-rebar-grid.jpg', '鉄筋が組まれた現場', True, 'feat__pic', '図-03 FACTORY', 1600, 1280, 'c', tombo=True)}
    <div class="feat__body">
      {lbl('SECTION C', 'FACTORY')}
      <h2 class="h2" id="fa-h" data-lines>{ln('伊佐市の', '自社加工場。')}</h2>
      <p class="lead" data-up>伊佐市菱刈に自社の加工場を構えています。現場に合わせた型枠の加工を自社で行い、施工につなげています。</p>
      <ul class="points" data-up><li>所在地：伊佐市菱刈前目3268-4</li></ul>
    </div>
  </div>
</section>
<section class="bp pub" aria-labelledby="pb-h">
  <div class="bp__grid" aria-hidden="true"></div>
  <div class="wrap pub__g">
    <div>
      {lbl('SECTION D', 'PUBLIC WORKS', 'lbl--w')}
      <h2 class="rec__t" id="pb-h" data-lines>{ln('公共工事を', '中心に。')}</h2>
      <div class="license" data-up><small>建設業許可</small><b>鹿児島県知事許可（般）第015825号</b></div>
      <p class="rec__d" data-up>公共工事を中心とした土木工事・型枠工事に携わっています。工事のご相談はお電話でお気軽にどうぞ。</p>
      <div class="btns" style="margin-top:28px" data-up>{btn(TELL, '<small>工事のご相談</small>' + TEL, 'btn--w btn--tel')}</div>
    </div>
    <div class="rec__pic">
      {dim('ダム現場の大規模足場', 'dim--top dim--w')}
      <figure class="fig fig--bp" data-reveal="c"><div class="fig__in"><img src="img/dam-scaffold.jpg" alt="" width="1600" height="758" loading="lazy"></div><span class="real">実際の現場写真</span></figure>
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="fl-h">
  <div class="wrap">
    {lbl('SECTION E', 'FLOW')}
    <h2 class="h2" id="fl-h" data-lines>{ln('仕事の流れ')}</h2>
    <ol class="flow">
      <li data-up><span class="flow__n">01</span><div><p class="flow__en">CONSULT</p><h3 class="flow__t">ご相談・お見積もり</h3><p class="flow__d">図面や工程をうかがい、施工内容とお見積もりをご提案します。</p></div></li>
      <li data-up><span class="flow__n">02</span><div><p class="flow__en">PLAN</p><h3 class="flow__t">ご契約・段取り</h3><p class="flow__d">工程・人員・資材を計画し、現場の準備を進めます。</p></div></li>
      <li data-up><span class="flow__n">03</span><div><p class="flow__en">FABRICATE</p><h3 class="flow__t">型枠の加工</h3><p class="flow__d">自社加工場で、現場に合わせた型枠を加工します。</p></div></li>
      <li data-up><span class="flow__n">04</span><div><p class="flow__en">BUILD</p><h3 class="flow__t">施工</h3><p class="flow__d">安全を第一に、型枠の組立て・土木工事を進めます。</p></div></li>
      <li data-up><span class="flow__n">05</span><div><p class="flow__en">INSPECT</p><h3 class="flow__t">検査・お引き渡し</h3><p class="flow__d">仕上がりを確認し、検査を経てお引き渡しします。</p></div></li>
    </ol>
    <p class="note">※一般的な流れです。工事の内容により異なります。</p>
  </div>
</section>
''' + contact(ln('工事のご相談は', 'お気軽に。'), '', btn('company.html#contact', 'お問い合わせ', 'btn--ink'))
page('service.html', '事業内容｜株式会社一栄工務店（伊佐市の型枠工事・土木工事）', '株式会社一栄工務店の事業内容。公共工事を中心とした型枠工事・土木工事一式、伊佐市の自社加工場、仕事の流れをご紹介します。', service)

# ======================= works =======================
def case(i, en, jp, img, alt, lb, tags, d):
    return f'''<section class="case" aria-labelledby="c{i}">
  <div class="wrap">
    <div class="case__head"><p class="case__no"><span>CASE</span><b>{i:02d}</b></p><div><p class="case__en">{en}</p><h2 class="case__t" id="c{i}" data-lines>{ln(jp)}</h2></div></div>
    <div class="case__pic">
      {dim(en, 'dim--top')}
      <figure class="fig case__fig" data-reveal="c" data-lb="{lb}" tabindex="0" role="button" aria-label="写真を拡大する：{jp}"><div class="fig__in"><img src="img/{img}" alt="{alt}" width="1600" height="758" loading="lazy"></div><span class="real">実際の現場</span>{ICON_ZOOM}{TOMBO}</figure>
    </div>
    <div class="case__meta">{''.join('<span>%s</span>' % t for t in tags)}</div>
    <p class="case__d" data-up>{d}</p>
  </div>
</section>
'''

works = phero(3, 'WORKS', '施工実績', '現場の一部をご紹介します。', 'dam-scaffold.jpg', 'ダム現場の大規模な足場', False, '施工実績', 1600, 758) + \
    case(1, 'CURVED FORMWORK', '曲面の大型型枠', 'katawaku-curve.jpg', '構造物の曲面に合わせて組まれた赤い大型型枠と足場', '【型枠工事】曲面の大型型枠', ['型枠工事', '曲面', '大型'], '構造物の曲面に合わせた、大きな型枠の現場です。曲面の型枠は、加工と組立ての精度が仕上がりを左右します。') + \
    case(2, 'DAM SCAFFOLDING', 'ダム現場の大規模足場', 'dam-scaffold.jpg', 'ダムの堤体に組まれた大規模な足場', '【土木工事】ダム現場の大規模足場', ['土木工事', 'ダム', '高所'], 'ダムの現場に組まれた、大規模な足場です。高さのある現場でも、安全を第一に作業を進めています。') + f'''
{ruler(['MORE ON INSTAGRAM', '@18.kensetu.m'])}
<section class="sec" aria-labelledby="ig-h">
  <div class="wrap ig">
    <div>
      {lbl('SECTION C', 'MORE ON INSTAGRAM')}
      <h2 class="h2" id="ig-h" data-lines>{ln('ほかの現場は、', 'Instagramで。')}</h2>
      <p class="lead" data-up>日々の現場のようすや、仲間たちの姿を発信しています。</p>
      <div class="btns" style="margin-top:28px" data-up>{btn(IG, 'Instagramを見る（@18.kensetu.m）', '', True)}</div>
    </div>
    <div class="ig__grid" data-up>
      {fig('px-rebar-boots.jpg', '', True, '', '', 1000, 1333)}{fig('px-pour.jpg')}{fig('px-helmet-back.jpg', '', True, '', '', 1000, 1333)}
      {fig('px-foundation-form.jpg')}{fig('px-retaining-wall.jpg')}{fig('px-frame-building.jpg')}
    </div>
  </div>
</section>
<div class="lb" role="dialog" aria-modal="true" aria-label="写真の拡大"><button type="button" aria-label="閉じる">CLOSE ×</button><figure><img src="" alt=""><figcaption></figcaption></figure></div>
'''
page('works.html', '施工実績｜株式会社一栄工務店（伊佐市の型枠工事・土木工事）', '株式会社一栄工務店の施工実績。曲面の大型型枠、ダム現場の大規模足場など、現場の一部をご紹介します。', works)

# ======================= recruit =======================
faqs = [
    ('建設の仕事はまったくの未経験です。大丈夫ですか？', '未経験の方も歓迎しています。最初は先輩について、現場の流れから覚えていただけます。くわしくは面接でお話しします。'),
    ('女性でも働けますか？', 'はい、女性の方も大歓迎です。#土木女子 として活躍してほしいと考えています。気になることは面接でお気軽にご相談ください。'),
    ('道具は自分でそろえる必要がありますか？', '必要な道具や準備については、面接でご説明します。最初からすべてそろえる必要はありませんので、安心してください。'),
    ('車の免許や資格は必要ですか？', '応募の時点で資格がなくても大丈夫です。免許の有無や通勤方法については、面接でご相談ください。'),
    ('見学や話を聞くだけでもいいですか？', 'まずはお電話でお気軽にご相談ください。'),
]
faq_html = ''.join(f'<div class="faq__item" data-up><h3 style="margin:0"><button class="faq__q" type="button" aria-expanded="true" aria-controls="fa{i}"><span class="faq__k">Q{i+1}</span><span class="faq__qt">{q}</span><i aria-hidden="true"></i></button></h3><div class="faq__a" id="fa{i}"><p>{a}</p></div></div>' for i, (q, a) in enumerate(faqs))

def pos(i, en, jp, img, w, h, d, tag):
    return f'<article class="pos__card" data-up><p class="pos__no"><span>POSITION</span><b>{i:02d}</b></p>{fig(img, "", True, "pos__pic", "", w, h)}<div class="pos__body"><p class="pos__en">{en}</p><h3 class="pos__t">{jp}</h3><p class="pos__d">{d}</p><span class="pos__tag">{tag}</span></div></article>'

recruit = f'''<section class="hero rhero" aria-labelledby="rh">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap hero__g">
    <div class="hero__body">
      <p class="crumb"><a href="index.html">トップ</a><span aria-hidden="true">/</span><span>採用情報</span></p>
      <p class="rhero__flag">事業拡大につき 従業員募集中！</p>
      <h1 class="hero__title" id="rh">{ln('最高の', '仲間たちと、', '<em>未来</em>をつくろう。')}</h1>
      <p class="hero__sub">事業拡大につき、従業員を募集しています。<br>未経験OK。女性・若者、大歓迎。</p>
      <div class="btns hero__btns">{btn(TELL, '<small>今すぐ電話で応募する</small>' + TEL, 'btn--tel')}{btn('#req', '募集要項を見る', 'btn--line')}</div>
    </div>
    <div class="hero__pic">
      {dim('RECRUIT', 'dim--top hero__dimx')}
      {dim('', 'dim--v hero__dimy')}
      <figure class="fig hero__fig"><div class="fig__in"><img src="img/katawaku-curve.jpg" alt="一栄工務店の曲面型枠の現場" width="1600" height="758"></div><span class="real">実際の現場写真</span>{TOMBO}<figcaption class="fig__cap"><b>募集職種</b>型枠大工・土木作業員・現場監督</figcaption></figure>
    </div>
  </div>
</section>
{ruler(['型枠大工', 'FORMWORK CARPENTER', '土木作業員', 'CIVIL WORKER', '現場監督', 'SITE MANAGER'])}

<section class="sec" aria-labelledby="ms-h">
  <div class="wrap msg">
    <div>
      {lbl('SECTION A', 'MESSAGE')}
      <h2 class="h2" id="ms-h" data-lines>{ln('地図に残る仕事を、', '<em>仲間</em>と。')}</h2>
      <div class="lead msg__body" data-up>
        <p>ダムや道路、くらしを支える構造物。私たちの仕事は、何十年も地域に残り続けます。</p>
        <p>一栄工務店は2014年創業の若い会社です。約21名の仲間とともに、型枠と土木の現場に立っています。</p>
        <p>経験は問いません。大切なのは「やってみたい」という気持ち。#土木女子 も大歓迎です。</p>
        <p class="msg__last">一緒に、未来をつくりませんか。</p>
      </div>
    </div>
    {fig('px-helmet-back.jpg', 'ヘルメットをかぶった作業員の後ろ姿', True, 'msg__pic', '図-01 現場', 1000, 1333, 'c', tombo=True)}
  </div>
</section>

<section class="sec sec--con" aria-labelledby="ps-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap">
    {lbl('SECTION B', 'POSITIONS')}
    <h2 class="h2" id="ps-h" data-lines>{ln('募集職種')}</h2>
    <div class="pos">
      {pos(1, 'FORMWORK CARPENTER', '型枠大工<small>（見習い可）</small>', 'px-shoring.jpg', 1800, 380, 'コンクリート構造物の型枠を加工・組み立てる仕事です。見習いからスタートできます。', '未経験OK')}
      {pos(2, 'CIVIL WORKER', '土木作業員', 'px-rebar-workers.jpg', 1600, 1280, '公共工事を中心とした土木工事の現場作業です。未経験の方も歓迎します。', '未経験OK')}
      {pos(3, 'SITE MANAGER', '現場監督', 'px-frame-building.jpg', 1600, 1067, '現場の工程・安全・品質をまとめる仕事です。経験者の方、大歓迎です。', '経験者歓迎')}
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="wl-h">
  <div class="wrap">
    {lbl('SECTION C', 'WELCOME')}
    <h2 class="h2" id="wl-h" data-lines>{ln('こんな人、', '<em>歓迎</em>です。')}</h2>
    <ul class="welcome">
      <li data-up>ものづくりが好きな人</li><li data-up>体を動かす仕事がしたい人</li><li data-up>手に職をつけたい人</li>
      <li data-up>チームで何かをやりとげたい人</li><li data-up>建設の仕事に挑戦したい女性<span class="nw">（#土木女子）</span></li><li data-up>経験を活かしてもっと大きな現場に挑みたい人</li>
    </ul>
  </div>
</section>

<section class="sec sec--con" aria-labelledby="gr-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap msg">
    <div>
      {lbl('SECTION D', 'GROWTH')}
      <h2 class="h2" id="gr-h" data-lines>{ln('未経験からの', '1年（例）')}</h2>
      <div class="growth"><span class="growth__line" aria-hidden="true"><i></i></span><ol>
        <li data-up><p class="growth__when">1 MONTH</p><h3 class="growth__t">はじめの1か月</h3><p class="growth__d">現場の流れ、道具の名前、安全のルールを覚える。先輩について、運搬や片付けからスタート。</p></li>
        <li data-up><p class="growth__when">3 MONTHS</p><h3 class="growth__t">3か月ごろ</h3><p class="growth__d">先輩と一緒に、かんたんな作業を任されるように。</p></li>
        <li data-up><p class="growth__when">6 MONTHS</p><h3 class="growth__t">半年ごろ</h3><p class="growth__d">作業の段取りがわかり、自分で動ける場面が増える。</p></li>
        <li data-up><p class="growth__when">1 YEAR</p><h3 class="growth__t">1年ごろ</h3><p class="growth__d">ひととおりの作業ができるように。次の目標に向けてステップアップ。</p></li>
      </ol></div>
      <p class="note">※一般的な育ち方の例です。実際の流れは人によって異なります。</p>
    </div>
    {fig('px-rebar-boots.jpg', '鉄筋の上に立つ作業員の足もと', True, 'msg__pic', '図-02 足もと', 1000, 1333, 'c', tombo=True)}
  </div>
</section>

<section class="sec" id="req" aria-labelledby="rq-h">
  <div class="wrap">
    {lbl('SECTION E', 'REQUIREMENTS')}
    <h2 class="h2" id="rq-h" data-lines>{ln('募集要項')}</h2>
    <table class="tbl" data-up>
      <tr><th scope="row">募集職種</th><td>型枠大工（見習い可）／土木作業員／現場監督</td></tr>
      <tr><th scope="row">雇用形態</th><td>正社員（型枠大工・土木作業員）<br>※現場監督は面接でご説明します</td></tr>
      <tr><th scope="row">給与</th><td><span class="pay">月給197,600円〜321,100円</span>（型枠大工・経験による）<span class="warn">※最新の条件は面接でご説明します</span></td></tr>
      <tr><th scope="row">応募資格</th><td>未経験OK・経験者歓迎。女性・若者大歓迎</td></tr>
      <tr><th scope="row">勤務地</th><td>伊佐市・霧島市の拠点、および各現場</td></tr>
      <tr><th scope="row">勤務時間・休日</th><td>面接でご相談ください</td></tr>
      <tr><th scope="row">待遇</th><td>面接でご相談ください</td></tr>
    </table>
  </div>
</section>

<section class="sec sec--con" aria-labelledby="fq-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap">
    {lbl('SECTION F', 'FAQ')}
    <h2 class="h2" id="fq-h" data-lines>{ln('よくある質問')}</h2>
    <div class="faq">{faq_html}</div>
  </div>
</section>

<section class="sec" id="apply" aria-labelledby="ap-h">
  <div class="wrap">
    {lbl('SECTION G', 'HOW TO APPLY')}
    <h2 class="h2" id="ap-h" data-lines>{ln('応募方法')}</h2>
    <p class="lead" data-up>まずはお気軽にご連絡ください。「ホームページを見た」とお伝えいただくとスムーズです。</p>
    <div class="apply">
      <a class="apply__m apply__m--tel" href="{TELL}" data-up><span class="apply__n">01</span><span><span class="apply__d">電話で応募する</span><span class="apply__t">{TEL}</span></span><i aria-hidden="true"></i></a>
      <a class="apply__m" href="{IG}" target="_blank" rel="noopener" data-up><span class="apply__n">02</span><span><span class="apply__t">InstagramでDM</span><span class="apply__d">@18.kensetu.m にメッセージ</span></span><i aria-hidden="true"></i></a>
      <a class="apply__m" href="#form" data-up><span class="apply__n">03</span><span><span class="apply__t">フォームで応募する</span><span class="apply__d">下の入力欄から送信</span></span><i aria-hidden="true"></i></a>
    </div>
    <form class="form form--2" id="form" action="#" method="post" data-sample>
      <p class="form__sample full">※見本のフォームです。送信しても実際には届きません。</p>
      <label>お名前<span>必須</span><input type="text" name="name" autocomplete="name" required></label>
      <label>電話番号<span>必須</span><input type="tel" name="tel" autocomplete="tel" inputmode="tel" required></label>
      <label class="full">希望職種<span>必須</span><select name="job" required><option value="">選んでください</option><option>型枠大工（見習い可）</option><option>土木作業員</option><option>現場監督</option><option>まだ決めていない</option></select></label>
      <label class="full">ご質問など<textarea name="msg"></textarea></label>
      <div class="full"><button class="btn" type="submit"><span>この内容で応募する</span><i aria-hidden="true"></i></button></div>
      <p class="form__msg full" tabindex="-1" role="status">見本のため送信されません</p>
    </form>
  </div>
</section>
''' + join_band(TELL, 'CALL US ― ' + TEL, '電話で応募する')
page('recruit.html', '採用情報｜株式会社一栄工務店｜型枠大工・土木作業員・現場監督 募集中（未経験OK）', '株式会社一栄工務店の採用情報。型枠大工（見習い可）・土木作業員・現場監督を募集中。未経験OK、女性・若者大歓迎。伊佐市・霧島市。', recruit, 'is-recruit')

# ======================= company =======================
def office(en, name, addr, q):
    return f'''<div class="office" data-up><div class="office__map"><iframe src="https://maps.google.com/maps?q={q}&z=15&output=embed" title="{name}の地図" loading="lazy"></iframe></div><div class="office__body"><p class="office__en">{en}</p><h3 class="office__t">{name}</h3><p class="office__a">{addr}</p><a class="office__link" href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank" rel="noopener">Googleマップで開く<i aria-hidden="true"></i></a></div></div>'''

company = phero(5, 'COMPANY', '会社概要', '伊佐市を拠点に、型枠工事・土木工事を手がけています。', 'px-columns.jpg', 'コンクリートの柱と型枠が並ぶ工事現場', True, '会社概要') + f'''
<section class="sec" aria-labelledby="gt-h">
  <div class="wrap greet">
    {fig('px-frame-building.jpg', '工事中の構造物', True, 'greet__pic', '図-01 構造物', 1600, 1067, 'l', tombo=True)}
    <div>
      {lbl('SECTION A', 'MESSAGE')}
      <h2 class="h2" id="gt-h" data-lines>{ln('仲間とともに、', '地域の<em>未来</em>を。')}</h2>
      <div class="lead greet__body" data-up>
        <p>株式会社一栄工務店は、伊佐市を拠点に型枠工事・土木工事を手がけています。</p>
        <p>私たちが大切にしているのは、ともに働く仲間です。一人ひとりが力を合わせることで、地域のくらしを支える確かな仕事ができると考えています。</p>
        <p>これからも一つひとつの現場に誠実に向き合い、最高の仲間たちと共に、未来を作ってまいります。</p>
      </div>
      <p class="greet__sign" data-up><small>株式会社一栄工務店</small>代表取締役　宮内 真美</p>
      <p class="sample-note">※文章は見本です</p>
    </div>
  </div>
</section>
<section class="sec sec--con" aria-labelledby="pf-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap">
    {lbl('SECTION B', 'PROFILE')}
    <h2 class="h2" id="pf-h" data-lines>{ln('会社概要')}</h2>
    <table class="tbl" data-up>
      <tr><th scope="row">会社名</th><td>株式会社一栄工務店（ICHIEI）</td></tr>
      <tr><th scope="row">代表者</th><td>代表取締役 宮内 真美</td></tr>
      <tr><th scope="row">創業</th><td>平成26年（2014年）</td></tr>
      <tr><th scope="row">従業員数</th><td>約21名</td></tr>
      <tr><th scope="row">建設業許可</th><td>鹿児島県知事許可（般）第015825号</td></tr>
      <tr><th scope="row">事業内容</th><td>型枠工事、土木工事一式<br>（公共工事を中心とした土木工事・型枠工事）</td></tr>
      <tr><th scope="row">所在地（事務所）</th><td>鹿児島県伊佐市菱刈前目2800-2</td></tr>
      <tr><th scope="row">TEL / FAX</th><td><a class="ul" href="{TELL}">{TEL}</a> / 0995-26-2157</td></tr>
      <tr><th scope="row">Instagram</th><td><a class="ul" href="{IG}" target="_blank" rel="noopener">@18.kensetu.m</a></td></tr>
    </table>
  </div>
</section>
<section class="sec" aria-labelledby="of-h">
  <div class="wrap">
    {lbl('SECTION C', 'OFFICES')}
    <h2 class="h2" id="of-h" data-lines>{ln('拠点')}</h2>
    <div class="offices">
      {office('OFFICE', '事務所', '鹿児島県伊佐市菱刈前目2800-2', '鹿児島県伊佐市菱刈前目2800-2')}
      {office('FACTORY', '伊佐市加工場', '鹿児島県伊佐市菱刈前目3268-4', '鹿児島県伊佐市菱刈前目3268-4')}
      {office('KIRISHIMA', '霧島営業所', '鹿児島県霧島市国分清水3丁目1026-1', '鹿児島県霧島市国分清水3丁目1026-1')}
    </div>
  </div>
</section>
<section class="sec sec--con" aria-labelledby="pt-h">
  <div class="gridbg" aria-hidden="true"></div>
  <div class="wrap partner">
    <div>
      {lbl('SECTION D', 'PARTNER')}
      <h2 class="h2" id="pt-h" data-lines>{ln('協力業者様、', '募集中。')}</h2>
    </div>
    <div class="partner__box" data-up>
      <p class="partner__icon"><span>NOTE</span>WANTED PARTNERS</p>
      <p style="margin:14px 0 26px">型枠・土木の現場を一緒に支えていただける協力業者様を募集しています。現場の拡大にあわせ、長くお付き合いできるパートナーを探しています。まずはお電話でお気軽にご相談ください。</p>
      <div class="btns">{btn(TELL, '<small>お電話はこちら</small>' + TEL, 'btn--tel')}</div>
    </div>
  </div>
</section>
<section class="sec" id="contact" aria-labelledby="ct-h">
  <div class="wrap">
    {lbl('SECTION E', 'CONTACT')}
    <h2 class="h2" id="ct-h" data-lines>{ln('お問い合わせ')}</h2>
    <p class="lead" data-up>工事のご相談、採用、協力業者様のお問い合わせはこちらから。お急ぎの方はお電話（<a class="ul" href="{TELL}">{TEL}</a>）へどうぞ。</p>
    <form class="form form--2" action="#" method="post" data-sample>
      <p class="form__sample full">※見本のフォームです。送信しても実際には届きません。</p>
      <label class="full">お問い合わせの種類<span>必須</span><select name="type" required><option value="">選んでください</option><option>工事のご相談</option><option>採用について</option><option>協力業者として</option><option>その他</option></select></label>
      <label>お名前・会社名<span>必須</span><input type="text" name="name" autocomplete="name" required></label>
      <label>電話番号<span>必須</span><input type="tel" name="tel" autocomplete="tel" inputmode="tel" required></label>
      <label class="full">メールアドレス<input type="email" name="email" autocomplete="email"></label>
      <label class="full">内容<span>必須</span><textarea name="msg" required></textarea></label>
      <div class="full"><button class="btn" type="submit"><span>送信する</span><i aria-hidden="true"></i></button></div>
      <p class="form__msg full" tabindex="-1" role="status">見本のため送信されません</p>
    </form>
  </div>
</section>
'''
page('company.html', '会社概要｜株式会社一栄工務店（伊佐市の型枠工事・土木工事）', '株式会社一栄工務店の会社概要。代表あいさつ、会社情報、伊佐市・霧島市の拠点、協力業者様募集、お問い合わせ。', company)
print('ok')
