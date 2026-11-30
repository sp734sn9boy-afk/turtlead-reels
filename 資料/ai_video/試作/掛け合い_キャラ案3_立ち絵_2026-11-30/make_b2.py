# 案B改：立ち絵・表情4×2・口パク・冒頭コマ・会話コマ・シルエット → 比較シート「キャラ案3B改_比較.png」
import os, textwrap
from PIL import Image, ImageDraw
import b2_anime as b
from frames import opening, talk, font, F_BOLD, F_ROUND, fit

os.chdir(os.path.dirname(os.path.abspath(__file__)))
BG = (255, 250, 238)
EX = ["normal", "surprise", "happy", "jito"]
JP = {"normal": "ふつう", "surprise": "驚き（サムネ用）", "happy": "笑顔", "jito": "ジト目"}
HEAD = {"kai": (230, 60, 1030, 1060), "mina": (1330, 160, 2230, 1160)}


def face(who, kind, m=0, blink=False):
    kw = {who: (kind, m, blink)}
    return b.draw(**kw).crop(HEAD[who]).resize((400, int(400 * (HEAD[who][3] - HEAD[who][1]) / (HEAD[who][2] - HEAD[who][0]))), Image.LANCZOS)


# 立ち絵
t = Image.new("RGB", (1600, 1200), BG)
p = b.draw().resize((1600, 1200), Image.LANCZOS)
t.paste(p, (0, 0), p)
t.save("案B改_立ち絵.png")

# 表情4×2＋口パク
h = Image.new("RGB", (1760, 1500), BG)
d = ImageDraw.Draw(h)
for r, who in enumerate(("kai", "mina")):
    for c, k in enumerate(EX):
        sp = face(who, k, 1 if k in ("surprise", "happy") else 0)
        h.paste(sp, (c * 440 + 20, r * 560), sp)
        d.text((c * 440 + 220, r * 560 + 528), ("カイ " if who == "kai" else "ミナ ") + JP[k], font=font(F_BOLD, 32), fill=(60, 50, 50), anchor="mm")
d.text((20, 1140), "口パク（閉じ・半開き・大きく）と目パチ：目と口だけ差し替え（もと絵は1枚のまま）", font=font(F_BOLD, 34), fill=(200, 80, 40))
for i, (m, bl) in enumerate(((0, False), (1, False), (2, False), (0, True))):
    for j, who in enumerate(("kai", "mina")):
        sp = face(who, "normal", m, bl).resize((200, 250), Image.LANCZOS)
        h.paste(sp, (i * 440 + 20 + j * 210, 1200), sp)
h.save("案B改_表情と口パク.png")

# 冒頭コマ・会話コマ
k_sur = b.one("kai", kai=("surprise", 2, False)).crop((120, 0, 1180, 1250))
opening(k_sur, 980, 790, 2010).save("案B改_冒頭コマ.png")
pair = b.draw(mina=("happy", 2, False)).crop((0, 0, 2400, 1600))
pair = pair.resize((1000, 667), Image.LANCZOS)
talk(None, None, by=1920, pair=pair).save("案B改_会話コマ.png")

