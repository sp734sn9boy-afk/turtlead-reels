# 外囿木工 マイタウンガイド2026 広告 D案（扉が開く）
# 仕上がり180x56mm／塗り足し3mm。版は端のずれ対策で188x64mmに描く（座標＝仕上がり＋4mm）
# 使い方: python3 build_D.py → vis_D.html / ad_D.html / fonts/d-*.woff2 / img/d_*.jpg
import os, re, subprocess, qrcode, qrcode.constants
from PIL import Image, ImageEnhance

OUT = '/home/user/turtlead-reels/hokamoku_ad2026'
FSRC = '/tmp/claude-0/s/179607190409/scratchpad/ad26/fonts'
SHIRYO = '/home/user/turtlead-reels/hokamoku_shiryo'
WORK = '/tmp/claude-0/s/179607190409/scratchpad/adD'
os.makedirs(WORK, exist_ok=True)

def T(x):  # 仕上がり座標 → 版の座標
    return round(x + 4, 2)

# ---------- 写真の下ごしらえ ----------
src = Image.open(SHIRYO + '/mtg2025/230809201519u94t_l.jpg').convert('RGB')
src.crop((330, 0, 1600, 1350)).save(OUT + '/img/d_after.jpg', quality=95)           # すき間に見える完成した木の引き戸
ImageEnhance.Color(ImageEnhance.Brightness(src.crop((1080, 160, 1500, 640))).enhance(.5)).enhance(1.6).save(OUT + '/img/d_mokume.jpg', quality=95)  # 腰板の木目（同じ写真の板）

# ---------- 寸法（仕上がり座標 mm） ----------
KAMOI = 3.4      # 鴨居の下端
SHIKI = 52.6     # 敷居の上端
LS_R = 58.0      # 左の障子の右端
RS_L = 95.0      # 右の障子の左端
HASHIRA = (104.0, 107.4)
INFO_L = 110.0
KOSHI = 38.6     # 左の障子の腰板の上端

SUMI, BENGARA, KIN, KAMI = '#1b1714', '#9a3324', '#e2ad45', '#f8f4ea'

def kumiko(x0, x1, y0, y1, cols, rows):
    """障子の組子（紙の部分）。荒組で文字が読めるように細く淡く"""
    w, h = x1 - x0, y1 - y0
    lines = []
    for i in range(1, cols):
        x = x0 + w * i / cols
        lines.append('<i class="ko" style="left:%smm;top:%smm;width:.45mm;height:%smm"></i>' % (T(x) - .22, T(y0), h))
    for j in range(1, rows):
        y = y0 + h * j / rows
        lines.append('<i class="ko" style="left:%smm;top:%smm;width:%smm;height:.45mm"></i>' % (T(x0), T(y) - .22, w))
    return ''.join(lines)

