"""月別集計（日付ごとに金額を手で入れている表）と日報を照らし合わせ、漏れを探す。

使い方: python check_missing.py 月別集計.xlsx 日報フォルダ 出力.xlsx
- 月別集計: 各月のシートの B列=日付、I列から右=その日の売上1件ずつ（色は種類）。
- 日報: build_summary.py と同じ読み方（契約日・契約金額）。
- 同じ金額で、日付がいちばん近いもの同士を1対1で組み合わせる（60日以内）。
"""
import json
import datetime as dt
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

sys.path.insert(0, os.path.dirname(__file__))
from build_summary import read_nippo, to_date  # noqa: E402

FN = "游ゴシック"
HEAD = PatternFill("solid", fgColor="1F4E78")
RED = PatternFill("solid", fgColor="F8CBAD")
YEL = PatternFill("solid", fgColor="FFF2CC")
GRN = PatternFill("solid", fgColor="E2EFDA")
thin = Side(style="thin", color="BFBFBF")
BD = Border(left=thin, right=thin, top=thin, bottom=thin)
YEN = '#,##0;-#,##0;"-"'
MAXDAYS = 60
# 代表に確認して「漏れではない」と分かったもの（月別集計の日付, 金額）: 理由
from build_summary import SKIP_BOOKS  # noqa: E402
# 今期の始まり（決算は1月末）。今の号の日報で年が去年のまま残った契約日を、今期として読み替えるのに使う
FY_START = dt.date(2026, 2, 1)

KNOWN = {
    # 2/1の前期繰越33万円は、日報「2026前期繰越」に入れたので、ここには置かない
}
# 日報側の確認済み（冊子・エリア, 会社名, 金額）→ 理由。
# お客さまの名前を含むので、リポジトリには入れず、環境変数 KNOWN_NIPPO_JSON のファイルから読む
# 形式: [["冊子・エリア", "会社名", 金額, "理由"], ...]
KNOWN_NIPPO = {}
if os.environ.get("KNOWN_NIPPO_JSON") and os.path.exists(os.environ["KNOWN_NIPPO_JSON"]):
    KNOWN_NIPPO = {(bk, co, amt): why for bk, co, amt, why in json.load(open(os.environ["KNOWN_NIPPO_JSON"], encoding="utf-8"))}


def color_name(cell):
    c = cell.font.color if cell.font else None
    if c is None:
        return "黒"
    if c.type == "rgb" and c.rgb and str(c.rgb).upper() not in ("FF000000", "00000000"):
        return {"FF92D050": "緑", "FFFF0000": "赤", "FF0070C0": "青", "FF00B0F0": "水色", "FF7030A0": "紫", "FFFFC000": "オレンジ"}.get(str(c.rgb).upper(), f"色({c.rgb})")
    if c.type == "theme" and c.theme not in (None, 1):
        return f"色つき(テーマ{c.theme})"
    return "黒"


def read_shuukei(path):
    vals = openpyxl.load_workbook(path, data_only=True)
    fmts = openpyxl.load_workbook(path)
    out = []
    for ws in vals.worksheets:
        wf = fmts[ws.title]
        for r in range(4, 40):
            d = to_date(ws.cell(r, 2).value)
            if not d:
                continue
            for c in range(9, 40):
                v = ws.cell(r, c).value
                if isinstance(v, (int, float)) and v:
                    out.append(dict(date=d, amount=v, color=color_name(wf.cell(r, c)), sheet=ws.title, cell=ws.cell(r, c).coordinate))
    return out


