// SEIKO不動産 ホームページ（2026-12 合同会社turtle ad）
// 動き：開幕の幕／見出しのせり上がり／トップ写真の寄り＋切替／写真の窓開き／横に流れる大きな英字／
//       入口カードの登場／PCで横に流れる写真／流れの線が伸びる／背景のゆっくりした動き
// 動きを減らす設定・GSAPが読めないときは、全部見えたまま（隠さない）
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) root.classList.add('no-motion');

  // ---- ヘッダー：下へスクロールで隠れ、上へで出る／スマホの追従ボタン ----
  var lastY = 0;
  function onScroll() {
    var hd = document.querySelector('.hd'); if (!hd) return;
    var y = window.scrollY;
    hd.classList.toggle('is-solid', y > 40);
    if (!root.classList.contains('menu-open')) hd.classList.toggle('is-hide', y > 500 && y > lastY + 4);
    if (y < lastY - 4) hd.classList.remove('is-hide');
    var sp = document.querySelector('.spbar'); if (sp) sp.classList.toggle('is-on', y > 320);
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  document.addEventListener('DOMContentLoaded', function () {
    onScroll();
    // 念のため：幕が残っていたら外す
    setTimeout(function () { var cu = document.querySelector('.curtain'); if (cu) cu.remove(); }, 4000);

    // ---- メニュー ----
    var mb = document.querySelector('.menu-btn');
    function closeMenu() { root.classList.remove('menu-open'); if (mb) { mb.setAttribute('aria-expanded', 'false'); mb.querySelector('.t').textContent = 'MENU'; } }
    if (mb) mb.addEventListener('click', function () {
      var open = root.classList.toggle('menu-open');
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
      mb.querySelector('.t').textContent = open ? 'CLOSE' : 'MENU';
    });
    document.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', closeMenu); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });

    koma();
    loanCalc();

    var curtain = document.querySelector('.curtain');
    var slides = [].slice.call(document.querySelectorAll('.slide'));
    if (reduce || !window.gsap || !window.ScrollTrigger) { if (curtain) curtain.remove(); heroCaption(0); return; }
    gsap.registerPlugin(ScrollTrigger);

    // ---- 開幕の幕（1回の訪問で最初の1回だけ） ----
    var intro = gsap.timeline({ defaults: { ease: 'power4.out' } });
    var hasCurtain = false;
    if (curtain) {
      var seen = false;
      try { seen = sessionStorage.getItem('seiko-intro') === '1'; sessionStorage.setItem('seiko-intro', '1'); } catch (e) {}
      if (seen) curtain.remove();
      else {
        hasCurtain = true;
        intro.from(curtain.querySelector('img'), { opacity: 0, y: 20, scale: .85, duration: .7 })
             .from(curtain.querySelectorAll('.curtain__bar i'), { scaleX: 0, duration: .5, stagger: .08, ease: 'power2.out' }, '<.1')
             .to(curtain.querySelector('img'), { opacity: 0, y: -20, duration: .3 }, '+=.15')
             .to(curtain, { yPercent: -100, duration: 1, ease: 'power4.inOut', onComplete: function () { curtain.remove(); } });
      }
    }
    var at = hasCurtain ? '-=.5' : .1;
    var heroLines = document.querySelectorAll('.hero__title .ln > span, .ttl .ln > span');
    intro.from(heroLines, { yPercent: 115, rotate: 3, duration: 1.4, stagger: .16 }, at)
         .from('.hero__kicker, .crumb, .phero .kicker', { opacity: 0, y: 14, duration: .9 }, '<.2')
         .from('.hero__sub, .hero__lead, .phero__txt', { opacity: 0, y: 24, duration: 1, stagger: .1, clearProps: 'transform,opacity' }, '<.3')
         .from('.hero .btns > *, .phero .btns > *', { opacity: 0, y: 20, duration: .9, stagger: .08, clearProps: 'transform,opacity' }, '<.2')
         .from('.hero__doors a', { yPercent: 100, duration: .9, stagger: .08, ease: 'power3.out', clearProps: 'transform' }, '<.1')
         .from('.hero__meta, .ring, .ring__c', { opacity: 0, duration: 1 }, '<.2')
         .from('.phero__img', { clipPath: 'inset(100% 0 0 0 round 40px)', duration: 1.4, ease: 'power4.inOut' }, hasCurtain ? '<-1' : .15)
         .from('.phero__img img', { scale: 1.3, duration: 2.2, ease: 'power2.out' }, '<')
         .from('.phero__chip', { scale: 0, rotate: -20, duration: .8, ease: 'back.out(2)' }, '<1')
         .from('.phero__big', { xPercent: 20, opacity: 0, duration: 1.8, ease: 'power3.out' }, '<-1');
    // 4つの動詞の下線が順に伸びる
    gsap.utils.toArray('.hero__title .v').forEach(function (v, i) {
      gsap.fromTo(v, { '--s': 0 }, { '--s': 1, duration: .8, delay: (hasCurtain ? 2.1 : .9) + i * .18, ease: 'power3.out' });
    });

    // ---- トップの写真：ゆっくり寄りながら切り替わる ----
    if (slides.length) {
      var cur = 0;
      var show = function (i, d) {
        slides.forEach(function (s, k) { s.classList.toggle('is-on', k === i); });
        heroCaption(i, d);
        gsap.fromTo(slides[i].querySelector('img'), { scale: 1.18, xPercent: i % 2 ? 2 : -2 }, { scale: 1.02, xPercent: 0, duration: d + 1.6, ease: 'none' });
      };
      show(0, 7);
      (function loop() {
        setTimeout(function () {
          cur = (cur + 1) % slides.length;
          var img = slides[cur].querySelector('img'); if (img.loading === 'lazy') img.loading = 'eager';
          show(cur, 6); loop();
        }, cur === 0 ? 7000 : 6000);
      })();
      gsap.to('.hero__slides', { yPercent: 16, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero__body', { yPercent: -30, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    }

    // ---- 下層ページの頭：写真と英字がゆっくり動く ----
    if (document.querySelector('.phero__img')) gsap.fromTo('.phero__img > img', { yPercent: -5 }, { yPercent: 5, ease: 'none', scrollTrigger: { trigger: '.phero', start: 'top top', end: 'bottom top', scrub: true } });
    if (document.querySelector('.phero__big')) gsap.to('.phero__big', { xPercent: -18, ease: 'none', scrollTrigger: { trigger: '.phero', start: 'top top', end: 'bottom top', scrub: true } });

    // ---- 見出し：行ごとにせり上がる ----
    gsap.utils.toArray('.h2, .ceo__q').forEach(function (h) {
      var l = h.querySelectorAll('.ln > span'); if (!l.length) return;
      gsap.from(l, { yPercent: 115, rotate: 2, duration: 1.2, stagger: .12, ease: 'power4.out', scrollTrigger: { trigger: h, start: 'top 88%', once: true } });
    });
    gsap.utils.toArray('.kicker').forEach(function (k) {
      if (k.closest('.phero')) return;
      gsap.from(k, { opacity: 0, x: -20, duration: .9, ease: 'power3.out', clearProps: 'transform,opacity', scrollTrigger: { trigger: k, start: 'top 90%', once: true } });
    });

    // ---- 写真：下から窓が開くように現れる ----
    gsap.utils.toArray('.pic').forEach(function (p) {
      if (p.closest('.phero') || p.closest('.strip')) return;
      var img = p.querySelector('img');
      var tl = gsap.timeline({ scrollTrigger: { trigger: p, start: 'top 88%', once: true } });
      tl.fromTo(p, { clipPath: 'inset(100% 0% 0% 0% round 22px)' }, { clipPath: 'inset(0% 0% 0% 0% round 22px)', duration: 1.4, ease: 'power4.inOut', clearProps: 'clipPath' });
      if (img) tl.from(img, { scale: 1.25, duration: 2, ease: 'power3.out' }, '<');
    });

    // ---- 4つの入口：カードが順に立ち上がる ----
    var doors = gsap.utils.toArray('.door');
    if (doors.length) {
      gsap.fromTo(doors, { y: 120, rotate: function (i) { return [-6, 4, -3, 5][i % 4]; }, opacity: 0 }, { y: 0, rotate: 0, opacity: 1, duration: 1.2, stagger: .12, ease: 'power4.out', clearProps: 'transform,opacity,rotate,translate', scrollTrigger: { trigger: '.doors__grid', start: 'top 85%', once: true } });
      gsap.from('.door__en', { yPercent: 60, opacity: 0, duration: 1.1, stagger: .12, delay: .35, ease: 'power3.out', clearProps: 'transform,opacity', scrollTrigger: { trigger: '.doors__grid', start: 'top 85%', once: true } });
    }
    var types = gsap.utils.toArray('.type');
    if (types.length) gsap.fromTo(types, { y: 80, rotate: function (i) { return [-3, 2, -2][i % 3]; }, opacity: 0 }, { y: 0, rotate: 0, opacity: 1, duration: 1.1, stagger: .12, ease: 'power4.out', clearProps: 'transform,opacity,rotate,translate', scrollTrigger: { trigger: types[0].parentNode, start: 'top 85%', once: true } });

    // ---- 文・カード：ふわっと上がる ----
    ScrollTrigger.batch('[data-up]', {
      start: 'top 92%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 44, duration: 1, stagger: .1, ease: 'power3.out', overwrite: true, clearProps: 'transform,opacity' }); }
    });

    // ---- 大きな番号（WHY・ポイント）が回りながら出る ----
    gsap.utils.toArray('.why__no, .point__no, .card__no, .topic__no').forEach(function (n) {
      gsap.from(n, { scale: .4, rotate: -25, opacity: 0, duration: 1, ease: 'back.out(1.8)', clearProps: 'transform,opacity,rotate,scale', scrollTrigger: { trigger: n, start: 'top 90%', once: true } });
    });

    // ---- 流れ：線がスクロールに合わせて伸びる ----
    gsap.utils.toArray('.flow').forEach(function (f) {
      var line = f.querySelector('.flow__line');
      if (line) gsap.fromTo(line, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: f, start: 'top 75%', end: 'bottom 60%', scrub: .6 } });
      f.querySelectorAll('.flow__n').forEach(function (n) {
        gsap.from(n, { scale: .3, opacity: 0, duration: .7, ease: 'back.out(2)', clearProps: 'transform,opacity,scale', scrollTrigger: { trigger: n, start: 'top 82%', once: true } });
      });
    });

    // ---- 横に流れる大きな英字（スクロールの速さで速くなる） ----
    gsap.utils.toArray('.marquee').forEach(function (m) {
      var tr = m.querySelector('.marquee__track');
      tr.innerHTML += tr.innerHTML;
      tr.querySelectorAll('.marquee__item').forEach(function (it, i) { if (i >= tr.children.length / 2) it.setAttribute('aria-hidden', 'true'); });
      var dir = m.dataset.dir === 'r' ? 1 : -1;
      var tw = gsap.fromTo(tr, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: 36, ease: 'none', repeat: -1 });
      ScrollTrigger.create({ trigger: m, start: 'top bottom', end: 'bottom top', onUpdate: function (self) {
        var v = Math.min(Math.abs(self.getVelocity()) / 200, 7);
        gsap.to(tw, { timeScale: (1 + v) * (self.direction < 0 ? -1 : 1), duration: .2, overwrite: true });
        gsap.to(tw, { timeScale: 1, duration: 1.4, delay: .25 });
      } });
    });

    // ---- 透かしの英字 ----
    gsap.utils.toArray('.ghost, .ft__ghost').forEach(function (g, i) {
      gsap.fromTo(g, { xPercent: i % 2 ? -10 : 6 }, { xPercent: i % 2 ? 4 : -12, ease: 'none', scrollTrigger: { trigger: g.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 背景がゆっくり動く ----
    gsap.utils.toArray('.erben__bg, .cta__bg').forEach(function (b) {
      gsap.fromTo(b, { yPercent: -8 }, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: b.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });
    gsap.utils.toArray('.ceo__tag').forEach(function (t) {
      gsap.from(t, { scale: 0, rotate: -30, duration: .9, ease: 'back.out(2)', clearProps: 'transform', scrollTrigger: { trigger: t, start: 'top 92%', once: true } });
    });
    gsap.utils.toArray('.dog__pic').forEach(function (d) {
      gsap.to(d, { rotate: 4, yoyo: true, repeat: -1, duration: 2.4, ease: 'sine.inOut' });
    });

    // ---- 写真の列：パソコンでは画面を止めて横に流れる ----
    var mm = gsap.matchMedia();
    mm.add('(min-width: 900px)', function () {
      gsap.utils.toArray('.strip').forEach(function (st) {
        var tr = st.querySelector('.strip__track');
        var dist = function () { return Math.max(0, tr.scrollWidth - st.clientWidth); };
        gsap.to(tr, { x: function () { return -dist(); }, ease: 'none',
          scrollTrigger: { trigger: st, start: 'center center', end: function () { return '+=' + dist(); }, pin: true, scrub: 1, invalidateOnRefresh: true } });
        st.querySelectorAll('.strip__item img').forEach(function (im) {
          gsap.fromTo(im, { scale: 1.15 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: st, start: 'top bottom', end: 'bottom top', scrub: true } });
        });
      });
    });
    // スマホ：写真の列もふわっと出す
    mm.add('(max-width: 899px)', function () {
      gsap.utils.toArray('.strip__item').forEach(function (it) {
        gsap.from(it, { opacity: 0, x: 60, duration: 1, ease: 'power3.out', clearProps: 'transform,opacity', scrollTrigger: { trigger: it, start: 'top 90%', once: true } });
      });
    });

    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });

  // トップの写真の番号と進捗線
  function heroCaption(i, d) {
    var n = document.querySelector('.hero__count b'), bar = document.querySelector('.hero__bar i');
    if (!n) return;
    n.textContent = ('0' + (i + 1)).slice(-2);
    if (bar && d) { root.style.setProperty('--dur', d + 's'); bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
  }

  // ---- 物件の切り替えタブ（アットホームのコマ部品） ----
  function koma() {
    document.querySelectorAll('.koma').forEach(function (k) {
      var tabs = [].slice.call(k.querySelectorAll('[role=tab]'));
      tabs.forEach(function (t) {
        t.addEventListener('click', function () {
          tabs.forEach(function (x) {
            var on = x === t;
            x.setAttribute('aria-selected', on ? 'true' : 'false');
            var p = document.getElementById(x.getAttribute('aria-controls'));
            if (p) p.hidden = !on;
          });
          if (window.ScrollTrigger) ScrollTrigger.refresh();
        });
      });
    });
  }

  // ---- ローンの計算（元利均等返済・ボーナス払いなし） ----
  function loanCalc() {
    var form = document.querySelector('.calc'); if (!form) return;
    var amt = form.querySelector('#amt'), yrs = form.querySelector('#yrs'), rate = form.querySelector('#rate');
    function yen(n) { return Math.round(n).toLocaleString('ja-JP'); }
    function calc() {
      var P = amt.value * 10000, n = yrs.value * 12, r = rate.value / 100 / 12;
      var m = r === 0 ? P / n : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
      var total = m * n, interest = total - P;
      form.querySelector('[for=amt] output').innerHTML = (+amt.value).toLocaleString('ja-JP') + '<small>万円</small>';
      form.querySelector('[for=yrs] output').innerHTML = yrs.value + '<small>年</small>';
      form.querySelector('[for=rate] output').innerHTML = (+rate.value).toFixed(2) + '<small>%</small>';
      form.querySelector('.calc__big span').textContent = yen(m);
      form.querySelector('[data-o=total]').textContent = yen(total) + '円';
      form.querySelector('[data-o=int]').textContent = yen(interest) + '円';
      form.querySelector('.calc__bar i').style.width = (P / total * 100) + '%';
    }
    [amt, yrs, rate].forEach(function (i) { i.addEventListener('input', calc); });
    form.querySelectorAll('.quick button').forEach(function (b) {
      b.addEventListener('click', function () { amt.value = b.dataset.v; calc(); });
    });
    calc();
  }
})();

/* フォーム送信：?type= で内容を選んだ状態にする／n8n（SEIKO HP問い合わせ・来店予約受付）へ送る
   送り先メール（info@seiko-fudousan.jp）はn8n側で決める。ここにメールアドレスは書かない */
(function(){
  var ENDPOINT='https://turtlead.app.n8n.cloud/webhook/seiko-contact';
  var p=new URLSearchParams(location.search).get('type');
  if(p){var r=document.querySelector('.fm input[name=type][value="'+p+'"]'); if(r) r.checked=true;}
  var no=new URLSearchParams(location.search).get('no');
  if(no&&/^[0-9-]{3,12}$/.test(no)){var t=document.querySelector('.fm textarea[name=msg]'); if(t&&!t.value) t.value='物件番号 '+no+' について問い合わせます。\n';}
  function label(f,name,value){
    var el=f.querySelector('[name="'+name+'"][value="'+value+'"]');
    if(el&&el.parentNode&&el.type==='radio') return el.parentNode.textContent.trim();
    return value;
  }
  [].forEach.call(document.querySelectorAll('[data-send-form]'),function(f){
    var done=f.querySelector('.fm__done'), err=f.querySelector('.fm__err'), btn=f.querySelector('.fm__send');
    f.addEventListener('submit',function(e){
      e.preventDefault();
      if(btn.disabled) return;
      var data={form:f.getAttribute('data-send-form'),page:location.href};
      [].forEach.call(f.elements,function(el){
        if(!el.name||el.disabled) return;
        if((el.type==='radio'||el.type==='checkbox')&&!el.checked) return;
        data[el.name]=(el.type==='radio')?label(f,el.name,el.value):el.value;
      });
      btn.disabled=true; if(err) err.hidden=true;
      var show=function(ok){
        btn.disabled=ok; var m=ok?done:err;
        if(ok){f.reset(); if(typeof gtag==='function') gtag('event','generate_lead',{form_name:data.form});}
        if(m){m.hidden=false;m.scrollIntoView({block:'center',behavior:'smooth'});}
      };
      fetch(ENDPOINT,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
        .then(function(r){ if(r.ok) return show(true);
          return r.json().then(function(j){ if(err&&j&&j.error){err.firstChild.textContent=j.error+'。うまくいかないときは、お電話（';} show(false); },function(){show(false);}); })
        .catch(function(){show(false);});
    });
  });
})();

/* GA4：電話・LINE・Instagramのクリックを数える（GA4のタグが入っているときだけ動く） */
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[href]'); if(!a||typeof gtag!=='function') return;
  var h=a.getAttribute('href')||'';
  if(h.indexOf('tel:')===0) gtag('event','click_tel',{link_url:h});
  else if(/line\.me|lin\.ee/.test(h)) gtag('event','click_line',{link_url:h});
  else if(/instagram\.com/.test(h)) gtag('event','click_instagram',{link_url:h});
});
