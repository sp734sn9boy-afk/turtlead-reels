'use strict';
const manifest=JSON.parse(document.getElementById('manifest').textContent),pages=manifest.pages;
const book=document.getElementById('book'),viewport=document.getElementById('viewport'),mq=matchMedia('(max-width:759px)');
document.title=document.querySelector("title").textContent;
document.querySelector('h1').replaceChildren(document.createTextNode(`${manifest.area}版 `),Object.assign(document.createElement('span'),{textContent:manifest.issue}));
let current=0,zoom=1,touchStart=null,turnTimer=null,turning=false;
function groups(){if(mq.matches)return pages.map((_,i)=>[i]);const list=[[null,0]];for(let i=1;i<pages.length;i+=2)list.push([i,i+1<pages.length?i+1:null]);return list;}
function currentGroup(){return groups().findIndex(g=>g.includes(current));}
function render(direction=''){
 clearTimeout(turnTimer);turning=false;book.removeAttribute('aria-busy');
 const gs=groups(),gi=currentGroup(),g=gs[gi];book.replaceChildren();book.dataset.pages=g.filter(i=>i!==null).map(i=>i+1).join(',');book.dataset.layout=mq.matches?'single':'spread';
 const height=Math.min(viewport.clientHeight-20,780),width=mq.matches?Math.min(viewport.clientWidth-20,height*595.276/841.89):Math.min(viewport.clientWidth-20,height*595.276/841.89*2);
 book.style.width=Math.max(100,width)*zoom+'px';
 for(const i of g){const div=document.createElement('div');div.className='page'+(i===null?' blank':'')+(direction?' turn-'+direction:'');if(i!==null){const img=document.createElement('img');img.src=zoom>1?pages[i].zoom:pages[i].image;img.alt=`${manifest.area}版 ${i+1}ページ`;img.decoding='async';img.onerror=()=>{document.getElementById('error').textContent='ページ画像を読み込めません。再読み込みしてください。';};div.append(img);}book.append(div);}
 document.getElementById('counter').textContent=g.filter(i=>i!==null).map(i=>i+1).join('–')+' / '+pages.length+'ページ';document.getElementById('prev').disabled=gi===0;document.getElementById('next').disabled=gi===gs.length-1;
 document.getElementById('zoom').textContent=Math.round(zoom*100)+'%';document.getElementById('plus').disabled=zoom>=3;document.getElementById('minus').disabled=zoom<=1;document.getElementById('jump').value=current;
 document.getElementById('mode').textContent=mq.matches?'1ページ表示':'見開き表示';
 document.querySelectorAll('#thumbs button').forEach((b,i)=>b.setAttribute('aria-current',g.includes(i)?'page':'false'));
 for(const i of gs[Math.min(gi+1,gs.length-1)])if(i!==null){const im=new Image();im.src=pages[i].image;}
}
function move(step){
 if(turning)return;
 const gs=groups(),old=gs[currentGroup()],next=Math.max(0,Math.min(gs.length-1,currentGroup()+step));
 if(next===currentGroup())return;
 current=gs[next].find(i=>i!==null);viewport.scrollTo(0,0);render();
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 const mobile=mq.matches,direction=step>0?'next':'prev',front=mobile?old[0]:old[step>0?1:0],back=mobile?null:gs[next][step>0?0:1];
 const leaf=document.createElement('div');leaf.className=`paper-leaf paper-${direction}${mobile?' paper-single':''}`;leaf.setAttribute('aria-hidden','true');
 for(const [side,index] of [['front',front],['back',back]]){const face=document.createElement('div');face.className=`paper-face paper-${side}`;if(index!==null&&index!==undefined){const img=document.createElement('img');img.src=zoom>1?pages[index].zoom:pages[index].image;img.alt='';face.append(img);}leaf.append(face);}
 if(!mobile){const still=old[step>0?0:1];if(still!==null&&still!==undefined){const panel=document.createElement('div');panel.className=`paper-still paper-still-${direction}`;panel.setAttribute('aria-hidden','true');const img=document.createElement('img');img.src=zoom>1?pages[still].zoom:pages[still].image;img.alt='';panel.append(img);book.append(panel);}}
 turning=true;book.setAttribute('aria-busy','true');book.append(leaf);
 const finish=()=>{book.querySelectorAll('.paper-leaf,.paper-still').forEach(x=>x.remove());turning=false;book.removeAttribute('aria-busy');clearTimeout(turnTimer);};
 leaf.addEventListener('animationend',finish,{once:true});turnTimer=setTimeout(finish,1000);
}
function jump(i){current=i;viewport.scrollTo(0,0);render();}
document.getElementById('prev').onclick=()=>move(-1);document.getElementById('next').onclick=()=>move(1);
document.getElementById('plus').onclick=()=>{zoom=Math.min(3,zoom+.5);render();};document.getElementById('minus').onclick=()=>{zoom=Math.max(1,zoom-.5);render();};document.getElementById('reset').onclick=()=>{zoom=1;render();};
const select=document.getElementById('jump'),thumbs=document.getElementById('thumbs');pages.forEach((p,i)=>{const option=document.createElement('option');option.value=i;option.textContent=i+1;select.append(option);const b=document.createElement('button');b.setAttribute('aria-label',`${i+1}ページへ`);const im=document.createElement('img');im.src=p.thumb;im.loading='lazy';im.alt='';b.append(im,document.createTextNode(String(i+1)));b.onclick=()=>jump(i);thumbs.append(b);});select.onchange=()=>jump(Number(select.value));
document.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(e.key==='ArrowRight'){e.preventDefault();move(1);}if(e.key==='ArrowLeft'){e.preventDefault();move(-1);}});
viewport.addEventListener('touchstart',e=>{touchStart=e.touches.length===1?[e.touches[0].clientX,e.touches[0].clientY]:null;},{passive:true});
viewport.addEventListener('touchcancel',()=>{touchStart=null;},{passive:true});
viewport.addEventListener('touchend',e=>{const start=touchStart;touchStart=null;if(!start||zoom!==1||e.touches.length||!e.changedTouches.length)return;const dx=e.changedTouches[0].clientX-start[0],dy=e.changedTouches[0].clientY-start[1];if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.5)move(dx<0?1:-1);},{passive:true});
mq.addEventListener('change',()=>render());window.addEventListener('resize',()=>render());render();

