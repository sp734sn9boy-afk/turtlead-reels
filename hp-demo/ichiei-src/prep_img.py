# 一栄 見本 v2（図面とコンクリート）用の画像を用意する
# ・写真は今の版（site/img）からコピー。オレンジが強い素材は色を抑えて少し青寄りに
# ・ロゴは黒（墨）版・白版、マークは墨・白、ファビコンは青地に白マーク
from PIL import Image, ImageEnhance
import os, shutil
S = '/tmp/claude-0/s/092800303297/scratchpad/site/img'
O = '/tmp/claude-0/s/092800303297/scratchpad/site2/img'
os.makedirs(O, exist_ok=True)
INK = (17, 18, 20)
mute = {'px-excavator.jpg': .1, 'px-shoring.jpg': .15, 'px-site-team.jpg': .3, 'px-helmet-back.jpg': .3,
        'px-pour.jpg': .4, 'px-frame-building.jpg': .55, 'px-rebar-boots.jpg': .5, 'px-retaining-wall.jpg': .8,
        'px-foundation-form.jpg': .6, 'px-rebar-grid.jpg': .6, 'px-rebar-workers.jpg': .55, 'px-columns.jpg': .7}
for f in os.listdir(S):
    if not f.endswith('.jpg'): continue
    if f in mute:
        im = Image.open(os.path.join(S, f)).convert('RGB')
        im = ImageEnhance.Color(im).enhance(mute[f])
        r, g, b = im.split()  # ほんの少し青寄り（コンクリートの冷たい灰色）
        r = r.point(lambda v: int(v * .97)); b = b.point(lambda v: min(255, int(v * 1.03 + 3)))
        Image.merge('RGB', (r, g, b)).save(os.path.join(O, f), quality=84, optimize=True, progressive=True)
    else:
        shutil.copy(os.path.join(S, f), os.path.join(O, f))

def recolor(src, dst, rgb):
    im = Image.open(os.path.join(S, src)).convert('RGBA')
    a = im.split()[3]
    out = Image.new('RGBA', im.size, rgb + (255,)); out.putalpha(a); out.save(os.path.join(O, dst), optimize=True)
recolor('logo-en-white.png', 'logo-en-ink.png', INK)
recolor('logo-full-white.png', 'logo-full-ink.png', INK)
recolor('mark-white.png', 'mark-ink.png', INK)
for f in ['logo-full-white.png', 'mark-white.png', 'logo-en-white.png']:
    shutil.copy(os.path.join(S, f), os.path.join(O, f))
# ファビコン：青い四角に白いマーク
fav = Image.new('RGBA', (64, 64), (31, 79, 216, 255))
m = Image.open(os.path.join(S, 'mark-white.png')).convert('RGBA'); m.thumbnail((42, 42), Image.LANCZOS)
fav.alpha_composite(m, ((64 - m.width) // 2, (64 - m.height) // 2)); fav.save(os.path.join(O, 'favicon.png'))
print(sorted(os.listdir(O)))