# シルエット（黒い影）＋小さいアイコン
s = Image.new("RGB", (1600, 900), (255, 255, 255))
ds = ImageDraw.Draw(s)
for i, who in enumerate(("kai", "mina")):
    sp = b.one(who)
    a = sp.split()[3].point(lambda v: 255 if v > 100 else 0)
    blk = Image.new("RGBA", sp.size, (30, 30, 30, 255))
    blk.putalpha(a)
    blk = fit(blk, 700)
    s.paste(blk, (i * 800 + 400 - blk.width // 2, 40), blk)
    ds.text((i * 800 + 400, 800), "カイ（ヘッドホン＋1本毛）" if who == "kai" else "ミナ（ボブ＋ピン）", font=font(F_BOLD, 40), fill=(60, 50, 50), anchor="mm")
s.save("案B改_シルエット.png")
icons = Image.new("RGB", (600, 180), (255, 255, 255))
for i, (who, k) in enumerate((("kai", "normal"), ("mina", "normal"), ("kai", "happy"), ("mina", "happy"))):
    sp = face(who, k).resize((120, 150), Image.LANCZOS)
    icons.paste(sp, (20 + i * 145, 15), sp)
icons.save("案B改_小アイコン.png")

# 比較シート
SW = 2400
sh = Image.new("RGB", (SW, 3360), (255, 255, 255))
d = ImageDraw.Draw(sh)
d.text((60, 50), "カイとミナ 案B改（AI立ち絵1枚を固定＋目と口だけ差し替え）", font=font(F_ROUND, 76), fill=(30, 30, 40))
d.text((60, 160), "カイ＝オレンジのヘッドホン（頭）＋大きな1本毛／ミナ＝太いミントの丸メガネ＋ボブ＋桜島ピン　2026-11-30", font=font(F_BOLD, 40), fill=(90, 80, 80))
def head(y, s_, col=(40, 120, 200)):
    d.rectangle((0, y, SW, y + 80), fill=col)
    d.text((40, y + 40), s_, font=font(F_ROUND, 48), fill=(255, 255, 255), anchor="lm")
head(250, "立ち絵（もと絵はこの1枚だけ）／シルエット確認")
sh.paste(Image.open("案B改_立ち絵.png").resize((1200, 900), Image.LANCZOS), (20, 350))
sh.paste(Image.open("案B改_シルエット.png").resize((1120, 630), Image.LANCZOS), (1250, 350))
sh.paste(Image.open("案B改_小アイコン.png"), (1250, 1010))
d.text((1870, 1100), "← スマホの小さいアイコンでも\n　 ヘッドホンとメガネで見分けがつく", font=font(F_BOLD, 30), fill=(60, 50, 50), anchor="lm")
head(1270, "表情4つ×2人・口パク・目パチ（全部同じもと絵から）")
sh.paste(Image.open("案B改_表情と口パク.png").resize((1320, 1125), Image.LANCZOS), (20, 1370))
sh.paste(Image.open("案B改_冒頭コマ.png").resize((500, 889), Image.LANCZOS), (1370, 1370))
sh.paste(Image.open("案B改_会話コマ.png").resize((500, 889), Image.LANCZOS), (1890, 1370))
d.text((1620, 2290), "冒頭コマ", font=font(F_BOLD, 34), fill=(90, 80, 80), anchor="mm")
d.text((2140, 2290), "会話コマ", font=font(F_BOLD, 34), fill=(90, 80, 80), anchor="mm")
head(2580, "直した点と残った弱点", (200, 70, 90))
fixes = [
    "直した点：①表情は「ふつう」の1枚から目・口だけ差し替え（別人にならない） ②カイのヘッドホンを頭に・1本毛を大きく",
    "③ミナのメガネを太いミントのふちに・桜島ピン ④驚き顔は白目に小さな黒目＋汗＋青い線で大げさに",
    "残った弱点：①影だけだとヘッドホンが髪にうもれ、カイは1本毛で見分ける形（ヘッドホンの形は出ない）",
    "②まゆは髪にかかるので動かしていない ③メガネ・ピンはコードで重ねたので線が少しくっきり ④絵柄は今どきアニメ寄り",
]
for i, line in enumerate(fixes):
    d.text((50, 2690 + i * 70), line, font=font(F_BOLD, 38), fill=(40, 30, 40))
d.text((50, 3010), "画像：もと絵はCanvaのAI画像生成で1回だけ作成（media MAHcYLMKwqQ・追加費用なし）。目・口・メガネ・ピンはコードで描画（b2_anime.py）。", font=font(F_BOLD, 32), fill=(110, 100, 100))
d.text((50, 3065), "毎日の動画は b2_anime.draw(kai=(表情, 口, 目パチ), mina=(...)) を呼ぶだけ。AIで作り直さないので顔は毎回同じ。", font=font(F_BOLD, 32), fill=(110, 100, 100))
sh = sh.crop((0, 0, SW, 3150))
sh.save("キャラ案3B改_比較.png")
print("ok", sh.size)