VIS = '''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>外囿木工 D案 絵</title><style>
*{box-sizing:border-box;margin:0;padding:0}
#vis{position:relative;width:188mm;height:64mm;overflow:hidden;background:%(SUMI)s}
#vis>*{position:absolute}
.ph{object-fit:cover}
.wood{background:linear-gradient(180deg,#4b3626,#2c2017 70%%,#231a13)}
.ko{position:absolute;background:#d7c39c}
.waku{border:1.5mm solid #3b2a1d;box-shadow:inset 0 0 0 .3mm #6e553e}
</style></head><body><div id="vis">
<!-- すき間の向こう：完成した木の引き戸＋光 -->
<img class="ph" src="img/d_after.jpg" style="left:%(gapL)smm;top:%(ky)smm;width:%(gapW)smm;height:%(gh)smm;object-position:38%% 50%%;filter:brightness(1.05) contrast(1.18) saturate(1.25) sepia(.12)">
<div style="left:%(gapL)smm;top:%(ky)smm;width:%(gapW)smm;height:%(gh)smm;mix-blend-mode:screen;
 background:radial-gradient(ellipse 62%% 58%% at 50%% 46%%,rgba(255,240,190,.95),rgba(255,200,100,.45) 30%%,rgba(255,170,60,0) 68%%)"></div>
<div style="left:%(gapL)smm;top:%(ky)smm;width:%(gapW)smm;height:%(gh)smm;mix-blend-mode:screen;opacity:.5;
 background:repeating-conic-gradient(from 0deg at 50%% 46%%,rgba(255,236,180,.0) 0deg 7deg,rgba(255,236,180,.75) 9deg 11deg,rgba(255,236,180,0) 13deg 20deg);
 -webkit-mask:radial-gradient(ellipse 80%% 75%% at 50%% 46%%,#000 20%%,transparent 85%%)"></div>
%(speed)s
<!-- 鴨居・敷居（光が床に落ちる） -->
<div class="wood" style="left:0;top:0;width:188mm;height:%(kamoi)smm;border-bottom:.6mm solid #120e0b"></div>
<div class="wood" style="left:0;top:%(shiki)smm;width:188mm;height:12mm;border-top:.6mm solid #6e553e"></div>
<div style="left:%(lgL)smm;top:%(shiki)smm;width:%(lgW)smm;height:6mm;mix-blend-mode:screen;background:radial-gradient(ellipse 50%% 70%% at 50%% 0,rgba(255,200,110,.75),transparent 80%%)"></div>
<!-- 左の障子（左へ開いていく）：影→本体 -->
<div style="left:%(lsShL)smm;top:%(ky)smm;width:6mm;height:%(gh)smm;background:linear-gradient(90deg,rgba(0,0,0,.6),rgba(0,0,0,0))"></div>
<div class="waku" style="left:0;top:%(ky)smm;width:%(lsW)smm;height:%(gh)smm;background:%(KAMI)s"></div>
%(kumiL)s
<img class="ph" src="img/d_mokume.jpg" style="left:%(lkx)smm;top:%(koshi)smm;width:%(lkw)smm;height:%(koshiH)smm">
<div style="left:%(lkx)smm;top:%(koshi)smm;width:%(lkw)smm;height:.9mm;background:#3b2a1d"></div>
<!-- 光が紙を照らす（すき間に近いほど暖かい） -->
<div style="left:%(warmL)smm;top:%(ky)smm;width:24mm;height:%(kpH)smm;mix-blend-mode:multiply;background:linear-gradient(90deg,rgba(255,214,150,0),rgba(255,206,140,.55))"></div>
<i style="left:%(hikL)smm;top:%(hikT)smm;width:1.8mm;height:6mm;border-radius:.9mm;border:.4mm solid #5a4330;background:#efe7d6"></i>
<!-- 右の障子（右へ開いて柱の裏へ） -->
<div style="left:%(rsShL)smm;top:%(ky)smm;width:5mm;height:%(gh)smm;background:linear-gradient(270deg,rgba(0,0,0,.6),rgba(0,0,0,0))"></div>
<div class="waku" style="left:%(rsL)smm;top:%(ky)smm;width:14mm;height:%(gh)smm;background:%(KAMI)s"></div>
%(kumiR)s
<img class="ph" src="img/d_mokume.jpg" style="left:%(rkx)smm;top:%(koshi)smm;width:12mm;height:%(koshiH)smm">
<div style="left:%(rkx)smm;top:%(koshi)smm;width:12mm;height:.9mm;background:#3b2a1d"></div>
<div style="left:%(rsL)smm;top:%(ky)smm;width:10mm;height:%(kpH)smm;mix-blend-mode:multiply;background:linear-gradient(270deg,rgba(255,214,150,0),rgba(255,206,140,.55))"></div>
<i style="left:%(rhikL)smm;top:%(hikT)smm;width:1.8mm;height:6mm;border-radius:.9mm;border:.4mm solid #5a4330;background:#efe7d6"></i>
<!-- 柱と情報の面 -->
<div style="left:%(hsL)smm;top:0;width:%(hsW)smm;height:64mm;background:linear-gradient(90deg,#2a1f16,#4b3626 45%%,#2a1f16);box-shadow:-1.2mm 0 2mm rgba(0,0,0,.55)"></div>
<div style="left:%(infoL)smm;top:0;width:%(infoW)smm;height:64mm;background:%(SUMI)s"></div>
<div style="left:%(infoL)smm;top:0;width:%(infoW)smm;height:.9mm;background:%(KIN)s;top:%(kinT)smm"></div>
</div></body></html>'''

