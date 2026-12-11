# 外囿木工 マイタウンガイド2026 広告 C案（仕上がり180x56mm／塗り足し3mm）
# 全幅で「左の障子」と「右の黄土の戸」が左右に開き、真ん中に after（本物の木の引き戸）が見える構図
import os, re, subprocess, qrcode, qrcode.constants

OUT = '/home/user/turtlead-reels/hokamoku_ad2026'
FSRC = '/tmp/claude-0/s/179607190409/scratchpad/ad26/fonts'
B, PAD, O = 3, 1, 1.5   # 塗り足し／PDF端のずれ対策の余白／絵の画像のはみ出し
def T(x): return round(x + B + PAD, 2)      # 仕上がり座標 → 版(188x64)の座標
def V(x): return round(x + B, 2)            # 仕上がり座標 → 絵の箱(186x62)の座標

SUMI, BENI, KI = '#1f1a17', '#8b2f1f', '#d9a23a'   # 墨・弁柄・黄土

# ---------- 部品 ----------
def qr_svg(size_mm):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data('https://x.gd/yBa3I'); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    d = ''.join('M%d %dh1v1h-1z' % (x, y) for y in range(n) for x in range(n) if m[y][x])
    return '<svg style="display:block;width:%smm;height:%smm" viewBox="0 0 %d %d" shape-rendering="crispEdges"><path d="%s" fill="#000"/></svg>' % (size_mm, size_mm, n, n, d)

def rittai(cls, x, y, text, size, fill, line='#fff', lw=.9, depth=.8, dcol=BENI, extra=''):
    """立体文字：奥（弁柄の厚み）→ 白の縁 → 本体。すべてベクター"""
    base = 'left:%smm;top:%smm;font-size:%smm;%s' % (x, y, size, extra)
    layers = []
    steps = max(1, int(depth / .15))
    for i in range(steps, 0, -1):
        o = depth * i / steps
        layers.append('<div class="a %s" style="%s;transform:translate(%smm,%smm);color:%s;-webkit-text-stroke:%smm %s">%s</div>' % (cls, base, round(o, 3), round(o, 3), dcol, lw * 2, dcol, text))
    layers.append('<div class="a %s" style="%s;color:%s;-webkit-text-stroke:%smm %s">%s</div>' % (cls, base, line, lw * 2, line, text))
    layers.append('<div class="a %s" style="%s;color:%s">%s</div>' % (cls, base, fill, text))
    return '\n'.join(layers)

def fuchi(cls, x, y, html, size, fill, line=SUMI, lw=.55, extra=''):
    """縁取り文字（縁→本体の2層）"""
    base = 'left:%smm;top:%smm;font-size:%smm;%s' % (x, y, size, extra)
    return ('<div class="a %s" style="%s;color:%s;-webkit-text-stroke:%smm %s">%s</div>' % (cls, base, line, lw * 2, line, re.sub(r'style="color:[^"]*"', '', html)) +
            '<div class="a %s" style="%s;color:%s">%s</div>' % (cls, base, fill, html))

# ---------- 背景の絵（写真・障子・黄土の戸・影を400dpiの画像に焼き込む） ----------
L_R, R_L = 50, 108   # 左の障子の右端・右の戸の左端（仕上がり座標）
kumiko = ('background-image:linear-gradient(90deg,transparent calc(100%% - .35mm),#c7ad7f 0),linear-gradient(0deg,transparent calc(100%% - .35mm),#c7ad7f 0);'
          'background-size:%smm 100%%,100%% 6.6mm;background-position:%smm 0,0 1.2mm') % (round((L_R + 3) / 6, 3), 0)
