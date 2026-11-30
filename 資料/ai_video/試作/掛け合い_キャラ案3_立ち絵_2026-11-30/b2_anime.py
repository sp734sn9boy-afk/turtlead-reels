# 案B改：AIで作った立ち絵1枚（b2_ai_tachie.png・固定のもと絵）だけを使う
# ・ミナの太いミントのメガネと桜島ピンはコードで上から描く（毎回同じ）
# ・表情4つ（ふつう/驚き/笑顔/ジト目）・口パク・目パチは「目・口だけ」をコードで差し替える → 顔が別人にならない
import math, os
from PIL import Image, ImageDraw, ImageFilter
from pen3 import bez, arc

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(os.path.join(HERE, "b2_ai_tachie.png")).convert("RGBA")  # 2400x1800
LINE = (40, 30, 36)
MOUTH = (165, 60, 70)
TONGUE = (235, 120, 125)
MINT = (38, 184, 152)
MINT_D = (18, 110, 90)
SWEAT = (120, 190, 240)
BLUEL = (90, 120, 200)
FACE = {
    "kai": {"eyes": [(485, 615, 66, 46), (750, 610, 64, 46)], "mouth": (615, 798), "mw": 66, "cheek": 120},
    "mina": {"eyes": [(1652, 685, 62, 50), (1910, 676, 62, 50)], "mouth": (1790, 860), "mw": 56, "cheek": 120},
}
GLASSES = [(1652, 700, 100, 94), (1914, 694, 100, 94)]
SPLIT = 1262  # 2人の境目（x）


def ring_color(im, cx, cy, rx, ry):
    cs = []
    for k in range(90):
        a = k * math.pi / 45
        c = im.getpixel((int(cx + (rx + 14) * math.cos(a)), int(cy + (ry + 14) * math.sin(a))))
        if sum(c[:3]) > 540 and c[0] > c[2] + 20:
            cs.append(c[:3])
    if not cs:
        return (250, 222, 196)
    return tuple(sorted(v[i] for v in cs)[len(cs) // 2] for i in range(3))


def patch(im, cx, cy, rx, ry, col=None, top_only=None):
    """まわりの肌色でぼかしながら消す。top_only=割合 なら目の上側だけ消す"""
    col = col or ring_color(im, cx, cy, rx, ry)
    pad = 24
    box = (int(cx - rx - pad), int(cy - ry - pad), int(cx + rx + pad), int(cy + ry + pad))
    mk = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    md = ImageDraw.Draw(mk)
    if top_only:
        md.rectangle((pad - 6, pad - 6, pad + 2 * rx + 6, pad + 2 * ry * top_only), fill=255)
    else:
        md.ellipse((pad, pad, pad + 2 * rx, pad + 2 * ry), fill=255)
    im.paste(Image.new("RGBA", mk.size, col + (255,)), box[:2], mk.filter(ImageFilter.GaussianBlur(6)))
    return col


_BASE = None


def base():
    """切り抜き＋ミナのメガネ・ピンを描いた『もと絵』（キャッシュ）"""
    global _BASE
    if _BASE is not None:
        return _BASE
    p = os.path.join(HERE, "b2_base.png")
    if os.path.exists(p):
        _BASE = Image.open(p).convert("RGBA")
        return _BASE
    im = SRC.copy()
    # 白背景を透明に
    small = im.convert("RGB").resize((1200, 900), Image.LANCZOS)
    for xy in ((2, 2), (1197, 2), (600, 2), (2, 300), (1197, 300), (640, 300)):
        ImageDraw.floodfill(small, xy, (255, 0, 255), thresh=40)
    mask = Image.new("L", small.size, 255)
    px, m = small.load(), mask.load()
    for y in range(900):
        for x in range(1200):
            if px[x, y] == (255, 0, 255):
                m[x, y] = 0
    im.putalpha(mask.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)))
    d = ImageDraw.Draw(im)
    # 桜島ピン（AIの山を上からかくす）
    hx, hy = 2058, 520
    d.rounded_rectangle((hx - 80, hy + 18, hx + 80, hy + 44), 12, fill=MINT_D)
    mt = [(hx - 78, hy + 26), (hx - 40, hy - 22), (hx - 18, hy - 30), (hx, hy - 20), (hx + 16, hy - 32), (hx + 40, hy - 22), (hx + 78, hy + 26)]
    d.polygon(mt, fill=MINT)
    d.line(mt + [mt[0]], fill=LINE, width=7, joint="curve")
    for (x, y, r) in ((hx + 6, hy - 52, 18), (hx + 30, hy - 76, 14), (hx + 56, hy - 92, 10)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=LINE, width=5)
    _BASE = im
    im.save(p)
    return im


def glasses(d):
    for (x, y, rx, ry) in GLASSES:
        d.ellipse((x - rx - 13, y - ry - 13, x + rx + 13, y + ry + 13), outline=LINE, width=34)
        d.ellipse((x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), outline=MINT, width=24)
    (x1, y1, rx1, _), (x2, y2, rx2, _) = GLASSES
    br = bez((x1 + rx1 + 6, y1 - 6), ((x1 + x2) / 2, y1 - 34), (x2 - rx2 - 6, y2 - 6), 16)
    d.line(br, fill=LINE, width=26, joint="curve")
    d.line(br, fill=MINT, width=14, joint="curve")


