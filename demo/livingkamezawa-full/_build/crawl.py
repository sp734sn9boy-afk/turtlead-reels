#!/usr/bin/env python3
"""今のサイト（livingkamezawa.com）の量の多いページを集めてキャッシュに保存する。
使い方: python3 crawl.py  （キャッシュ: ../../livingkamezawa/_research/pages/）"""
import os, re, json, time, urllib.request, urllib.parse
BASE = 'https://www.livingkamezawa.com'
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.normpath(os.path.join(HERE, '..', '..', 'livingkamezawa', '_research', 'pages'))
SECTIONS = ['works', 'voice', 'menu', 'blog', 'chirashi', 'events']
os.makedirs(CACHE, exist_ok=True)
idx_path = os.path.join(CACHE, 'index.json')
index = json.load(open(idx_path)) if os.path.exists(idx_path) else {}

def fname(path):
    return re.sub(r'[^A-Za-z0-9]', '_', path.strip('/')) or 'root'

def get(path):
    if path in index and os.path.exists(os.path.join(CACHE, index[path] + '.html')):
        return open(os.path.join(CACHE, index[path] + '.html'), encoding='utf-8', errors='replace').read()
    url = BASE + urllib.parse.quote(path, safe='/%._-~')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (site-renewal-sample builder)'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8', errors='replace')
    except Exception as e:
        print('ERR', path, e); return None
    time.sleep(0.15)
    n = fname(path); index[path] = n
    open(os.path.join(CACHE, n + '.html'), 'w', encoding='utf-8').write(body)
    return body

def norm(href):
    href = href.strip()
    if href.startswith(BASE): href = href[len(BASE):]
    elif href.startswith('http://www.livingkamezawa.com'): href = href[len('http://www.livingkamezawa.com'):]
    elif href.startswith('//') or re.match(r'^[a-z]+:', href): return None
    if not href.startswith('/'): return None
    href = href.split('#')[0].split('?')[0]
    href = urllib.parse.unquote(href)
    if href.endswith('/index.html'): href = href[:-10]
    if not (href.endswith('/') or href.endswith('.html')): return None
    if '/assets_c/' in href or '/mt/' in href: return None
    return href

queue = ['/%s/' % s for s in SECTIONS]
seen = set(queue)
while queue:
    p = queue.pop(0)
    body = get(p)
    if body is None: continue
    for h in re.findall(r'href=["\']([^"\']+)["\']', body):
        n = norm(h)
        if not n or n in seen: continue
        if n.split('/')[1] not in SECTIONS: continue
        seen.add(n); queue.append(n)
    if len(seen) > 1500: break
json.dump(index, open(idx_path, 'w'), ensure_ascii=False, indent=0)
print('pages', len(index))