vis = '''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>外囿木工 広告C 絵</title><style>
*{box-sizing:border-box;margin:0;padding:0}
.vis{position:relative;width:189mm;height:65mm;overflow:hidden;background:#2a211b}
.in{position:absolute;left:1.5mm;top:1.5mm;width:186mm;height:62mm}
.ab{position:absolute;display:block}
.rail{background:linear-gradient(180deg,#3b2c22,#1f1712)}
.shoji{background:#f7f4ec;border-right:1.4mm solid #2b2018;%(k)s;box-shadow:inset 0 0 0 .4mm #6b5644,2.4mm 0 3.4mm rgba(0,0,0,.6),.6mm 0 .9mm rgba(0,0,0,.5)}
.to{background:%(ki)s;border-left:1.4mm solid #2b2018;box-shadow:inset .4mm 0 0 #f0c463,-2.4mm 0 3.4mm rgba(0,0,0,.6),-.6mm 0 .9mm rgba(0,0,0,.5);
 background-image:repeating-linear-gradient(90deg,rgba(255,255,255,.0) 0 7mm,rgba(120,70,10,.10) 7mm 7.25mm),linear-gradient(180deg,#dfab46,#d39a31)}
.kage{box-shadow:.6mm .8mm 1.6mm rgba(0,0,0,.55);border:.7mm solid #fff}
</style></head><body><div class="vis" id="vis"><div class="in">
<img class="ab" src="img/after_hikido.jpg" style="left:%(phx)smm;top:%(pht)smm;width:96mm;height:54mm">
<div class="ab shoji" style="left:-2mm;top:%(top)smm;width:%(lw)smm;height:%(h)smm"></div>
<div class="ab to" style="left:%(rl)smm;top:%(top)smm;width:%(rw)smm;height:%(h)smm"></div>
<div class="ab rail" style="left:0;top:0;width:186mm;height:%(top)smm"></div>
<div class="ab rail" style="left:0;top:%(bot)smm;width:186mm;height:%(bh)smm"></div>
<img class="ab kage" src="img/before_shoji.jpg" style="left:%(bx)smm;top:%(by)smm;width:15mm;height:9.2mm;object-fit:cover">
</div></div></body></html>''' % {
    'k': kumiko, 'ki': KI, 'phx': V(30.5), 'pht': V(0.5), 'top': V(1.6), 'lw': V(L_R) + 2, 'h': 54.0 - 1.6, 'rl': V(R_L), 'rw': 186 - V(R_L) + 2,
    'bot': V(54.0), 'bh': 62 - V(54.0), 'bx': V(4.0), 'by': V(43.6)}

