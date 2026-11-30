# カイとミナ（オリジナルキャラクター）をコードで描く
from PIL import Image, ImageDraw
import math

S = 2  # 描くときの倍率（あとで縮小してなめらかに）
OL = (40, 32, 40)  # 線の色
SKIN = (255, 224, 196)
CHEEK = (255, 160, 150)


def _ell(d, box, fill, w=7):
    x0, y0, x1, y1 = [v * S for v in box]
    d.ellipse((x0, y0, x1, y1), fill=fill, outline=OL, width=w * S)


def _poly(d, pts, fill, w=7):
    p = [(x * S, y * S) for x, y in pts]
    d.polygon(p, fill=fill)
    d.line(p + [p[0]], fill=OL, width=w * S, joint="curve")


def _line(d, pts, w=6, fill=OL):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=w * S, joint="curve")


def _arc(d, box, a0, a1, w=6):
    d.arc([v * S for v in box], a0, a1, fill=OL, width=w * S)


def _eyes(d, cx, cy, expr, gap=62, color=(40, 30, 40)):
    for sx in (-1, 1):
        ex = cx + sx * gap
        if expr in ("happy", "grin", "smug"):
            _arc(d, (ex - 24, cy - 14, ex + 24, cy + 26), 200, 340, 7)
        elif expr == "surprise":
            _ell(d, (ex - 22, cy - 30, ex + 22, cy + 30), (255, 255, 255), 6)
            _ell(d, (ex - 8, cy - 8, ex + 8, cy + 8), color, 2)
        elif expr == "flat":  # ジト目
            _line(d, [(ex - 26, cy - 4), (ex + 26, cy - 4)], 6)
            _ell(d, (ex - 12, cy - 4, ex + 12, cy + 16), color, 2)
        else:
            _ell(d, (ex - 18, cy - 26, ex + 18, cy + 26), color, 2)
            d.ellipse([(ex - 9) * S, (cy - 18) * S, (ex + 1) * S, (cy - 6) * S], fill=(255, 255, 255))


def _mouth(d, cx, cy, expr, open_):
    if open_ >= 1:
        h = 26 if open_ == 1 else 44
        wdt = 30 if expr != "surprise" else 26
        if expr == "surprise":
            h += 14
        _ell(d, (cx - wdt, cy - 6, cx + wdt, cy - 6 + h), (170, 50, 60), 6)
        d.ellipse([(cx - wdt * 0.55) * S, (cy - 6 + h * 0.5) * S, (cx + wdt * 0.55) * S, (cy - 6 + h - 6) * S], fill=(240, 120, 120))
    else:
        if expr in ("happy", "grin", "smug"):
            _arc(d, (cx - 30, cy - 22, cx + 30, cy + 14), 20, 160, 6)
        elif expr == "flat":
            _line(d, [(cx - 18, cy), (cx + 18, cy)], 6)
        elif expr == "surprise":
            _ell(d, (cx - 12, cy - 6, cx + 12, cy + 18), (170, 50, 60), 5)
        elif expr == "sweat":
            _line(d, [(cx - 22, cy + 4), (cx - 8, cy - 4), (cx + 6, cy + 4), (cx + 22, cy - 4)], 6)
        else:
            _arc(d, (cx - 22, cy - 14, cx + 22, cy + 10), 30, 150, 6)


def kai(expr="normal", mouth=0):
    """カイ：お調子者の男の子。オレンジのパーカー、ツンツン頭、頭にアンテナみたいなアホ毛"""
    W, H = 520, 760
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 260
    # 体（パーカー）
    _poly(d, [(120, 760), (140, 520), (200, 470), (320, 470), (380, 520), (400, 760)], (255, 140, 40))
    _line(d, [(260, 500), (260, 760)], 5)
    _line(d, [(232, 488), (226, 560)], 4)
    _line(d, [(288, 488), (294, 560)], 4)
    _poly(d, [(200, 640), (320, 640), (330, 700), (190, 700)], (240, 120, 30), 5)  # ポケット
    # 腕
    if expr == "surprise":
        _poly(d, [(140, 530), (60, 420), (90, 400), (175, 500)], (255, 140, 40))
        _poly(d, [(380, 530), (460, 420), (430, 400), (345, 500)], (255, 140, 40))
        _ell(d, (40, 370, 100, 430), SKIN)
        _ell(d, (420, 370, 480, 430), SKIN)
    elif expr in ("grin", "smug"):
        _poly(d, [(380, 530), (450, 470), (430, 440), (350, 500)], (255, 140, 40))
        _ell(d, (420, 400, 480, 460), SKIN)  # 親指を立てる手
        _poly(d, [(445, 405), (452, 360), (470, 362), (468, 410)], SKIN, 5)
    # 首と顔
    _ell(d, (cx - 175, 90, cx + 175, 470), SKIN)
    # 髪（ツンツン）
    hair = (60, 45, 50)
    spikes = [(cx - 185, 270), (cx - 200, 170), (cx - 140, 190), (cx - 130, 80), (cx - 60, 130), (cx - 20, 40),
              (cx + 40, 120), (cx + 110, 60), (cx + 130, 160), (cx + 205, 150), (cx + 185, 270),
              (cx + 150, 210), (cx + 60, 190), (cx - 20, 215), (cx - 110, 200), (cx - 150, 230)]
    _poly(d, spikes, hair)
    _line(d, [(cx + 20, 52), (cx + 40, -10 + 40), (cx + 70, 10)], 6)  # アホ毛
    _ell(d, (cx + 62, 2, cx + 86, 26), (255, 200, 40), 4)  # アホ毛の先に光る玉（AI好き）
    # 顔のパーツ
    _eyes(d, cx, 300, expr if expr != "sweat" else "surprise")
    for sx in (-1, 1):
        d.ellipse([(cx + sx * 110 - 26) * S, 350 * S, (cx + sx * 110 + 26) * S, 376 * S], fill=CHEEK + (200,))
    _mouth(d, cx, 395, expr, mouth)
    if expr in ("surprise", "sweat"):
        _poly(d, [(cx + 160, 200), (cx + 175, 250), (cx + 160, 262), (cx + 145, 250)], (150, 210, 255), 4)
    if expr == "sweat":
        _poly(d, [(cx - 170, 230), (cx - 155, 280), (cx - 170, 292), (cx - 185, 280)], (150, 210, 255), 4)
    return im.resize((W, H), Image.LANCZOS)


