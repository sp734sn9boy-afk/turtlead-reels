#!/usr/bin/env python3
"""見本サイトを turtle-ad.com/demo/<name>/ に別Workerとして公開する。
使い方: python3 tools/deploy_demo.py <name> [img,works]   (demo/<name>/ の中身を埋め込む。_で始まるフォルダと .md は除く。2つ目の引数のフォルダは容量対策で別Workerに分ける)
"""
import base64, json, mimetypes, os, subprocess, sys, tempfile
name = sys.argv[1]
splits = [x for x in (sys.argv[2].split(',') if len(sys.argv) > 2 else []) if x]  # 例: img,works  を別Workerに分ける
root0 = os.path.join(os.path.dirname(__file__), '..', 'demo', name)
A = 'f454f40c78bac034334c7e50a82f6302'; Z = 'fe88d28485d01025fc168501ac8ca04b'
def deploy(root, script, base, exclude):
    files = {}
    for d, _, fs in os.walk(root):
        reld = os.path.relpath(d, root).replace(os.sep, '/')
        if reld != '.' and any(part.startswith('_') for part in reld.split('/')): continue
        if any(os.sep+x in d[len(root):]+os.sep for x in exclude): continue
        for f in fs:
            if f.endswith(('.md', '.txt', '.py')): continue
            p = os.path.join(d, f); rel = os.path.relpath(p, root).replace(os.sep, '/')
            ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
            if ct.startswith('text/') or ct in ('application/javascript',): ct += '; charset=utf-8'
            raw = open(p, 'rb').read()
            if ct.startswith(('text/', 'application/javascript', 'image/svg', 'application/json')):
                files[rel] = (ct, 't', raw.decode('utf-8'))
            else:
                files[rel] = (ct, 'b', base64.b64encode(raw).decode())
    js = 'const F=' + json.dumps(files) + ''';
    const B=''' + json.dumps(base) + ''';
    function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
    export default{async fetch(req){const u=new URL(req.url);let p=u.pathname;
    if(p===B)return Response.redirect(u.origin+B+'/',301);
    p=p.slice(B.length+1);if(p===''||p.endsWith('/'))p+='index.html';
    let f=F[p]||F[p+'.html'];if(!f&&F[p+'/index.html']){return Response.redirect(u.origin+u.pathname+'/',301)}
    const h={'X-Robots-Tag':'noindex, nofollow','Cache-Control':'public, max-age=300'};
    if(!f){return new Response('Not Found',{status:404,headers:h})}
    h['Content-Type']=f[0];return new Response(f[1]==='t'?f[2]:dec(f[2]),{headers:h})}}''';
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, 'worker.js'), 'w').write(js)
    open(os.path.join(tmp, 'meta.json'), 'w').write(json.dumps({'main_module': 'worker.js', 'compatibility_date': '2025-01-01'}))
    print('files:', len(files), 'size MB:', round(len(js)/1e6, 2))
    H = ['-H', 'Authorization: Bearer proxy-injected']
    api = 'https://api.cloudflare.com/client/v4'
    r = subprocess.run(['curl', '-s', '-X', 'PUT', f'{api}/accounts/{A}/workers/scripts/{script}', *H,
        '-F', f'metadata=@{tmp}/meta.json;type=application/json',
        '-F', f'worker.js=@{tmp}/worker.js;type=application/javascript+module'], capture_output=True, text=True)
    print('upload:', json.loads(r.stdout).get('success'), r.stdout[:300] if '"success":false' in r.stdout else '')
    routes = json.loads(subprocess.run(['curl', '-s', f'{api}/zones/{Z}/workers/routes', *H], capture_output=True, text=True).stdout)['result'] or None
    if routes is None:
        print('routes: API混雑のため確認を省略（既存ルートを使用）'); return
    have = {x['pattern'] for x in routes}
    for host in ('www.turtle-ad.com', 'turtle-ad.com'):
        for pat in (f'{host}{base}', f'{host}{base}/*'):
            if pat in have: continue
            r = subprocess.run(['curl', '-s', '-X', 'POST', f'{api}/zones/{Z}/workers/routes', *H, '-H', 'Content-Type: application/json',
                '-d', json.dumps({'pattern': pat, 'script': script})], capture_output=True, text=True)
            print('route', pat, json.loads(r.stdout).get('success'))
    print(f'https://www.turtle-ad.com{base}/')

base0 = f'/demo/{name}'
for sp in splits:
    deploy(os.path.join(root0, sp), f'turtle-ad-demo-{name}-{sp}', f'{base0}/{sp}', [])
deploy(root0, f'turtle-ad-demo-{name}', base0, splits)
