# 案1「ズレ顔らくがき」：ガタガタの線・目の大きさが左右ちがう・パーツが片方にずれる・2頭身
# 驚くと目と口が顔からはみ出して「顔が崩壊」する
from pen import *

LW = 10
expr_list = ["normal", "surprise", "happy", "flat"]


def P(seed):
    return Pen(lw=LW, wob=4, jag=4.5, seed=seed)


def mouth(p, cx, cy, kind, m):
    if kind == "surprise":
        rx, ry = [(22, 30), (42, 72), (62, 128)][m]
        p.ell(cx, cy + ry * 0.6, rx, ry, MOUTH, n=14)
        p.ell(cx + 4, cy + ry * 1.15, rx * 0.55, ry * 0.3, TONGUE, n=10, outline=False)
        return
    if m == 0:
        if kind == "happy":
            p.line([(cx - 40, cy + 6), (cx, cy + 16), (cx + 46, cy - 14)])
        elif kind == "flat":
            p.line([(cx - 10, cy), (cx + 40, cy + 2)])
        elif kind == "trouble":
            p.line([(cx - 40, cy + 4), (cx - 20, cy - 8), (cx, cy + 6), (cx + 20, cy - 8), (cx + 40, cy + 4)], step=0)
        else:
            p.line([(cx - 28, cy - 4), (cx - 4, cy + 10), (cx + 24, cy - 2)])
        return
    if kind in ("happy", "normal"):
        w, h = (34, 26) if m == 1 else (52, 52)
        pts = [(cx - w, cy - 6), (cx + w, cy - 10)] + Pen.ellpts(cx, cy - 8, w, h, 0, 180, 9)[1:]
        p.shape(pts, MOUTH)
        p.ell(cx + 6, cy + h * 0.55, w * 0.5, h * 0.3, TONGUE, n=10, outline=False)
        if kind == "happy" and m == 2:
            p.shape([(cx - w + 8, cy - 6), (cx + w - 8, cy - 10), (cx + w - 14, cy + 8), (cx - w + 12, cy + 10)], WHITE, lw=6)
    else:  # flat / trouble：横長でゆがんだ口
        w, h = (30, 18) if m == 1 else (46, 34)
        p.ell(cx + 14, cy + 6, w, h, MOUTH, n=11, rot=-8)