gh = SHIKI - KAMOI
speed = []
speed.append('<div style="left:%smm;top:%smm;width:%smm;height:%smm;box-shadow:inset 0 0 5mm 1.5mm rgba(20,10,0,.6)"></div>' % (T(LS_R - 2), T(KAMOI), RS_L - LS_R + 4, SHIKI - KAMOI))
for (dx, op) in [(2.6, .5), (5.6, .3), (9.0, .15)]:  # 動いた跡（残像）
    speed.append('<i style="left:%smm;top:%smm;width:2.4mm;height:%smm;background:rgba(248,244,234,%s);border-left:.5mm solid rgba(80,55,35,.5);filter:blur(.3mm)"></i>' % (T(LS_R + dx - 1.6), T(KAMOI), SHIKI - KAMOI, op))
    speed.append('<i style="left:%smm;top:%smm;width:2.4mm;height:%smm;background:rgba(248,244,234,%s);border-left:.5mm solid rgba(80,55,35,.5);filter:blur(.3mm)"></i>' % (T(RS_L - dx - .6), T(KAMOI), SHIKI - KAMOI, op * .8))

vis = VIS % dict(SUMI=SUMI, KAMI=KAMI, KIN=KIN,
    gapL=T(LS_R - 2), gapW=RS_L - LS_R + 4, ky=T(KAMOI), gh=gh, kamoi=T(KAMOI), shiki=T(SHIKI),
    lgL=T(LS_R - 4), lgW=RS_L - LS_R + 8,
    lsShL=T(LS_R - 1), lsW=T(LS_R), kumiL=kumiko(-4, LS_R - 1.5, KAMOI + 1.5, KOSHI, 4, 4),
    lkx=T(-4), lkw=T(LS_R) - 1.5, koshi=T(KOSHI), koshiH=SHIKI - 1.5 - KOSHI,
    warmL=T(LS_R - 25.5), kpH=KOSHI - KAMOI,
    hikL=T(LS_R - 4.2), hikT=T(19.0),
    rsShL=T(RS_L - 4), rsL=T(RS_L), kumiR=kumiko(RS_L + 1.5, RS_L + 12.5, KAMOI + 1.5, KOSHI, 1, 4), rkx=T(RS_L + 1.5),
    rhikL=T(RS_L + 2.2),
    speed=''.join(speed),
    hsL=T(HASHIRA[0]), hsW=HASHIRA[1] - HASHIRA[0], infoL=T(HASHIRA[1]), infoW=188 - T(HASHIRA[1]), kinT=T(KAMOI) - .9)

# ---------- 部品 ----------
def crest(size):
    return ('<svg style="display:block;width:%smm;height:%smm" viewBox="0 0 48 48"><polygon points="24,3 42.2,13.5 42.2,34.5 24,45 5.8,34.5 5.8,13.5" fill="%s"/>'
            '<g fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" transform="translate(24 24) scale(.8) translate(-24 -24)"><polygon points="24,3 42.2,13.5 42.2,34.5 24,45 5.8,34.5 5.8,13.5" stroke-width="1.3"/>'
            '<path d="M24 24L24 3M30.1 13.5L24 24M30.1 13.5L24 3M30.1 13.5L42.2 13.5M24 24L42.2 13.5M36.1 24L24 24M36.1 24L42.2 13.5M36.1 24L42.2 34.5M24 24L42.2 34.5M30.1 34.5L24 24M30.1 34.5L42.2 34.5M30.1 34.5L24 45M24 24L24 45M17.9 34.5L24 24M17.9 34.5L24 45M17.9 34.5L5.8 34.5M24 24L5.8 34.5M11.9 24L24 24M11.9 24L5.8 34.5M11.9 24L5.8 13.5M24 24L5.8 13.5M17.9 13.5L24 24M17.9 13.5L5.8 13.5M17.9 13.5L24 3"/></g></svg>') % (size, size, BENGARA)

def qr_svg(size_mm):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data('https://x.gd/yBa3I'); q.make(fit=True)
    m = q.get_matrix(); n = len(m); b = 2  # 白フチ2セル
    d = ''.join('M%d %dh1v1h-1z' % (x + b, y + b) for y in range(n) for x in range(n) if m[y][x])
    return '<svg style="display:block;width:%smm;height:%smm" viewBox="0 0 %d %d" shape-rendering="crispEdges"><rect width="%d" height="%d" fill="#fff"/><path d="%s" fill="#000"/></svg>' % (size_mm, size_mm, n + 2 * b, n + 2 * b, n + 2 * b, n + 2 * b, d)

