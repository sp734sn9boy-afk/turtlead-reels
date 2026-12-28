#!/usr/bin/env python3
"""マイタウンジョブの各社ページに誌面を出す Worker「mytownjob-genko」を公開する。
使い方: python3 tools/deploy_mytownjob_genko.py         … コードと画像だけ上げる
        python3 tools/deploy_mytownjob_genko.py --route … ルートも付けて公開する
        python3 tools/deploy_mytownjob_genko.py --off   … ルートを外して元の表示に戻す
日本語のパスはルートに書いても一致しないので、https:// 付きの全体ルートで受けて本体に渡す。
パソコン側で mytownjob-site を公開し直しても（ルート mytownjob.jp/*）、こちらは残る。"""
import glob, json, os, subprocess, sys
API = 'https://api.cloudflare.com/client/v4'
ACC, ZONE = 'f454f40c78bac034334c7e50a82f6302', '48fc94169cdb7ba3fb798e0f01d0947c'
NAME = 'mytownjob-genko'
ROUTES = {'https://mytownjob.jp/wp-content/*': 'mytownjob-site', 'https://mytownjob.jp/wp-includes/*': 'mytownjob-site',  # 画像などは本体へ直接
          'https://mytownjob.jp/*': NAME}
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mytownjob-genko'))

def api(*a):
    r = json.loads(subprocess.run(['curl', '-sS', '-m', '120', *a], capture_output=True, text=True, check=True).stdout)
    if not r['success']: sys.exit(json.dumps(r['errors'], ensure_ascii=False))
    return r['result']

if '--off' in sys.argv:
    for r in api(f'{API}/zones/{ZONE}/workers/routes'):
        if r['script'] == NAME or r['pattern'] in ROUTES:
            api('-X', 'DELETE', f"{API}/zones/{ZONE}/workers/routes/{r['id']}"); print('ルート削除', r['pattern'])
    sys.exit()

meta = {'main_module': 'index.js', 'compatibility_date': '2026-12-02',
        'bindings': [{'type': 'service', 'name': 'SITE', 'service': 'mytownjob-site'}]}
a = ['-X', 'PUT', f'{API}/accounts/{ACC}/workers/scripts/{NAME}', '-F', 'metadata=' + json.dumps(meta) + ';type=application/json']
for f in ['index.js', 'images.js']: a += ['-F', f'{f}=@{f};filename={f};type=application/javascript+module']
for f in sorted(glob.glob('img/*.webp')): a += ['-F', f'{f}=@{f};filename={f};type=application/octet-stream']
print('公開', api(*a)['id'])
if '--route' in sys.argv:
    have = {r['pattern']: r for r in api(f'{API}/zones/{ZONE}/workers/routes')}
    for p, script in ROUTES.items():
        if p in have: print('ルートあり', p, have[p]['script']); continue
        api('-X', 'POST', f'{API}/zones/{ZONE}/workers/routes', '-H', 'Content-Type: application/json', '-d', json.dumps({'pattern': p, 'script': script}))
        print('ルート追加', p)
