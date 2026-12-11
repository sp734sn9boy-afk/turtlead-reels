# 外囿木工 マイタウンガイド2026 広告（仕上がり180x56mm／塗り足し3mm）を作る
# 使い方: python3 build_ad.py  → OUT に vis_A.html / vis_B.html / ad_A.html / ad_B.html / fonts/*.woff2
import os, re, subprocess, qrcode, qrcode.constants, sys
sys.path.insert(0, '/tmp/claude-0/s/179607190409/scratchpad/hokamoku/build')
from kumiko import asanoha

OUT = '/home/user/turtlead-reels/hokamoku_ad2026'
FSRC = '/tmp/claude-0/s/179607190409/scratchpad/ad26/fonts'
B = 3  # 塗り足し mm
PAD = 1  # PDFの端のずれ対策：版の外にさらに1mm描いて、あとでMediaBoxで切る
O = 1.5  # 絵の画像を外側へはみ出させる量

# ---------- 部品 ----------
def crest(size):
    return ('<svg class="mon" style="width:%smm;height:%smm" viewBox="0 0 48 48"><polygon points="24,3 42.2,13.5 42.2,34.5 24,45 5.8,34.5 5.8,13.5" fill="#8b3a28"/>'
            '<g fill="none" stroke="#f5f4f0" stroke-width="1.5" stroke-linecap="round" transform="translate(24 24) scale(.8) translate(-24 -24)"><polygon points="24,3 42.2,13.5 42.2,34.5 24,45 5.8,34.5 5.8,13.5" stroke-width="1.2"/>'
            '<path d="M24 24L24 3M30.1 13.5L24 24M30.1 13.5L24 3M30.1 13.5L42.2 13.5M24 24L42.2 13.5M36.1 24L24 24M36.1 24L42.2 13.5M36.1 24L42.2 34.5M24 24L42.2 34.5M30.1 34.5L24 24M30.1 34.5L42.2 34.5M30.1 34.5L24 45M24 24L24 45M17.9 34.5L24 24M17.9 34.5L24 45M17.9 34.5L5.8 34.5M24 24L5.8 34.5M11.9 24L24 24M11.9 24L5.8 34.5M11.9 24L5.8 13.5M24 24L5.8 13.5M17.9 13.5L24 24M17.9 13.5L5.8 13.5M17.9 13.5L24 3"/></g></svg>') % (size, size)

def qr_svg(size_mm):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data('https://x.gd/yBa3I'); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    d = ''.join('M%d %dh1v1h-1z' % (x, y) for y in range(n) for x in range(n) if m[y][x])
    return '<svg class="qr" style="width:%smm;height:%smm" viewBox="0 0 %d %d" shape-rendering="crispEdges"><rect width="%d" height="%d" fill="#fff"/><path d="%s" fill="#000"/></svg>' % (size_mm, size_mm, n, n, n, n, d)

def koshi_svg(w, h):  # 障子の腰：麻の葉
    s = 4.2
    segs = asanoha(w, h, s)
    d = ' '.join('M%.2f %.2fL%.2f %.2f' % a for a in segs)
    return '<svg class="koshi" viewBox="0 0 %s %s" preserveAspectRatio="xMidYMid slice"><path d="%s"/></svg>' % (w, h, d)

def shoji(x, y, w, h, side, cols=3, rowh=6.2, koshi=7.0):
    """障子1枚（mm, 絵の箱の座標）。side=l/r で影と引手の向き"""
    return ('<div class="shoji shoji--%s" style="left:%smm;top:%smm;width:%smm;height:%smm;--cols:%d;--rowh:%smm;--koshi:%smm">'
            '<div class="shoji__kami"></div><div class="shoji__koshi">%s</div><i class="shoji__hikite"></i></div>') % (
        side, x, y, w, h, cols, rowh, koshi, koshi_svg(w, koshi))

