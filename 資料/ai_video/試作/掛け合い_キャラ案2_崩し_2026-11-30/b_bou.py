# 案2「でか頭・棒人間」：頭が体の2倍、点の目が離れている、手足はただの棒、口は黒い穴
# 驚くと顔がタテに伸びて、口がアゴより下まで落ちる（低予算ギャグアニメ調）
from pen import *

LW = 10
expr_list = ["normal", "surprise", "happy", "flat"]


def P(seed):
    return Pen(H=1100, oy=100, lw=LW, wob=2.5, jag=0, seed=seed)


def hole(p, cx, cy, rx, ry, n=24):
    p.ell(cx, cy, rx, ry, OL, n=n)


def mouth(p, cx, cy, kind, m):
    if kind == "surprise":
        rx, ry = [(16, 22), (34, 70), (46, 140)][m]
        hole(p, cx, cy + ry, rx, ry)
        return
    if m == 0:
        if kind == "happy":
            p.line([(cx - 36, cy - 6), (cx + 10, cy + 8), (cx + 40, cy - 16)])
        elif kind == "smile":
            p.arc(cx, cy - 16, 30, 24, 20, 160)
        elif kind == "flat":
            p.line([(cx + 30, cy), (cx + 56, cy)])
        elif kind == "trouble":
            p.line([(cx - 34, cy + 8), (cx - 12, cy - 8), (cx + 12, cy + 8), (cx + 34, cy - 8)], step=0)
        else:
            p.line([(cx - 14, cy), (cx + 14, cy)])
        return
    if kind in ("happy", "smile"):
        w, h = (26, 22) if m == 1 else (40, 40)
        p.shape([(cx - w, cy - 8), (cx + w, cy - 8)] + Pen.ellpts(cx, cy - 8, w, h, 0, 180, 12)[1:], OL)
    elif kind == "flat":
        hole(p, cx + 42, cy + 2, 12 if m == 1 else 20, 8 if m == 1 else 16)
    else:
        hole(p, cx, cy + 4, 16 if m == 1 else 24, 12 if m == 1 else 26)


def body(p, color, arms, legs=((270, 760, 258, 925), (330, 760, 344, 925)), skirt=False):
    for x0, y0, x1, y1 in legs:
        p.line([(x0, y0), (x1, y1)])
        p.line([(x1, y1), (x1 + (-26 if x1 < 300 else 26), y1 + 4)])
    for a in arms:
        p.line(a)
    p.line([(300, 560), (300, 600)])
    if skirt:
        p.shape([(252, 590), (348, 590), (392, 790), (208, 790)], color)
    else:
        p.shape([(252, 590), (348, 590), (372, 765), (228, 765)], color)


def kai(expr="normal", mouth_open=0, seed=0):
    p = P(seed)
    hx, hy, rx, ry = 300, 330, 272, 228
    arms = {
        "normal": [[(258, 615), (205, 700), (200, 770)], [(342, 615), (395, 700), (400, 770)]],
        "surprise": [[(258, 615), (60, 600)], [(342, 615), (540, 600)]],
        "happy": [[(258, 615), (190, 680), (238, 730)], [(342, 615), (410, 680), (362, 730)]],
        "flat": [[(258, 615), (262, 700), (278, 770)], [(342, 615), (338, 700), (322, 770)]],
    }[expr]
    legs = ((270, 760, 200, 925), (330, 760, 400, 925)) if expr == "surprise" else ((270, 760, 258, 925), (330, 760, 344, 925))
    body(p, KAI, arms, legs)
    if expr == "surprise":
        hx, hy, rx, ry = 300, 300, 222, 286
    p.ell(hx, hy, rx, ry, SKIN, n=44)
    # 髪：上にのせただけの黒いかたまり＋大きいトゲ3本
    t = hy - ry
    k = 1.0 if expr != "surprise" else 1.3
    hair = Pen.ellpts(hx, hy, rx * 1.02, ry * 1.02, 196, 344, 14)
    pk = [(hx + rx * 0.62, t + 30 - 70 * k), (hx + rx * 0.35, t + 40), (hx + 0.05 * rx, t - 80 * k),
          (hx - rx * 0.28, t + 36), (hx - rx * 0.58, t + 20 - 60 * k)]
    bottom = [(hx + rx * 0.98, hy - ry * 0.32), (hx + rx * 0.5, hy - ry * 0.46), (hx, hy - ry * 0.40), (hx - rx * 0.5, hy - ry * 0.46), (hx - rx * 0.98, hy - ry * 0.32)]
    p.shape(hair[:7] + [hair[7]] + pk + hair[8:] + bottom, HAIR) if False else p.shape(hair[:4] + [pk[4], hair[5], pk[3], pk[2], pk[1], hair[9], pk[0]] + hair[11:] + bottom, HAIR)
    p.line([(hx + 10, t - 70 * k), (hx + 50, t - 120 * k), (hx + 80, t - 120 * k)])
    p.ell(hx + 94, t - 122 * k, 16, 16, YEL, n=12)
    L, R = (172, 335), (428, 335)  # 目がものすごく離れている
    if expr == "normal":
        p.dot(*L, 11); p.dot(*R, 11)
        p.ell(150, 400, 30, 16, CHEEK, outline=False); p.ell(450, 400, 30, 16, CHEEK, outline=False)
        mouth(p, 300, 430, "normal", mouth_open)
    elif expr == "surprise":
        p.ell(196, 260, 58, 58, WHITE); p.ell(404, 260, 58, 58, WHITE)
        p.dot(196, 260, 6); p.dot(404, 260, 6)
        mouth(p, 300, 360, "surprise", mouth_open)
        bang(p, 520, 120, 90, 14); bang(p, 560, 150, 70, 22)
    elif expr == "happy":  # ドヤ：目が「ー」、片まゆだけ上がる、鼻の穴がふくらむ
        p.line([(130, 342), (214, 336)]); p.line([(386, 336), (470, 342)])
        p.line([(132, 290), (210, 284)]); p.line([(390, 270), (430, 246), (470, 262)], step=0)
        p.ell(300, 380, 20, 15, SKIN, n=16)
        p.dot(290, 384, 5); p.dot(310, 384, 5)
        mouth(p, 300, 440, "happy", mouth_open)
        star(p, 60, 150, 30)
    else:  # 困り
        p.line([(140, 300), (200, 280)]); p.line([(400, 280), (460, 300)])
        p.dot(176, 340, 8); p.dot(424, 340, 8)
        for k2 in range(6):
            x = 200 + k2 * 40
            p.line([(x, 205), (x, 250)], color=BLUE)
        mouth(p, 300, 440, "trouble", mouth_open)
        sweat(p, 520, 230, 30)
    return p.out()


