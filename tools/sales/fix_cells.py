"""日報の「売上管理表」のセルだけを書き換える（請求書シートや画像はそのまま）。
使い方: python fix_cells.py 元.xlsx 出力.xlsx F12=2026-02-06 [H12=77000 ...]
日付は YYYY-MM-DD、数字はそのまま、それ以外は文字として入れる。
"""
import re, sys, zipfile, datetime as dt
sys.path.insert(0, __import__('os').path.dirname(__file__))
from make_nippo import set_cell, serial

def main(src, dst, *assigns):
    zin = zipfile.ZipFile(src)
    xml = zin.read('xl/worksheets/sheet1.xml').decode('utf-8')
    for a in assigns:
        ref, v = a.split('=', 1)
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
            v = serial(v)
        elif re.fullmatch(r'-?\d+(\.\d+)?', v):
            v = float(v) if '.' in v else int(v)
        xml = set_cell(xml, ref, v)
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'xl/worksheets/sheet1.xml':
            data = xml.encode('utf-8')
        zout.writestr(item, data)
    zout.close()

if __name__ == '__main__':
    main(*sys.argv[1:])
