// SEIKO不動産 本番サイト用 Cloudflare Worker を組み立てる（2026-12-15 合同会社turtle ad）
// 使い方: node build.mjs  → dist/ に site と img1〜img3 の Worker ができる
// 文字のファイルは .txt を付けて埋め込む（.js のままだとプログラムとして読まれるため）
// 理由: Workers の静的ファイル(assets)アップロードはクラウドの作業場ではプロキシで401になるため、
//       ファイルをWorkerのコードに埋め込む。無料プランは1つのWorkerが3MBまでなので、写真は3つに分ける。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const BASE = path.dirname(fileURLToPath(import.meta.url)); // Windowsでも動くように
const SRC = path.resolve(BASE, '../seiko-demo-20261211');
const OUT = path.resolve(BASE, 'dist');
const IMG_WORKERS = 3, IMG_LIMIT = 2_600_000;
fs.rmSync(OUT, { recursive: true, force: true });
const textExt = new Set(['.html', '.css', '.js', '.xml', '.txt']);
const all = [];
(function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else all.push(path.relative(SRC, p).split(path.sep).join('/')); } })(SRC);
const texts = all.filter(f => textExt.has(path.extname(f)));
const html = texts.filter(f => f.endsWith('.html')).map(f => fs.readFileSync(path.join(SRC, f), 'utf8')).join('\n') + fs.readFileSync(path.join(SRC, 'css/style.css'), 'utf8');
// 使っている画像だけ載せる（ogp.jpg と favicon は必ず）
const imgs = all.filter(f => f.startsWith('images/') && (html.includes(path.basename(f)) || /ogp\.jpg|favicon/.test(f)));
const unused = all.filter(f => f.startsWith('images/') && !imgs.includes(f));
const small = imgs.filter(f => fs.statSync(path.join(SRC, f)).size < 60_000);
const big = imgs.filter(f => !small.includes(f)).sort((a, b) => fs.statSync(path.join(SRC, b)).size - fs.statSync(path.join(SRC, a)).size);
const groups = Array.from({ length: IMG_WORKERS }, () => ({ files: [], size: 0 }));
for (const f of big) { const g = groups.reduce((a, b) => (a.size <= b.size ? a : b)); g.files.push(f); g.size += fs.statSync(path.join(SRC, f)).size; }
for (const g of groups) if (g.size > IMG_LIMIT) throw new Error('写真が多すぎます。IMG_WORKERS を増やしてください');
function copy(list, dir) { for (const f of list) { const d = path.join(OUT, dir, 'files', f + (textExt.has(path.extname(f)) ? '.txt' : '')); fs.mkdirSync(path.dirname(d), { recursive: true }); if (textExt.has(path.extname(f))) fs.writeFileSync(d, fs.readFileSync(path.join(SRC, f), 'utf8').replace(/\r\n/g, '\n')); else fs.copyFileSync(path.join(SRC, f), d); } } // Windowsの改行(CRLF)はLFにそろえる
function manifest(list) { return list.map((f, i) => `import f${i} from './files/${f}${textExt.has(path.extname(f)) ? '.txt' : ''}';`).join('\n') + '\nexport default {\n' + list.map((f, i) => `  '/${f}': f${i},`).join('\n') + '\n};\n'; }
const rules = `[[rules]]\ntype = "Text"\nglobs = ["**/*.txt"]\nfallthrough = true\n\n[[rules]]\ntype = "Data"\nglobs = ["**/*.jpg", "**/*.png", "**/*.ico"]\nfallthrough = true\n`;
// 写真の Worker
const imgMap = {};
groups.forEach((g, i) => {
  const name = `seiko-fudousan-img${i + 1}`, dir = `img${i + 1}`;
  copy(g.files, dir);
  for (const f of g.files) imgMap['/' + f] = `IMG${i + 1}`;
  fs.writeFileSync(path.join(OUT, dir, 'files.js'), manifest(g.files));
  fs.writeFileSync(path.join(OUT, dir, 'index.js'), fs.readFileSync(path.join(path.dirname(OUT), 'src/img.js'), 'utf8'));
  fs.writeFileSync(path.join(OUT, dir, 'wrangler.toml'), `name = "${name}"\nmain = "index.js"\ncompatibility_date = "2026-11-30"\nworkers_dev = false\npreview_urls = false\n\n${rules}`);
  console.log(name, (g.size / 1e6).toFixed(2) + 'MB', g.files.length + '枚');
});
// サイト本体の Worker
const siteFiles = [...texts, ...small];
copy(siteFiles, 'site');
fs.writeFileSync(path.join(OUT, 'site', 'files.js'), manifest(siteFiles) + `export const IMG_MAP = ${JSON.stringify(imgMap, null, 2)};\n`);
fs.writeFileSync(path.join(OUT, 'site', 'index.js'), fs.readFileSync(path.join(path.dirname(OUT), 'src/site.js'), 'utf8'));
fs.copyFileSync(path.join(path.dirname(OUT), 'wrangler.site.toml'), path.join(OUT, 'site', 'wrangler.toml'));
// ---- お知らせ・ブログ（/news/）の部品 ----
const HERE = path.dirname(OUT);
fs.copyFileSync(path.join(HERE, 'src/news.js'), path.join(OUT, 'site', 'news.js'));
fs.copyFileSync(path.join(HERE, 'src/bukken.js'), path.join(OUT, 'site', 'bukken.js'));
fs.copyFileSync(path.join(HERE, 'src/infosheet.js'), path.join(OUT, 'site', 'infosheet.js')); // 物件ごとのインフォシート（2026-12-18）
fs.copyFileSync(path.join(HERE, 'src/admin.html'), path.join(OUT, 'site', 'admin.html.txt'));
// 記事ページのひな形：お役立ちページの頭・ヘッダー・フッターをそのまま使う（サイトを直すと記事ページも一緒に変わる）
let tpl = fs.readFileSync(path.join(SRC, 'guide.html'), 'utf8').replace(/\r\n/g, '\n');
const swap = (re, to) => { if (!re.test(tpl)) throw new Error('ひな形が作れません: ' + re); tpl = tpl.replace(re, to); };
swap(/<title>[^<]*<\/title>/, '<title>{{TITLE}}</title>');
swap(/(<meta name="description" content=")[^"]*/, '$1{{DESC}}');
swap(/(<link rel="canonical" href=")[^"]*/, '$1{{CANON}}');
swap(/(<meta property="og:type" content=")[^"]*/, '$1{{OGTYPE}}');
swap(/(<meta property="og:title" content=")[^"]*/, '$1{{TITLE}}');
swap(/(<meta property="og:description" content=")[^"]*/, '$1{{DESC}}');
swap(/(<meta property="og:url" content=")[^"]*/, '$1{{CANON}}');
swap(/(<meta property="og:image" content=")[^"]*/, '$1{{OGIMG}}');
swap(/<\/head>/, '{{HEADEXTRA}}\n</head>');
swap(/<div class="curtain"[\s\S]*?<\/div><\/div>\n/, '');
swap(/<main id="main">[\s\S]*<\/main>/, '<main id="main">\n{{MAIN}}\n</main>');
tpl = tpl.replace(/ aria-current="page"/g, '');
tpl = tpl.replace(/\b(href|src)="(?!https?:|#|tel:|mailto:|\/)/g, '$1="/');
fs.writeFileSync(path.join(OUT, 'site', 'tpl.js'), 'export default ' + JSON.stringify(tpl) + ';\n');
const red = JSON.parse(fs.readFileSync(path.join(HERE, 'news-import/redirects.json'), 'utf8'));
const slugs = Object.fromEntries(Object.entries(red.slugs).map(([k, v]) => [k.normalize('NFC'), v]));
fs.writeFileSync(path.join(OUT, 'site', 'oldnews.js'), `export const SLUGS = ${JSON.stringify(slugs)};\nexport const UPLOADS = ${JSON.stringify(red.uploads)};\n`);
fs.appendFileSync(path.join(OUT, 'site', 'wrangler.toml'), '\n' + rules + '\n' + groups.map((g, i) => `[[services]]\nbinding = "IMG${i + 1}"\nservice = "seiko-fudousan-img${i + 1}"\n`).join('\n'));
console.log('site', siteFiles.length + 'ファイル', '／使っていない写真（載せない）:', unused.join(', ') || 'なし');
