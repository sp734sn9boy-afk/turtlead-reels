# 案C「ゆる線画スタンプ」：黒い線＋1人1色だけ（カイ＝オレンジ／ミナ＝ミント）。点の目。3頭身の全身
# LINEスタンプにそのまま使える記号的な絵。全部コードで描く
from pen3 import *

W0, H0 = 700, 1100
HX, HY, HR = 350, 330, 225
PALE = (255, 244, 234)


def eyes(p, kind, blink, y=350, gap=80, r=17):
    for sx in (-1, 1):
        ex = HX + sx * gap
        if blink and kind != "happy":
            p.line([(ex - 22, y), (ex + 22, y)], 10)
        elif kind == "normal":
            p.dot(ex, y, r)
        elif kind == "surprise":
            p.ell(ex, y - 4, 30, 34, WHITE, 9)
            p.dot(ex, y - 2, 8)
        elif kind == "happy":
            p.line(bez((ex - 24, y + 8), (ex, y - 24), (ex + 24, y + 8)), 10)
        else:  # jito
            p.line([(ex - 26, y - 4), (ex + 26, y - 4)], 10)
            p.dot(ex, y + 6, 10)
    for sx in (-1, 1):
        for k in range(3):  # 斜線のほっぺ
            x = HX + sx * 140 + k * 14 - 14
            p.line([(x + 6, 400), (x - 6, 424)], 5, (240, 110, 120))


def body(p, color, kind_mina):
    # 足
    for sx in (-1, 1):
        p.poly(rrect(HX + sx * 58 - 26, 860, HX + sx * 58 + 26, 1030, 20), PALE)
        p.poly(rrect(HX + sx * 66 - 46, 1010, HX + sx * 66 + 46, 1060, 24), INK, 0)
    if kind_mina:
        p.poly([(HX - 130, 760), (HX + 130, 760), (HX + 160, 900), (HX - 160, 900)], WHITE)  # スカート
        for x in (-80, 0, 80):
            p.line([(HX + x * 0.7, 770), (HX + x, 895)], 7)
    else:
        p.poly(rrect(HX - 140, 760, HX + 140, 880, 24), WHITE)  # 短パン
        p.line([(HX, 800), (HX, 880)], 8)
    # 胴（パーカー／カーディガン）
    tor = [(HX - 120, 540), (HX + 120, 540), (HX + 150, 800), (HX - 150, 800)]
    p.poly(tor, color)
    # 腕
    for sx in (-1, 1):
        p.poly([(HX + sx * 118, 556), (HX + sx * 175, 690), (HX + sx * 140, 720), (HX + sx * 100, 620)], color)
        p.ell(HX + sx * 168, 720, 30, 30, PALE)


def kai(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 11)
    body(p, ORANGE, False)
    p.line([(HX - 40, 600), (HX - 46, 680)], 8)
    p.line([(HX + 40, 600), (HX + 46, 680)], 8)
    p.ell(HX, HY, HR, HR - 10, PALE)
    # 髪：黒ベタのツンツン＋アンテナ毛
    top = arc(HX, HY - 6, HR + 10, HR, 190, 350)
    bangs = [(HX + 205, 290), (HX + 160, 210), (HX + 120, 270), (HX + 60, 200), (HX + 20, 262), (HX - 40, 196),
             (HX - 80, 266), (HX - 140, 214), (HX - 170, 290), (HX - 214, 300)]
    p.poly(top + bangs, INK)
    p.poly(bez((HX - 20, 120), (HX, 20), (HX + 80, 10), 12) + bez((HX + 80, 10), (HX + 30, 70), (HX + 30, 118), 12), INK)
    # ヘッドホン（首にかける＝記号）
    p.line(arc(HX, 600, 140, 46, 200, 340), 26)
    p.line(arc(HX, 600, 140, 46, 200, 340), 12, ORANGE)
    for sx in (-1, 1):
        p.ell(HX + sx * 132, 596, 40, 44, ORANGE)
        p.ell(HX + sx * 132, 596, 16, 20, INK, 0)
    eyes(p, kind, blink)
    mouth_shape(p, HX, 440, kind, m, 1.3, 10)
    return p.done()


def mina(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 11)
    back = arc(HX, HY - 4, HR + 34, HR + 20, 180, 360) + [(HX + HR + 30, 520), (HX - HR - 30, 520)]
    p.poly(back, INK)
    body(p, MINT, True)
    p.poly([(HX, 560), (HX - 60, 545), (HX - 70, 600)], WHITE, 8)
    p.poly([(HX, 560), (HX + 60, 545), (HX + 70, 600)], WHITE, 8)
    p.ell(HX, HY, HR - 6, HR - 10, PALE)
    p.poly(arc(HX, HY - 4, HR + 24, HR + 14, 195, 345) + [(HX + 205, 270), (HX - 205, 270)], INK)
    for sx in (-1, 1):
        p.poly([(HX + sx * 200, 260), (HX + sx * 250, 270), (HX + sx * 252, 520), (HX + sx * 214, 500)], INK)
    # ヘアピン（ミントの桜島）
    hx, hy = HX + 120, 240
    p.poly([(hx - 44, hy + 22), (hx - 14, hy - 18), (hx + 14, hy - 18), (hx + 44, hy + 22)], MINT, 8)
    p.ell(hx + 6, hy - 36, 14, 11, WHITE, 6)
    eyes(p, kind, blink, r=15)
    for sx in (-1, 1):
        p.ell(HX + sx * 80, 350, 50, 46, None, 9)
    p.line(bez((HX - 30, 346), (HX, 334), (HX + 30, 346)), 8)
    mouth_shape(p, HX, 440, kind, m, 1.3, 10)
    return p.done()


EXPRS = ["normal", "surprise", "happy", "jito"]
