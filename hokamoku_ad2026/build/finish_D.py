# D案: RGB PDF → 文字アウトライン化＋CMYK（Ghostscript）→ 墨文字・QRをK100に → MediaBox/TrimBox → 確認
import subprocess, re, cv2, numpy as np
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject

W = '/tmp/claude-0/s/179607190409/scratchpad/adD'
OUT = '/home/user/turtlead-reels/hokamoku_ad2026'
MM = 72 / 25.4
src, mid = f'{W}/ad_D_rgb.pdf', f'{W}/ad_D_cmyk.pdf'
dst = f'{OUT}/外囿木工_マイタウンガイド2026_180x56_D案_入稿用.pdf'
subprocess.run(['gs', '-q', '-o', mid, '-sDEVICE=pdfwrite', '-dNoOutputFonts', '-sColorConversionStrategy=CMYK',
                '-dProcessColorModel=/DeviceCMYK', '-dCompatibilityLevel=1.6', '-dAutoRotatePages=/None',
                '-dDownsampleColorImages=false', '-dAutoFilterColorImages=false', '-dColorImageFilter=/DCTEncode',
                '-dJPEGQ=95', src], check=True)
r = PdfReader(mid); w = PdfWriter(); p = r.pages[0]
top = float(p.mediabox.top)
cs = p['/Contents'].get_object(); data = cs.get_data().decode('latin1')
pat = r'(0\.62 0\.698 0\.698 0\.788|0\.722 0\.675 0\.671 0\.882) ([kK])'   # 墨文字(#231815)・QRの黒(#000)
print('K100に置き換え', len(re.findall(pat, data)), '箇所')
data = re.sub(pat, r'0 0 0 1 \2', data); cs.set_data(data.encode('latin1'))
p.add_transformation(Transformation().translate(-1 * MM, -(top - 63 * MM)))
mb = RectangleObject([0, 0, 186 * MM, 62 * MM])
p.mediabox = mb; p.cropbox = mb; p.bleedbox = mb; p.trimbox = RectangleObject([3 * MM, 3 * MM, 183 * MM, 59 * MM])
w.add_page(p); w.add_metadata({'/Title': '外囿木工 マイタウンガイド2026 広告 仕上がり180x56mm 塗り足し3mm (D案)'})
with open(dst, 'wb') as f: w.write(f)
fonts = subprocess.run(['pdffonts', dst], capture_output=True, text=True).stdout.strip().splitlines()[2:]
info = subprocess.run(['pdfinfo', '-box', dst], capture_output=True, text=True).stdout
trim_png = f'{OUT}/確認用_D案_仕上がり180x56_350dpi.png'
subprocess.run(['gs', '-q', '-o', trim_png, '-sDEVICE=png16m', '-r350', '-dUseTrimBox', '-dTextAlphaBits=4', '-dGraphicsAlphaBits=4', dst], check=True)
full_png = f'{W}/full_D.png'
subprocess.run(['gs', '-q', '-o', full_png, '-sDEVICE=png16m', '-r200', dst], check=True)
im = cv2.imread(full_png); h, ww = im.shape[:2]
edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
t = cv2.imread(trim_png)
d, pts, _ = cv2.QRCodeDetector().detectAndDecode(t)
if not d: d, pts, _ = cv2.QRCodeDetector().detectAndDecode(cv2.resize(t, None, fx=.5, fy=.5))
print('fonts=', len(fonts), '| trim px', t.shape[1], 'x', t.shape[0], '| full', ww, 'x', h,
      '| white edge px', int((edge.min(axis=1) >= 240).sum()), '| corners', [im[0, 0].tolist(), im[0, -1].tolist(), im[-1, 0].tolist(), im[-1, -1].tolist()], '| QR', repr(d))
print(' / '.join(l for l in info.splitlines() if 'Box' in l or 'Page size' in l))