def main(shuukei, folder, out):
    a = read_shuukei(shuukei)
    issues = []
    b = []
    files = sorted((f, d) for d in folder.split(os.pathsep) if d for f in os.listdir(d))
    for f, d in files:
        if f.endswith(".xlsx") and "売上まとめ" not in f and "契約一覧" not in f and not f.startswith("★") and f[:-5] not in SKIP_BOOKS:
            rows = read_nippo(os.path.join(d, f), issues, FY_START)
            if rows:
                b += [x for x in rows if x["amount"]]
    lo = min(x["date"] for x in a)
    hi = max(x["date"] for x in a)
    # 組み合わせ：日付の差が小さい順に1対1で決める
    pairs = []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x["amount"] == y["amount"] and y["date"]:
                diff = abs((x["date"] - y["date"]).days)
                if diff <= MAXDAYS:
                    pairs.append((diff, i, j))
    pairs.sort()
    ua, ub, match = set(), set(), {}
    # 1回目：日付の差が7日以内のものだけ先に組む（離れた日付の組み合わせは、合計の照合のあとで）
    for diff, i, j in pairs:
        if diff > 7:
            break
        if i not in ua and j not in ub:
            ua.add(i)
            ub.add(j)
            match[i] = (j, diff)

    # 2回目：月別集計の1件が、日報の2〜4件の合計になっているもの（同じ日から前後7日・同じ冊子）
    from itertools import combinations
    combo = {}
    for i, x in enumerate(a):
        if i in match or (x["date"], x["amount"]) in KNOWN:
            continue
        near = [j for j, y in enumerate(b) if j not in ub and y["date"] and abs((x["date"] - y["date"]).days) <= 7 and y["amount"] < x["amount"]]
        found = None
        for k in (2, 3, 4):
            for js in combinations(near, k):
                if len({b[j]["book"] for j in js}) == 1 and sum(b[j]["amount"] for j in js) == x["amount"]:
                    found = js
                    break
            if found:
                break
        if found:
            combo[i] = found
            ub.update(found)

    # 3回目：日報の1件が、月別集計の2〜4件（同じ日）に分けて入っているもの（前後7日）
    split = {}
    for j, y in enumerate(b):
        if j in ub or not y["date"]:
            continue
        near = [i for i, x in enumerate(a) if i not in match and i not in combo and i not in split
                and (x["date"], x["amount"]) not in KNOWN and abs((x["date"] - y["date"]).days) <= 7 and x["amount"] < y["amount"]]
        found = None
        for k in (2, 3, 4):
            for is_ in combinations(near, k):
                if len({a[i]["date"] for i in is_}) == 1 and sum(a[i]["amount"] for i in is_) == y["amount"]:
                    found = is_
                    break
            if found:
                break
        if found:
            for i in found:
                split[i] = (j, found)
            ub.add(j)

    # 4回目：残りを、日付の差が8〜60日のものまで広げて組む
    for diff, i, j in pairs:
        if diff > 7 and i not in ua and i not in combo and i not in split and j not in ub:
            ua.add(i)
            ub.add(j)
            match[i] = (j, diff)

    wb = openpyxl.Workbook()

    def sheet(title, heads, widths, first=False):
        ws = wb.active if first else wb.create_sheet(title)
        ws.title = title
        for k, (h, w) in enumerate(zip(heads, widths), 1):
            c = ws.cell(3, k, h)
            c.font = Font(name=FN, bold=True, color="FFFFFF")
            c.fill = HEAD
            c.border = BD
            c.alignment = Alignment(horizontal="center", wrap_text=True)
            ws.column_dimensions[c.column_letter].width = w
        ws.freeze_panes = "A4"
        return ws

    def row(ws, r, vals, fmts=(), fill=None):
        for k, v in enumerate(vals, 1):
            c = ws.cell(r, k, v)
            c.font = Font(name=FN)
            c.border = BD
            if fill:
                c.fill = fill
        for k, f in fmts:
            ws.cell(r, k).number_format = f

    # 1) 月別集計にあるのに日報にない
    ws1 = sheet("①集計にあって日報にない", ["月別集計の日付", "金額", "文字の色", "シート・セル", "日報の候補（同じ金額・日付は離れている）"], [14, 12, 14, 14, 70], first=True)
    ws1["A1"] = "① 月別集計に入っているのに、日報に見つからない売上（日報への入れ忘れ、または契約日の入れ間違いの可能性）"
    r = 4
    known_rows = []
    for i, x in enumerate(a):
        if i in match or i in combo or i in split:
            continue
        if (x["date"], x["amount"]) in KNOWN:
            known_rows.append((x, KNOWN[(x["date"], x["amount"])]))
            continue
        cands = [y for y in b if y["amount"] == x["amount"]]
        cand = "、".join(f"{y['book']} {y['company']}（契約日{y['date']:%Y/%m/%d}）" if y["date"] else f"{y['book']} {y['company']}（契約日なし）" for y in cands[:4]) or "同じ金額の行が日報にありません"
        row(ws1, r, [x["date"], x["amount"], x["color"], f"{x['sheet']} {x['cell']}", cand], [(1, "yyyy/m/d"), (2, YEN)], RED)
        r += 1
    n1 = r - 4

    # 2) 日報にあるのに月別集計にない（集計の期間内の契約日のもの）
    ws2 = sheet("②日報にあって集計にない", ["契約日", "冊子・エリア", "会社名", "金額", "入金日", "メモ"], [12, 24, 28, 12, 12, 40])
    ws2["A1"] = f"② 日報に入っているのに、月別集計に見つからない売上（契約日が{lo:%Y/%m/%d}〜{hi:%Y/%m/%d}のもの・契約日なしのもの）"
    r = 4
    for j, y in enumerate(b):
        if j in ub:
            continue
        old_year = False
        if y["date"] and not (lo <= y["date"] <= hi):
            # 「済」の付いていない新しい号で、契約日が今期より前 → 去年の日報をコピーして年が残っている可能性
            if y["date"] < lo and "済" not in y["book"]:
                old_year = True
            else:
                continue
        if (y["book"], y["company"], y["amount"]) in KNOWN_NIPPO:
            known_rows.append(({"date": y["date"], "amount": y["amount"], "sheet": "日報", "cell": f"{y['book']} {y['company']}"},
                               KNOWN_NIPPO[(y["book"], y["company"], y["amount"])]))
            continue
        memo = "契約日が入っていません" if not y["date"] else ("契約日の年が去年のまま？（コピー元の年が残っているかも）" if old_year else "")
        row(ws2, r, [y["date"], y["book"], y["company"], y["amount"], y["paid_date"], memo], [(1, "yyyy/m/d"), (4, YEN), (5, "yyyy/m/d")], YEL if not y["date"] else RED)
        r += 1
    n2 = r - 4

    # 3) 一致したもの（日付のずれつき）
    ws3 = sheet("③一致したもの", ["月別集計の日付", "金額", "文字の色", "日報の契約日", "ずれ（日）", "冊子・エリア", "会社名"], [14, 12, 14, 12, 9, 24, 28])
    ws3["A1"] = "③ 両方にあったもの（日付が7日以上ずれているものは黄色）"
    r = 4
    for i, x in enumerate(a):
        if i not in match:
            continue
        j, diff = match[i]
        y = b[j]
        row(ws3, r, [x["date"], x["amount"], x["color"], y["date"], diff, y["book"], y["company"]], [(1, "yyyy/m/d"), (2, YEN), (4, "yyyy/m/d")], YEL if diff >= 7 else GRN)
        r += 1
    for i, js in combo.items():
        x = a[i]
        ys = [b[j] for j in js]
        row(ws3, r, [x["date"], x["amount"], x["color"], ys[0]["date"], max(abs((x["date"] - y["date"]).days) for y in ys), ys[0]["book"],
                     "＋".join(f"{y['company']} {y['amount']:,.0f}円" for y in ys) + "（合計で一致）"], [(1, "yyyy/m/d"), (2, YEN), (4, "yyyy/m/d")], GRN)
        r += 1
    for i, (j, is_) in split.items():
        if i != is_[0]:
            continue
        x, y = a[i], b[j]
        row(ws3, r, [x["date"], sum(a[k]["amount"] for k in is_), x["color"], y["date"], abs((x["date"] - y["date"]).days), y["book"],
                     f"{y['company']}（月別集計では" + "＋".join(f"{a[k]['amount']:,.0f}円" for k in is_) + "に分けて入っている）"],
            [(1, "yyyy/m/d"), (2, YEN), (4, "yyyy/m/d")], GRN)
        r += 1
    n3 = r - 4

    ws4 = sheet("④確認済み", ["月別集計の日付", "金額", "シート・セル", "理由"], [14, 12, 14, 80])
    ws4["A1"] = "④ 代表に確認して、漏れではないと分かったもの"
    for k, (x, why) in enumerate(known_rows):
        row(ws4, 4 + k, [x["date"], x["amount"], f"{x['sheet']} {x['cell']}", why], [(1, "yyyy/m/d"), (2, YEN)], GRN)
    for ws in (ws1, ws2, ws3, ws4):
        ws["A1"].font = Font(name=FN, bold=True, size=12)
    ws1["A2"] = f"月別集計 {len(a)}件 ／ 日報 {len(b)}件 → 一致 {n3}件、①集計だけ {n1}件、②日報だけ {n2}件　（同じ金額で、日付が{MAXDAYS}日以内のものを同じ売上とみなしています）"
    ws1["A2"].font = Font(name=FN, color="595959")
    wb.save(out)
    print(dict(shuukei=len(a), nippo=len(b), match=n3, only_shuukei=n1, only_nippo=n2,
               only_shuukei_amount=sum(x["amount"] for i, x in enumerate(a) if i not in match and i not in combo and i not in split) - sum(x["amount"] for x, _ in known_rows if x["sheet"] != "日報")))


if __name__ == "__main__":
    main(*sys.argv[1:4])