def mouth(d, mx, my, w, kind, m):
    if kind == "surprise":
        rx, ry = [(w * 0.45, w * 0.5), (w * 0.6, w * 0.8), (w * 0.75, w * 1.15)][m]
        d.ellipse((mx - rx, my - ry * 0.3, mx + rx, my + ry * 1.7), fill=MOUTH, outline=LINE, width=9)
        d.ellipse((mx - rx * 0.6, my + ry * 0.9, mx + rx * 0.6, my + ry * 1.6), fill=TONGUE)
        return
    if m == 0:
        if kind == "happy":
            d.line(bez((mx - w, my - 10), (mx, my + 40), (mx + w, my - 10)), fill=LINE, width=9, joint="curve")
        elif kind == "jito":
            d.line([(mx - w * 0.5, my + 6), (mx + w * 0.5, my + 2)], fill=LINE, width=9)
        else:
            d.line(bez((mx - w * 0.8, my), (mx, my + 18), (mx + w * 0.8, my)), fill=LINE, width=8, joint="curve")
        return
    if kind == "jito":
        ww, h = (w * 0.35, 16) if m == 1 else (w * 0.45, 28)
        d.ellipse((mx - ww, my - h * 0.4, mx + ww, my + h * 1.2), fill=MOUTH, outline=LINE, width=8)
        return
    big = kind == "happy"
    h = (34 if m == 1 else 64) + (14 if big else 0)
    ww = w * ((0.75 if m == 1 else 0.95) + (0.2 if big else 0))
    pts = bez((mx - ww, my), (mx, my - 8), (mx + ww, my), 10) + arc(mx, my, ww, h, 0, 180, 24)[1:]
    d.polygon(pts, fill=MOUTH)
    d.ellipse((mx - ww * 0.55, my + h * 0.35, mx + ww * 0.55, my + h * 0.95), fill=TONGUE)
    d.line(pts + [pts[0]], fill=LINE, width=8, joint="curve")


def eyes(im, d, who, kind, blink):
    f = FACE[who]
    for i, (ex, ey, rx, ry) in enumerate(f["eyes"]):
        sx = -1 if i == 0 else 1
        if kind == "jito" and not blink:
            patch(im, ex, ey - ry * 0.35, rx + 12, ry + 6, top_only=0.62)
            y = ey - ry * 0.35 - ry - 6 + (2 * (ry + 6)) * 0.62
            d.line([(ex - rx - 6, y + sx * 4), (ex + rx + 6, y - sx * 4)], fill=LINE, width=14)
            continue
        if kind == "normal" and not blink:
            continue
        patch(im, ex, ey, rx + 14, ry + 16)
        if blink and kind != "happy":
            d.line(bez((ex - rx, ey - 2), (ex, ey + 26), (ex + rx, ey - 2)), fill=LINE, width=11, joint="curve")
        elif kind == "happy":
            d.line(bez((ex - rx, ey + 16), (ex, ey - 46), (ex + rx, ey + 16)), fill=LINE, width=14, joint="curve")
        elif kind == "surprise":  # 白目に小さな黒目（D案の描き方）
            d.ellipse((ex - rx - 2, ey - ry - 22, ex + rx + 2, ey + ry + 18), fill=(255, 255, 255), outline=LINE, width=11)
            d.ellipse((ex - 11, ey - 9, ex + 11, ey + 13), fill=LINE)


def extras(d, who, kind):
    f = FACE[who]
    (lx, ly, _, _), (rx_, ry_, _, _) = f["eyes"]
    if kind == "happy":  # 斜線のほっぺ
        for cx, cy in ((lx - 20, ly + f["cheek"]), (rx_ + 20, ry_ + f["cheek"])):
            for k in range(3):
                x = cx + k * 20 - 20
                d.line([(x + 9, cy - 16), (x - 9, cy + 16)], fill=(235, 100, 110), width=7)
    if kind == "surprise":  # 青い顔の線＋汗
        for cx in (lx, rx_):
            for k in range(3):
                x = cx - 30 + k * 30
                d.line([(x, ly + 75), (x, ly + 140)], fill=BLUEL, width=7)
        sx = (lx - 210) if who == "kai" else (rx_ + 190)
        sy = ly - 60
        drop = bez((sx, sy - 70), (sx - 50, sy + 10), (sx, sy + 40), 12) + bez((sx, sy + 40), (sx + 50, sy + 10), (sx, sy - 70), 12)
        d.polygon(drop, fill=SWEAT)
        d.line(drop, fill=LINE, width=7, joint="curve")
    if kind == "jito" and who == "mina":
        pass


def draw(kai=("normal", 0, False), mina=("normal", 0, False)):
    """kai/mina = (表情, 口0/1/2, 目パチ)。もと絵1枚に目と口だけ描きかえる"""
    im = base().copy()
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for who, (kind, m, blink) in (("kai", kai), ("mina", mina)):
        f = FACE[who]
        mx, my = f["mouth"]
        eyes(im, d, who, kind, blink)
        if not (kind == "normal" and m == 0):
            patch(im, mx, my + 22, f["mw"] + 56, 64)
            mouth(d, mx, my, f["mw"], kind, m)
        extras(d, who, kind)
    glasses(d)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.7)))
    return im


def one(who, **kw):
    """1人だけ切り出す"""
    im = draw(**kw)
    return im.crop((0, 0, SPLIT, im.height)) if who == "kai" else im.crop((SPLIT, 0, im.width, im.height))
