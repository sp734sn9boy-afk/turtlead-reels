# 案B「すっきりアニメ立ち絵」（VOICEVOX型）：CanvaのAIで2人の立ち絵を1枚だけ作る（b_ai_tachie.png）
# → その1枚を毎回使い、口と目だけコードで上から描きかえる（目パチ・口パク）。顔が毎日ブレない
import os
from PIL import Image, ImageDraw, ImageFilter
from pen3 import bez, arc

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(os.path.join(HERE, "b_ai_tachie.png")).convert("RGBA")
LINE = (40, 30, 36)
MOUTH = (165, 60, 70)
TONGUE = (235, 120, 125)
# 顔の部品の位置（b_ai_tachie.png 2400x3394 上の座標）
FACE = {
    "kai": {"mouth": (600, 1176), "mw": 70, "eyes": [(432, 912), (768, 912)], "erx": 82, "ery": 70, "lip": (600, 1222)},
    "mina": {"mouth": (1797, 1356), "mw": 62, "eyes": [(1616, 1118), (1940, 1118)], "erx": 92, "ery": 74, "lip": (1795, 1402)},
}


def _cutout(im):
    """白い背景を透明にする（四すみから塗りつぶし）"""
    rgb = im.convert("RGB")
    mask = Image.new("L", im.size, 0)
    tmp = rgb.copy()
    for xy in ((2, 2), (im.width - 3, 2), (2, im.height - 3), (im.width - 3, im.height - 3)):
        ImageDraw.floodfill(tmp, xy, (255, 0, 255), thresh=40)
    px = tmp.load()
    m = mask.load()
    for y in range(im.height):
        for x in range(im.width):
            m[x, y] = 0 if px[x, y] == (255, 0, 255) else 255
    out = im.copy()
    out.putalpha(mask.filter(ImageFilter.GaussianBlur(1.2)))
    return out


_BASE = None


def base():
    global _BASE
    if _BASE is None:
        p = os.path.join(HERE, "b_base_cut.png")
        if os.path.exists(p):
            _BASE = Image.open(p).convert("RGBA")
        else:
            small = SRC.resize((1200, 1697), Image.LANCZOS)
            cut = _cutout(small).resize(SRC.size, Image.LANCZOS)
            _BASE = SRC.copy()
            _BASE.putalpha(cut.split()[3])
            _BASE.save(p)
    return _BASE


def patch(d, im, cx, cy, rx, ry):
    """まわりの肌色（ふちの明るい色の中央値）で部品を消す"""
    import math
    cs = []
    for k in range(72):
        a = k * math.pi / 36
        c = im.getpixel((int(cx + (rx + 14) * math.cos(a)), int(cy + (ry + 14) * math.sin(a))))
        if sum(c[:3]) > 520 and c[0] > c[2] + 20:
            cs.append(c[:3])
    if not cs:
        cs = [im.getpixel((int(cx), int(cy - ry - 6)))[:3]]
    col = tuple(sorted(v[i] for v in cs)[len(cs) // 2] for i in range(3))
    pad = 24
    box = (int(cx - rx - pad), int(cy - ry - pad), int(cx + rx + pad), int(cy + ry + pad))
    mk = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    ImageDraw.Draw(mk).ellipse((pad, pad, pad + 2 * rx, pad + 2 * ry), fill=255)
    d.paste(Image.new("RGBA", mk.size, col + (255,)), box[:2], mk.filter(ImageFilter.GaussianBlur(7)))


def draw(states):
    """states = {"kai": (m, blink), "mina": (m, blink)}  m=0閉じ/1半開き/2大きく"""
    im = base().copy()
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for who, (m, blink) in states.items():
        f = FACE[who]
        mx, my = f["mouth"]
        w = f["mw"]
        if blink:
            for ex, ey in f["eyes"]:
                patch(im, im, ex, ey, f["erx"], f["ery"])
                d.line(bez((ex - f["erx"] + 6, ey - 4), (ex, ey + 26), (ex + f["erx"] - 6, ey - 4)), fill=LINE, width=10, joint="curve")
        if m:
            patch(im, im, mx, my + 20, w + 50, 62)
            h = 30 if m == 1 else 60
            ww = w * (0.7 if m == 1 else 0.9)
            pts = bez((mx - ww, my), (mx, my - 10), (mx + ww, my), 10) + arc(mx, my, ww, h, 0, 180, 24)[1:]
            d.polygon(pts, fill=MOUTH)
            d.ellipse((mx - ww * 0.55, my + h * 0.35, mx + ww * 0.55, my + h * 0.95), fill=TONGUE)
            d.line(pts + [pts[0]], fill=LINE, width=7, joint="curve")
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
    return im