def mina(expr="normal", mouth=0):
    """ミナ：しっかり者の女の子。黒髪ボブ、黄色いヘアピン、水色のカーディガン"""
    W, H = 520, 760
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 260
    hair = (45, 35, 55)
    # 後ろ髪
    _poly(d, [(cx - 190, 200), (cx - 205, 430), (cx - 120, 450), (cx + 120, 450), (cx + 205, 430), (cx + 190, 200), (cx, 90)], hair)
    # 体
    _poly(d, [(120, 760), (140, 520), (200, 470), (320, 470), (380, 520), (400, 760)], (120, 200, 230))
    _poly(d, [(220, 470), (260, 560), (300, 470)], (255, 255, 255), 5)
    _line(d, [(260, 560), (260, 760)], 5)
    for y in (600, 660, 720):
        _ell(d, (252, y, 268, y + 16), (255, 230, 120), 3)
    if expr == "tsukkomi":  # ツッコミの手
        _poly(d, [(140, 540), (40, 470), (60, 440), (170, 500)], (120, 200, 230))
        _poly(d, [(10, 400), (70, 390), (80, 470), (20, 480)], SKIN, 6)
    elif expr == "point":
        _poly(d, [(380, 540), (470, 470), (450, 440), (350, 500)], (120, 200, 230))
        _ell(d, (440, 420, 490, 470), SKIN)
        _poly(d, [(470, 430), (505, 400), (515, 412), (482, 445)], SKIN, 5)
    # 顔
    _ell(d, (cx - 170, 100, cx + 170, 470), SKIN)
    # 前髪（ボブ）
    _poly(d, [(cx - 182, 300), (cx - 180, 170), (cx - 100, 95), (cx + 20, 80), (cx + 130, 105), (cx + 185, 180),
              (cx + 182, 300), (cx + 150, 230), (cx + 110, 200), (cx + 40, 215), (cx - 10, 190), (cx - 60, 220), (cx - 130, 215)], hair)
    _poly(d, [(cx + 95, 150), (cx + 165, 135), (cx + 170, 160), (cx + 100, 175)], (255, 205, 60), 5)  # ヘアピン
    e = expr if expr in ("happy", "flat", "surprise", "smug") else ("flat" if expr == "tsukkomi" else "normal")
    _eyes(d, cx, 305, e, gap=60)
    for sx in (-1, 1):
        d.ellipse([(cx + sx * 108 - 24) * S, 352 * S, (cx + sx * 108 + 24) * S, 376 * S], fill=CHEEK + (180,))
    _mouth(d, cx, 400, "happy" if expr in ("happy", "point") else ("flat" if expr == "flat" else expr), mouth)
    if expr == "tsukkomi":  # 怒りマーク
        for a in range(4):
            ang = a * math.pi / 2 + math.pi / 4
            x, y = cx + 178 + 22 * math.cos(ang), 250 + 22 * math.sin(ang)
            _line(d, [(cx + 178 + 8 * math.cos(ang), 250 + 8 * math.sin(ang)), (x, y)], 8, (230, 60, 60))
    return im.resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    sheet = Image.new("RGBA", (520 * 5, 760 * 2), (250, 245, 235, 255))
    for i, e in enumerate(["normal", "surprise", "happy", "grin", "sweat"]):
        sheet.alpha_composite(kai(e, i % 3), (520 * i, 0))
    for i, e in enumerate(["normal", "point", "flat", "tsukkomi", "happy"]):
        sheet.alpha_composite(mina(e, i % 3), (520 * i, 760))
    sheet.convert("RGB").save("chars_sheet.jpg", quality=90)
