import sys, cv2, numpy as np

def sky_mask(img):
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    sm = cv2.bilateralFilter(img, 9, 20, 9)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    edges = cv2.Canny(gray, 18, 50)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8))
    barrier = ((edges > 0) | (hsv[..., 1] > 45) | (hsv[..., 2] < 150)).astype(np.uint8)
    fm = np.zeros((h+2, w+2), np.uint8)
    fm[1:-1, 1:-1] = barrier
    work = sm.copy()
    for x in range(0, w, 15):
        if fm[1, x+1] == 0:
            cv2.floodFill(work, fm, (x, 0), (0, 0, 0), (2, 2, 2), (2, 2, 2), 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
    m = (fm[1:-1, 1:-1] == 255).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    # second pass: sky-like smooth bright low-sat regions touching sky
    g = gray.astype(np.float32)
    var = cv2.GaussianBlur(g*g, (0, 0), 4) - cv2.GaussianBlur(g, (0, 0), 4)**2
    cand = ((hsv[..., 1] < 30) & (hsv[..., 2] > 175) & (var < 600)).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab = cv2.connectedComponents(cand | m, connectivity=8)
    keep = set(np.unique(lab[cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0])) - {0}
    n, lab = cv2.connectedComponents(cand | cv2.dilate(m, np.ones((9, 9), np.uint8)), connectivity=8)
    keep = set(np.unique(lab[m > 0])) - {0}
    lowest = np.percentile(np.where(m)[0], 98) if m.sum() else h
    reg = np.isin(lab, list(keep)) & (np.arange(h)[:, None] < lowest + h*0.03)
    m = (m | reg).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    inv = (1 - m).astype(np.uint8)
    n2, lab2, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for i in range(1, n2):
        if st[i, cv2.CC_STAT_AREA] < (h*w)*0.0008:
            m[lab2 == i] = 1
    return m, None

def make_sky(h, w, horizon):
    y = np.linspace(0, 1, h)[:, None]
    t = np.clip(y / max(horizon, 1e-3), 0, 1) ** 1.2
    top = np.array([214, 150, 74], np.float32)   # BGR deep-ish blue
    bot = np.array([246, 226, 196], np.float32)  # pale near horizon
    sky = top*(1-t[..., None]) + bot*t[..., None]
    sky = np.repeat(sky, w, axis=1)
    return sky

def enhance(img):
    f = img.astype(np.float32)/255
    # white balance a bit warm, lift exposure & midtones
    lab = cv2.cvtColor((f*255).astype(np.uint8), cv2.COLOR_BGR2LAB)
    l = lab[..., 0]
    clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
    lab[..., 0] = clahe.apply(l)
    f = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32)/255
    f = np.clip(f*1.10, 0, 1) ** 0.82
    # saturation
    hsv = cv2.cvtColor((f*255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1]*1.22, 0, 255)
    f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    f[..., 2] *= 1.02; f[..., 0] *= 0.99
    return np.clip(f, 0, 255)

def process(src, dst, crop_top, crop_h, out_w, out_h, polys=None):
    img = cv2.imread(src)
    img = img[crop_top:crop_top+crop_h]
    m, ref = sky_mask(img)
    h, w = img.shape[:2]
    if polys:
        sx = w/out_w; sy = h/out_h
        pm = np.zeros((h, w), np.uint8)
        for p in polys:
            cv2.fillPoly(pm, [np.array([[x*sx, y*sy] for x, y in p], np.int32)], 1)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        sat = hsv[..., 1].astype(np.float32); val = hsv[..., 2].astype(np.float32)
        soft = np.clip((40 - sat)/15, 0, 1) * np.clip((val - 120)/40, 0, 1)
        soft = cv2.GaussianBlur(soft, (0, 0), 1.2)
        pmf = cv2.GaussianBlur(pm.astype(np.float32), (0, 0), 40)
        extra = soft * pmf
    else:
        extra = None
    rows = np.where(m.any(axis=1))[0]
    horizon = (np.percentile(np.where(m)[0], 99)/h) if m.sum() else 0.5
    alpha = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)[..., None]
    base = enhance(img)
    sky = make_sky(h, w, horizon)
    # keep subtle original texture in sky
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    tex = cv2.GaussianBlur(g, (0, 0), 25)
    tex = (tex - tex[m > 0].mean())/40 if m.sum() else 0
    sky = np.clip(sky + (tex[..., None] * 18 if np.ndim(tex) else 0), 0, 255)
    # local sky brightness from sky pixels only (no influence from bright/dark objects)
    mf = m.astype(np.float32)
    num = cv2.GaussianBlur(g*mf, (0, 0), 20); den = cv2.GaussianBlur(mf, (0, 0), 20)
    local = num/np.maximum(den, 1e-3)
    rel = np.clip(g / np.maximum(local, 1), 0, 1) ** 1.3
    # edge band: pixels just outside the object that still look like sky
    hsv0 = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    skylike = np.clip((40 - hsv0[..., 1])/15, 0, 1) * np.clip(1 - np.abs(g - local)/25, 0, 1)
    band = (cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0) & (m == 0)
    alpha = cv2.GaussianBlur(mf, (0, 0), 0.7)
    alpha = np.where(band, np.maximum(alpha, skylike), alpha)
    if extra is not None:
        alpha = np.maximum(alpha, extra)
    alpha = alpha[..., None]
    skyd = sky * rel[..., None]
    # crisper building
    bl = cv2.GaussianBlur(base, (0, 0), 1.2)
    base = np.clip(base + 0.6*(base - bl), 0, 255)
    out = base*(1-alpha) + skyd*alpha
    # horizon haze blend
    out = cv2.resize(out.astype(np.uint8), (out_w, out_h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 84, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    cv2.imwrite(dst.replace('.jpg', '_mask.png'), cv2.resize(m*255, (out_w//2, out_h//2)))

if __name__ == '__main__':
    import json
    a = sys.argv
    process(a[1], a[2], int(a[3]), int(a[4]), int(a[5]), int(a[6]), json.loads(a[7]) if len(a) > 7 else None)
