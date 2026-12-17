"""日報（売上管理表）と「月額・顧問の契約一覧」から、売上まとめの Excel を作る。

使い方: python build_summary.py 日報のフォルダ 出力.xlsx [年度の始まり YYYY-MM] [今日 YYYY-MM-DD]
- フォルダの中の .xlsx のうち「売上管理表」シートがあるものを日報として読む。
- ファイル名に「契約一覧」が入っているものは、月額・顧問の契約一覧として読む。
- 売上の日付は「契約日」。月額・顧問は、料金がかかる月の1日の売上として数える。
"""
import datetime as dt
import glob
import os
import re
import sys
from collections import defaultdict

# フォルダに入っているが、去年発行した号の日報（今年の売上に数えない）。2026-12-09 代表確認
SKIP_BOOKS = {"2026指宿済", "2026南九州済", "2026伊佐湧水済", "マイホームvol4済"}

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

TYPES = ["マイタウンガイド", "マイホームガイド", "マイタウンジョブ", "HP制作", "HP月額", "AI顧問", "名刺・チラシ・その他", "前期からの繰越"]
MONTHLY = {"HP月額", "AI顧問"}
FN = "游ゴシック"
HEAD = PatternFill("solid", fgColor="1F4E78")
SUB = PatternFill("solid", fgColor="DDEBF7")
WARN = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="BFBFBF")
BD = Border(left=thin, right=thin, top=thin, bottom=thin)
YEN = '#,##0;-#,##0;"-"'
WD = "月火水木金土日"


def font(b=False, c="000000", s=11):
    return Font(name=FN, bold=b, color=c, size=s)


def to_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and 30000 < v < 60000:
        return (dt.datetime(1899, 12, 30) + dt.timedelta(days=int(v))).date()
    return None


def num(v):
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        s = re.sub(r"[,，円¥\s]", "", v)
        try:
            return float(s)
        except ValueError:
            return None
    return None


def type_of(fname, c3):
    n = fname + " " + str(c3 or "")
    if "繰越" in fname:
        return "前期からの繰越"
    if "マイホーム" in fname:
        return "マイホームガイド"
    if "ジョブ" in fname:
        return "マイタウンジョブ"
    if "ホームページ" in fname:
        return "HP制作"
    if "AI顧問" in fname:
        return "AI顧問"
    if "チラシ" in fname or "名刺" in fname:
        return "名刺・チラシ・その他"
    if "マイタウン" in n or "ガイド" in n:
        return "マイタウンガイド"
    return "マイタウンガイド"


def month_start(d):
    return dt.date(d.year, d.month, 1)


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return dt.date(d.year + y, m + 1, 1)


def parse_month(v):
    d = to_date(v)
    if d:
        return month_start(d)
    if isinstance(v, str):
        m = re.match(r"\s*(\d{4})\D+(\d{1,2})", v)
        if m:
            return dt.date(int(m.group(1)), int(m.group(2)), 1)
    return None


def read_nippo(path, issues, fy_start=None):
    name = os.path.splitext(os.path.basename(path))[0]
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    if "売上管理表" not in wb.sheetnames:
        return None
    ws = wb["売上管理表"]
    rows = list(ws.iter_rows(min_row=1, max_row=70, max_col=16, values_only=True))
    kind = type_of(name, rows[2][2] if len(rows) > 2 else None)
    out = []
    for r in rows[8:70]:
        r = list(r) + [None] * (16 - len(r))
        company = (str(r[4]).strip() if r[4] else "")
        amount = num(r[7]) or 0
        paid = num(r[14]) or 0
        if not company and not amount and not paid:
            continue
        d = to_date(r[5])
        # 今の号の日報は去年の行をコピーして使うので、年が去年のまま残ることがある。
        # 代表は月日だけ見ているので、「済」でも「繰越」でもない冊子では今期の日付として読み替える。
        if d and fy_start and d < fy_start and "済" not in name and "繰越" not in name:
            nd = d
            while nd < fy_start:
                try:
                    nd = nd.replace(year=nd.year + 1)
                except ValueError:  # 2/29
                    nd = nd.replace(year=nd.year + 1, day=28)
            issues.append((f"{name} の No.{r[0]}（{company or '会社名なし'}）",
                           f"契約日の年が{d.year}年のままだったので、{nd:%Y/%m/%d}として数えました"))
            d = nd
        rec = dict(date=d, kind=kind, book=name, company=company or "（会社名なし）", amount=amount,
                   paid_date=to_date(r[13]), paid=paid, no=r[0], note=str(r[10] or ""))
        out.append(rec)
        where = f"{name} の No.{r[0]}（{rec['company']}）"
        if d is None:
            issues.append((where, "契約日が入っていない（または日付になっていない）ので、売上の月に入りません"))
        if amount == 0 and paid:
            issues.append((where, f"契約金額が0円なのに入金{paid:,.0f}円が入っています"))
        if not company:
            issues.append((where, "会社名がありません"))
    return out


