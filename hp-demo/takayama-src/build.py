# -*- coding: utf-8 -*-
# 髙山自動車板金塗装 HP見本の5ページを書き出す
import urllib.parse, os
OUT = "/home/user/turtlead-reels/hp-demo/takayama"
TEL, TEL_H = "0995-29-5003", "0995295003"
MOB, MOB_H = "090-8838-5245", "09088385245"
FAX = "0995-29-5004"
ADDR = "鹿児島県伊佐市大口平出水1210-7"
NAME = "髙山自動車板金塗装"
MAPQ = urllib.parse.quote(ADDR)

I = {
 "tel": '<path d="M5 3.5h3.6l1.8 4.6-2.3 1.4a11.5 11.5 0 0 0 6.4 6.4l1.4-2.3 4.6 1.8v3.6a2 2 0 0 1-2.2 2A17 17 0 0 1 3 5.7a2 2 0 0 1 2-2.2z"/>',
 "key": '<circle cx="8" cy="15.5" r="4.2"/><path d="M11 12.5 19.5 4M16.2 7.3l2.4 2.4M13.8 9.7l2 2"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "spray": '<path d="M4 7.5h9.5v5H4zM13.5 9.5H17M7.5 12.5l-.8 7h3.2l.8-7M10 4.5v3M19 6.5l2-1M19 9.5h2.5M19 12.5l2 1"/>',
 "clip": '<rect x="5" y="4.5" width="14" height="16.5" rx="2"/><path d="M9 3h6v3.2H9zM8.8 13.2l2.2 2.2 4.4-4.6"/>',
 "car": '<path d="M3.5 16.5v-3l2-5.2A2 2 0 0 1 7.4 7h9.2a2 2 0 0 1 1.9 1.3l2 5.2v3zM3.5 13.5h17"/><circle cx="7.5" cy="17.2" r="1.8"/><circle cx="16.5" cy="17.2" r="1.8"/>',
 "wheel": '<circle cx="12" cy="12" r="8.6"/><circle cx="12" cy="12" r="2.4"/><path d="M3.6 10.4h6M14.4 10.4h6M12 14.4v6.2"/>',
 "shield": '<path d="M12 3l8 3v6c0 4.8-3.4 8-8 9-4.6-1-8-4.2-8-9V6z"/><path d="M9 8.5l3 3.8 3-3.8M12 12.3v4.5M9.5 13.6h5"/>',
 "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
 "doc": '<path d="M6 3h8.5L19 7.5V21H6z"/><path d="M14 3v5h5M9.5 12.5l2.5 3 2.5-3M12 15.5v3.5M10 16.5h4"/>',
 "wrench": '<path d="M14.5 4.2a4.6 4.6 0 0 0-5.8 5.9L3.6 15.2a2 2 0 0 0 2.9 2.9l5.1-5.1a4.6 4.6 0 0 0 5.9-5.8l-2.8 2.8-2.6-.6-.6-2.6z"/>',
 "check": '<circle cx="12" cy="12" r="8.6"/><path d="M8 12.3l2.8 2.8 5.4-5.6"/>',
 "bubble": '<path d="M4 5.5h16v10H9.5L5.5 19v-3.5H4z"/>',
 "pin": '<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
 "smart": '<rect x="7" y="2.8" width="10" height="16.5" rx="4"/><circle cx="12" cy="8" r="1.6"/><path d="M10 13h4M10 15.8h4M12 19.3V22"/>',
 "copykey": '<circle cx="7" cy="9" r="3.4"/><path d="M9.5 11.4l6 6M13.4 15.3l1.6-1.6"/><circle cx="14" cy="6" r="2.6"/><path d="M16 7.8l4.5 4.5"/>',
 "stop": '<path d="M3.5 15.5v-3l2-5A2 2 0 0 1 7.4 6h9.2a2 2 0 0 1 1.9 1.5l2 5v3z"/><circle cx="7.5" cy="16" r="1.7"/><circle cx="16.5" cy="16" r="1.7"/><path d="M9.5 11h5"/>',
 "people": '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19.5c.6-3.4 2.8-5.2 5.5-5.2s4.9 1.8 5.5 5.2"/><circle cx="17" cy="9" r="2.5"/><path d="M15.8 13.8c2.6-.3 4.4 1.3 4.9 4.2"/>',
}
def ic(n, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'

NAV = [("index.html","トップ","#C9CBC7"),("service.html","事業内容","#8F938E"),("key.html","鍵の出張作成","#A3162B"),("recruit.html","採用情報","#696D69"),("company.html","会社概要・アクセス","#46494A")]

GA = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-GMV9JL9JLK"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-GMV9JL9JLK');</script>"""

JSFLAG = "<script>document.documentElement.classList.add('js');setTimeout(function(){if(!window.__tkReady){document.documentElement.classList.remove('js');}},3000);</script>"
def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
{GA}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#E3E4E1">
<link rel="icon" type="image/png" href="img/favicon.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Noto+Sans+JP:wght@400;500;700;900&family=Zen+Old+Mincho:wght@700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css">
{JSFLAG}
</head>"""

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a></li>' for h,t,_ in NAV)
    return f"""<a class="skip" href="#main">本文へ移動</a>
<div class="paintline" aria-hidden="true"></div>
<header class="site-head">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="{NAME} トップへ"><span class="logo-chip" aria-hidden="true">髙</span><span class="logo-txt"><b>{NAME}</b><small>TAKAYAMA BODY &amp; PAINT</small></span></a>
    <div class="head-right">
      <p class="head-area" style="margin:0"><b>伊佐市大口</b>板金塗装・車検・鍵</p>
      <nav class="gnav" aria-label="メインメニュー"><ul>{items}</ul></nav>
      <a class="btn btn-red head-tel" href="tel:{TEL_H}">{ic("tel")}<span class="num">{TEL}</span></a>
    </div>
  </div>
</header>"""

def dock(cur):
    if cur == "key.html":
        mid = f'<a class="d-key" href="tel:{MOB_H}">{ic("tel")}<span>携帯に電話</span></a>'
    else:
        mid = f'<a class="d-key" href="key.html">{ic("key")}<span>鍵をなくした</span></a>'
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h==cur else ""}><span class="dot" style="background:{c}"></span>{t}{ic("arrow")}</a></li>' for h,t,c in NAV)
    return f"""<nav class="dock" aria-label="すぐに使うボタン">
  <a class="d-tel" href="tel:{TEL_H}">{ic("tel")}<span>電話する</span></a>
  {mid}
  <button class="d-menu" type="button" aria-controls="menu" aria-expanded="false"><i></i>MENU</button>
</nav>
<div class="sheet" id="menu" hidden role="dialog" aria-modal="true" aria-label="メニュー">
  <div class="sheet-bg" data-close></div>
  <div class="sheet-panel">
    <div class="sheet-grip" aria-hidden="true"></div>
    <div class="sheet-top"><span class="tape">MENU</span><button class="sheet-close" type="button" data-close>閉じる</button></div>
    <ul class="sheet-nav">{items}</ul>
    <a class="btn btn-red" href="tel:{TEL_H}">{ic("tel")}<span>電話する <span class="num">{TEL}</span></span></a>
  </div>
</div>"""

def cta():
    return f"""<section class="cta" aria-labelledby="cta-h">
  <div class="wrap">
    <div>
      <span class="tape rv-tape">CONTACT</span>
      <h2 id="cta-h" class="rv" style="margin-top:14px">車のこと、まずは<br>一本お電話を。</h2>
      <p class="rv">キズやヘコミの相談、車検、鍵の紛失まで。お見積もりだけでも大丈夫です。</p>
    </div>
    <div>
      <div class="btns rv-stag">
        <a class="btn btn-red" href="tel:{TEL_H}">{ic("tel")}<span><span class="num">{TEL}</span><small>に電話する</small></span></a>
        <a class="btn btn-ghost" href="tel:{MOB_H}">{ic("tel")}<span>携帯 <span class="num" style="font-size:19px">{MOB}</span></span></a>
      </div>
      <p class="note">営業時間はお電話でご確認ください</p>
    </div>
  </div>
</section>"""

def footer():
    items = "".join(f'<li><a href="{h}">{t}</a></li>' for h,t,_ in NAV)
    return f"""<footer class="site-foot">
  <div class="wrap">
    <a class="logo" href="index.html"><span class="logo-chip" aria-hidden="true">髙</span><span class="logo-txt"><b>{NAME}</b><small>TAKAYAMA BODY &amp; PAINT</small></span></a>
    <address class="foot-addr">{ADDR}<br>TEL <a href="tel:{TEL_H}">{TEL}</a> / 携帯 <a href="tel:{MOB_H}">{MOB}</a><br>FAX {FAX}<br>営業時間・定休日はお電話でご確認ください</address>
    <ul class="foot-nav">{items}</ul>
    <p class="copy">&copy; {NAME}</p>
  </div>
</footer>"""

def page(fname, title, desc, body, cur, bodycls="", with_cta=True):
    html = head(title, desc) + f'\n<body class="{bodycls}">\n' + header(cur) + '\n<main id="main">\n' + body + ('\n' + cta() if with_cta else '') + '\n</main>\n' + footer() + '\n' + dock(cur) + """
<script src="js/gsap.min.js"></script>
<script src="js/ScrollTrigger.min.js"></script>
<script src="js/main.js"></script>
</body>
</html>
"""
    open(os.path.join(OUT, fname), "w", encoding="utf-8").write(html)

def sh(en, h2, idh, p=None, dark=False):
    pp = f'<p class="rv">{p}</p>' if p else ""
    return f'<div class="sec-head"><span class="tape rv-tape">{en}</span><h2 id="{idh}" class="rv">{h2}</h2>{pp}</div>'

def photo(src, alt, cls="", img_style="", stock=True, extra=""):
    cr = '<span class="credit">※写真はイメージです</span>' if stock else ""
    return f'<div class="px{(" "+cls) if cls else ""}"><img src="{src}" alt="{alt}" loading="lazy" style="{img_style}"></div>{cr}{extra}'

MAP = f'<iframe src="https://www.google.com/maps?q={MAPQ}&amp;output=embed" title="{NAME}の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>'

# ================= index =================
chips = [
 ("sw1","spray","BODY & PAINT","板金塗装","キズ・ヘコミ・事故の修理。塗装ブースで仕上げます。","service.html#bankin",""),
 ("sw2","clip","INSPECTION","車検","車検・点検のご相談はお気軽に。","service.html#shaken",""),
 ("sw3","car","CAR SALES","車販売","次の一台探しもお手伝いします。","service.html#hanbai",""),
 ("","key","KEY SERVICE","鍵の出張作成","鍵をなくしたら、出張して作ります。スマートキーも対応。","key.html","chip-key"),
 ("sw5","wheel","RENTAL CAR","レンタカー","ちょっと車が必要なときに。","service.html#rental",""),
 ("sw6","shield","INSURANCE","保険・ローン","自動車保険やローンのご相談も。","service.html#hoken",""),
]
chip_html = "".join(f'''<li class="chip {k}"><a href="{href}"><div class="chip-sw {sw}">{ic(icn)}<em>{en}</em></div><div class="chip-body"><h3>{t}</h3><p>{d}</p><span class="link-more">くわしく{ic("arrow")}</span></div></a></li>''' for sw,icn,en,t,d,href,k in chips)

voices = ["駐車場で、バンパーをこすってしまった","ドアに、いつの間にかヘコミが…","事故にあって、どこに頼めばいいかわからない","車の鍵を、なくしてしまった","車検の時期が、もうすぐ来る","修理のあいだ、車がないと困る"]
voice_html = "".join(f'<li class="voice">{ic("bubble")}「{v}」</li>' for v in voices)

def flow(steps):
    out = []
    for i,(icn,t,d) in enumerate(steps):
        arrow = '<span class="flow-arrow" aria-hidden="true"></span>' if i < len(steps)-1 else ""
        out.append(f'<li><span class="flow-ic">{ic(icn)}</span><div><h3>{t}</h3><p>{d}</p></div>{arrow}</li>')
    return '<ol class="flow">' + "".join(out) + '</ol>'

index_body = f"""
<section class="hero" aria-labelledby="hero-h">
  <div class="hero-inner">
    <div class="hero-photo rv-wipe">
      {photo("img/booth.jpg","工場の塗装ブース","", "", stock=False)}
      <span class="tape hero-tape">BODY REPAIR &amp; PAINT / ISA CITY</span>
      <span class="realtag">当工場の塗装ブース</span>
    </div>
    <div class="hero-card">
      <h1 id="hero-h" class="hero-catch"><span class="ln"><span>直す<em>腕</em>と、</span></span><span class="ln"><span>駆けつける<em>足</em>。</span></span></h1>
      <p class="hero-sub rv">板金塗装の工場で、愛車をていねいに直す。鍵をなくしたら、こちらから出張する。伊佐市大口の{NAME}です。</p>
      <div class="btns rv-stag">
        <a class="btn btn-red" href="tel:{TEL_H}">{ic("tel")}<span><small>電話で相談する</small><span class="num">{TEL}</span></span></a>
        <a class="btn btn-line" href="key.html">{ic("key")}鍵をなくした方はこちら</a>
      </div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="what-h">
  <div class="wrap">
    {sh("WHAT WE DO","車の「困った」に、<br>ひとつの工場で。","what-h","直す・売る・点検する・貸す。車にまつわることを、まとめてご相談いただけます。")}
    <ul class="chips rv-stag">{chip_html}</ul>
  </div>
</section>

<div class="gloss" aria-hidden="true"><span class="gloss-hl"></span><div class="wrap"><p><small>FINISH</small>直したところが、目立たないように。</p></div></div>

<section class="sec sec-paper" aria-labelledby="shop-h">
  <div class="wrap shop">
    <div class="shop-photo rv">
      {photo("img/booth.jpg","工場内の塗装ブースと制御盤","", "object-position:72% 50%", stock=False)}
      <span class="tape-corner tc1" aria-hidden="true"></span><span class="tape-corner tc2" aria-hidden="true"></span>
      <span class="realtag">当工場の塗装ブース</span>
    </div>
    <div class="shop-text">
      {sh("OUR WORKSHOP","仕上げは、<br>塗装ブースの中で。","shop-h")}
      <p class="lead-big rv">板金塗装の仕上がりを左右するのは、塗る「場所」です。</p>
      <p class="rv">当工場には、専用の塗装ブースがあります。<br>ほこりの少ない囲まれた空間で塗るから、つやのある、きれいな仕上がりをめざせます。</p>
      <p class="rv">直したところが目立たないように。それが、私たちのこだわりです。</p>
      <a class="btn btn-line rv" href="service.html#bankin">板金塗装について見る{ic("arrow")}</a>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="voice-h">
  <div class="wrap">
    {sh("WHEN YOU NEED US","こんな時、<br>思い出してください。","voice-h")}
    <ul class="voices rv-stag">{voice_html}</ul>
    <div class="voices-after">
      <p class="rv">どれも、まずはお電話を。<br>状態をうかがって、できることをご案内します。</p>
      <a class="btn btn-red rv" href="tel:{TEL_H}">{ic("tel")}<span><small>電話で相談する</small><span class="num">{TEL}</span></span></a>
    </div>
  </div>
</section>

<section class="sec sec-paper" aria-labelledby="flow-h">
  <div class="wrap">
    {sh("HOW IT WORKS","ご相談から、お渡しまで。","flow-h")}
    {flow([("tel","お電話","まずはお気軽に。車の状態や、困っていることをお聞かせください。"),("search","車を見せていただく","キズやヘコミの具合を、実際に確かめます。"),("doc","お見積もり","作業の内容と費用をご説明します。ご納得いただいてから進めます。"),("wrench","修理・作業","工場で、ていねいに作業します。"),("check","お渡し","仕上がりを一緒にご確認いただいて、お渡しです。")])}
    <p class="flow-note rv">保険を使う修理や、修理中の車のことも、ご相談ください。</p>
  </div>
</section>

<section class="sec sec-dark" aria-labelledby="rec-h">
  <div class="wrap rec-teaser">
    <div class="rec-photo rv">{photo("img/px-spray.jpg","スプレーガンで車を塗装する手元","", "object-position:50% 40%")}</div>
    <div>
      <span class="tape on-dark rv-tape">RECRUIT</span>
      <h2 id="rec-h" class="rv" style="font-size:clamp(25px,6.4vw,38px);margin-top:14px">一緒に、車を直す<br>仲間を探しています。</h2>
      <ul class="tags rv-stag"><li>整備士</li><li>鈑金塗装</li><li>未経験OK</li></ul>
      <p class="rv">整備士・鈑金塗装スタッフを募集中。未経験の方も大歓迎です。やる気のある方、お待ちしております！</p>
      <a class="btn btn-ghost rv" href="recruit.html">採用情報を見る{ic("arrow")}</a>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="acc-h">
  <div class="wrap">
    {sh("ACCESS","伊佐市大口の工場です。","acc-h")}
    <div class="access">
      <div class="map rv">{MAP}</div>
      <div>
        <dl class="info rv-stag">
          <div><dt>住所</dt><dd>{ADDR}</dd></div>
          <div><dt>TEL</dt><dd><a href="tel:{TEL_H}">{TEL}</a></dd></div>
          <div><dt>携帯</dt><dd><a href="tel:{MOB_H}">{MOB}</a></dd></div>
          <div><dt>FAX</dt><dd>{FAX}</dd></div>
          <div><dt>営業時間<br>定休日</dt><dd>お電話でご確認ください</dd></div>
        </dl>
        <a class="btn btn-line rv" style="margin-top:22px" href="company.html">会社概要・アクセスを見る{ic("arrow")}</a>
      </div>
    </div>
  </div>
</section>
"""
page("index.html", f"{NAME}｜伊佐市大口の板金塗装・車検・鍵の出張作成",
     f"伊佐市大口の{NAME}。塗装ブースのある工場で、キズ・ヘコミ・事故の修理をていねいに。車検、車販売、レンタカー、保険・ローン、車の鍵の紛失作成（出張・スマートキー対応）もご相談ください。",
     index_body, "index.html")

# ================= service =================
def svc(id_, en, h2, paras, ph, rev=False, extra="", btn="", cls="svc-grid"):
    return f"""<section class="svc" id="{id_}" aria-labelledby="{id_}-h">
  <div class="wrap {cls}{' rev' if rev else ''}">
    {ph}
    <div>
      <span class="tape rv-tape">{en}</span>
      <h2 id="{id_}-h" class="rv">{h2}</h2>
      {''.join(f'<p class="rv">{p}</p>' for p in paras)}
      {extra}
      <a class="btn btn-red rv" href="tel:{TEL_H}">{ic("tel")}{btn}</a>
    </div>
  </div>
</section>"""

anchors = [("#bankin","板金塗装","#C9CBC7"),("#shaken","車検","#AEB2AD"),("#hanbai","車販売","#8F938E"),("#rental","レンタカー","#696D69"),("#hoken","保険・ローン","#46494A")]
anch_html = "".join(f'<li><a href="{h}"><i style="background:{c}"></i>{t}</a></li>' for h,t,c in anchors) + f'<li><a class="a-key" href="key.html"><i></i>鍵の出張作成</a></li>'

bankin_ph = f"""<div>
  <div class="svc-ph rv">{photo("img/booth.jpg","工場の塗装ブース","", "object-position:55% 50%", stock=False)}<span class="realtag">当工場の塗装ブース</span></div>
  <div class="bankin-sub">
    <div class="svc-ph rv">{photo("img/px-polish.jpg","塗装面を磨き上げる作業","", "object-position:60% 50%")}</div>
    <div class="svc-ph rv">{photo("img/px-spray.jpg","スプレーガンで塗装する手元","", "object-position:50% 35%")}</div>
  </div>
</div>"""

service_body = f"""
<section class="phero" aria-labelledby="ph-h">
  <div class="wrap">
    <span class="tape rv-tape">SERVICE</span>
    <h1 id="ph-h" class="rv">事業内容</h1>
    <p class="lead rv">板金塗装を中心に、車検、車販売、レンタカー、保険・ローンまで。車のことを、ひとつの窓口でご相談いただけます。</p>
    <ul class="anchors rv-stag" aria-label="ページ内の目次">{anch_html}</ul>
  </div>
</section>
<div style="height:40px"></div>
{svc("bankin","BODY REPAIR &amp; PAINT","キズもヘコミも、<br>もとの姿へ。",
 ["ぶつけた、こすった、へこんだ。<br>そんな車の傷を、板金（へこみを叩いて直す作業）と塗装（色を塗り直す作業）で直します。","仕上げの塗装は、工場内の塗装ブースで。<br>ほこりを抑えた空間で、直したところが目立たない仕上がりをめざします。"],
 bankin_ph, cls="svc-grid svc-main",
 extra='<ul class="checks rv"><li class="checks-title" style="padding:0;margin-bottom:10px">こんな修理のご相談に</li><li>バンパーのこすりキズ</li><li>ドアやボディのヘコミ</li><li>事故による損傷</li><li>塗装のはがれ・色あせ</li></ul><p class="small-note rv">保険を使った修理や、修理中の代わりの車については、お電話でご相談ください。</p>',
 btn="修理の相談をする")}
<div class="gloss" aria-hidden="true"><span class="gloss-hl"></span><div class="wrap"><p><small>BODY &amp; PAINT</small>つやのある仕上がりを、めざして。</p></div></div>
{svc("shaken","INSPECTION","車検の時期が来たら、<br>ご相談を。",
 ["車検・点検のご相談を承っています。<br>費用やかかる日数、必要な書類なども、お気軽にお問い合わせください。","板金塗装の工場なので、気になるキズやヘコミがあれば、あわせてご相談いただけます。"],
 f'<div class="svc-ph rv">{photo("img/px-engine.jpg","エンジンルームを点検する手元")}</div>', rev=True, btn="車検の相談をする")}
{svc("hanbai","CAR SALES","次の一台も、<br>相談しながら。",
 ["車の販売も行っています。<br>「こんな車がほしい」「予算はこれくらい」など、ご希望をお聞かせください。","買ったあとの車検や修理も、同じ工場でご相談いただけます。"],
 f'<div class="svc-ph rv">{photo("img/px-car.jpg","白い乗用車","", "object-position:62% 60%")}</div>', btn="車のことを相談する")}
{svc("rental","RENTAL CAR","車が必要なときに、<br>レンタカーを。",
 ["レンタカーのお取り扱いがあります。<br>旅行や帰省、修理や車検で車がないときなど、ご利用ください。","車種や料金、空き状況はお電話でお問い合わせください。"],
 f'<div class="svc-ph rv">{photo("img/px-road.jpg","山あいの道を走る車","", "object-position:50% 60%")}</div>', rev=True, btn="レンタカーを問い合わせる")}
<section class="svc" id="hoken" aria-labelledby="hoken-h">
  <div class="wrap">
    <div class="svc-grid">
      <div>
        <span class="tape rv-tape">INSURANCE &amp; LOAN</span>
        <h2 id="hoken-h" class="rv">保険もローンも、<br>車といっしょに。</h2>
        <p class="rv">自動車保険、自動車ローンのお取り扱いがあります。<br>車の購入や修理とあわせて、ご相談いただけます。</p>
        <a class="btn btn-red rv" href="tel:{TEL_H}">{ic("tel")}保険・ローンを相談する</a>
      </div>
      <ul class="trouble rv-stag" style="grid-template-columns:1fr 1fr">
        <li style="border-top-color:#46494A">{ic("shield")}<br>自動車保険</li>
        <li style="border-top-color:#46494A">{ic("doc")}<br>自動車ローン</li>
      </ul>
    </div>
  </div>
</section>
<section class="sec" style="padding-top:20px" aria-labelledby="ks-h">
  <div class="wrap">
    <div class="keystrip rv">
      <span class="gloss-hl" aria-hidden="true"></span>
      {ic("key","ico ico-big")}
      <div><h2 id="ks-h">車の鍵をなくしたら、<br>出張します。</h2><p>鍵の作成・スマートキーにも対応しています。</p></div>
      <a class="btn btn-white" href="key.html">鍵の出張作成を見る{ic("arrow")}</a>
    </div>
  </div>
</section>
"""
page("service.html", f"事業内容｜{NAME}（伊佐市）",
     f"{NAME}の事業内容。塗装ブースで仕上げる板金塗装、車検、車販売、レンタカー、自動車保険・ローンのご相談。伊佐市大口の工場です。",
     service_body, "service.html")

# ================= key =================
trouble = [("key","車の鍵を、どこかでなくしてしまった"),("smart","スマートキーをなくした・見つからない"),("copykey","合鍵（スペアキー）がなくて不安"),("stop","鍵がなくて、車を動かせない")]
tr_html = "".join(f'<li>{ic(i)}<br>{t}</li>' for i,t in trouble)
chk = ["車のメーカー・車種・年式（わかる範囲で）","今いる場所","なくした鍵の種類（ふつうの鍵 / スマートキー）","車検証が手元にあるか"]
chk_html = "".join(f'<li><span class="cbox"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg></span>{c}</li>' for c in chk)

key_body = f"""
<section class="khero" aria-labelledby="kh-h">
  <div class="wrap">
    <div>
      <span class="tape on-dark rv-tape">KEY SERVICE</span>
      <h1 id="kh-h" class="rv">車の鍵をなくしたら、<br><em>髙山</em>へ。</h1>
      <p class="lead rv">鍵の紛失作成、出張します。スマートキーにも対応。焦らず、まずはお電話ください。</p>
      <div class="rv" style="margin-top:24px">
        <a class="bigtel" href="tel:{TEL_H}"><span class="t1">{ic("tel")}今すぐ電話する</span><span class="num">{TEL}</span></a>
        <a class="subtel" href="tel:{MOB_H}">{ic("tel")}携帯 <span class="num">{MOB}</span></a>
      </div>
    </div>
    <div class="khero-ph rv-wipe">{photo("img/px-smartkey.jpg","車内に置かれたスマートキー","", "object-position:45% 60%")}</div>
  </div>
</section>

<section class="sec" aria-labelledby="tr-h">
  <div class="wrap">
    {sh("IN TROUBLE?","こんな時、お電話ください。","tr-h")}
    <ul class="trouble rv-stag">{tr_html}</ul>
  </div>
</section>

<section class="sec sec-paper" aria-labelledby="come-h">
  <div class="wrap come">
    <div class="come-ph rv">{photo("img/px-key.jpg","車の鍵","", "object-position:50% 50%")}</div>
    <div>
      {sh("WE COME TO YOU","動けない車のところへ、<br>こちらから。","come-h")}
      <p class="rv">鍵がないと、車を工場まで運ぶのも大変です。<br>そんな時は、出張して鍵を作成します。</p>
      <p class="rv">一般的な鍵はもちろん、スマートキーにも対応しています。</p>
      <p class="rv">車種によって作業の内容が変わるため、まずはお電話で車の情報をお聞かせください。</p>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="bc-h">
  <div class="wrap" style="max-width:820px">
    {sh("BEFORE YOU CALL","スムーズに<br>ご案内するために。","bc-h","お電話のときに、わかる範囲で教えてください。")}
    <ul class="checklist rv">{chk_html}</ul>
    <p class="flow-note rv">わからないことがあっても大丈夫です。お電話でひとつずつ確認します。</p>
  </div>
</section>

<section class="sec sec-paper" id="flow" aria-labelledby="kf-h">
  <div class="wrap" style="max-width:820px">
    {sh("FLOW","お電話から、<br>鍵のお渡しまで。","kf-h")}
    <div class="kflow">{flow([("tel","お電話","車の情報と、今いる場所をお聞かせください。"),("doc","ご案内","作業の内容と費用の目安をお伝えします。"),("car","出張・作成","現地にうかがい、鍵を作成します。"),("key","お渡し","動作を確かめて、お渡しです。")])}</div>
  </div>
</section>

<section class="ktelband" aria-labelledby="kt-h">
  <div class="wrap">
    <div class="inner">
      <span class="tape on-dark rv-tape">CALL NOW</span>
      <h2 id="kt-h" class="rv" style="margin-top:14px">鍵のこと、<br>まずはお電話で。</h2>
      <div class="rv">
        <a class="bigtel" href="tel:{TEL_H}"><span class="t1">{ic("tel")}今すぐ電話する</span><span class="num">{TEL}</span></a>
        <a class="subtel" href="tel:{MOB_H}">{ic("tel")}携帯 <span class="num">{MOB}</span></a>
      </div>
      <p class="note">受付時間はお電話でご確認ください</p>
    </div>
  </div>
</section>
"""
page("key.html", f"車の鍵の紛失・出張作成｜{NAME}（伊佐市）",
     f"車の鍵をなくしたら、伊佐市大口の{NAME}へ。鍵の紛失作成に出張します。スマートキーにも対応。まずはお電話ください（{TEL}）。",
     key_body, "key.html", bodycls="page-key", with_cta=False)

# ================= recruit =================
rec_body = f"""
<section class="phero" aria-labelledby="rh-h">
  <div class="wrap">
    <span class="tape rv-tape">RECRUIT</span>
    <h1 id="rh-h" class="rv">車を直す仕事を、<br>ここで覚えませんか。</h1>
    <p class="lead rv">整備士・鈑金塗装スタッフを募集しています。未経験の方も大歓迎。やる気のある方、お待ちしております！</p>
  </div>
  <div class="phero-band rv-wipe">{photo("img/px-bumper.jpg","防護服で車のバンパーを塗装する様子","", "object-position:50% 30%")}</div>
</section>

<section class="sec" aria-labelledby="pos-h">
  <div class="wrap">
    {sh("POSITIONS","募集している仕事","pos-h")}
    <div class="pos rv-stag">
      <article class="pos-card"><div class="svc-ph">{photo("img/px-engine.jpg","エンジンを整備する手元")}</div><div class="pc-body"><h3>整備士</h3><p>車検や点検、修理など、車の「調子」を見る仕事です。経験のある方も、これから学びたい方も歓迎します。</p></div></article>
      <article class="pos-card"><div class="svc-ph">{photo("img/px-spray.jpg","スプレーガンで塗装する手元","", "object-position:50% 35%")}</div><div class="pc-body"><h3>鈑金塗装スタッフ</h3><p>キズやヘコミを直し、塗装で仕上げる仕事です。塗装ブースのある工場で、腕を磨けます。</p></div></article>
    </div>
  </div>
</section>

<div class="gloss" aria-hidden="true"><span class="gloss-hl"></span><div class="wrap"><p><small>SKILL UP</small>塗装ブースのある工場で、腕を磨く。</p></div></div>

<section class="sec sec-paper" aria-labelledby="ne-h">
  <div class="wrap noexp">
    <div>
      <span class="tape rv-tape">NO EXPERIENCE OK</span>
      <h2 id="ne-h" class="rv" style="font-size:clamp(26px,6.6vw,40px);margin-top:14px">はじめは、<br>誰でも未経験。</h2>
    </div>
    <div class="noexp-lines">
      <p class="rv">車が好き。<br>手を動かすのが好き。</p>
      <p class="rv">それだけで、十分なスタートです。</p>
      <p class="sm rv">仕事は、現場で少しずつ覚えていけます。<br>わからないことは、遠慮なく聞いてください。</p>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="wt-h">
  <div class="wrap">
    {sh("WE ARE LOOKING FOR","こんな方を待っています","wt-h")}
    <ul class="want rv-stag"><li>車やバイクが好きな方</li><li>ものづくり・手仕事が好きな方</li><li>地元・伊佐で働きたい方</li><li>技術を身につけたい方</li></ul>
  </div>
</section>

<section class="sec sec-paper" aria-labelledby="yk-h">
  <div class="wrap" style="max-width:860px">
    {sh("REQUIREMENTS","募集要項","yk-h")}
    <table class="table rv">
      <tr><th scope="row">職種</th><td>整備士 / 鈑金塗装</td></tr>
      <tr><th scope="row">経験</th><td>未経験OK</td></tr>
      <tr><th scope="row">勤務地</th><td>{ADDR}</td></tr>
      <tr><th scope="row">給与</th><td>面談でご説明します</td></tr>
      <tr><th scope="row">勤務時間・休日</th><td>面談でご説明します</td></tr>
      <tr><th scope="row">待遇</th><td>面談でご説明します</td></tr>
    </table>
  </div>
</section>

<section class="cta" aria-labelledby="ap-h">
  <div class="wrap">
    <div>
      <span class="tape rv-tape">ENTRY</span>
      <h2 id="ap-h" class="rv" style="margin-top:14px">まずは、お気軽に<br>お電話ください。</h2>
      <p class="rv">見学だけ、話を聞くだけでも大丈夫です。お気軽にお問い合わせください。</p>
    </div>
    <div>
      <div class="btns rv-stag">
        <a class="btn btn-red" href="tel:{TEL_H}">{ic("tel")}<span><small>電話で問い合わせる</small><span class="num">{TEL}</span></span></a>
        <a class="btn btn-ghost" href="tel:{MOB_H}">{ic("tel")}<span>携帯 <span class="num" style="font-size:19px">{MOB}</span></span></a>
      </div>
    </div>
  </div>
</section>
"""
page("recruit.html", f"採用情報｜整備士・鈑金塗装スタッフ募集｜{NAME}（伊佐市）",
     f"伊佐市大口の{NAME}で、整備士・鈑金塗装スタッフを募集しています。未経験の方も大歓迎。塗装ブースのある工場で、車を直す仕事を覚えませんか。",
     rec_body, "recruit.html", with_cta=False)

# ================= company =================
gmap_open = f"https://www.google.com/maps/search/?api=1&amp;query={MAPQ}"
co_body = f"""
<section class="phero" aria-labelledby="ch-h">
  <div class="wrap">
    <span class="tape rv-tape">COMPANY</span>
    <h1 id="ch-h" class="rv">会社概要・アクセス</h1>
    <p class="lead rv">伊佐市大口で、車の修理と暮らしの足を支えています。</p>
  </div>
  <div class="phero-band rv-wipe">{photo("img/booth.jpg","工場の塗装ブース","", "object-position:50% 45%", stock=False)}<span class="realtag">当工場の塗装ブース</span></div>
</section>

<section class="sec" aria-labelledby="ov-h">
  <div class="wrap" style="max-width:900px">
    {sh("PROFILE","会社概要","ov-h")}
    <table class="table rv">
      <tr><th scope="row">屋号</th><td>{NAME}</td></tr>
      <tr><th scope="row">所在地</th><td>{ADDR}</td></tr>
      <tr><th scope="row">電話</th><td><a href="tel:{TEL_H}">{TEL}</a></td></tr>
      <tr><th scope="row">携帯</th><td><a href="tel:{MOB_H}">{MOB}</a></td></tr>
      <tr><th scope="row">FAX</th><td>{FAX}</td></tr>
      <tr><th scope="row">事業内容</th><td>板金塗装 / 車検 / 車販売 / レンタカー / 鍵の紛失作成（出張・スマートキー対応） / 自動車保険・ローン取扱</td></tr>
      <tr><th scope="row">設備</th><td>塗装ブース</td></tr>
      <tr><th scope="row">営業時間・定休日</th><td>お電話でご確認ください</td></tr>
    </table>
  </div>
</section>

<section class="sec sec-paper" id="access" aria-labelledby="ac-h">
  <div class="wrap">
    {sh("ACCESS","工場への行き方","ac-h")}
    <div class="access">
      <div class="map rv">{MAP}</div>
      <div>
        <p class="rv" style="display:flex;gap:8px;font-weight:700;color:var(--sumi);font-size:17px">{ic("pin")}<span>{ADDR}</span></p>
        <p class="rv">お越しの際は、事前にお電話いただくとスムーズです。</p>
        <a class="btn btn-line rv" href="{gmap_open}" target="_blank" rel="noopener">{ic("pin")}Googleマップで開く</a>
      </div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="ct-h">
  <div class="wrap co-grid">
    <div>
      {sh("CONTACT","お問い合わせ","ct-h","修理のご相談、お見積もり、鍵のこと、採用のことなど、お気軽にどうぞ。")}
    </div>
    <div class="contact-box rv">
      <dl>
        <div><dt>電話</dt><dd><a href="tel:{TEL_H}">{TEL}</a></dd></div>
        <div><dt>携帯</dt><dd><a href="tel:{MOB_H}">{MOB}</a></dd></div>
        <div><dt>FAX</dt><dd>{FAX}</dd></div>
      </dl>
      <p class="small-note" style="margin:10px 0 0">営業時間はお電話でご確認ください</p>
      <div class="btns">
        <a class="btn btn-red" href="tel:{TEL_H}">{ic("tel")}電話する</a>
        <button class="copybtn" type="button" data-copy="{FAX}">FAX用の番号をコピー</button>
      </div>
    </div>
  </div>
</section>
"""
page("company.html", f"会社概要・アクセス｜{NAME}（伊佐市大口）",
     f"{NAME}の会社概要とアクセス。{ADDR}。TEL {TEL}・携帯 {MOB}・FAX {FAX}。営業時間・定休日はお電話でご確認ください。",
     co_body, "company.html", with_cta=False)
print("ok")