# ---------------- カイ ----------------
def kai(expr="normal", mouth_open=0, seed=0):
    p = P(seed)
    hx, hy, rx, ry = 300, 320, 215, 190
    if expr == "surprise":
        rx, ry = 200, 205  # 顔がタテにのびる
    # 体（小さいパーカー）・半ズボン・足
    p.tube([(250, 830), (244, 925)], 18, SKIN)
    p.tube([(370, 830), (378, 925)], 18, SKIN)
    p.ell(232, 938, 40, 22, HAIR, n=12)
    p.ell(392, 938, 40, 22, HAIR, n=12)
    p.shape([(215, 755), (405, 755), (402, 838), (318, 838), (310, 805), (300, 838), (218, 838)], HAIR)
    arms = {
        "normal": ([(245, 530), (195, 620), (186, 700)], [(375, 530), (428, 615), (436, 690)]),
        "surprise": ([(245, 530), (150, 450), (100, 345)], [(375, 530), (470, 450), (520, 345)]),
        "happy": ([(245, 530), (180, 610), (232, 660)], [(375, 530), (465, 505), (486, 430)]),
        "flat": ([(245, 530), (205, 630), (210, 705)], [(375, 530), (476, 470), (470, 330)]),
    }[expr]
    for a in arms:
        p.tube(a, 17, KAI)
    p.shape([(242, 490), (378, 490), (420, 772), (200, 772)], KAI, step=40)
    p.line([(310, 520), (310, 770)])
    p.shape([(250, 680), (370, 680), (380, 735), (242, 735)], KAI)  # ポケット
    hands = [arms[0][-1], arms[1][-1]]
    for i, (x, y) in enumerate(hands):
        if expr == "flat" and i == 1:
            continue
        p.ell(x, y, 25, 23, SKIN, n=10)
    if expr == "happy":  # 親指
        p.tube([(492, 418), (500, 372)], 9, SKIN)
    if expr == "surprise":  # ひらいた指
        for (x, y), s in ((hands[0], -1), (hands[1], 1)):
            for k in range(3):
                a = math.radians(-90 + s * (k - 1) * 35)
                p.line([(x + 22 * math.cos(a), y + 22 * math.sin(a)), (x + 46 * math.cos(a), y + 46 * math.sin(a))])
    # 頭
    p.ell(hx, hy, rx, ry, SKIN, n=13)
    # 髪（ふぞろいなツンツン）
    rad = [1.02, 1.32, 1.06, 1.40, 1.02, 1.30, 1.08, 1.36, 1.0]
    if expr == "surprise":
        rad = [r * 1.12 for r in rad]  # 髪が逆立つ
    hair = []
    for i, a in enumerate(range(195, 346, 150 // 8)):
        t = math.radians(a)
        hair.append((hx + rx * rad[i] * math.cos(t), hy + ry * rad[i] * math.sin(t)))
    for i, a in enumerate(range(345, 194, -25)):
        t = math.radians(a)
        rr = 0.52 if i % 2 else 0.66
        hair.append((hx + rx * rr * math.cos(t) * 1.25, hy + ry * rr * math.sin(t)))
    p.shape(hair, HAIR)
    top = hy - ry * 1.0
    p.line([(hx - 10, top + 20), (hx + 10, top - 50), (hx + 60, top - 80)])  # アホ毛
    p.ell(hx + 72, top - 88, 17, 17, YEL, n=9)
    # 顔のパーツ（右下にずれて、左右の目の大きさがちがう）
    L, R = (240, 335), (390, 352)
    mx, my = 330, 440
    if expr == "normal":
        p.dot(*L, 31); p.dot(L[0] - 10, L[1] - 11, 9, WHITE)
        p.dot(*R, 15); p.dot(R[0] - 4, R[1] - 5, 4, WHITE)
        p.line([(208, 282), (268, 276)]); p.line([(368, 315), (410, 304)])
        p.line([(326, 372), (312, 398), (334, 404)], step=0)
        cheeks(p, [(196, 418), (430, 428)])
        mouth(p, mx, my, "normal", mouth_open)
    elif expr == "surprise":
        # 目が顔からはみ出す
        p.ell(222, 300, 78, 86, WHITE, n=14)
        p.ell(410, 318, 52, 60, WHITE, n=12)
        p.dot(232, 292, 8); p.dot(404, 330, 6)
        for (x, y, r) in ((222, 300, 78), (410, 318, 52)):
            for k in range(5):
                a = math.radians(-150 + k * 30)
                p.line([(x + (r + 18) * math.cos(a), y + (r + 22) * math.sin(a)), (x + (r + 42) * math.cos(a), y + (r + 48) * math.sin(a))])
        mouth(p, 318, 420, "surprise", mouth_open)
        sweat(p, 520, 230, 18); sweat(p, 90, 260, 14)
        bang(p, 540, 140, 80, 12)
    elif expr == "happy":  # ドヤ顔：鼻がでかくなる
        p.line([(200, 336), (272, 322)]); p.line([(362, 352), (412, 344)])
        p.line([(198, 262), (240, 238), (276, 256)], step=0); p.line([(358, 290), (390, 262), (420, 276)], step=0)
        p.shape([(330, 340), (290, 432), (372, 428)], SKIN)
        p.dot(316, 422, 6); p.dot(348, 420, 6)
        for k in range(3):
            p.line([(270 - k * 6, 404 + k * 18), (232 - k * 10, 404 + k * 22)])
        cheeks(p, [(190, 410), (436, 424)])
        mouth(p, 340, 470, "happy", mouth_open)
        star(p, 470, 170, 34)
    else:  # 困り：ハの字まゆ・小さい目・青ざめ線
        p.line([(200, 300), (262, 276)]); p.line([(372, 296), (420, 318)])
        p.dot(240, 338, 12); p.dot(392, 352, 7)
        for k in range(5):
            x = 230 + k * 36
            p.line([(x, 222 + (k % 2) * 8), (x, 268 + (k % 2) * 8)], color=BLUE)
        cheeks(p, [(196, 418), (430, 428)])
        mouth(p, mx, my, "trouble", mouth_open)
        sweat(p, 470, 260, 24)
        p.ell(470, 330, 25, 23, SKIN, n=10)  # 頭をかく手
    return p.out()


# ---------------- ミナ ----------------
def mina(expr="normal", mouth_open=0, seed=0):
    p = P(seed + 7)
    hx, hy, rx, ry = 300, 340, 200, 182
    if expr == "surprise":
        rx, ry = 188, 198
    # 後ろ髪（ボブ）
    back = [(70, 560), (58, 330)] + Pen.ellpts(hx, 330, 242, 215, 180, 360, 10)[1:-1] + [(542, 330), (530, 560), (420, 548), (300, 560), (180, 548)]
    p.shape(back, HAIR)
    # 足・スカート
    p.tube([(255, 850), (252, 930)], 17, SKIN)
    p.tube([(350, 850), (354, 930)], 17, SKIN)
    p.ell(240, 942, 36, 20, HAIR, n=12)
    p.ell(366, 942, 36, 20, HAIR, n=12)
    p.shape([(212, 765), (392, 765), (432, 860), (172, 860)], HAIR)
    arms = {
        "normal": ([(248, 545), (205, 640), (200, 710)], [(358, 545), (402, 640), (408, 710)]),
        "surprise": ([(248, 545), (150, 520), (108, 410)], [(358, 545), (455, 520), (492, 410)]),
        "happy": ([(248, 545), (205, 640), (200, 710)], [(358, 545), (452, 488), (476, 400)]),
        "flat": ([(248, 545), (205, 640), (200, 710)], [(358, 545), (470, 470)]),
    }[expr]
    for a in arms:
        p.tube(a, 16, MINA)
    p.shape([(240, 505), (362, 505), (410, 780), (192, 780)], MINA, step=40)
    p.shape([(262, 505), (302, 590), (340, 505)], WHITE, lw=8)
    for y in (620, 680, 740):
        p.dot(302, y, 7, OL)
    hands = [arms[0][-1], arms[1][-1]]
    if expr == "flat":
        hands = hands[:1]
    for (x, y) in hands:
        p.ell(x, y, 23, 22, SKIN, n=10)
    if expr == "happy":
        p.tube([(482, 392), (494, 348)], 8, SKIN)  # 人さし指
    # 頭
    p.ell(hx, hy, rx, ry, SKIN, n=13)
    # 前髪（ぱっつん・ギザギザ）
    bang_pts = Pen.ellpts(hx, hy, rx * 1.1, ry * 1.12, 185, 355, 9)
    edge = []
    for i in range(9):
        x = 512 - i * 53
        edge.append((x, 262 + (14 if i % 2 else -4)))
    p.shape(bang_pts + edge, HAIR)
    p.shape([(400, 200), (470, 178), (478, 202), (408, 226)], YEL, lw=8)  # ヘアピン
    L, R = (262, 365), (372, 354)  # 左が小さく右が大きい（カイと逆）
    mx, my = 318, 455
    if expr == "normal":
        p.dot(*L, 15); p.dot(L[0] - 4, L[1] - 5, 4, WHITE)
        p.dot(*R, 25); p.dot(R[0] - 8, R[1] - 9, 7, WHITE)
        p.line([(L[0] - 14, L[1] - 6), (L[0] - 30, L[1] - 12)]); p.line([(R[0] + 22, R[1] - 8), (R[0] + 42, R[1] - 16)])
        p.dot(320, 406, 6)
        cheeks(p, [(212, 420), (432, 412)])
        mouth(p, mx, my, "normal", mouth_open)
    elif expr == "surprise":
        p.ell(245, 330, 56, 64, WHITE, n=12)
        p.ell(392, 322, 76, 84, WHITE, n=14)
        p.dot(250, 340, 7); p.dot(386, 312, 8)
        mouth(p, 314, 432, "surprise", mouth_open)
        sweat(p, 92, 250, 16); bang(p, 520, 150, 76, 10)
    elif expr == "happy":
        p.arc(L[0], L[1] + 8, 22, 18, 200, 340); p.arc(R[0], R[1] + 10, 34, 28, 200, 340)
        cheeks(p, [(212, 420), (432, 412)])
        mouth(p, mx, my, "happy", mouth_open)
    else:  # ジト目
        p.line([(220, 352), (300, 356)]); p.line([(330, 340), (420, 336)])
        p.shape([(232, 356)] + Pen.ellpts(262, 356, 22, 18, 0, 180, 8)[1:] + [(284, 356)], OL, lw=6)
        p.shape([(348, 340)] + Pen.ellpts(374, 340, 26, 20, 0, 180, 8)[1:] + [(400, 340)], OL, lw=6)
        p.line([(232, 310), (296, 316)]); p.line([(336, 300), (414, 296)])
        mouth(p, 330, 452, "flat", mouth_open)
        # ツッコミの手刀（頭より手前に描く）
        p.tube([(470, 470), (515, 360)], 16, MINA)
        x, y = 520, 330
        p.shape([(x - 26, y + 22), (x - 30, y - 60), (x + 4, y - 78), (x + 30, y - 12), (x + 22, y + 26)], SKIN)
        for k in range(3):
            p.line([(x + 44, y - 70 + k * 30), (x + 74, y - 80 + k * 30)])
    return p.out()


if __name__ == "__main__":
    from PIL import Image
    sh = Image.new("RGB", (2400, 2000), (250, 246, 236))
    for i, e in enumerate(expr_list):
        sh.paste(kai(e, i % 3), (600 * i, 0), kai(e, i % 3))
        m = mina(e, i % 3)
        sh.paste(m, (600 * i, 1000), m)
    sh.save("/tmp/claude-0/-home-user-turtlead-reels/dc061bd9-c4a7-597d-9b15-9f5eefe4b0df/scratchpad/a_test.jpg")