def read_contracts(path, issues, fy_start, fy_end):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.worksheets[0]
    out = []
    for r in ws.iter_rows(min_row=5, values_only=True):
        if not r or not r[0]:
            continue
        company, kind, fee, start, end = r[0], r[1], num(r[2]), parse_month(r[3]), parse_month(r[4])
        where = f"月額・顧問の契約一覧（{company}）"
        if kind not in MONTHLY:
            issues.append((where, "種類が「HP月額」か「AI顧問」になっていません"))
            continue
        if not fee:
            issues.append((where, "月額が入っていません"))
            continue
        if not start:
            issues.append((where, "料金がかかる最初の月が入っていません（公開したら入れてください）"))
            continue
        m = start
        last = end or fy_end
        while m <= last and m <= fy_end:
            if m >= fy_start:
                out.append(dict(date=m, kind=kind, book="月額・顧問の契約一覧", company=company, amount=fee,
                                paid_date=None, paid=None, no="", note=f"{m.month}月分"))
            m = add_months(m, 1)
    return out


def hdr(ws, row, labels, widths=None):
    for j, h in enumerate(labels, 1):
        c = ws.cell(row, j, h)
        c.font = font(True, "FFFFFF")
        c.fill = HEAD
        c.border = BD
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if widths:
            ws.column_dimensions[L(j)].width = widths[j - 1]
    ws.row_dimensions[row].height = 32


def put(ws, r, c, v, fmt=None, bold=False, fill=None):
    cell = ws.cell(r, c, v)
    cell.font = font(bold)
    cell.border = BD
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    return cell


