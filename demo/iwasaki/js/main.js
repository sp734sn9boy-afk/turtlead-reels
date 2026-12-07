/* 岩﨑塗装店 見本サイト 共通JS  制作：合同会社turtle ad */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasG = !!(window.gsap && window.ScrollTrigger);
  window.__iwasakiReady = true;
  if (!hasG || reduce) root.classList.remove('js');
  if (hasG) gsap.registerPlugin(ScrollTrigger);

  /* ---- ヘッダー ---- */
  var hd = document.querySelector('.hd');
  var lastY = window.scrollY;
  function onScroll() {
    var y = window.scrollY;
    if (!hd) return;
    hd.classList.toggle('is-scrolled', y > 40);
    if (!root.classList.contains('menu-open')) {
      if (y > lastY && y > 300) hd.classList.add('is-hidden');
      else if (y < lastY - 4 || y < 300) hd.classList.remove('is-hidden');
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---- スマホのメニュー ---- */
  var btn = document.querySelector('.hd__btn');
  var menu = document.getElementById('menu');
  function setMenu(open) {
    if (!btn || !menu) return;
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
    menu.classList.toggle('is-open', open);
    menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    root.classList.toggle('menu-open', open);
    if (open) { var f = menu.querySelector('a'); if (f) f.focus(); } else btn.focus({ preventScroll: true });
  }
  if (btn && menu) {
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('is-open')) setMenu(false); });
    [].forEach.call(menu.querySelectorAll('a'), function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  }

  /* ---- 見本フォーム（送信しない） ---- */
  var form = document.getElementById('demoForm');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var m = document.getElementById('formMsg');
    if (m) { m.hidden = false; m.focus(); }
  });

  /* ---- ビフォーアフター（指で動かせる） ---- */
  [].forEach.call(document.querySelectorAll('.js-ba'), function (box) {
    var input = box.querySelector('input');
    function set(v) { box.style.setProperty('--pos', v + '%'); }
    if (!input) return;
    input.addEventListener('input', function () { box.classList.add('is-touched'); box.__touched = true; set(input.value); });
    set(input.value);
    box.__set = function (v) { input.value = v; set(v); };
  });

  /* ---- 文字を1字ずつに分ける ---- */
  function splitChars(el) {
    var lines = el.querySelectorAll('.ln');
    var targets = lines.length ? lines : [el];
    [].forEach.call(targets, function (t) {
      [].slice.call(t.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split('').forEach(function (c) {
            var s = document.createElement('span'); s.className = 'ch'; s.textContent = c; s.setAttribute('aria-hidden', 'true'); frag.appendChild(s);
          });
          t.replaceChild(frag, n);
        } else if (n.nodeType === 1 && !n.classList.contains('ch')) {
          var txt = n.textContent; n.textContent = '';
          txt.split('').forEach(function (c) { var s = document.createElement('span'); s.className = 'ch'; s.textContent = c; s.setAttribute('aria-hidden', 'true'); n.appendChild(s); });
        }
      });
    });
  }

  /* ---- ローディング幕（1回だけ・4秒で必ず外す） ---- */
  var loader = document.querySelector('.loader');
  var started = false;
  function startIntro() {
    if (started) return; started = true;
    if (loader) { loader.classList.add('is-done'); setTimeout(function () { loader.style.display = 'none'; }, 900); }
    try { sessionStorage.setItem('iwasakiLoaded', '1'); } catch (e) {}
    intro();
  }
  if (loader && !root.classList.contains('no-loader')) {
    var minT = new Promise(function (r) { setTimeout(r, 2300); });
    var loadP = new Promise(function (r) { if (document.readyState === 'complete') r(); else window.addEventListener('load', r); });
    Promise.all([minT, loadP]).then(startIntro);
    setTimeout(startIntro, 4000);
  } else {
    if (loader) loader.style.display = 'none';
    document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', startIntro) : startIntro();
  }

  /* ---- 最初の画面の演出 ---- */
  function intro() {
    heroPhotos(hasG && !reduce);
    if (!hasG || reduce) return;
    var title = document.querySelector('.hero__title, .pg h1');
    if (title) splitChars(title);
    var tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
    if (title) tl.fromTo(title.querySelectorAll('.ch'), { opacity: 0, yPercent: 110, rotate: 10 }, { opacity: 1, yPercent: 0, rotate: 0, duration: .7, stagger: .045 });
    tl.to('.hero__kicker', { opacity: 1, y: 0, duration: .6 }, title ? '-=.9' : 0);
    var stroke = document.querySelector('.rainbow-stroke .draw');
    if (stroke) { var L = stroke.getTotalLength(); gsap.set(stroke, { strokeDasharray: L, strokeDashoffset: L }); tl.to(stroke, { strokeDashoffset: 0, duration: 1, ease: 'power2.inOut' }, '-=.4'); }
    if (document.querySelector('.hero__sub')) tl.fromTo('.hero__sub', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .7 }, '-=.6');
    if (document.querySelector('.hero__cta')) tl.fromTo('.hero__cta', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .7 }, '-=.5');
    if (document.querySelector('.hero__art')) {
      tl.fromTo('.house', { opacity: 0, y: 40, scale: .92 }, { opacity: 1, y: 0, scale: 1, duration: .9, ease: 'back.out(1.4)' }, .2)
        .fromTo('.h-arc path', { strokeDasharray: 800, strokeDashoffset: 800 }, { strokeDashoffset: 0, duration: 1.2, stagger: .07, ease: 'power2.out' }, .5)
        .fromTo('.hero__photo', { opacity: 0, scale: .6, rotate: -20 }, { opacity: 1, scale: 1, rotate: 5, duration: .8, ease: 'back.out(1.8)' }, 1)
        .fromTo('.hero__kid', { yPercent: 120, opacity: 0 }, { yPercent: 0, opacity: 1, duration: .8, ease: 'back.out(1.6)' }, 1.2)
        .fromTo('.bubble--hero', { scale: 0 }, { scale: 1, duration: .6, ease: 'back.out(2.4)', transformOrigin: '10% 100%' }, 1.8)
        .fromTo('.badge--hero', { opacity: 0, scale: .2 }, { opacity: 1, scale: 1, duration: .8, ease: 'back.out(2)' }, 1.5);
      housePaint();
    }
    if (document.querySelector('.pg__roll')) tl.to('.pg__roll', { scaleX: 1, duration: 1.2, ease: 'power2.inOut' }, .2);
  }

  /* ---- 家のイラスト：ローラーで屋根と壁が塗られていく（くり返し） ---- */
  function housePaint() {
    var wall = document.getElementById('hWallPaint'), roof = document.getElementById('hRoofPaint');
    var rl = document.querySelector('.h-roller');
    if (!wall || !roof || !rl) return;
    var t = gsap.timeline({ repeat: -1, repeatDelay: 2.2 });
    t.set(roof, { attr: { width: 0 } }).set(wall, { attr: { height: 0 } })
      .set(rl, { x: 40, y: 175, opacity: 0 }).to({}, { duration: 1.4 })
      .to(rl, { opacity: 1, duration: .3 })
      .to(roof, { attr: { width: 480 }, duration: 1.8, ease: 'none' }, '<')
      .to(rl, { x: 520, duration: 1.8, ease: 'none' }, '<')
      .to(rl, { keyframes: [{ y: 95, duration: .9, ease: 'sine.out' }, { y: 175, duration: .9, ease: 'sine.in' }] }, '<')
      .to(rl, { x: 130, y: 196, duration: .5, ease: 'power2.inOut' })
      .to(wall, { attr: { height: 220 }, duration: 2.6, ease: 'none' })
      .to(rl, { y: 405, duration: 2.6, ease: 'none' }, '<')
      .to(rl, { keyframes: [{ x: 430, duration: .65 }, { x: 130, duration: .65 }, { x: 430, duration: .65 }, { x: 280, duration: .65 }] }, '<')
      .to(rl, { opacity: 0, duration: .3 })
      .fromTo('.h-spark', { scale: 0, transformOrigin: '50% 50%' }, { scale: 1, duration: .5, ease: 'back.out(3)' }, '<')
      .to({}, { duration: 1.6 });
  }

  /* ---- ヒーローの施工写真：施工前と施工後を切り替え＋ゆっくり寄る ---- */
  function heroPhotos(anim) {
    var slides = [].slice.call(document.querySelectorAll('.hero__photo .sl'));
    if (slides.length < 2) return;
    var cur = 0;
    function zoom(s) { var img = s.querySelector('img'); if (anim && img) gsap.fromTo(img, { scale: 1.18 }, { scale: 1, duration: 3.6, ease: 'none' }); }
    zoom(slides[0]);
    if (reduce) return;
    setInterval(function () {
      var prev = slides[cur]; cur = (cur + 1) % slides.length; var next = slides[cur];
      if (anim) {
        gsap.set(next, { zIndex: 2 }); gsap.set(prev, { zIndex: 1 });
        next.classList.add('is-on');
        gsap.fromTo(next, { opacity: 0, clipPath: 'inset(0 100% 0 0)' }, { opacity: 1, clipPath: 'inset(0 0% 0 0)', duration: 1, ease: 'power2.inOut', onComplete: function () { prev.classList.remove('is-on'); gsap.set(prev, { opacity: 0 }); } });
      } else { prev.classList.remove('is-on'); next.classList.add('is-on'); }
      zoom(next);
    }, 3600);
  }

  if (!hasG || reduce) return;

  /* ===== ここから下はスクロールの演出 ===== */
  function scrollFx() {
    var hero = document.querySelector('.hero');
    if (hero) gsap.to('.hero__art', { yPercent: 10, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });

    // ふわっと出る
    gsap.utils.toArray('.js-up').forEach(function (el) {
      gsap.to(el, { opacity: 1, y: 0, duration: .9, ease: 'power3.out', delay: (+el.getAttribute('data-d') || 0), scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
    });
    // 見出しの黄色いマーカーが塗られる
    gsap.utils.toArray('.mk').forEach(function (el) {
      ScrollTrigger.create({ trigger: el, start: 'top 85%', once: true, onEnter: function () { setTimeout(function () { el.classList.add('is-on'); }, 300); } });
    });

    // 写真・イラストの窓が開く
    gsap.utils.toArray('.js-clip').forEach(function (el) {
      gsap.fromTo(el, { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.2, ease: 'power4.inOut', scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
      var img = el.querySelector('img');
      if (img) gsap.fromTo(img, { scale: 1.25 }, { scale: 1, duration: 1.6, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
    });

    // 流れる大きな文字（スクロールの速さで速くなる）
    gsap.utils.toArray('.marquee').forEach(function (m) {
      var track = m.querySelector('.marquee__track');
      var dir = m.getAttribute('data-dir') === 'r' ? 1 : -1;
      var tw = gsap.fromTo(track, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: 24, ease: 'none', repeat: -1 });
      ScrollTrigger.create({
        trigger: m, start: 'top bottom', end: 'bottom top',
        onUpdate: function (self) {
          var v = Math.min(Math.abs(self.getVelocity()) / 220, 7);
          gsap.to(tw, { timeScale: 1 + v, duration: .2, overwrite: true });
          gsap.to(tw, { timeScale: 1, duration: 1.2, delay: .25 });
        }
      });
    });

    // ローラーで塗る帯（スクロールに合わせて色が広がる）
    gsap.utils.toArray('.pband').forEach(function (pb) {
      var fill = pb.querySelector('.pband__fill'), roller = pb.querySelector('.pband__roller');
      var o = { p: 0 };
      function draw() {
        fill.style.clipPath = 'inset(0 ' + (100 - o.p) + '% 0 0)';
        if (roller) { roller.style.left = o.p + '%'; roller.style.opacity = o.p > 98 ? 0 : 1; }
      }
      draw();
      // スクロール連動だと途中で止めたときにローラーが文字に重なったままになるので、見えたら1回で塗り切る
      gsap.to(o, { p: 100, duration: 1.1, ease: 'power1.inOut', onUpdate: draw, scrollTrigger: { trigger: pb, start: 'top 75%', once: true } });
    });

    // ビフォーアフター：見えたら1回だけ自動で動いて見せる
    gsap.utils.toArray('.js-ba').forEach(function (box) {
      var o = { v: 50 };
      ScrollTrigger.create({ trigger: box, start: 'top 70%', once: true, onEnter: function () {
        gsap.timeline().to(o, { v: 12, duration: 1, ease: 'power2.inOut', onUpdate: function () { if (!box.__touched) box.__set(o.v); } })
          .to(o, { v: 88, duration: 1.4, ease: 'power2.inOut', onUpdate: function () { if (!box.__touched) box.__set(o.v); } })
          .to(o, { v: 50, duration: 1, ease: 'power2.inOut', onUpdate: function () { if (!box.__touched) box.__set(o.v); } });
      } });
    });

    // 塗り替えサイン：1つずつチェックが付く
    gsap.utils.toArray('.ck__item').forEach(function (li, i) {
      ScrollTrigger.create({ trigger: li, start: 'top 78%', once: true, onEnter: function () { setTimeout(function () { li.classList.add('is-on'); }, (i % 2) * 180); } });
    });

    // キャラがぴょこっと出る
    gsap.utils.toArray('.js-pop').forEach(function (el) {
      var isB = el.classList.contains('bubble');
      gsap.fromTo(el, { scale: 0, rotate: isB ? 0 : -25, transformOrigin: isB ? '50% 100%' : '50% 100%' }, { scale: 1, rotate: 0, duration: .9, delay: isB ? .35 : 0, ease: 'back.out(2.2)', scrollTrigger: { trigger: el.parentNode, start: 'top 82%', once: true } });
    });
    var ck = document.querySelector('.cta__kid');
    gsap.utils.toArray('.cta').forEach(function (c) {
      var kid = c.querySelector('.cta__kid');
      if (kid) gsap.fromTo(kid, { yPercent: 100 }, { yPercent: 0, duration: 1, ease: 'back.out(1.6)', scrollTrigger: { trigger: c, start: 'top 75%', once: true } });
      var drips = c.querySelectorAll('.drips i');
      if (drips.length) gsap.to(drips, { scaleY: 1, duration: 1.2, stagger: { each: .08, from: 'random' }, ease: 'bounce.out', scrollTrigger: { trigger: c, start: 'top 80%', once: true } });
    });

    // 虹色のペンキの線がスクロールで伸びる
    gsap.utils.toArray('.rline__p').forEach(function (p) {
      var sec = p.closest('section');
      gsap.fromTo(p, { strokeDasharray: '1 1', strokeDashoffset: 1 }, { strokeDashoffset: 0, ease: 'none', scrollTrigger: { trigger: sec, start: 'top 75%', end: 'bottom 60%', scrub: true } });
    });

    // 数字のカウント
    gsap.utils.toArray('[data-cn]').forEach(function (b) {
      var end = +b.getAttribute('data-cn'), o = { v: end === 0 ? 9 : 0 };
      ScrollTrigger.create({ trigger: b, start: 'top 85%', once: true, onEnter: function () {
        gsap.to(o, { v: end, duration: 1.4, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); } });
        gsap.fromTo(b.parentNode, { scale: .6 }, { scale: 1, duration: .8, ease: 'back.out(2)' });
      } });
    });

    // 施工の流れ：線が伸びて順に灯る
    gsap.utils.toArray('.flow').forEach(function (fl) {
      var line = fl.querySelector('.flow__line i');
      if (line) gsap.fromTo(line, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: fl, start: 'top 65%', end: 'bottom 65%', scrub: true } });
      gsap.utils.toArray(fl.querySelectorAll('.flow__step')).forEach(function (s) {
        gsap.fromTo(s.querySelector('.flow__card'), { x: 30, opacity: 0 }, { x: 0, opacity: 1, duration: .7, ease: 'power3.out', scrollTrigger: { trigger: s, start: 'top 88%', once: true } });
        ScrollTrigger.create({ trigger: s, start: 'top 66%', onEnter: function () { s.classList.add('is-lit'); }, onLeaveBack: function () { s.classList.remove('is-lit'); } });
      });
    });

    // 塗料の長持ちバー
    gsap.utils.toArray('.paint__bar span').forEach(function (b, i) {
      gsap.to(b, { scaleX: 1, duration: 1.2, delay: i * .12, ease: 'power3.out', scrollTrigger: { trigger: b, start: 'top 90%', once: true } });
    });
    // 理由の番号
    gsap.utils.toArray('.rs__no').forEach(function (n) {
      gsap.fromTo(n, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 92%', once: true } });
    });
    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  }
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', scrollFx) : scrollFx();
})();