# ---------- 文字（すべてベクター） ----------
CSS = '''
@font-face{font-family:"NSB";src:url(fonts/c-notoserif-black.woff2) format("woff2")}
@font-face{font-family:"MPK";src:url(fonts/c-mplus1-black.woff2) format("woff2")}
@font-face{font-family:"MPB";src:url(fonts/c-mplus1-bold.woff2) format("woff2")}
@font-face{font-family:"YBK";src:url(fonts/c-yujiboku.woff2) format("woff2")}
@page{size:188mm 64mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:188mm;height:64mm;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{position:relative;width:188mm;height:64mm;overflow:hidden;background:#2a211b;color:#1f1a17;font-family:"MPB"}
.a{position:absolute;white-space:nowrap;line-height:1}
.bg{position:absolute}
.ki{font-family:"YBK"}
.kp{font-family:"MPK";letter-spacing:.01em}
.na{font-family:"NSB";letter-spacing:.04em}
.chip{display:flex;align-items:center;height:5.5mm;padding:0 1.2mm;font-feature-settings:'palt';background:#8b2f1f;color:#fff;font-family:"MPK";font-size:8.3pt;letter-spacing:-.01em;border:.35mm solid #fff;outline:.35mm solid #1f1a17}
.num{font-family:"MPK";transform-origin:0 0}
.lab{display:flex;flex-direction:column;justify-content:center;align-items:center;background:#1f1a17;color:#fff;font-family:"MPK";line-height:1.05;font-size:6.8pt}
.lab2{display:flex;justify-content:center;align-items:center;border:.4mm solid #1f1a17;color:#1f1a17;font-family:"MPK";font-size:7.4pt}
.ken{display:flex;height:5.2mm;border:.4mm solid #1f1a17;background:#fff}
.ken span{flex:1;display:flex;align-items:center;padding-left:1.6mm;font-family:"MPB";font-size:8pt;letter-spacing:.04em}
.ken b{display:flex;align-items:center;justify-content:center;width:9mm;background:#1f1a17;color:#fff;font-family:"MPK";font-size:7.8pt;font-weight:normal;letter-spacing:.1em}
.tag{padding:.7mm 1.5mm .8mm;font-family:"MPK";font-size:7pt;line-height:1}
.qrw{background:#fff;padding:.9mm}
'''
E = []
E.append('<img class="bg" src="img/vis_C.png" style="left:%smm;top:%smm;width:189mm;height:65mm" alt="">' % (PAD - O, PAD - O))
# キャッチ：巨大な「木」で「木になる？」「木が効く！」の2行を受ける（去年の遊びを強く）
E.append(rittai('na', T(2.6), T(1.9), '木', 20.6, BENI, line='#fff', lw=.95, depth=1.0, dcol=SUMI, extra='letter-spacing:0'))
E.append(fuchi('kp', T(24.6), T(3.6), 'になる？木工屋職人の', 6.6, '#fff', lw=.75))
E.append(fuchi('kp', T(24.6), T(11.8), '<span style="color:#f0c060">が効く！</span>リフォーム', 7.6, '#fff', lw=.8))
# 3つの仕事（左の障子に、去年と同じ弁柄の札）
for i, t in enumerate(['ふすま・障子・網戸の新調・貼替', 'オーダー家具・建具制作', '屋内外の手すり設置']):
    E.append('<div class="a chip" style="left:%smm;top:%smm">%s</div>' % (T(3.0), T(22.6 + i * 6.3), t))
# before → after（矢印は太く）
E.append('<div class="a tag" style="left:%smm;top:%smm;background:#1f1a17;color:#fff">before</div>' % (T(3.0), T(41.7)))
E.append('<svg class="a" style="left:%smm;top:%smm;width:36mm;height:10mm" viewBox="0 0 36 10"><path d="M1 5.2 H27" stroke="#fff" stroke-width="3.4" fill="none"/><path d="M26 0.6 L35.2 5.2 L26 9.8 Z" fill="#fff"/>'
         '<path d="M1.6 5.2 H27.5" stroke="#8b2f1f" stroke-width="2" fill="none"/><path d="M27 2.4 L33.2 5.2 L27 8 Z" fill="#8b2f1f"/></svg>' % (T(20.6), T(43.3)))
E.append('<div class="a tag" style="left:%smm;top:%smm;background:#8b2f1f;color:#fff;font-size:8pt;padding:1mm 2mm">after　障子 → 木の引き戸</div>' % (T(57.2), T(45.3)))
# 戸が左右に開く向きの印（≪ ≫）
def yaji(x, y, d):
    pts = '0,0 4,4 0,8' if d > 0 else '4,0 0,4 4,8'
    pl = ''.join('<polyline points="%s" transform="translate(%s 0)" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (pts, dx, c, w)
                 for dx in (0, 3.6) for c, w in (('#fff', 2.6), ('#8b2f1f', 1.3)))
    return '<svg class="a" style="left:%smm;top:%smm;width:9.6mm;height:10mm" viewBox="-1.5 -1 11.6 10">%s</svg>' % (T(x), T(y), pl)