def build(src_dir, out_path, fy_start, today):
    fy_end = add_months(fy_start, 11)
    issues = []
    recs = []
    books = []
    contracts_found = False
    # 日報のフォルダはいくつでも（「:」でつなぐ）。2027年の号の日報も、契約日で今期に入るものは数える。
    paths = sorted(p for d in src_dir.split(os.pathsep) if d for p in glob.glob(os.path.join(d, "*.xlsx")))
    for p in paths:
        base = os.path.basename(p)
        if base.startswith("~$") or "売上まとめ" in base or os.path.splitext(base)[0] in SKIP_BOOKS:
            continue
        if "契約一覧" in base:
            recs += read_contracts(p, issues, fy_start, fy_end)
            contracts_found = True
            continue
        try:
            rows = read_nippo(p, issues, fy_start)
        except Exception as e:  # 壊れたファイルなどは飛ばして知らせる
            issues.append((base, f"読めませんでした（{e}）"))
            continue
        if rows is None:
            continue
        books.append((os.path.splitext(base)[0], type_of(base, None), rows))
        recs += rows
    if not contracts_found:
        issues.append(("月額・顧問の契約一覧", "ファイルが見つからないので、HP月額・AI顧問の毎月の売上が入っていません"))

    # 同じ会社・同じ金額・同じ契約日が別の冊子にある → 二重に数えていないか確認
    seen = defaultdict(list)
    for r in recs:
        if r["date"] and r["book"] != "月額・顧問の契約一覧" and r["amount"]:
            seen[(r["company"], r["amount"], r["date"])].append(r["book"])
    # 代表が「両方とも正しい」と確かめたものは、外のJSON（OK_DUPLICATES_JSON：[[会社, 金額, "YYYY-MM-DD"], ...]）に置いて出さない
    ok = set()
    if os.environ.get("OK_DUPLICATES_JSON") and os.path.exists(os.environ["OK_DUPLICATES_JSON"]):
        import json
        ok = {(c, float(a), str(d)) for c, a, d in json.load(open(os.environ["OK_DUPLICATES_JSON"], encoding="utf-8"))}
    for (co, am, d), bk in seen.items():
        if len(set(bk)) > 1 and (co, float(am), d.isoformat()) not in ok:
            issues.append(("、".join(sorted(set(bk))), f"{co} {am:,.0f}円（契約日{d:%Y/%m/%d}）が両方に入っています。二重に数えていないか確認してください"))
    for r in recs:
        if r["date"] and r["book"] != "月額・顧問の契約一覧" and r["date"] > today + dt.timedelta(days=31):
            issues.append((f"{r['book']}（{r['company']}）", f"契約日が先の日付（{r['date']:%Y/%m/%d}）になっています"))

    def month_key(d):
        if d is None:
            return "日付なし"
        if d < fy_start:
            return "前"
        if d > add_months(fy_end, 1) - dt.timedelta(days=1):
            return "後"
        return month_start(d)

    months = [add_months(fy_start, i) for i in range(12)]
    agg = defaultdict(float)
    cnt = defaultdict(int)
    for r in recs:
        k = month_key(r["date"])
        agg[(k, r["kind"])] += r["amount"]
        if r["amount"]:
            cnt[k] += 1

    wb = openpyxl.Workbook()
    # ---- まとめ ----
    ws = wb.active
    ws.title = "まとめ"
    ws["A1"] = f"売上まとめ（{fy_start:%Y年%m月}〜{fy_end:%Y年%m月}）"
    ws["A1"].font = font(True, s=14)
    ws["A2"] = f"最終更新：{dt.datetime.now():%Y/%m/%d %H:%M}　日報から自動で作っています。この表には書き込まないでください（毎朝作り直します）。"
    ws["A2"].font = font(c="595959")
    cur = month_start(today)
    cur_total = sum(agg[(cur, t)] for t in TYPES)
    unpaid = sum(r["amount"] - (r["paid"] or 0) for r in recs
                 if r["book"] != "月額・顧問の契約一覧" and r["date"] and r["amount"] - (r["paid"] or 0) > 0)
    hp_active = sorted({r["company"] for r in recs if r["kind"] == "HP月額" and r["date"] == cur})
    put(ws, 4, 1, f"{cur.month}月の売上累計", bold=True, fill=SUB)
    put(ws, 4, 2, cur_total, YEN, bold=True)
    put(ws, 5, 1, "未入金（日報の残金額の合計）", bold=True, fill=SUB)
    put(ws, 5, 2, unpaid, YEN, bold=True)
    put(ws, 6, 1, f"HP月額の契約（{cur.month}月に料金がかかる数）", bold=True, fill=SUB)
    put(ws, 6, 2, f"{len(hp_active)}社（目標：2028年1月に14社）", bold=True)
    put(ws, 7, 1, "確認してほしいこと", bold=True, fill=WARN)
    put(ws, 7, 2, f"{len(issues)}件 →「確認してほしいこと」シート", bold=True)
    labels = ["月"] + TYPES + ["合計", "うち毎月入る売上", "件数"]
    hdr(ws, 9, labels, [30, 15, 15, 15, 13, 13, 13, 15, 14, 14, 15, 8])
    r0 = 10
    keys = (["前"] if any(k == "前" for (k, _) in agg) else []) + months + (["後"] if any(k == "後" for (k, _) in agg) else []) + (["日付なし"] if any(k == "日付なし" for (k, _) in agg) else [])
    for i, k in enumerate(keys):
        r = r0 + i
        label = {"前": f"{fy_start:%Y年%m月}より前の契約日", "後": f"{fy_end:%Y年%m月}より後の契約日", "日付なし": "契約日なし（要確認）"}.get(k) if isinstance(k, str) else f"{k:%Y年%m月}"
        put(ws, r, 1, label, bold=(k == cur), fill=(SUB if k == cur else (WARN if isinstance(k, str) else None)))
        tot = 0
        for j, t in enumerate(TYPES):
            v = agg[(k, t)]
            tot += v
            put(ws, r, 2 + j, v, YEN)
        put(ws, r, 2 + len(TYPES), tot, YEN, bold=True, fill=SUB)
        put(ws, r, 3 + len(TYPES), sum(agg[(k, t)] for t in MONTHLY), YEN, fill=SUB)
        put(ws, r, 4 + len(TYPES), cnt[k])
    rt = r0 + len(keys)
    put(ws, rt, 1, "年度の合計（この期間の契約日）", bold=True, fill=SUB)
    for j, t in enumerate(TYPES):
        put(ws, rt, 2 + j, sum(agg[(m, t)] for m in months), YEN, bold=True, fill=SUB)
    put(ws, rt, 2 + len(TYPES), sum(agg[(m, t)] for m in months for t in TYPES), YEN, bold=True, fill=SUB)
    put(ws, rt, 3 + len(TYPES), sum(agg[(m, t)] for m in months for t in MONTHLY), YEN, bold=True, fill=SUB)
    put(ws, rt, 4 + len(TYPES), sum(cnt[m] for m in months), bold=True, fill=SUB)
    ws.freeze_panes = "B10"
    ws.cell(rt + 2, 1, "※「うち毎月入る売上」＝HP月額・AI顧問。毎月決まって入る売上なので、この数字が毎月増えているかを見ます。").font = font(c="595959")
    ws.cell(rt + 3, 1, "※ HP月額・AI顧問は、料金がかかる月（例：1月分）の売上として数えています。入金はその翌月末です。").font = font(c="595959")

    # ---- 冊子別 ----
    bs = wb.create_sheet("冊子・エリア別")
    bs["A1"] = "冊子・エリア別（1冊ごとの売上）"
    bs["A1"].font = font(True, s=14)
    hdr(bs, 3, ["種類", "冊子・エリア", "件数", "売上合計", "入金済み", "未入金", "いちばん新しい契約日"], [18, 28, 8, 14, 14, 14, 16])
    r = 4
    order = {t: i for i, t in enumerate(TYPES)}
    for name, kind, rows in sorted(books, key=lambda b: (order.get(b[1], 99), b[0])):
        amt = sum(x["amount"] for x in rows)
        paid = sum(x["paid"] or 0 for x in rows)
        dates = [x["date"] for x in rows if x["date"]]
        put(bs, r, 1, kind)
        put(bs, r, 2, name)
        put(bs, r, 3, sum(1 for x in rows if x["amount"]))
        put(bs, r, 4, amt, YEN, bold=True)
        put(bs, r, 5, paid, YEN)
        put(bs, r, 6, amt - paid, YEN, fill=(WARN if amt - paid > 0 else None))
        put(bs, r, 7, max(dates) if dates else None, "yyyy/m/d")
        r += 1
    bs.freeze_panes = "A4"
    bs.auto_filter.ref = f"A3:G{r-1}"

    # ---- 日別（月ごと） ----
    for m in months:
        if m > cur:
            break
        ds = wb.create_sheet(f"日別{m.month}月")
        ds["A1"] = f"{m:%Y年%m月} 日別の売上と累計"
        ds["A1"].font = font(True, s=14)
        hdr(ds, 3, ["日付", "曜日", "売上", "売上累計", "件数", "件数累計"] + TYPES, [10, 6, 12, 13, 7, 8] + [13] * len(TYPES))
        day = m
        r = 4
        acc = 0
        accn = 0
        while day.month == m.month:
            todays = [x for x in recs if x["date"] == day]
            s = sum(x["amount"] for x in todays)
            n = sum(1 for x in todays if x["amount"])
            acc += s
            accn += n
            put(ds, r, 1, day, "m/d")
            wcell = put(ds, r, 2, WD[day.weekday()])
            if day.weekday() == 6:
                wcell.font = font(c="C00000")
            elif day.weekday() == 5:
                wcell.font = font(c="0070C0")
            put(ds, r, 3, s, YEN)
            put(ds, r, 4, acc, YEN, bold=True)
            put(ds, r, 5, n)
            put(ds, r, 6, accn)
            for j, t in enumerate(TYPES):
                put(ds, r, 7 + j, sum(x["amount"] for x in todays if x["kind"] == t), YEN)
            r += 1
            day += dt.timedelta(days=1)
        put(ds, r, 1, "合計", bold=True, fill=SUB)
        put(ds, r, 3, acc, YEN, bold=True, fill=SUB)
        put(ds, r, 5, accn, bold=True, fill=SUB)
        ds.freeze_panes = "C4"

    # ---- 明細 ----
    ms = wb.create_sheet("明細")
    ms["A1"] = "明細（日報と契約一覧の中身。並べ替え・絞り込みに使ってください）"
    ms["A1"].font = font(True, s=14)
    hdr(ms, 3, ["契約日", "種類", "冊子・エリア", "会社名", "金額（税込）", "入金日", "入金額", "残金額", "備考"], [11, 16, 24, 28, 13, 11, 12, 12, 34])
    r = 4
    for x in sorted(recs, key=lambda x: (x["date"] or dt.date(1900, 1, 1), x["book"])):
        put(ms, r, 1, x["date"], "yyyy/m/d")
        put(ms, r, 2, x["kind"])
        put(ms, r, 3, x["book"])
        put(ms, r, 4, x["company"])
        put(ms, r, 5, x["amount"], YEN)
        put(ms, r, 6, x["paid_date"], "yyyy/m/d")
        put(ms, r, 7, x["paid"], YEN)
        put(ms, r, 8, None if x["paid"] is None else x["amount"] - x["paid"], YEN)
        put(ms, r, 9, x["note"])
        r += 1
    ms.freeze_panes = "A4"
    ms.auto_filter.ref = f"A3:I{max(r-1, 4)}"

    # ---- 確認してほしいこと ----
    qs = wb.create_sheet("確認してほしいこと")
    qs["A1"] = "確認してほしいこと（日報を直すと、次の朝の更新で消えます）"
    qs["A1"].font = font(True, s=14)
    hdr(qs, 3, ["どこ", "内容"], [46, 80])
    for i, (w, msg) in enumerate(issues):
        put(qs, 4 + i, 1, w)
        put(qs, 4 + i, 2, msg)
    if not issues:
        qs["A4"] = "ありません"

    wb.save(out_path)
    return dict(total=cur_total, issues=len(issues), books=len(books), recs=len(recs))


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    fy = dt.date.fromisoformat((sys.argv[3] if len(sys.argv) > 3 else "2026-02") + "-01")
    today = dt.date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else dt.date.today()
    print(build(src, out, fy, today))