VIS_CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff}
.vis{position:relative;overflow:hidden;background:#2b221b}
.ph{position:absolute;display:block;object-fit:cover}
.waku{position:absolute;background:#3d3026;background-image:linear-gradient(180deg,#4a3a2c,#30261e)}
.shoji{position:absolute;border:1.3mm solid #3d3026;background:#f6f3ec;box-shadow:inset 0 0 0 .35mm #6b5644}
.shoji--l{box-shadow:inset 0 0 0 .35mm #6b5644,2.2mm 0 3.2mm rgba(0,0,0,.55),.6mm 0 .8mm rgba(0,0,0,.45)}
.shoji--r{box-shadow:inset 0 0 0 .35mm #6b5644,-2.2mm 0 3.2mm rgba(0,0,0,.55),-.6mm 0 .8mm rgba(0,0,0,.45)}
.shoji__kami{position:absolute;left:0;right:0;top:0;bottom:var(--koshi);
 background-image:linear-gradient(90deg,transparent calc(100% - .32mm),#cdb68c 0),linear-gradient(0deg,transparent calc(100% - .32mm),#cdb68c 0);
 background-size:calc(100% / var(--cols)) 100%,100% var(--rowh);background-position:0 0,0 0}
.shoji__koshi{position:absolute;left:0;right:0;bottom:0;height:var(--koshi);background:#ebe4d4;border-top:.9mm solid #6b5644;overflow:hidden}
.koshi{position:absolute;inset:0;width:100%;height:100%}
.koshi path{stroke:#8f7556;stroke-width:.28;fill:none}
.shoji__hikite{position:absolute;top:46%;width:1.6mm;height:5mm;border-radius:.8mm;border:.35mm solid #6b5644;background:#efe9dc}
.shoji--l .shoji__hikite{right:1.1mm}.shoji--r .shoji__hikite{left:1.1mm}
.kage{position:absolute;box-shadow:0 .5mm 1.6mm rgba(0,0,0,.55)}
'''

def vis_html(name, w, body):
    return '''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>%s</title><style>%s
.vis{width:%smm;height:65mm}.in{position:absolute;left:1.5mm;top:1.5mm;width:%smm;height:62mm}</style></head><body><div class="vis" id="vis"><div class="in">%s</div></div></body></html>''' % (name, VIS_CSS, w + 3, w, body)

# ---------- 絵 A：左に絵（幅86mm＝塗り足し3+83） ----------
# 絵の箱の座標 = 仕上がり座標 + 3（左の塗り足し分）
VA_W = 86
vis_a = vis_html('外囿木工 広告A 絵', VA_W, '''
<img class="ph" src="img/after_hikido.jpg" style="left:2.5mm;top:4.6mm;width:92mm;height:51.75mm">
<div class="waku" style="left:0;top:0;width:%(w)smm;height:6mm"></div>
<div class="waku" style="left:0;top:55mm;width:%(w)smm;height:7mm"></div>
%(l)s%(r)s
''' % {'w': VA_W, 'l': shoji(-2, 6, 26, 49, 'l', cols=3, rowh=6.4, koshi=7.2), 'r': shoji(62, 6, 26, 49, 'r', cols=3, rowh=6.4, koshi=0.01)})

# ---------- 絵 B：右に絵（仕上がり x95〜180 ＋右塗り足し3 → 幅88mm） ----------
VB_W = 88
vis_b = vis_html('外囿木工 広告B 絵', VB_W, '''
<img class="ph" src="img/after_hikido.jpg" style="left:2.5mm;top:4.5mm;width:92mm;height:51.75mm">
<div class="waku" style="left:0;top:0;width:%(w)smm;height:5.5mm"></div>
<div class="waku" style="left:0;top:46mm;width:%(w)smm;height:16mm"></div>
%(l)s%(r)s
<img class="ph kage" src="img/before_shoji.jpg" style="left:21.5mm;top:9mm;width:21mm;height:12.8mm;border:.7mm solid #f6f3ec">
''' % {'w': VB_W, 'l': shoji(-2, 5.5, 18, 40.5, 'l', cols=2, rowh=6.0, koshi=6.0), 'r': shoji(69, 5.5, 21, 40.5, 'r', cols=2, rowh=6.0, koshi=6.0)})

# ---------- 広告ページ共通 ----------
AD_CSS = '''
@font-face{font-family:"ZOM";src:url(fonts/zom-black.woff2) format("woff2");font-weight:900}
@font-face{font-family:"ZOM";src:url(fonts/zom-bold.woff2) format("woff2");font-weight:700}
@font-face{font-family:"BUD";src:url(fonts/bizud-bold.woff2) format("woff2");font-weight:700}
@font-face{font-family:"BUDP";src:url(fonts/bizudp-bold.woff2) format("woff2");font-weight:700}
@page{size:188mm 64mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:188mm;height:64mm;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{position:relative;width:188mm;height:64mm;overflow:hidden;background:#f5f4f0;color:#211e1c;font-family:"BUDP";font-weight:700}
.a{position:absolute;white-space:nowrap}
.vimg{position:absolute}
.hashira{position:absolute;top:0;height:64mm;background:#3d3026}
.min{font-family:"ZOM"}
.tate{writing-mode:vertical-rl;text-orientation:upright}
.mon{display:block}
.kana{font-size:6.6pt;letter-spacing:.92em;color:#8b3a28;line-height:1}
.na{font-family:"ZOM";font-weight:900;line-height:1;letter-spacing:.06em}
.sub{font-size:7pt;line-height:1.35;color:#8b3a28}
.adr{font-size:8.4pt;line-height:1.2}
.lbl{display:flex;flex-direction:column;justify-content:center;align-items:center;background:#8b3a28;color:#fff;font-family:"BUD";line-height:1.05;letter-spacing:.02em}
.num{font-family:"BUD";font-weight:700;line-height:1;letter-spacing:-.01em}
.kei{display:flex;align-items:center;justify-content:center;border:.3mm solid #8b3a28;color:#8b3a28;font-size:7.4pt;line-height:1}
.ken{display:flex;height:6mm;border:.35mm solid #211e1c;background:#fff}
.ken span{flex:1;display:flex;align-items:center;padding-left:2mm;font-family:"BUDP";font-size:8.4pt;letter-spacing:.05em}
.ken b{display:flex;align-items:center;justify-content:center;width:10mm;background:#211e1c;color:#fff;font-size:8pt;letter-spacing:.1em}
.mail{font-family:"BUDP";font-size:7.4pt;line-height:1}
.tag{background:#8b3a28;color:#fff;font-size:6.6pt;line-height:1;padding:.7mm 1.4mm .8mm}
.tag--w{background:#f6f3ec;color:#211e1c}
.tan{display:flex;justify-content:center;align-items:center;background:#8b3a28;color:#fff;font-family:"BUD";font-weight:700;font-size:8.3pt;line-height:1.0;letter-spacing:0;padding:1mm 0}
.kyatchi{color:#211e1c;line-height:1.12;letter-spacing:.04em}
'''

def page(title, body):
    return '''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>%s</title>
<!-- 仕上がり 180x56mm ＋ 塗り足し上下左右3mm = 186x62mm。端のずれ対策で188x64mmに描き、PDFでは外側1mmを切る（座標は仕上がり＋4mm） -->
<style>%s</style></head><body><div class="pg">%s</div></body></html>''' % (title, AD_CSS, body)

def T(x):  # 仕上がり座標→版の座標
    return round(x + B + PAD, 2)

def name_block(x, y, name_mm=10.5):
    # ふりがな＋店名
    # 「ほか」は「外」の真上、「ぞの」は「囿」の真上（1字の送り＝name_mm×1.06、字の中心＝送りの左から name_mm/2）
    adv = name_mm * 1.06
    kana = ''.join('<div class="a kana" style="left:%smm;top:%smm;width:%smm;text-align:center;letter-spacing:.35em;padding-left:.35em">%s</div>'
                   % (round(T(x) + i * adv + name_mm / 2 - 6, 2), T(y), 12, t) for i, t in enumerate(['ほか', 'ぞの']))
    return kana + '<div class="a na" style="left:%smm;top:%smm;font-size:%smm">外囿木工</div>' % (T(x), T(y + 3.2), name_mm)

QR = qr_svg(15)

# ---------- A案 ----------
A = []
A.append('<img class="vimg" src="img/vis_A.png" style="left:%smm;top:%smm;height:65mm;width:%smm" alt="">' % (PAD - O, PAD - O, VA_W + 2 * O))
A.append('<div class="hashira" style="left:%smm;width:3.6mm"></div>' % (T(83) - .3))
# 左の障子に縦書きキャッチ
A.append('<div class="a min tate kyatchi" style="left:%smm;top:%smm;font-weight:900;font-size:6.0mm;line-height:1.08;height:40mm">ふすまを、<br><span style="padding-top:6.5mm;display:inline-block">木の扉に。</span></div>' % (T(3.6), T(5.6)))
# 右の障子に仕事の短冊
tans = ['ふすま・障子・網戸の新調・貼替', 'オーダー家具・建具制作', '屋内外の手すり設置']
for i, t in enumerate(tans):
    A.append('<div class="a tate tan" style="left:%smm;top:%smm;width:4.7mm;height:45mm">%s</div>' % (T(64.4 + i * 5.5), T(4.7), t))
A.append('<div class="a tag" style="left:%smm;top:%smm">施工例：木の引き戸</div>' % (T(23.6), T(46.2)))
# 情報
A.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(86.6), T(5.0), crest(10.5)))
A.append(name_block(98.6, 2.9, 10.6))
A.append('<div class="a sub" style="left:%smm;top:%smm">伊佐の建具職人<br>昭和42年創業</div>' % (T(146.5), T(3.6)))
A.append('<div class="a adr" style="left:%smm;top:%smm">伊佐市大口里675</div>' % (T(146.5), T(11.3)))
A.append('<div class="a lbl" style="left:%smm;top:%smm;width:10.4mm;height:9.6mm;font-size:7.6pt">TEL<br>&amp;FAX</div>' % (T(86.6), T(19.4)))
A.append('<div class="a num" style="left:%smm;top:%smm;font-size:11.9mm">0995-22-7115</div>' % (T(98.6), T(18.0)))
A.append('<div class="a kei" style="left:%smm;top:%smm;width:10.4mm;height:6mm">携帯</div>' % (T(86.6), T(31.4)))
A.append('<div class="a num" style="left:%smm;top:%smm;font-size:6.8mm">090-2586-2619</div>' % (T(98.6), T(30.8)))
A.append('<div class="a ken" style="left:%smm;top:%smm;width:60mm"><span>伊佐市　外囿木工</span><b>検索</b></div>' % (T(86.6), T(40.2)))
A.append('<div class="a mail" style="left:%smm;top:%smm">E-mail　hokamoku7115@yahoo.co.jp</div>' % (T(86.6), T(49.2)))
A.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(162.0), T(38.0), QR))
ad_a = page('外囿木工 マイタウンガイド2026 広告 A案', '\n'.join(A))

# ---------- B案 ----------
Bb = []
Bb.append('<img class="vimg" src="img/vis_B.png" style="left:%smm;top:%smm;height:65mm;width:%smm" alt="">' % (T(95) - O, PAD - O, VB_W + 2 * O))
Bb.append('<div class="hashira" style="left:%smm;width:3.6mm"></div>' % (T(92) - .3))
Bb.append('<div class="a tag" style="left:%smm;top:%smm">before</div>' % (T(116.5), T(4.4)))
Bb.append('<div class="a tag tag--w" style="left:%smm;top:%smm">after：木の引き戸</div>' % (T(137.5), T(36.8)))
# 敷居の帯に仕事
Bb.append('<div class="a" style="left:%smm;top:%smm;width:82mm;text-align:center;color:#fff;font-size:8.3pt;line-height:1.42;letter-spacing:.03em">ふすま・障子・網戸の新調・貼替<br>オーダー家具・建具制作　／　屋内外の手すり設置</div>' % (T(96.5), T(43.9)))
# 情報（左）
Bb.append('<div class="a min" style="left:%smm;top:%smm;font-weight:700;font-size:3.62mm;line-height:1;letter-spacing:0">木になる？ 木工屋職人の<span style="color:#8b3a28;font-weight:900">「木が効く」</span>リフォーム</div>' % (T(3), T(3.0)))
Bb.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(3), T(11.2), crest(10.0)))
Bb.append(name_block(14.6, 8.4, 10.2))
Bb.append('<div class="a sub" style="left:%smm;top:%smm">伊佐の建具職人<br>昭和42年創業</div>' % (T(61.8), T(9.9)))
Bb.append('<div class="a adr" style="left:%smm;top:%smm">伊佐市大口里675</div>' % (T(61.8), T(17.4)))
Bb.append('<div class="a lbl" style="left:%smm;top:%smm;width:10.4mm;height:9.6mm;font-size:7.6pt">TEL<br>&amp;FAX</div>' % (T(3), T(24.8)))
Bb.append('<div class="a num" style="left:%smm;top:%smm;font-size:11.6mm">0995-22-7115</div>' % (T(15), T(23.5)))
Bb.append('<div class="a kei" style="left:%smm;top:%smm;width:10.4mm;height:5.6mm">携帯</div>' % (T(3), T(36.4)))
Bb.append('<div class="a num" style="left:%smm;top:%smm;font-size:6.4mm">090-2586-2619</div>' % (T(15), T(35.9)))
Bb.append('<div class="a ken" style="left:%smm;top:%smm;width:56mm;height:5.6mm"><span>伊佐市　外囿木工</span><b>検索</b></div>' % (T(3), T(42.6)))
Bb.append('<div class="a mail" style="left:%smm;top:%smm">E-mail　hokamoku7115@yahoo.co.jp</div>' % (T(3), T(49.9)))
Bb.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(73.5), T(37.4), QR))
ad_b = page('外囿木工 マイタウンガイド2026 広告 B案', '\n'.join(Bb))

for fn, s in [('vis_A.html', vis_a), ('vis_B.html', vis_b), ('ad_A.html', ad_a), ('ad_B.html', ad_b)]:
    open(os.path.join(OUT, fn), 'w').write(s)

# ---------- 使う文字だけのフォント ----------
txt = re.sub(r'<[^>]+>', '', ad_a + ad_b) + 'ほかぞの外囿木工0123456789-&'
open('/tmp/claude-0/s/179607190409/scratchpad/ad26/chars.txt', 'w').write(txt)
for src, dst in [('ZenOldMincho-Black.ttf', 'zom-black'), ('ZenOldMincho-Bold.ttf', 'zom-bold'), ('BIZUDGothic-Bold.ttf', 'bizud-bold'), ('BIZUDPGothic-Bold.ttf', 'bizudp-bold')]:
    subprocess.run(['pyftsubset', os.path.join(FSRC, src), '--text-file=/tmp/claude-0/s/179607190409/scratchpad/ad26/chars.txt',
                    '--layout-features=*', '--flavor=woff2', '--output-file=' + os.path.join(OUT, 'fonts', dst + '.woff2')], check=True)
print('ok')
