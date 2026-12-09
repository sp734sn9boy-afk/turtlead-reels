"""「月額・顧問の契約一覧」の入力用ファイルを作る（最初の1回だけ使う）。"""
import sys
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

FN = "游ゴシック"
thin = Side(style="thin", color="BFBFBF")
BD = Border(left=thin, right=thin, top=thin, bottom=thin)
INP = PatternFill("solid", fgColor="FFF2CC")

rows = [
    ("㈱蒼天産業", "HP月額", 4400, None, None, "公開した翌月分から。最初の2か月分は振込、3か月目から口座振替"),
    ("Body Salon RISE", "HP月額", None, None, None, "11/30公開。月額の金額を確認して入れる"),
    ("㈱エイセイ", "HP月額", 5500, None, None, "公開した翌月分から"),
    ("㈱SEIKO", "HP月額", 5500, None, None, "公開した翌月分から"),
    ("㈱SEIKO", "AI顧問", 33000, "2027/01", None, "最低2027年6月分まで。以後1か月ごと自動更新"),
]
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "契約一覧"
ws["A1"] = "月額・顧問の契約一覧（HP月額・AI顧問）"
ws["A1"].font = Font(name=FN, bold=True, size=14)
ws["A2"] = "新しく契約したら1行足す。「料金がかかる最初の月」は、HPなら公開した翌月（例：12月公開→2027/01）。やめたら「最後の月」を入れる。"
ws["A2"].font = Font(name=FN, color="595959")
heads = ["会社名", "種類", "月額（税込）", "料金がかかる最初の月", "最後の月（やめたら入れる）", "メモ"]
widths = [24, 12, 13, 20, 22, 60]
for j, (h, w) in enumerate(zip(heads, widths), 1):
    c = ws.cell(4, j, h)
    c.font = Font(name=FN, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="1F4E78")
    c.border = BD
    c.alignment = Alignment(horizontal="center", wrap_text=True)
    ws.column_dimensions[c.column_letter].width = w
ws.row_dimensions[4].height = 32
for i in range(60):
    r = 5 + i
    vals = rows[i] if i < len(rows) else (None,) * 6
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v)
        c.font = Font(name=FN)
        c.border = BD
        c.fill = INP
    ws.cell(r, 3).number_format = '#,##0'
    ws.cell(r, 4).number_format = '@'
    ws.cell(r, 5).number_format = '@'
dv = DataValidation(type="list", formula1='"HP月額,AI顧問"', allow_blank=True)
ws.add_data_validation(dv)
dv.add("B5:B64")
ws.freeze_panes = "A5"
wb.save(sys.argv[1])
