"""今の日報（売上管理表＋請求書シート）をひな形にして、新しい日報を作る。
請求書シートの画像（印鑑など）を消さないよう、openpyxl を使わず XML を直接書き換える。
使い方: python make_nippo.py ひな形.xlsx 出力.xlsx 設定.json
"""
import json, re, shutil, sys, zipfile, datetime as dt
from xml.sax.saxutils import escape

def serial(d):
    return (dt.date.fromisoformat(d) - dt.date(1899, 12, 30)).days

def set_cell(xml, ref, value):
    m = re.search(r'<c r="%s"(?: [^>/]*)?(?:/>|>.*?</c>)' % ref, xml)
    if not m:
        raise SystemExit(f"cell {ref} not found")
    s = re.search(r' s="(\d+)"', m.group(0))
    sattr = f' s="{s.group(1)}"' if s else ''
    if value is None or value == '':
        new = f'<c r="{ref}"{sattr}/>'
    elif isinstance(value, (int, float)):
        new = f'<c r="{ref}"{sattr}><v>{value}</v></c>'
    else:
        new = f'<c r="{ref}"{sattr} t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'
    return xml[:m.start()] + new + xml[m.end():]

def main(src, dst, cfg_path):
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    zin = zipfile.ZipFile(src)
    sheet = zin.read('xl/worksheets/sheet1.xml').decode('utf-8')
    wbx = zin.read('xl/workbook.xml').decode('utf-8')
    sheet = set_cell(sheet, 'B1', cfg.get('area', ''))
    sheet = set_cell(sheet, 'E1', cfg.get('year', 2026))
    sheet = set_cell(sheet, 'C3', cfg['kind'])
    sheet = set_cell(sheet, 'D3', cfg.get('kind_code', 0))
    cols = dict(zip('BCDEFGHIJKLMNO', ['zip', 'addr1', 'addr2', 'company', 'date', 'frame', 'amount', 'pay', 'valid', 'note', 'staff', 'appno', 'paid_date', 'paid']))
    for i in range(62):
        r = 9 + i
        row = cfg['rows'][i] if i < len(cfg['rows']) else {}
        for col, key in cols.items():
            v = row.get(key)
            if key in ('date', 'valid', 'paid_date') and v:
                v = serial(v)
            sheet = set_cell(sheet, f'{col}{r}', v)
        # 残金額の表示用キャッシュ（開いたときに再計算される）
        p = (row.get('amount') or 0) - (row.get('paid') or 0)
        sheet = re.sub(r'(<c r="P%d"[^>]*>(?:<f[^>]*>[^<]*</f>|<f[^>]*/>))<v>[^<]*</v>' % r, r'\g<1><v>%d</v>' % p, sheet)
    # 請求書①（sheet2）には前の明細が手で書かれていることがあるので、空の請求書②の形を使って作り直す
    inv1 = zin.read('xl/worksheets/sheet2.xml').decode('utf-8')
    inv2 = zin.read('xl/worksheets/sheet3.xml').decode('utf-8')
    reg = re.search(r'<c r="J10"[^>]*t="s"[^>]*><v>(\d+)</v></c>', inv1)
    inv1 = re.sub(r'売上管理表!(\$?[A-Z]+\$?)10\b', r'売上管理表!\g<1>9', inv2)
    inv1 = inv1.replace(' tabSelected="1"', '')
    if reg:
        m = re.search(r'<c r="J10"(?: [^>/]*)?(?:/>|>.*?</c>)', inv1)
        if m:
            sattr = re.search(r' s="(\d+)"', m.group(0))
            sattr = f' s="{sattr.group(1)}"' if sattr else ''
            inv1 = inv1[:m.start()] + f'<c r="J10"{sattr} t="s"><v>{reg.group(1)}</v></c>' + inv1[m.end():]
    wbx = re.sub(r'<calcPr([^>]*?)/>', lambda m: '<calcPr' + m.group(1).replace(' fullCalcOnLoad="1"', '') + ' fullCalcOnLoad="1"/>', wbx)
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        if item.filename == 'xl/calcChain.xml':
            continue
        data = zin.read(item.filename)
        if item.filename == 'xl/worksheets/sheet1.xml':
            data = sheet.encode('utf-8')
        elif item.filename == 'xl/worksheets/sheet2.xml':
            data = inv1.encode('utf-8')
        elif item.filename == 'xl/workbook.xml':
            data = wbx.encode('utf-8')
        elif item.filename == '[Content_Types].xml':
            data = data.replace(b'<Override PartName="/xl/calcChain.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.calcChain+xml"/>', b'')
        elif item.filename == 'xl/_rels/workbook.xml.rels':
            data = re.sub(rb'<Relationship [^>]*Target="calcChain.xml"/>', b'', data)
        zout.writestr(item, data)
    zout.close()

if __name__ == '__main__':
    main(*sys.argv[1:4])
