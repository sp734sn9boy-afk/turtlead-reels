# 案D「昭和マンガ顔」：まん丸の顔・白目に黒目の点・太まゆ・斜線のほっぺ。2.5頭身の上半身
# 驚くと黒目が小さくなる＝マンガの「えっ!?」がそのまま出る。全部コードで描く
from pen3 import *

W0, H0 = 820, 1000
HX, HY, RX, RY = 410, 380, 265, 250


def eyes(p, kind, blink, gap=100, y=400, lash=False):
    for sx in (-1, 1):
        ex = HX + sx * gap
        if blink and kind != "happy":
            p.line(bez((ex - 46, y), (ex, y + 20), (ex + 46, y)), 12)
            continue
        if kind == "happy":
            p.line(bez((ex - 46, y + 14), (ex, y - 40), (ex + 46, y + 14)), 13)
            continue
        if kind == "surprise":
            p.ell(ex, y - 8, 56, 72, WHITE, 11)
            p.dot(ex, y - 6, 10)
            continue
        p.ell(ex, y, 46, 58, WHITE, 11)
        if kind == "jito":
            p.dot(ex - sx * 4, y + 22, 20)
            p.poly([(ex - 52, y - 66), (ex + 52, y - 66), (ex + 52, y - 6), (ex - 52, y - 6)], SKIN, 0)
            p.line([(ex - 50, y - 6), (ex + 50, y - 6)], 12)
        else:
            p.dot(ex + sx * 6, y + 6, 24)
            p.dot(ex + sx * 6 - 8, y - 4, 7, WHITE)
        if lash:
            p.line([(ex + sx * 40, y - 40), (ex + sx * 62, y - 58)], 9)


def brows(p, kind, color, thick, gap=100):
    for sx in (-1, 1):
        ex = HX + sx * gap
        if kind == "surprise":
            pts = bez((ex - 42, 290), (ex, 258), (ex + 42, 290))
        elif kind == "jito":
            pts = [(ex - 44, 322 if sx < 0 else 312), (ex + 44, 312 if sx < 0 else 322)]
        else:
            pts = bez((ex - 42, 316), (ex, 300), (ex + 42, 316))
        p.line(pts, thick, color)


def cheeks(p):
    for sx in (-1, 1):
        for k in range(3):
            x = HX + sx * 175 + k * 16 - 16
            p.line([(x + 8, 470), (x - 8, 500)], 6, (235, 100, 110))


def kai(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 12)
    # 肩（パーカー）
    p.poly([(HX - 260, 1000), (HX - 210, 600), (HX + 210, 600), (HX + 260, 1000)], ORANGE)
    p.poly(bez((HX - 160, 600), (HX, 720), (HX + 160, 600), 16), ORANGE_D, 10)
    for sx in (-1, 1):
        p.line([(HX + sx * 50, 690), (HX + sx * 56, 830)], 9)
    # ヘッドホン（首）
    p.line(arc(HX, 640, 200, 60, 200, 340), 34)
    p.line(arc(HX, 640, 200, 60, 200, 340), 16, ORANGE)
    p.ell(HX, HY, RX, RY, SKIN)
    # 耳
    for sx in (-1, 1):
        p.ell(HX + sx * (RX - 6), 430, 34, 44, SKIN)
    p.ell(HX, HY, RX - 14, RY - 14, SKIN, 0)
    # 髪（紺・トゲトゲ＋アンテナ毛）
    top = arc(HX, HY - 6, RX + 14, RY + 10, 188, 352)
    bangs = [(HX + 262, 360), (HX + 230, 250), (HX + 170, 300), (HX + 120, 200), (HX + 60, 270), (HX, 190),
             (HX - 60, 266), (HX - 130, 196), (HX - 170, 290), (HX - 236, 250), (HX - 266, 360)]
    p.poly(top + bangs, NAVY)
    p.poly(bez((HX - 30, 140), (HX - 10, 10), (HX + 100, 0), 12) + bez((HX + 100, 0), (HX + 40, 60), (HX + 40, 136), 12), NAVY)
    brows(p, kind, NAVY, 20)
    eyes(p, kind, blink)
    cheeks(p)
    mouth_shape(p, HX, 545, kind, m, 1.9, 12)
    return p.done()


def mina(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 12)
    p.poly(arc(HX, HY - 10, RX + 40, RY + 30, 180, 360) + [(HX + RX + 34, 650), (HX - RX - 34, 650)], BLACKH)
    p.poly([(HX - 250, 1000), (HX - 200, 610), (HX + 200, 610), (HX + 250, 1000)], MINT)
    p.poly([(HX, 650), (HX - 100, 620), (HX - 120, 720)], WHITE, 10)
    p.poly([(HX, 650), (HX + 100, 620), (HX + 120, 720)], WHITE, 10)
    p.ell(HX, HY, RX - 10, RY, SKIN)
    p.poly(arc(HX, HY - 10, RX + 30, RY + 20, 198, 342) + [(HX + 236, 290), (HX - 236, 290)], BLACKH)
    for sx in (-1, 1):
        p.poly([(HX + sx * 236, 280), (HX + sx * 296, 300), (HX + sx * 300, 650), (HX + sx * 252, 630)], BLACKH)
    hx, hy = HX + 150, 255
    p.poly([(hx - 56, hy + 28), (hx - 18, hy - 22), (hx + 18, hy - 22), (hx + 56, hy + 28)], MINT, 9)
    p.ell(hx + 8, hy - 44, 18, 14, WHITE, 7)
    p.ell(hx + 32, hy - 68, 12, 10, WHITE, 6)
    for sx in (-1, 1):
        p.ell(HX + sx * 100, 400, 82, 80, (236, 246, 250), 0)
    brows(p, kind, BLACKH, 11)
    eyes(p, kind, blink, lash=True)
    for sx in (-1, 1):
        p.ell(HX + sx * 100, 400, 82, 80, None, 10, NAVY)
    p.line(bez((HX - 20, 394), (HX, 380), (HX + 20, 394)), 9, NAVY)
    cheeks(p)
    mouth_shape(p, HX, 545, kind, m, 1.8, 12)
    return p.done()


EXPRS = ["normal", "surprise", "happy", "jito"]
