# RGB PDF → 文字アウトライン化＋CMYK（Ghostscript）→ MediaBox/TrimBox 設定 → 確認
import subprocess, sys, re, cv2, numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from pypdf import Transformation

W = '/tmp/claude-0/s/179607190409/scratchpad/ad26/work'
OUT = '/home/user/turtlead-reels/hokamoku_ad2026'
MM = 72 / 25.4
names = {'A': '外囿木工_マイタウンガイド2026_180x56_入稿用.pdf', 'B': '外囿木工_マイタウンガイド2026_180x56_B案_入稿用.pdf', 'C': '外囿木工_マイタウンガイド2026_180x56_C案_入稿用.pdf'}

for v in sys.argv[1:] or ['A', 'B']:
    src, mid, dst = f'{W}/ad_{v}_rgb.pdf', f'{W}/ad_{v}_cmyk.pdf', f'{OUT}/{names[v]}'
    subprocess.run(['gs', '-q', '-o', mid, '-sDEVICE=pdfwrite', '-dNoOutputFonts', '-sColorConversionStrategy=CMYK',
                    '-dProcessColorModel=/DeviceCMYK', '-dCompatibilityLevel=1.6', '-dAutoRotatePages=/None',
                    '-dDownsampleColorImages=false', '-dAutoFilterColorImages=false', '-dColorImageFilter=/DCTEncode',
                    '-dJPEGQ=95', src], check=True)
    r = PdfReader(mid); w = PdfWriter()
    p = r.pages[0]
    top = float(p.mediabox.top)
    # 墨（#211e1c）とQRの黒は4色の混色になるので、にじみ防止にK100（スミ1色）へ置き換える
    cs = p['/Contents'].get_object()
    data = cs.get_data().decode('latin1')
    def kuro(m):  # 墨に近い色（CMYがそれぞれ0.55以上・Kが0.7以上）だけをK100に
        c, mm, y, k = map(float, m.group(1, 2, 3, 4))
        return ('0 0 0 1 ' + m.group(5)) if min(c, mm, y) >= .55 and k >= .7 else m.group(0)
    pat = r'(?<![\d.])([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([kK])\b'
    before = data
    data = re.sub(pat, kuro, data)
    n0 = sum(1 for a, b in zip(re.findall(pat, before), re.findall(pat, data)) if a != b)
    cs.set_data(data.encode('latin1'))
    print(v, 'K100に置き換え', n0, '箇所')
    # 版の左下を原点(0,0)にそろえる
    x0, y0 = 1 * MM, top - 63 * MM
    p.add_transformation(Transformation().translate(-x0, -y0))
    mb = RectangleObject([0, 0, 186 * MM, 62 * MM])
    tb = RectangleObject([3 * MM, 3 * MM, 183 * MM, 59 * MM])
    p.mediabox = mb; p.cropbox = mb; p.bleedbox = mb; p.trimbox = tb
    w.add_page(p)
    w.add_metadata({'/Title': f'外囿木工 マイタウンガイド2026 広告 仕上がり180x56mm 塗り足し3mm ({v}案)'})
    with open(dst, 'wb') as f: w.write(f)
    # 確認
    fonts = subprocess.run(['pdffonts', dst], capture_output=True, text=True).stdout.strip().splitlines()[2:]
    info = subprocess.run(['pdfinfo', '-box', dst], capture_output=True, text=True).stdout
    boxes = [l for l in info.splitlines() if 'Box' in l or 'Page size' in l]
    # 仕上がりサイズのPNG（350dpi）と全体（塗り足し込み）
    trim_png = f'{OUT}/確認用_{v}案_仕上がり180x56_350dpi.png'
    subprocess.run(['gs', '-q', '-o', trim_png, '-sDEVICE=png16m', '-r350', '-dUseTrimBox', '-dTextAlphaBits=4', '-dGraphicsAlphaBits=4', dst], check=True)
    full_png = f'{W}/full_{v}.png'
    subprocess.run(['gs', '-q', '-o', full_png, '-sDEVICE=png16m', '-r200', dst], check=True)
    im = cv2.imread(full_png); h, ww = im.shape[:2]
    edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
    white_edge = int((edge.min(axis=1) >= 252).sum())
    corners = [im[0, 0].tolist(), im[0, -1].tolist(), im[-1, 0].tolist(), im[-1, -1].tolist()]
    t = cv2.imread(trim_png)
    det = cv2.QRCodeDetector()
    data, pts, _ = det.detectAndDecode(t)
    if not data:  # QRの辺りを切り出して再挑戦
        data, pts, _ = det.detectAndDecode(cv2.resize(t, None, fx=.5, fy=.5))
    print(v, 'fonts=', len(fonts), '| trim px', t.shape[1], 'x', t.shape[0], '| full', ww, 'x', h, '| white edge px', white_edge, '| corners', corners, '| QR', repr(data))
    print('  ', ' / '.join(boxes))