E.append(yaji(51.6, 25.0, -1))
E.append(yaji(97.2, 25.0, 1))
# 右の黄土の戸：店名・電話
X = 111.6
E.append(''.join('<div class="a" style="left:%smm;top:%smm;width:12mm;text-align:center;font-family:MPK;font-size:6.8pt;letter-spacing:.4em;padding-left:.4em">%s</div>' % (round(T(X) + i * 13.9 * 1.04 + 6.95 - 6, 2), T(3.0), t) for i, t in enumerate(['ほか', 'ぞの'])))
E.append(rittai('na', T(X), T(5.6), '外囿木工', 13.9, SUMI, line='#fff', lw=.75, depth=.9, dcol=BENI))
E.append('<div class="a" style="left:%smm;top:%smm;writing-mode:vertical-rl;font-family:MPK;font-size:7pt;letter-spacing:.06em;color:#8b2f1f">伊佐の建具職人</div>' % (T(173.6), T(4.0)))
E.append('<div class="a" style="left:%smm;top:%smm;font-family:MPK;font-size:8.2pt">伊佐市大口里675<span style="font-family:MPB;font-size:7.4pt;margin-left:2.2mm;color:#8b2f1f">昭和42年創業</span></div>' % (T(X), T(21.4)))
E.append('<div class="a lab" style="left:%smm;top:%smm;width:7mm;height:10.4mm">TEL<br>&amp;<br>FAX</div>' % (T(X), T(25.4)))
E.append('<div class="a num" data-w="57.0" style="left:%smm;top:%smm;font-size:12.6mm">0995-22-7115</div>' % (T(X + 8.2), T(24.4)))
E.append('<div class="a lab2" style="left:%smm;top:%smm;width:7mm;height:5.8mm">携帯</div>' % (T(X), T(37.2)))
E.append('<div class="a num" data-w="40.8" style="left:%smm;top:%smm;font-size:7.4mm">090-2586-2619</div>' % (T(X + 8.2), T(36.6)))
E.append('<div class="a ken" style="left:%smm;top:%smm;width:49mm"><span>伊佐市　外囿木工</span><b>検索</b></div>' % (T(X), T(44.2)))
E.append('<div class="a" style="left:%smm;top:%smm;font-family:MPB;font-size:7.2pt">E-mail：hokamoku7115@yahoo.co.jp</div>' % (T(X), T(50.1)))
E.append('<div class="a qrw" style="left:%smm;top:%smm">%s</div>' % (T(163.0), T(38.8), qr_svg(12.2)))

FIT = '''<script>
document.fonts.ready.then(function(){var k=96/25.4;document.querySelectorAll('[data-w]').forEach(function(e){var w=e.getBoundingClientRect().width,t=parseFloat(e.dataset.w)*k;
 if(w>t){e.style.transform='scaleX('+(t/w).toFixed(4)+')';}});document.body.dataset.fit='1';});
</script>'''
html = '''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>外囿木工 マイタウンガイド2026 広告 C案</title>
<!-- 仕上がり 180x56mm ＋ 塗り足し3mm = 186x62mm。端のずれ対策で188x64mmに描き、PDFでは外側1mmを切る（座標は仕上がり＋4mm） -->
<style>%s</style></head><body><div class="pg">%s</div>%s</body></html>''' % (CSS, '\n'.join(E), FIT)

open(os.path.join(OUT, 'vis_C.html'), 'w').write(vis)
open(os.path.join(OUT, 'ad_C.html'), 'w').write(html)
txt = re.sub(r'<[^>]+>', '', html) + 'ほかぞの外囿木工0123456789-&：'
open('/tmp/claude-0/s/179607190409/scratchpad/ad26/chars_c.txt', 'w').write(txt)
for src, dst in [('NotoSerifJP-Black.ttf', 'c-notoserif-black'), ('MPLUS1-Black.ttf', 'c-mplus1-black'), ('MPLUS1-Bold.ttf', 'c-mplus1-bold'), ('YujiBoku-Regular.ttf', 'c-yujiboku')]:
    subprocess.run(['pyftsubset', os.path.join(FSRC, src), '--text-file=/tmp/claude-0/s/179607190409/scratchpad/ad26/chars_c.txt',
                    '--layout-features=*', '--flavor=woff2', '--output-file=' + os.path.join(OUT, 'fonts', dst + '.woff2')], check=True, capture_output=True)
print('ok')
