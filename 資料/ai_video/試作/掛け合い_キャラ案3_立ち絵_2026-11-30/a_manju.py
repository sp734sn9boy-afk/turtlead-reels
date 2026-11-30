# 案A「まんじゅう頭」：ゆっくり解説と同じ“顔だけ”の1頭身。えりだけ服の色を見せる
# 全部コードで描く → 毎日まったく同じ顔。目パチ（blink）と口パク（m=0/1/2）と表情4つ
from pen3 import *

W0, H0 = 900, 900
CX, CY, RX, RY = 450, 470, 320, 285


def face_base(p, kind, blink, eye_dy=0, lash=False, small=False):
    ey = 500 + eye_dy
    for sx in (-1, 1):
        ex = CX + sx * 125
        if blink and kind != "happy":
            p.line(bez((ex - 40, ey), (ex, ey + 18), (ex + 40, ey)), 13)
            continue
        if kind == "normal":
            rx, ry = (30, 44) if small else (34, 48)
            p.ell(ex, ey, rx, ry, INK, 0)
            p.dot(ex - 10, ey - 16, 13, WHITE)
            p.dot(ex + 10, ey + 18, 6, WHITE)
            if lash:
                p.line([(ex + sx * 30, ey - 34), (ex + sx * 50, ey - 50)], 9)
        elif kind == "surprise":
            p.ell(ex, ey - 6, 48, 58, WHITE, 11)
            p.dot(ex, ey - 2, 15)
        elif kind == "happy":
            p.line(bez((ex - 40, ey + 12), (ex, ey - 40), (ex + 40, ey + 12)), 14)
        elif kind == "jito":
            p.ell(ex, ey + 8, 34, 30, INK, 0)
            p.poly([(ex - 50, ey - 30), (ex + 50, ey - 30), (ex + 50, ey + 6), (ex - 50, ey + 6)], SKIN, 0)
            p.line([(ex - 42, ey + 4), (ex + 42, ey + 4)], 12)
    # ほっぺ
    for sx in (-1, 1):
        p.ell(CX + sx * 205, 600, 52, 30, BLUSH, 0)


def brows(p, kind, thick, color):
    for sx in (-1, 1):
        ex = CX + sx * 125
        if kind == "surprise":
            pts = bez((ex - 36, 400), (ex, 372), (ex + 36, 400))
        elif kind == "jito":
            pts = [(ex - 38, 430 if sx < 0 else 418), (ex + 38, 418 if sx < 0 else 430)]
        elif kind == "happy":
            pts = bez((ex - 34, 420), (ex, 404), (ex + 34, 420))
        else:
            pts = bez((ex - 34, 424), (ex, 412), (ex + 34, 424))
        p.line(pts, thick, color)


