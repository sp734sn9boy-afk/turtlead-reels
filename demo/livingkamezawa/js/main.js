/* リビング亀沢 見本A */
(function(){
  var html=document.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasGsap=!!(window.gsap&&window.ScrollTrigger);
  if(!hasGsap||reduce){html.classList.remove('anim');}

  /* ヘッダーと相談ピル */
  var hd=document.querySelector('.hd');
  var isTop=document.body.classList.contains('top');
  function onScroll(){
    var y=window.scrollY||window.pageYOffset;
    if(hd&&isTop){hd.classList.toggle('is-solid',y>window.innerHeight*0.75);}
    html.classList.toggle('show-dock',y>(isTop?window.innerHeight*0.6:160));
  }
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  /* メニュー（ふすま） */
  var menu=document.getElementById('menu');
  var openBtn=document.querySelector('.menu-btn');
  var closeBtn=menu&&menu.querySelector('.close-btn');
  var lenis=null;
  function setMenu(open){
    if(!menu)return;
    menu.classList.toggle('open',open);
    menu.setAttribute('aria-hidden',open?'false':'true');
    if(openBtn)openBtn.setAttribute('aria-expanded',open?'true':'false');
    document.body.style.overflow=open?'hidden':'';
    if(lenis){open?lenis.stop():lenis.start();}
    if(open&&closeBtn){setTimeout(function(){closeBtn.focus();},420);}else if(openBtn){openBtn.focus();}
  }
  if(openBtn)openBtn.addEventListener('click',function(){setMenu(true);});
  if(closeBtn)closeBtn.addEventListener('click',function(){setMenu(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&menu&&menu.classList.contains('open'))setMenu(false);});

  /* 横に流れるギャラリー */
  document.querySelectorAll('[data-reel]').forEach(function(box){
    var reel=box.querySelector('.reel');
    box.querySelectorAll('[data-dir]').forEach(function(b){
      b.addEventListener('click',function(){
        var card=reel.querySelector('article');var w=card?card.getBoundingClientRect().width+24:400;
        reel.scrollBy({left:w*parseInt(b.getAttribute('data-dir'),10),behavior:reduce?'auto':'smooth'});
      });
    });
  });

  /* ビフォーアフター */
  document.querySelectorAll('.ba-item').forEach(function(item){
    var ba=item.querySelector('.ba');
    var btns=item.querySelectorAll('.ba-tabs button');
    var st=null;
    function setCut(v){ba.style.setProperty('--cut',v+'%');}
    function press(which){btns.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-v')===which?'true':'false');});}
    setCut(reduce||!hasGsap?100:100);press('before');
    btns.forEach(function(b){
      b.addEventListener('click',function(){
        var v=b.getAttribute('data-v');press(v);
        if(st){st.kill();st=null;}
        var to=v==='after'?0:100;
        if(hasGsap&&!reduce){var o={c:parseFloat(getComputedStyle(ba).getPropertyValue('--cut'))||100};gsap.to(o,{c:to,duration:1.1,ease:'power2.inOut',onUpdate:function(){setCut(o.c);}});}
        else setCut(to);
      });
    });
    if(hasGsap&&!reduce){
      st=ScrollTrigger.create({trigger:ba,start:'top 80%',end:'center 45%',scrub:0.6,
        onUpdate:function(s){var c=100-s.progress*100;setCut(c);press(c<50?'after':'before');}});
    }
  });

  /* フォーム（見本なので送らない） */
  var form=document.querySelector('form.form');
  if(form){form.addEventListener('submit',function(e){e.preventDefault();var m=form.querySelector('.form-msg');if(m){m.classList.add('on');m.focus();}});}

  if(!hasGsap||reduce)return;

  gsap.registerPlugin(ScrollTrigger);

  /* なめらかスクロール */
  if(window.Lenis){
    lenis=new Lenis({lerp:0.09,smoothWheel:true});
    lenis.on('scroll',ScrollTrigger.update);
    gsap.ticker.add(function(t){lenis.raf(t*1000);});
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){var id=a.getAttribute('href');if(id.length>1&&document.querySelector(id)){e.preventDefault();lenis.scrollTo(id,{offset:-90});}});});
  }

  /* 写真がマスクから現れる */
  gsap.utils.toArray('[data-mask]').forEach(function(el){
    var img=el.querySelector('img');
    var tl=gsap.timeline({scrollTrigger:{trigger:el,start:'top 86%',once:true}});
    tl.to(el,{clipPath:'inset(0 0 0% 0)',duration:1.5,ease:'expo.inOut'},0);
    if(img)tl.to(img,{scale:1,duration:2.2,ease:'expo.out'},0.15);
  });
  /* 文字がふわっと */
  gsap.utils.toArray('[data-up]').forEach(function(el){
    gsap.to(el,{opacity:1,y:0,duration:1.3,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 88%',once:true}});
  });
  /* 写真の帯：ゆっくり視差 */
  gsap.utils.toArray('[data-parallax]').forEach(function(el){
    var img=el.querySelector('img');if(!img)return;
    gsap.fromTo(img,{yPercent:-7},{yPercent:7,ease:'none',scrollTrigger:{trigger:el,start:'top bottom',end:'bottom top',scrub:true}});
  });
  /* 大きな英字が横にゆっくり */
  gsap.utils.toArray('[data-drift]').forEach(function(el){
    gsap.fromTo(el,{xPercent:6},{xPercent:-6,ease:'none',scrollTrigger:{trigger:el.parentNode,start:'top bottom',end:'bottom top',scrub:true}});
  });
  /* ヒーロー：スクロールで写真が少し沈む */
  var hero=document.querySelector('.hero-ph');
  if(hero){gsap.to(hero,{yPercent:12,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});}

  window.addEventListener('load',function(){ScrollTrigger.refresh();});
})();
