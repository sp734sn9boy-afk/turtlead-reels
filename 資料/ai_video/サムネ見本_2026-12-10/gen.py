# AIニュースの表紙（つかみ）見本 3案の生成スクリプト（2026-12-10 デザイン主任）
# ルール集 資料/ai_video/サムネ_インパクトの作り方.md を反映した版。
# HTMLとCSSだけで組む（画像はタートルの顔PNGだけ）。make_daily.py に組み込むときは、
# CONTENT の中身を台本から差し替え、各案の関数（design_a など）をそのまま移せばよい。
#
# 文字の書き方
#   pre    … 前置き（帯に入る。8文字まで）
#   sub    … 説明の小さい行（"/" で2行まで。主役の約0.45倍）
#   main   … 主役（大きい文字。"/" で2行・合計13文字前後まで）
#            "|" で語を分け、頭に "!!" を付けた語だけ「色を変えて一段大きく」なる（数字1〜3文字向け）
#   bubble … タートルのつっこみ（6〜8文字）
import html, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

CONTENT = {
    "kicker": "AIニュース", "date": "12/10",
    "pre": "実際どうなの？",
    "sub": "ChatGPTに1回質問/ふつうなら電気は",   # 台本の1・2行目
    "main": "テレビ/!!15|秒分",                     # 台本の3行目（主役）
    "bubble": "意外と少ない!?",
    "face": "surprise",
    "theme": ("#9b7bff", "#7b58f2", "#ffe14d"),    # 曜日の色（木曜＝紫）。make_daily.py の THEMES と同じ並び
}

INK = "#10142a"; RED = "#ff3b3b"; YEL = "#fff35c"; ORG = "#ffb020"

FONTS = """
@font-face{font-family:Dela;src:url("DelaGothicOne-Regular.ttf");}
@font-face{font-family:Potta;src:url("PottaOne-Regular.ttf");}
@font-face{font-family:Noto;src:url("NotoSansJP[wght].ttf");font-weight:100 900;}
"""

# 共通：シールは縦260〜380px（Instagram一覧で切れない）、タートルの目は右端120px・下300pxに入れない
BASE_CSS = f"""
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{position:relative;background:var(--c2)}}
.stripes{{position:absolute;inset:0;background:repeating-linear-gradient(135deg,
  color-mix(in srgb,var(--c2) 78%,{INK}) 0 60px,color-mix(in srgb,var(--c2) 88%,{INK}) 60px 120px)}}
.ln{{position:relative;white-space:nowrap;line-height:1;width:max-content}}
.ly{{display:block;white-space:nowrap}}
.ly+.ly{{position:absolute;left:0;top:0}}
.w{{display:inline-block;position:relative}}
.c{{display:inline-block;transform:translateY(var(--y)) rotate(var(--r))}}
/* ふち：外側 白（＋影）→ 内側 紺 → 中身。主役だけ一番外に紺の細線を足して3重 */
.o3{{filter:drop-shadow(0 .07em 0 rgba(16,20,42,.7))}}
.o3 .c{{color:{INK};-webkit-text-stroke:.40em {INK};paint-order:stroke fill}}
.o2 .c{{color:#fff;-webkit-text-stroke:.32em #fff;paint-order:stroke fill}}
.sub .o2 .c{{-webkit-text-stroke:.24em #fff}}
.sub .o2{{filter:drop-shadow(0 .07em 0 rgba(16,20,42,.6))}}
.o1 .c{{color:{INK};-webkit-text-stroke:.19em {INK};paint-order:stroke fill}}
.sub .o1 .c{{-webkit-text-stroke:.12em {INK}}}
.f .c{{color:#fff}}
.f .kk .c{{color:{YEL};background:linear-gradient(180deg,{YEL} 30%,{ORG} 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.kick{{position:absolute;left:50px;top:270px;transform:rotate(-6deg);transform-origin:left center;display:flex;z-index:20}}
.kick span{{font-family:Noto;font-weight:900;font-size:56px;padding:2px 24px 8px;border:7px solid {INK}}}
.kick .k1{{color:{INK};background:var(--acc);border-radius:16px 0 0 16px}}
.kick .k2{{color:#fff;background:{INK};border-radius:0 16px 16px 0}}
.head{{position:absolute;left:330px;top:1300px;width:800px;height:607px;image-rendering:pixelated;transform:rotate(-10deg);transform-origin:50% 60%;z-index:8}}
"""

