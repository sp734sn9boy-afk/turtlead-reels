const {chromium}=require('playwright');
const css=`@import url('https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@700;900&display=block');
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;font-family:'Zen Kaku Gothic New';font-weight:900;color:#fff;position:relative}
.b{position:absolute;left:60px;right:60px;line-height:1.12;letter-spacing:-.01em;text-shadow:0 4px 26px rgba(10,16,30,.85),0 0 6px rgba(10,16,30,.7)}
.c{position:absolute;left:60px;right:180px;top:1290px;text-align:center}.c span{display:inline-block;background:rgba(18,24,38,.82);font-size:50px;line-height:1.35;padding:12px 32px;border-radius:12px}
.ai{position:absolute;left:60px;right:180px;top:1205px;text-align:center;font-size:32px;font-weight:700;text-shadow:0 1px 5px #000,0 0 3px #000}.ai i{display:inline-block;font-style:normal;background:rgba(18,24,38,.66);padding:6px 20px;border-radius:8px}y{color:#ffd879}
.g{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(rgba(12,18,32,.72),rgba(12,18,32,0))}`;
const ai='';
const w='工務店・リフォーム会社さんへ';
const S={
ai:'<div class="ai"><i>架空の施工事例・AIで作成</i></div>',
s1:`<div class="g" style="height:420px"></div><div class="b" style="top:150px;font-size:62px">${w}</div><div class="b" style="top:240px;font-size:232px">施工<br>写真、</div><div class="b" style="top:775px;font-size:150px"><y>眠って<br>いませんか</y></div><div class="c"><span>施工写真、眠っていませんか。</span></div>`,
s2:`<div class="g"></div><div class="b" style="top:160px;font-size:138px">工事の写真を<br><y>アニメ動画に</y></div><div class="c"><span>工事の写真と困りごとから、<br>アニメ動画を作ります。</span></div>`,
s3:`<div class="g"></div><div class="b" style="top:160px;font-size:138px">工事の前から<br><y>できあがりまで</y></div><div class="c"><span>工事の前から、<br>できあがりまで、15秒に。</span></div>`,
s4:`<div class="g" style="height:1060px;background:linear-gradient(rgba(12,18,32,.88) 68%,rgba(12,18,32,0))"></div><div class="b" style="top:160px;font-size:50px">工務店・リフォーム会社向け</div><div class="b" style="top:240px;font-size:118px">施工事例を、<br><y>15秒の<br>アニメ動画に。</y></div><div class="b" style="top:660px;font-size:88px">1本 9,800円<small style="font-size:42px">（税込）</small></div><div class="b" style="top:775px;font-size:58px">turtle-ad.com/jirei/douga</div><div class="c"><span>施工事例を動画に。1本9,800円。</span></div><div class="ai" style="top:1400px"><i>合同会社turtle ad ／ VOICEVOX:玄野武宏</i></div>`};
(async()=>{const b=await chromium.launch({args:['--ignore-certificate-errors']});const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const k in S){await p.setContent(`<style>${css}</style>${S[k]}`,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);console.log(k,await p.evaluate(()=>[document.fonts.check("900 40px 'Zen Kaku Gothic New'",'壁'),document.fonts.size,...[...document.querySelectorAll('.b,.c span')].map(e=>e.scrollWidth+'/'+e.clientWidth)]));await p.screenshot({path:k+'.png',omitBackground:true})}
await b.close()})()