CSS = '''
@font-face{font-family:"DELA";src:url(fonts/d-dela.woff2) format("woff2")}
@font-face{font-family:"MP";src:url(fonts/d-mplus.woff2) format("woff2");font-weight:100 900}
@font-face{font-family:"SYU";src:url(fonts/d-syuku.woff2) format("woff2")}
@page{size:188mm 64mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:188mm;height:64mm;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{position:relative;width:188mm;height:64mm;overflow:hidden;color:#fff;font-family:"MP";font-weight:900}
.a{position:absolute;white-space:nowrap;line-height:1}
.bg{position:absolute;left:0;top:0;width:188mm;height:64mm}
.sumi{color:#231815}.ben{color:%(B)s}.kin{color:%(K)s}
.halo{paint-order:stroke fill;-webkit-text-stroke:1.1mm %(P)s}
.tan{font-weight:800;color:#fff;letter-spacing:.02em}
.tan i{font-style:normal;color:%(K)s;margin-right:.6mm}
.kana{font-family:"MP";font-weight:800;color:%(K)s;font-size:2.35mm;text-align:center}
.na{font-family:"SYU";letter-spacing:.04em}
.lbl{display:flex;flex-direction:column;justify-content:center;align-items:center;background:%(B)s;color:#fff;font-weight:900;line-height:1.08}
.kei{display:flex;align-items:center;justify-content:center;border:.35mm solid %(K)s;color:%(K)s;font-weight:800}
.ken{display:flex;border:.35mm solid #fff;background:#fff}
.ken span{flex:1;display:flex;align-items:center;padding-left:2mm;color:#231815;font-weight:700;font-size:3.1mm;letter-spacing:.04em}
.ken b{display:flex;align-items:center;justify-content:center;width:11mm;background:%(B)s;color:#fff;font-weight:900;font-size:3.0mm;letter-spacing:.12em}
''' % dict(B=BENGARA, K=KIN, P=KAMI)

FIT = '''<script>
// data-w（mm）の幅にぴったり合わせて文字の大きさを決める
document.fonts.ready.then(()=>{const k=96/25.4;document.querySelectorAll('[data-w]').forEach(e=>{
 const want=parseFloat(e.dataset.w)*k;let fs=parseFloat(getComputedStyle(e).fontSize);
 for(let i=0;i<4;i++){fs=fs*want/e.getBoundingClientRect().width;e.style.fontSize=fs+'px';}
 e.dataset.fs=(fs/k).toFixed(2);});document.body.dataset.fit='1';});
</script>'''

A = []
A.append('<img class="bg" src="img/vis_D.png" alt="">')
# キャッチ（左の障子の紙に）
cx = 3.4
A.append('<div class="a sumi halo" data-w="50.5" style="left:%smm;top:%smm;font-size:4.3mm"><span class="ben">木</span>になる？木工屋職人の</div>' % (T(cx), T(6.2)))
A.append('<div class="a sumi halo" data-w="50.5" style="left:%smm;top:%smm;font-family:DELA;font-size:10mm;letter-spacing:-.02em"><span class="ben">木</span>が効く！</div>' % (T(cx), T(12.6)))
A.append('<div class="a" style="left:%smm;top:%smm;width:50.5mm;height:11mm;background:%s;display:flex;align-items:center;justify-content:center"><span data-w="42" style="font-family:DELA;font-size:8mm;letter-spacing:.06em;color:#fff">リフォーム</span></div>' % (T(cx), T(25.4), BENGARA))
# 仕事（腰板に）
for i, t in enumerate(['ふすま・障子・網戸の新調・貼替', 'オーダー家具・建具制作', '屋内外の手すり設置']):
    A.append('<div class="a tan" style="left:%smm;top:%smm;font-size:3.15mm"><i>■</i>%s</div>' % (T(cx), T(40.6 + i * 3.95), t))