def mina(expr="normal", mouth_open=0, seed=0):
    p = P(seed + 5)
    hx, hy, rx, ry = 300, 340, 250, 222
    arms = {
        "normal": [[(258, 615), (220, 700), (214, 770)], [(342, 615), (380, 700), (386, 770)]],
        "surprise": [[(258, 615), (140, 560), (110, 470)], [(342, 615), (460, 560), (490, 470)]],
        "happy": [[(258, 615), (214, 700), (210, 770)], [(342, 615), (450, 560), (500, 450)]],
        "flat": [[(258, 615), (360, 690)], [(342, 615), (240, 690)]],  # 腕組み
    }[expr]
    if expr == "surprise":
        hx, hy, rx, ry = 300, 310, 210, 280
    # 後ろ髪（おかっぱのヘルメット）
    p.shape([(hx - rx - 26, hy + ry * 0.55)] + Pen.ellpts(hx, hy, rx + 26, ry + 24, 180, 360, 20)[1:-1] + [(hx + rx + 26, hy + ry * 0.55)], HAIR)
    body(p, MINA, [] if expr == "flat" else arms, skirt=True)
    p.shape([(272, 590), (300, 640), (328, 590)], WHITE, lw=8)
    p.ell(hx, hy, rx, ry, SKIN, n=44)
    # 前髪（まっすぐ切りそろえ）
    by = hy - ry * 0.42
    p.shape(Pen.ellpts(hx, hy, rx * 1.06, ry * 1.08, 182, 358, 18) + [(hx + rx * 1.0, by), (hx - rx * 1.0, by)], HAIR)
    p.shape([(hx + 90, by - 60), (hx + 170, by - 80), (hx + 176, by - 54), (hx + 96, by - 34)], YEL, lw=8)
    if expr == "flat":
        for a in arms:
            p.line(a)
    L, R = (190, 345), (410, 345)
    if expr == "normal":
        p.dot(*L, 12); p.dot(*R, 12)
        p.line([(L[0] - 14, L[1] - 6), (L[0] - 32, L[1] - 10)]); p.line([(R[0] + 14, R[1] - 6), (R[0] + 32, R[1] - 10)])
        p.ell(160, 410, 30, 16, CHEEK, outline=False); p.ell(440, 410, 30, 16, CHEEK, outline=False)
        mouth(p, 300, 440, "normal", mouth_open)
    elif expr == "surprise":
        p.ell(205, 280, 54, 54, WHITE); p.ell(395, 280, 54, 54, WHITE)
        p.dot(205, 280, 6); p.dot(395, 280, 6)
        mouth(p, 300, 370, "surprise", mouth_open)
        bang(p, 70, 120, 80, -14)
    elif expr == "happy":
        p.arc(L[0], L[1] + 12, 30, 26, 200, 340); p.arc(R[0], R[1] + 12, 30, 26, 200, 340)
        p.ell(160, 410, 30, 16, CHEEK, outline=False); p.ell(440, 410, 30, 16, CHEEK, outline=False)
        mouth(p, 300, 440, "smile", mouth_open)
    else:  # ジト目
        p.line([(146, 345), (230, 345)]); p.line([(370, 345), (454, 345)])
        p.shape([(170, 345)] + Pen.ellpts(190, 345, 20, 16, 0, 180, 8)[1:] + [(210, 345)], OL, lw=6)
        p.shape([(390, 345)] + Pen.ellpts(410, 345, 20, 16, 0, 180, 8)[1:] + [(430, 345)], OL, lw=6)
        mouth(p, 300, 440, "flat", mouth_open)
    return p.out()


if __name__ == "__main__":
    from PIL import Image
    sh = Image.new("RGB", (2400, 2200), (250, 246, 236))
    for i, e in enumerate(expr_list):
        k = kai(e, i % 3); sh.paste(k, (600 * i, 0), k)
        m = mina(e, i % 3); sh.paste(m, (600 * i, 1100), m)
    sh.save("/tmp/claude-0/-home-user-turtlead-reels/dc061bd9-c4a7-597d-9b15-9f5eefe4b0df/scratchpad/b_test.jpg")