# 主役の一文字ずつの「傾き（度）」と「上下（em）」。交互に ±3〜8度、±0.05〜0.12em
ROT = [-8, 5, -4, 7, -6, 3, -7, 6]
DY = [0.0, -0.10, 0.06, -0.06, 0.09, -0.08, 0.05, -0.11]


def chars(s, jit=0.0, start=0):
    out = []
    for i, ch in enumerate(s):
        k = start + i
        out.append(f'<span class="c" style="--r:{ROT[k % 8] * jit:.1f}deg;--y:{DY[k % 8] * jit:.3f}em">{html.escape(ch)}</span>')
    return "".join(out)


def segs_of(line):
    out = []
    for s in line.split("|"):
        out.append(("kk", s[2:]) if s.startswith("!!") else ("n", s))
    return out


def line_html(segs, layers, size, cls, jit=0.0, kk_scale=1.6, start=0):
    """同じ文字を layers の数だけ重ねて多重のふちにする（下から：外側→中身）"""
    def one(layer):
        k = start; parts = []
        for role, s in segs:
            fs = size * (kk_scale if role == "kk" else 1)
            parts.append(f'<span class="w {role}" style="font-size:{fs:.0f}px">{chars(s, jit, k)}</span>')
            k += len(s)
        return f'<span class="ly {layer}">{"".join(parts)}</span>'
    return f'<div class="ln {cls}">{"".join(one(l) for l in layers)}</div>'


def jag(n=16, inner=0.80, seed=0):
    pts = []
    for i in range(n * 2):
        a = math.pi * 2 * i / (n * 2) - math.pi / 2
        rr = 1.0 if i % 2 == 0 else inner + 0.05 * ((i * 7 + seed) % 3 - 1)
        pts.append(f"{50 + 50 * rr * math.cos(a):.1f}% {50 + 50 * rr * math.sin(a):.1f}%")
    return ",".join(pts)


def split_bang(t):
    for mark in ("!?", "!!", "？", "?", "！", "!"):
        if t.endswith(mark):
            return t[:-len(mark)], mark
    return t, ""


FIT_JS = """<script>
// 右端120pxをこえる行だけ縮める（make_daily.py では fit() で大きさを決めるので不要）
document.fonts.ready.then(()=>{for(const el of document.querySelectorAll('.ln')){
 const r=el.getBoundingClientRect();const lim=940;if(r.right>lim){const s=(lim-r.left)/r.width;el.style.transform=getComputedStyle(el).transform.replace('none','')+` scale(${s})`;el.style.transformOrigin='left center';}}
 document.body.dataset.ready=1;});
</script>"""


def page(title, css, body, c):
    c1, c2, acc = c["theme"]
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>{title}</title><style>
:root{{--c1:{c1};--c2:{c2};--acc:{acc}}}
{FONTS}{BASE_CSS}{css}</style></head><body>
<div class="stripes"></div>
{body}
<div class="kick"><span class="k1">{html.escape(c['kicker'])}</span><span class="k2">{html.escape(c['date'])}</span></div>
<img class="head" src="head_{c['face']}.png">
{FIT_JS}</body></html>"""


def mains(c):
    return [segs_of(x) for x in c["main"].split("/")]


# ---------------------------------------------------------------- 案A：バラエティのテロップ（階段組み＋数字に赤丸）
# 書体：Dela Gothic One（主役）＋ Noto Sans JP Black（説明）／飾り：前置き帯・赤丸・!?
def design_a(c):
    subs = "".join(line_html(segs_of(x), ["o2", "o1", "f"], 92, f"sub sub{i}") for i, x in enumerate(c["sub"].split("/")))
    m = mains(c)
    keys = "".join(line_html(s, ["o3", "o2", "o1", "f"], 205, f"key key{i}", jit=1.0, start=i * 3) for i, s in enumerate(m))
    b, bang = split_bang(c["bubble"])
    css = f"""
.pre{{position:absolute;left:60px;top:400px;font-family:Noto;font-weight:900;font-size:64px;color:#fff;background:{RED};
 padding:0 24px 8px;border:7px solid {INK};border-radius:12px;transform:rotate(-3deg);box-shadow:8px 8px 0 {INK};z-index:7}}