# 施工例の札
A.append('<div class="a" style="left:%smm;top:%smm;background:rgba(27,23,20,.0);color:#fff;font-size:2.3mm;font-weight:800;background:%s;padding:.6mm 1.1mm">施工例：木の引き戸</div>' % (T(LS_R + 2.4), T(47.6), SUMI))
# 店名
A.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(INFO_L), T(5.6), crest(10.0)))
NX, NS = INFO_L + 12.2, 11.8
adv = NS * 1.04
for i, t in enumerate(['ほか', 'ぞの']):
    A.append('<div class="a kana" style="left:%smm;top:%smm;width:%smm;letter-spacing:.3em;padding-left:.3em">%s</div>' % (round(T(NX) + i * adv, 2), T(3.1), round(adv, 2), t))
A.append('<div class="a na" id="na" style="left:%smm;top:%smm;font-size:%smm">外囿木工</div>' % (T(NX), T(5.4), NS))
# 柱に縦書き（ロゴの「伊佐の建具職人 昭和四十二年創業」の並び）
A.append('<div class="a kin" style="left:%smm;top:%smm;writing-mode:vertical-rl;font-size:2.35mm;font-weight:800;letter-spacing:.06em;line-height:1">伊佐の建具職人　昭和<span style="text-combine-upright:all">42</span>年創業</div>' % (T(HASHIRA[0] + .52), T(9.0)))
A.append('<div class="a" style="left:%smm;top:%smm;font-size:3.0mm;font-weight:800;letter-spacing:.03em">伊佐市大口里675</div>' % (T(INFO_L), T(18.4)))
# 電話
A.append('<div class="a lbl" style="left:%smm;top:%smm;width:7.6mm;height:9.4mm;font-size:2.35mm">TEL<br>&amp;FAX</div>' % (T(INFO_L), T(22.4)))
A.append('<div class="a kin" data-w="58.2" style="left:%smm;top:%smm;font-size:11mm;letter-spacing:-.01em">0995-22-7115</div>' % (T(INFO_L + 8.8), T(21.6)))
A.append('<div class="a kei" style="left:%smm;top:%smm;width:7.6mm;height:5.4mm;font-size:2.45mm">携帯</div>' % (T(INFO_L), T(33.6)))
A.append('<div class="a" data-w="40" style="left:%smm;top:%smm;font-size:6mm">090-2586-2619</div>' % (T(INFO_L + 8.8), T(33.3)))
# 検索・メール・QR
A.append('<div class="a ken" style="left:%smm;top:%smm;width:50mm;height:6.2mm"><span>伊佐市　外囿木工</span><b>検索</b></div>' % (T(INFO_L), T(41.4)))
A.append('<div class="a" style="left:%smm;top:%smm;font-size:2.55mm;font-weight:700;letter-spacing:.01em">E-mail　hokamoku7115@yahoo.co.jp</div>' % (T(INFO_L), T(49.6)))
A.append('<div class="a" style="left:%smm;top:%smm">%s</div>' % (T(162.4), T(37.6), qr_svg(14.6)))
A.append('<div class="a kin" style="left:%smm;top:%smm;font-size:2.15mm;font-weight:800;width:14.6mm;text-align:center">QRコード</div>' % (T(162.4), T(34.5)))

ad = '''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>外囿木工 マイタウンガイド2026 広告 D案</title>
<!-- 仕上がり 180x56mm ＋ 塗り足し3mm = 186x62mm。端のずれ対策で188x64mmに描き、PDFでは外側1mmを切る（座標は仕上がり＋4mm） -->
<style>%s</style></head><body><div class="pg">%s</div>%s</body></html>''' % (CSS, '\n'.join(A), FIT)

open(OUT + '/vis_D.html', 'w').write(vis)
open(OUT + '/ad_D.html', 'w').write(ad)

# ---------- 使う文字だけのフォント ----------
txt = re.sub(r'<[^>]+>', '', ad) + 'ほかぞの外囿木工0123456789-&■'
open(WORK + '/chars.txt', 'w').write(txt)
for s, d in [('DelaGothicOne-Regular.ttf', 'd-dela'), ('MPLUS1[wght].ttf', 'd-mplus'), ('YujiSyuku-Regular.ttf', 'd-syuku')]:
    subprocess.run(['pyftsubset', os.path.join(FSRC, s), '--text-file=' + WORK + '/chars.txt', '--layout-features=*',
                    '--flavor=woff2', '--output-file=' + os.path.join(OUT, 'fonts', d + '.woff2')], check=True)
print('ok')
