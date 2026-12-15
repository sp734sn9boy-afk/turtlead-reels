# 旧ブログから取り込んだ記事（news-import/）を Cloudflare KV に入れる（2026-12-15 合同会社turtle ad）
# 使い方（クラウドの作業場で）: python3 -I upload-news.py <KVのID>
# ・トークンはプロキシが自動で付ける（ここには書かない）
# ・取り込みは最初の1回だけ（もう一度やると、社長が消した旧記事も戻る）
# ・社長があとから出した記事（番号1001〜）と一覧の新しい記事は消さない（取り込み分だけ入れ直す）
import json, sys, os, base64, subprocess, tempfile
ACC = 'f454f40c78bac034334c7e50a82f6302'
NS = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
API = f'https://api.cloudflare.com/client/v4/accounts/{ACC}/storage/kv/namespaces/{NS}'

def curl(args, data=None):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        if data is not None: json.dump(data, f)
        name = f.name
    try:
        out = subprocess.run(['curl', '-s', '-f', *args, *(['--data-binary', '@' + name, '-H', 'content-type: application/json'] if data is not None else [])], capture_output=True, check=True).stdout
    finally:
        os.unlink(name)
    return out

posts = json.load(open(os.path.join(HERE, 'news-import/posts.json')))
imgdir = os.path.join(HERE, 'news-import/img')
pairs = []
for f in sorted(os.listdir(imgdir)):
    ct = 'application/pdf' if f.endswith('.pdf') else 'image/jpeg'
    pairs.append({'key': 'img:' + f, 'value': base64.b64encode(open(os.path.join(imgdir, f), 'rb').read()).decode(), 'base64': True, 'metadata': {'ct': ct}})
for p in posts:
    pairs.append({'key': f"p:{p['id']}", 'value': json.dumps(p, ensure_ascii=False)})
# 一覧：今ある一覧から取り込み分を入れ替える（社長の新しい記事は残す）
try:
    cur = json.loads(curl([f'{API}/values/idx']))
except subprocess.CalledProcessError:
    cur = []
ids = {p['id'] for p in posts}
def plain(t, n=90):
    import re
    t = re.sub(r'\[写真\d+\]', '', t); t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t); t = re.sub(r'https?://\S+', '', t); t = re.sub(r'^■\s*', '', t, flags=re.M); t = re.sub(r'\s+', ' ', t).strip()
    return t[:n] + '…' if len(t) > n else t
idx = [x for x in cur if x['id'] not in ids] + [{'id': p['id'], 'date': p['date'], 'updated': p['updated'], 'title': p['title'], 'tag': p['tag'], 'thumb': (p['photos'] or [''])[0], 'excerpt': plain(p['text'])} for p in posts]
idx.sort(key=lambda x: (x['date'], int(x['id'])), reverse=True)
pairs.append({'key': 'idx', 'value': json.dumps(idx, ensure_ascii=False)})
# 20件ずつ送る（写真が大きいため）
for i in range(0, len(pairs), 20):
    r = json.loads(curl(['-X', 'PUT', f'{API}/bulk'], pairs[i:i + 20]))
    if not r.get('success'): raise SystemExit(r)
    print('送信', i + len(pairs[i:i + 20]), '/', len(pairs))
print('完了：記事', len(posts), '件・一覧', len(idx), '件')
