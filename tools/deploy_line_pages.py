#!/usr/bin/env python3
"""見本サイトの「LINEでお申込み」ページ（/demo/<英字>/line/）だけを別Workerで公開する。本体サイトは触らない。"""
import json, subprocess, tempfile, urllib.parse
PAGES={'shotoku':'株式会社正徳林業','kiwa':'株式会社嘉和山業'}
A='f454f40c78bac034334c7e50a82f6302'; Z='fe88d28485d01025fc168501ac8ca04b'; W='turtle-ad-demo-line'
api='https://api.cloudflare.com/client/v4'; H=['-H','Authorization: Bearer proxy-injected']
def page(name):
    u='https://line.me/R/oaMessage/@486zunqz/?'+urllib.parse.quote(f'{name}です。ホームページの見本を見ました。申し込みたいので、ご連絡をお願いします。')
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>LINEでお申込み｜合同会社turtle ad</title>
<meta http-equiv="refresh" content="0;url={u}">
<style>body{{font-family:sans-serif;text-align:center;padding:48px 20px;color:#0e1a33}}a{{display:inline-block;margin-top:20px;background:#06c755;color:#fff;font-weight:700;padding:14px 28px;border-radius:999px;text-decoration:none}}</style>
</head><body><p>turtle ad の公式LINEを開いています…</p><p>開かないときは、下のボタンを押してください。</p>
<a href="{u}">LINEを開く</a>
<script>location.replace('{u}');</script></body></html>'''
js='const P='+json.dumps({k:page(v) for k,v in PAGES.items()},ensure_ascii=False)+''';
export default{async fetch(q){const u=new URL(q.url),m=u.pathname.match(/^\\/demo\\/([a-z0-9-]+)\\/line(\\/(?:index\\.html)?)?$/);
const h={'X-Robots-Tag':'noindex, nofollow','Cache-Control':'public, max-age=300'};
if(!m||!P[m[1]])return new Response('Not Found',{status:404,headers:h});
if(!m[2])return Response.redirect(u.origin+u.pathname+'/',301);
return new Response(P[m[1]],{headers:{...h,'Content-Type':'text/html; charset=utf-8'}})}}'''
def call(*a): return json.loads(subprocess.run(['curl','-s','-m','40',*a,*H],capture_output=True,text=True).stdout)
t=tempfile.mkdtemp(); open(t+'/worker.js','w').write(js); open(t+'/meta.json','w').write(json.dumps({'main_module':'worker.js','compatibility_date':'2025-01-01'}))
r=call('-X','PUT',f'{api}/accounts/{A}/workers/scripts/{W}','-F',f'metadata=@{t}/meta.json;type=application/json','-F',f'worker.js=@{t}/worker.js;type=application/javascript+module')
print('upload',r.get('success'),r.get('errors'))
assert r.get('success')
have={x['pattern']:x.get('script') for x in call(f'{api}/zones/{Z}/workers/routes')['result']}
for s in PAGES:
    for host in ('www.turtle-ad.com','turtle-ad.com'):
        for pat in (f'{host}/demo/{s}/line',f'{host}/demo/{s}/line/*'):
            if pat in have: print('exists',pat,have[pat]); continue
            r=call('-X','POST',f'{api}/zones/{Z}/workers/routes','-H','Content-Type: application/json','-d',json.dumps({'pattern':pat,'script':W})); print(pat,r.get('success'),r.get('errors'))
