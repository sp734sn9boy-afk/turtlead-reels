# 崩しキャラ用の「ペン」：線の太さは一定、わざとのガタガタ（jag）とゆらぎ（wob）を足せる
# seed を変えると線だけ少しゆれる（動画で「線がプルプルする」効果に使える）
import math
from PIL import Image, ImageDraw

OL = (34, 26, 34)        # 線の色（全案共通）
SKIN = (255, 222, 192)
HAIR = (38, 30, 40)      # 黒髪（日本人の子らしく、髪は黒でそろえる）
KAI = (255, 128, 30)     # カイのオレンジ
MINA = (110, 190, 235)   # ミナの水色
YEL = (255, 206, 40)     # 差し色（アホ毛の玉・ヘアピン）
WHITE = (255, 255, 255)
MOUTH = (180, 50, 60)
TONGUE = (245, 125, 125)
CHEEK = (255, 150, 150)
BLUE = (110, 170, 255)   # 汗・青ざめ線
OUT = 1.0                # 書き出しの倍率（冒頭コマ用に大きく描くときに変える）


class Pen:
    def __init__(s, W=600, H=1000, lw=9, wob=0.0, jag=0.0, seed=0, S=3, freq=1.0, oy=0):
        s.W, s.H, s.S, s.lw, s.oy = W, H, S, lw, oy
        s.wob, s.jag, s.seed, s.freq = wob, jag, seed, freq
        s.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)

    # ---- ゆがみ ----
    def jit(s, pts, wob=None, jag=None):
        a = s.wob if wob is None else wob
        g = s.jag if jag is None else jag
        k, f = s.seed, s.freq
        out = []
        for x, y in pts:
            dx = dy = 0.0
            if a:
                dx += a * (math.sin(0.043 * f * y + 1.3 * k + 0.7) + 0.6 * math.sin(0.097 * f * x + 2.1 * k))
                dy += a * (math.sin(0.051 * f * x + 1.7 * k + 0.3) + 0.6 * math.sin(0.089 * f * y + 0.9 * k))
            if g:
                h = math.sin(round(x) * 12.9898 + round(y) * 78.233 + k * 3.1) * 43758.5453
                h2 = math.sin(round(x) * 39.346 + round(y) * 11.135 + k * 5.7) * 24634.6345
                dx += g * (2 * (h - math.floor(h)) - 1)
                dy += g * (2 * (h2 - math.floor(h2)) - 1)
            out.append((x + dx, y + dy))
        return out

    @staticmethod
    def dens(pts, step=14, close=False):
        p = list(pts) + ([pts[0]] if close else [])
        out = []
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        out.append(p[-1])
        return out[:-1] if close else out

    def _sc(s, pts):
        return [(x * s.S, (y + s.oy) * s.S) for x, y in pts]

    # ---- 基本の描き方 ----
    def _stroke(s, p, w, color, close):
        if close:
            p = p + [p[0]]
        s.d.line(p, fill=color, width=w)
        r = w / 2
        for x, y in p:
            s.d.ellipse((x - r, y - r, x + r, y + r), fill=color)

    def line(s, pts, lw=None, color=OL, close=False, raw=False, step=14):
        lw = s.lw if lw is None else lw
        q = pts if raw else s.jit(s.dens(pts, step, close) if step else pts)
        s._stroke(s._sc(q), int(lw * s.S), color, close)

    def shape(s, pts, fill=None, lw=None, color=OL, raw=False, step=0, outline=True):
        q = pts if raw else s.jit(s.dens(pts, step, True) if step else pts)
        p = s._sc(q)
        if fill is not None:
            s.d.polygon(p, fill=fill)
        if outline:
            s._stroke(p, int((s.lw if lw is None else lw) * s.S), color, True)

    @staticmethod
    def ellpts(cx, cy, rx, ry, a0=0, a1=360, n=48, rot=0):
        out = []
        for i in range(n + (0 if (a1 - a0) % 360 == 0 else 1)):
            a = math.radians(a0 + (a1 - a0) * i / n)
            x, y = rx * math.cos(a), ry * math.sin(a)
            if rot:
                r = math.radians(rot)
                x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
            out.append((cx + x, cy + y))
        return out

    def ell(s, cx, cy, rx, ry, fill=None, n=40, lw=None, rot=0, outline=True):
        s.shape(s.ellpts(cx, cy, rx, ry, n=n, rot=rot), fill, lw, outline=outline)

    def arc(s, cx, cy, rx, ry, a0, a1, lw=None, n=16, color=OL):
        s.line(s.ellpts(cx, cy, rx, ry, a0, a1, n), lw, color, step=0)

    def dot(s, x, y, r, color=OL):
        (x, y), = s.jit([(x, y)])
        S = s.S
        y += s.oy
        s.d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=color)

    def tube(s, pts, r, fill):
        q = s.jit(s.dens(pts, 14))
        p = s._sc(q)
        s._stroke(p, int((2 * r + 2 * s.lw) * s.S), OL, False)
        s._stroke(p, int(2 * r * s.S), fill, False)

    def hatch(s, clip_pts, segs, lw=None, color=OL):
        """clip_pts の内側だけに線（劇画の影など）を引く"""
        layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        w = int((s.lw if lw is None else lw) * s.S)
        for seg in segs:
            p = s._sc(s.jit(seg))
            dl.line(p, fill=color, width=w)
            for x, y in (p[0], p[-1]):
                dl.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=color)
        mask = Image.new("L", s.im.size, 0)
        ImageDraw.Draw(mask).polygon(s._sc(s.jit(clip_pts)), fill=255)
        a = Image.composite(layer, Image.new("RGBA", s.im.size, (0, 0, 0, 0)), mask)
        s.im.alpha_composite(a)

    def tint(s, clip_pts, color):
        """clip_pts の内側を半透明の色でぬる（青ざめ・影）"""
        layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(s._sc(s.jit(clip_pts)), fill=color)
        s.im.alpha_composite(layer)

    def out(s, scale=None):
        scale = OUT if scale is None else scale
        return s.im.resize((int(s.W * scale), int(s.H * scale)), Image.LANCZOS)


# ---- 共通パーツ ----
def sweat(p, x, y, r=16):
    p.shape([(x, y - 2.6 * r), (x + r, y - 0.2 * r)] + p.ellpts(x, y, r, r, 0, 180, 10)[1:] + [(x - r, y - 0.2 * r)], BLUE)


def star(p, x, y, r, fill=YEL):
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    p.shape(pts, fill)


def bang(p, x, y, h=70, rot=0):
    """「!」マーク"""
    r = math.radians(rot)
    def R(dx, dy):
        return (x + dx * math.cos(r) - dy * math.sin(r), y + dx * math.sin(r) + dy * math.cos(r))
    p.shape([R(-14, -h), R(14, -h), R(7, -h * 0.25), R(-7, -h * 0.25)], OL, lw=4)
    q = R(0, 0)
    p.dot(q[0], q[1], 10)


def cheeks(p, pts, n=3, color=CHEEK, lw=None):
    """ほっぺ：ななめの線3本（ヘタウマらしく）"""
    for (x, y) in pts:
        for i in range(n):
            ox = x + (i - (n - 1) / 2) * 18
            p.line([(ox + 8, y - 12), (ox - 8, y + 12)], lw, color, step=0)
