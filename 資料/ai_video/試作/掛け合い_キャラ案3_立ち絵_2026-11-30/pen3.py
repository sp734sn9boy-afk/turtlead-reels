# キャラ案3 共通の描画道具（きれいな線・2倍で描いて縮小＝なめらか）
import math
from PIL import Image, ImageDraw

SS = 3  # 3倍で描いて縮小
INK = (52, 36, 40)
SKIN = (255, 228, 208)
BLUSH = (255, 196, 196)
WHITE = (255, 255, 255)
MOUTH = (150, 40, 55)
TONGUE = (240, 110, 120)
# 2人の決まった色（全案共通のIDカラー）
ORANGE = (255, 138, 31)
ORANGE_D = (214, 96, 10)
NAVY = (40, 52, 98)
MINT = (38, 184, 152)
MINT_D = (22, 132, 108)
BLACKH = (36, 34, 44)


class Pen:
    def __init__(self, w, h, lw=10):
        self.W, self.H = w, h
        self.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.lw = lw

    def s(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def ell(self, cx, cy, rx, ry, fill=None, lw=None, color=INK):
        lw = self.lw if lw is None else lw
        self.d.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=fill,
                       outline=color if lw else None, width=int(lw * SS) if lw else 0)

    def poly(self, pts, fill=None, lw=None, color=INK):
        lw = self.lw if lw is None else lw
        p = self.s(pts)
        if fill:
            self.d.polygon(p, fill=fill)
        if lw:
            self.line(pts + [pts[0]], lw, color)

    def line(self, pts, lw=None, color=INK):
        lw = self.lw if lw is None else lw
        p = self.s(pts)
        self.d.line(p, fill=color, width=int(lw * SS), joint="curve")
        r = lw * SS / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=color)

    def dot(self, x, y, r, color=INK):
        self.d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=color)

    def done(self):
        return self.im.resize((self.W, self.H), Image.LANCZOS)


def arc(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def rrect(x0, y0, x1, y1, r, n=8):
    return (arc(x1 - r, y0 + r, r, r, -90, 0, n) + arc(x1 - r, y1 - r, r, r, 0, 90, n) +
            arc(x0 + r, y1 - r, r, r, 90, 180, n) + arc(x0 + r, y0 + r, r, r, 180, 270, n))


def mouth_shape(p, cx, cy, kind, m, sc=1.0, lw=None):
    """口：kind=normal/surprise/happy/jito, m=0(閉じ) 1(半開き) 2(大きく開く)"""
    lw = p.lw if lw is None else lw
    if kind == "surprise":
        rx, ry = [(16, 20), (24, 32), (32, 44)][m]
        rx, ry = rx * sc, ry * sc
        p.ell(cx, cy + ry * 0.5, rx, ry, MOUTH, lw)
        p.ell(cx, cy + ry * 1.0, rx * 0.6, ry * 0.35, TONGUE, 0)
        return
    if m == 0:
        if kind == "happy":
            p.line(bez((cx - 30 * sc, cy - 4 * sc), (cx, cy + 22 * sc), (cx + 30 * sc, cy - 4 * sc)), lw)
        elif kind == "jito":
            p.line([(cx - 16 * sc, cy + 2 * sc), (cx + 16 * sc, cy + 2 * sc)], lw)
        else:
            p.line(bez((cx - 20 * sc, cy), (cx, cy + 12 * sc), (cx + 20 * sc, cy)), lw)
        return
    if kind == "jito":
        w, h = (14, 9) if m == 1 else (20, 15)
        p.ell(cx, cy + 4 * sc, w * sc, h * sc, MOUTH, lw)
        return
    w, h = ((22, 16) if m == 1 else (30, 30)) if kind == "normal" else ((30, 22) if m == 1 else (38, 38))
    w, h = w * sc, h * sc
    pts = [(cx - w, cy - 2 * sc)] + bez((cx - w, cy - 2 * sc), (cx, cy - 6 * sc), (cx + w, cy - 2 * sc), 8)[1:] + arc(cx, cy - 2 * sc, w, h, 0, 180, 20)[1:]
    p.poly(pts, MOUTH, 0)
    p.ell(cx, cy + h * 0.62, w * 0.55, h * 0.3, TONGUE, 0)
    p.poly(pts, None, lw)