def kai(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 12)
    # えり（オレンジのパーカー）
    p.poly(arc(450, 905, 300, 150, 180, 360), ORANGE)
    for sx in (-1, 1):
        p.line([(450 + sx * 60, 800), (450 + sx * 70, 880)], 10)
        p.ell(450 + sx * 70, 885, 11, 11, WHITE, 8)
    # ヘッドホン（バンド）
    band = arc(CX, CY - 10, RX + 42, RY + 52, 192, 348)
    p.line(band, 46)
    p.line(band, 26, ORANGE)
    # 顔
    p.ell(CX, CY, RX, RY, SKIN)
    # 髪（紺・ツンツン前髪＋てっぺんの1本毛）
    top = arc(CX, CY - 8, RX + 14, RY + 14, 196, 344)
    bangs = [(CX + 300, 400), (CX + 230, 300), (CX + 190, 372), (CX + 110, 286), (CX + 60, 360),
             (CX - 20, 280), (CX - 70, 362), (CX - 150, 290), (CX - 190, 380), (CX - 250, 320), (CX - 300, 410)]
    hair = top + bangs
    p.poly(hair, NAVY)
    # てっぺんの1本毛（アンテナ）
    tuft = bez((CX - 30, 196), (CX - 10, 60), (CX + 90, 40), 14) + bez((CX + 90, 40), (CX + 30, 110), (CX + 40, 196), 14)
    p.poly(tuft, NAVY)
    p.poly(arc(CX, CY - 8, RX + 14, RY + 14, 250, 290, 10) + [(CX + 30, 260), (CX - 30, 260)], NAVY, 0)
    p.line(arc(CX, CY - 8, RX + 14, RY + 14, 196, 344), 12)
    # ヘッドホン（耳）
    for sx in (-1, 1):
        x = CX + sx * (RX + 12)
        p.poly(rrect(x - 46, 400, x + 46, 590, 40), ORANGE)
        p.poly(rrect(x - 20 + sx * 22, 430, x + 20 + sx * 22, 560, 18), ORANGE_D, 0)
    brows(p, kind, 16, NAVY)
    face_base(p, kind, blink)
    mouth_shape(p, CX, 650, kind, m, 2.4, 13)
    if kind == "surprise":
        for x, y in ((CX + 330, 250), (CX + 380, 330)):
            pass
    return p.done()


def mina(kind="normal", m=0, blink=False):
    p = Pen(W0, H0, 12)
    # 後ろ髪（ボブ）
    back = arc(CX, CY - 10, RX + 52, RY + 40, 180, 360) + [(CX + RX + 46, 770), (CX + RX - 10, 800), (CX - RX + 10, 800), (CX - RX - 46, 770)]
    p.poly(back, BLACKH)
    # えり（ミントのカーディガン＋白えり）
    p.poly(arc(450, 905, 290, 140, 180, 360), MINT)
    p.poly([(450, 790), (360, 770), (330, 830), (450, 850)], WHITE, 10)
    p.poly([(450, 790), (540, 770), (570, 830), (450, 850)], WHITE, 10)
    # 顔
    p.ell(CX, CY, RX - 10, RY, SKIN)
    # ぱっつん前髪
    top = arc(CX, CY - 10, RX + 30, RY + 26, 200, 340)
    p.poly(top + [(CX + 262, 375), (CX - 262, 375)], BLACKH)
    p.line(arc(CX, CY - 10, RX + 30, RY + 26, 200, 340), 12)
    # 横の髪（顔のふちを隠す）
    for sx in (-1, 1):
        x0 = CX + sx * 262
        side = [(x0 + sx * 10, 370), (x0 + sx * 70, 380), (x0 + sx * 76, 760), (x0 + sx * 34, 744), (x0 + sx * 4, 600)]
        p.poly(side, BLACKH, 0)
        p.line([(x0 + sx * 4, 600), (x0 + sx * 34, 744)], 10)
    # ヘアピン（ミントの桜島：鹿児島らしさをひとつだけ）
    hx, hy = CX + 180, 320
    p.poly([(hx - 70, hy + 36), (hx - 22, hy - 28), (hx + 22, hy - 28), (hx + 70, hy + 36)], MINT, 10)
    p.ell(hx + 8, hy - 54, 22, 17, WHITE, 8)
    p.ell(hx + 36, hy - 82, 15, 12, WHITE, 7)
    for sx in (-1, 1):
        p.ell(CX + sx * 125, 500, 78, 72, (236, 246, 250), 0)
    brows(p, kind, 10, BLACKH)
    face_base(p, kind, blink, lash=True, small=True)
    # 丸メガネ（ミナの記号）
    for sx in (-1, 1):
        p.ell(CX + sx * 125, 500, 78, 72, None, 10, NAVY)
    p.line(bez((CX - 47, 494), (CX, 478), (CX + 47, 494)), 9, NAVY)
    mouth_shape(p, CX, 650, kind, m, 2.2, 13)
    return p.done()


EXPRS = ["normal", "surprise", "happy", "jito"]
