const {chromium}=require('playwright');
const css=`@import url('https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700;900&display=block');
*{margin:0;box-sizing:border-box}body{width:1920px;height:1080px;background:#f6f3ec;font-family:'Zen Kaku Gothic New';font-weight:700;color:#1b2a44;position:relative;overflow:hidden}
.l{position:absolute;left:100px;top:0;width:1060px;height:850px;display:flex;flex-direction:column;justify-content:center}
.k{font-size:64px;color:#8a5a12;margin-bottom:22px}h1{font-size:104px;line-height:1.2;font-weight:900}h2{font-size:72px;line-height:1.25;font-weight:900;margin-bottom:38px}
.m{font-size:46px;line-height:1.5;background:#fff;border:2px solid #d9d2c2;border-radius:14px;padding:22px 34px;margin-bottom:20px}
table{border-collapse:collapse;font-size:56px;line-height:1.4;background:#fff}td{border:2px solid #d9d2c2;padding:18px 24px;vertical-align:top}td:first-child{white-space:nowrap;color:#5d6678}
.p{font-size:150px;font-weight:900;line-height:1.1}.p small{font-size:56px}.n{font-size:48px;line-height:1.5;color:#3c465a;margin-top:26px}
.c{position:absolute;left:100px;width:1060px;bottom:64px;text-align:left;font-size:54px;line-height:1.4;border-top:3px solid #1b2a44;padding-top:20px}
.a{position:absolute;right:80px;width:600px;bottom:18px;text-align:center;font-size:40px;color:#3c465a;white-space:nowrap}`;
const S=[
['<div class="k">工務店・リフォーム会社さんへ</div><h1>施工事例を、<br>15秒の<br>アニメ動画に。</h1>','工務店・リフォーム会社さんへ。<br>施工事例を、アニメ動画にしませんか。'],
['<h2>送るのは、写真と<br>短いメモだけ</h2><div class="m">台所が暗くて狭い</div><div class="m">間の壁を取った</div><div class="m">庭が見えるように窓を大きくした</div>','写真と短いメモを送るだけ。<br>写真がなくても作れます。'],
['<h2>台本は、作る前に確かめられます</h2><table><tr><td>0〜3秒</td><td>暗くて、せまかったキッチン。</td></tr><tr><td>3〜7秒</td><td>壁をなくすと、庭の光が入ってきた。</td></tr><tr><td>7〜11秒</td><td>庭が見える、明るいキッチンに。</td></tr><tr><td>11〜15秒</td><td>会社名と、しめのひとこと</td></tr></table>','台本は、先にメールで。<br>違う所は、制作の前に直せます。'],
['<h2 style="font-size:96px;margin:0">工事の前から、<br>できあがりまで。</h2><div class="n">15秒・縦長（MP4）<br>文字・ナレーション入り</div>','できあがりは、15秒の縦長動画。<br>工事の前と後を見せます。'],
['<div class="k">施工事例のアニメ動画</div><div class="p">1本 9,800円<small>（税込）</small></div><div class="n">映像はAIで描いた絵です。<br>形や寸法は、実際と同じにはなりません。</div><div style="font-size:60px;margin-top:30px;font-weight:900">turtle-ad.com/jirei/douga</div><div style="font-size:34px;margin-top:18px;color:#3c465a">合同会社turtle ad ／ VOICEVOX:玄野武宏</div>','1本9,800円、税込みです。<br>くわしくは、説明文のリンクからどうぞ。']];
(async()=>{const b=await chromium.launch({args:['--ignore-certificate-errors']});const p=await b.newPage({viewport:{width:1920,height:1080}});
for(let i=0;i<S.length;i++){await p.setContent(`<style>${css}</style><div class="l"${i==2?' style="width:1720px"':''}>${S[i][0]}</div><div class="c">${S[i][1]}</div><div class="a"${i==2?' hidden':''}>架空の施工事例・AIで作成</div>`,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);console.log(i+1,await p.evaluate(()=>[document.fonts.check("900 40px 'Zen Kaku Gothic New'",'壁'),document.fonts.size,document.querySelector('.l').scrollWidth,document.querySelector('.l').scrollHeight,Math.round(document.querySelector('.c').getBoundingClientRect().top)]));await p.screenshot({path:`w${i+1}.png`})}
await b.close()})()