.subs{{position:absolute;left:60px;top:500px;display:flex;flex-direction:column;gap:18px;transform:rotate(-2deg);z-index:5}}
.sub .w{{font-family:Noto;font-weight:900;letter-spacing:.01em}}
.sub1{{margin-left:120px}}
.keys{{position:absolute;left:0;top:765px;width:1080px;z-index:6}}
.key .w{{font-family:Dela;letter-spacing:.0em}}
.key0{{margin-left:80px;transform:rotate(-7deg)}}
.key1{{margin-left:110px;margin-top:6px;transform:rotate(-7deg)}}
.key .w.kk{{margin-right:.02em}}
.key .f .kk::after{{content:"";position:absolute;left:-.16em;right:-.14em;top:-.06em;bottom:-.02em;border:16px solid {RED};
 border-radius:52% 48% 46% 54%/56% 44% 56% 44%;transform:rotate(-10deg);
 -webkit-mask-image:conic-gradient(from 20deg,#000 0 325deg,transparent 325deg 340deg,#000 340deg)}}
.bub{{position:absolute;left:44px;top:1320px;z-index:9;transform:rotate(-6deg)}}
.bub .t{{position:relative;display:inline-block;font-family:Noto;font-weight:900;font-size:70px;color:{INK};background:#fff;padding:6px 34px 14px;
 border:8px solid {INK};border-radius:60px;box-shadow:0 10px 0 rgba(16,20,42,.5);letter-spacing:-.02em}}
.bub .t .q{{color:{RED}}}
.bub .t::after{{content:"";position:absolute;right:90px;bottom:-58px;border:26px solid transparent;border-top:40px solid {INK};border-left-width:8px}}
.bang{{position:absolute;left:830px;top:1210px;font-family:Dela;font-size:150px;color:{RED};-webkit-text-stroke:.16em #fff;paint-order:stroke fill;
 filter:drop-shadow(0 8px 0 {INK});transform:rotate(14deg);z-index:9}}
"""
    body = f"""<div class="pre">{html.escape(c['pre'])}</div>
<div class="subs">{subs}</div>
<div class="keys">{keys}</div>
<div class="bub"><div class="t">{html.escape(b)}<span class="q">{html.escape(bang)}</span></div></div>
<div class="bang">!?</div>"""
    return page("案A テロップ", css, body, c)


# ---------------------------------------------------------------- 案B：ニュース速報の帯（説明は帯の中、主役は帯の外で巨大な数字）
# 書体：Noto Sans JP Black（帯）＋ Dela Gothic One（主役）／飾り：帯（紺・赤）・!!・吹き出し
def design_b(c):
    sub_lines = c["sub"].split("/")
    subs = "".join(f'<div class="bl">{html.escape(x)}</div>' for x in sub_lines)
    m = mains(c)
    first = line_html(m[0], ["f"], 120, "zab", jit=0.0) if len(m) > 1 else ""
    rest = m[-1]
    key = line_html(rest, ["o3", "o2", "o1", "f"], 225, "key", jit=1.0, kk_scale=1.7, start=3)
    b, bang = split_bang(c["bubble"])
    css = f"""
.pre{{position:absolute;left:56px;top:400px;font-family:Noto;font-weight:900;font-size:60px;color:#fff;background:{RED};
 padding:0 26px 8px;border:7px solid {INK};transform:rotate(-4deg);z-index:8;box-shadow:8px 8px 0 {INK}}}
.band{{position:absolute;left:-40px;right:-40px;top:470px;padding:34px 100px 26px;background:{INK};transform:rotate(-4deg);z-index:6;
 border-top:10px solid #fff;border-bottom:10px solid #fff;box-shadow:0 14px 0 rgba(16,20,42,.45)}}
.bl{{font-family:Noto;font-weight:900;font-size:86px;color:#fff;line-height:1.18;letter-spacing:-.03em;white-space:nowrap}}
.bl+.bl{{margin-left:110px}}
.zabwrap{{position:absolute;left:70px;top:790px;z-index:7;transform:rotate(-7deg)}}
.zab{{background:{RED};padding:6px 30px 16px;border:8px solid {INK};box-shadow:10px 10px 0 {INK}}}
.zab .w{{font-family:Noto;font-weight:900;letter-spacing:-.02em}}
.keywrap{{position:absolute;left:60px;top:880px;z-index:6;transform:rotate(-7deg)}}
.key .w{{font-family:Dela;letter-spacing:-.05em}}
.key .w.kk{{letter-spacing:-.09em;margin-right:.03em}}
.key .w.n{{vertical-align:baseline}}
.bub{{position:absolute;left:40px;top:1360px;z-index:9;transform:rotate(-5deg)}}
.bub .t{{position:relative;display:inline-block;font-family:Noto;font-weight:900;font-size:68px;color:{INK};background:#fff;padding:6px 32px 14px;
 border:8px solid {INK};border-radius:22px;box-shadow:10px 10px 0 {INK};letter-spacing:-.02em}}
.bub .t .q{{color:{RED}}}
.bub .t::after{{content:"";position:absolute;right:80px;bottom:-56px;border:26px solid transparent;border-top:40px solid {INK};border-left-width:8px}}
.bang{{position:absolute;left:820px;top:1200px;font-family:Dela;font-size:150px;color:{RED};-webkit-text-stroke:.16em #fff;paint-order:stroke fill;
 filter:drop-shadow(0 8px 0 {INK});transform:rotate(12deg);z-index:9}}
"""
    body = f"""<div class="pre">{html.escape(c['pre'])}</div>
<div class="band">{subs}</div>
<div class="zabwrap">{first}</div>
<div class="keywrap">{key}</div>
<div class="bub"><div class="t">{html.escape(b)}<span class="q">{html.escape(bang)}</span></div></div>
<div class="bang">!!</div>"""
    return page("案B 速報帯", css, body, c)


# ---------------------------------------------------------------- 案C：マンガの叫び（筆文字の主役が紺の爆発の上で暴れる）
# 書体：Potta One（筆っぽい）＋ Dela Gothic One（数字）／飾り：爆発の形・ギザギザ吹き出し・!?
def design_c(c):
    subs = "".join(line_html(segs_of(x), ["o2", "o1", "f"], 90, f"sub sub{i}") for i, x in enumerate(c["sub"].split("/")))
    m = mains(c)
    keys = "".join(line_html(s, ["o3", "o2", "o1", "f"], 215, f"key key{i}", jit=1.5, kk_scale=1.55, start=i * 3 + 1) for i, s in enumerate(m))
    css = f"""
.pre{{position:absolute;left:66px;top:398px;z-index:8;font-family:Potta;font-size:64px;transform:rotate(-5deg)}}
.pre .c{{color:#fff;-webkit-text-stroke:.24em {RED};paint-order:stroke fill}}
.pre{{filter:drop-shadow(0 6px 0 {INK})}}
.subs{{position:absolute;left:56px;top:480px;display:flex;flex-direction:column;gap:4px;transform:rotate(-3deg);z-index:5}}
.sub .w{{font-family:Potta;letter-spacing:.02em}}
.sub .o1 .c{{color:#fff;-webkit-text-stroke:.10em #fff}}
.sub .f .c{{color:{INK}}}
.sub1{{margin-left:90px}}
.boom{{position:absolute;left:-90px;top:740px;width:1160px;height:560px;z-index:3;transform:rotate(-8deg)}}
.boom div{{position:absolute;clip-path:polygon({jag(20, .76, 1)})}}
.boom .b1{{inset:0;background:{RED}}}
.boom .b2{{inset:22px 30px;background:{INK}}}
.keys{{position:absolute;left:0;top:770px;width:1080px;z-index:6}}
.key .w{{font-family:Dela;letter-spacing:.02em}}
.key .w.kk{{letter-spacing:-.06em;margin-right:.06em}}
.key0{{margin-left:120px;transform:rotate(-9deg)}}
.key1{{margin-left:140px;margin-top:-10px;transform:rotate(-4deg)}}
.bub{{position:absolute;left:20px;top:1310px;width:600px;height:280px;transform:rotate(6deg);z-index:9}}
.bub div{{position:absolute;clip-path:polygon({jag(17, .84, 2)})}}
.bub .b1{{inset:0;background:{INK}}}
.bub .b2{{inset:11px 15px;background:#fff}}
.bub .t{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Potta;font-size:66px;color:{INK};clip-path:none}}
.bub .t .q{{color:{RED}}}
.bang{{position:absolute;left:820px;top:1200px;font-family:Dela;font-size:150px;color:var(--acc);-webkit-text-stroke:.16em {INK};paint-order:stroke fill;
 transform:rotate(16deg);z-index:9}}
"""
    b, bang = split_bang(c["bubble"])
    body = f"""<div class="pre">{chars(c['pre'], 0.6, 2)}</div>
<div class="subs">{subs}</div>
<div class="boom"><div class="b1"></div><div class="b2"></div></div>
<div class="keys">{keys}</div>
<div class="bub"><div class="b1"></div><div class="b2"></div><span class="t" style="display:flex">{html.escape(b)}<span class="q">{html.escape(bang)}</span></span></div>
<div class="bang">!?</div>"""
    return page("案C マンガ", css, body, c)


if __name__ == "__main__":
    for name, fn in (("案A", design_a), ("案B", design_b), ("案C", design_c)):
        open(os.path.join(HERE, f"{name}.html"), "w").write(fn(CONTENT))
    print("ok")
