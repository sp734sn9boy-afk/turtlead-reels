/* いつみシロアリ 見本サイト 共通JS  制作：合同会社turtle ad */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasG = !!(window.gsap && window.ScrollTrigger);
  window.__itsumiReady = true;
  if (!hasG || reduce) root.classList.remove('js');
  if (hasG) gsap.registerPlugin(ScrollTrigger);

  /* ---- 写真が無いときは枠の色だけ見せる ---- */
  function markMissing(img) {
    img.classList.add('is-missing');
    var p = img.closest('.pg__ph');
    if (p) p.classList.add('is-missing');
  }
  [].forEach.call(document.querySelectorAll('img'), function (img) {
    if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) markMissing(img);
    img.addEventListener('error', function () { markMissing(img); });
  });

  /* ---- ヘッダー ---- */
  var hd = document.querySelector('.hd');
  var lastY = window.scrollY;
  function onScroll() {
    var y = window.scrollY;
    if (!hd) return;
    hd.classList.toggle('is-scrolled', y > 60);
    if (!root.classList.contains('menu-open')) {
      if (y > lastY && y > 240) hd.classList.add('is-hidden');
      else if (y < lastY - 4 || y < 240) hd.classList.remove('is-hidden');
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

  /* ---- ローディング幕 ---- */
  var loader = document.querySelector('.loader');
  var started = false;
  function startIntro() {
    if (started) return; started = true;
    if (loader) { loader.classList.add('is-done'); setTimeout(function () { loader.style.display = 'none'; }, 700); }
    try { sessionStorage.setItem('itsumiLoaded', '1'); } catch (e) {}
    intro();
  }
  if (loader && !root.classList.contains('no-loader')) {
    var minT = new Promise(function (r) { setTimeout(r, 1600); });
    var loadP = new Promise(function (r) { if (document.readyState === 'complete') r(); else window.addEventListener('load', r); });
    Promise.all([minT, loadP]).then(startIntro);
    setTimeout(startIntro, 4000); // 4秒で必ず外す
  } else {
    if (loader) loader.style.display = 'none';
    document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', startIntro) : startIntro();
  }

  /* ---- 最初の画面の演出 ---- */
  function intro() {
    var title = document.querySelector('.hero__title, .pg h1');
    if (!hasG || reduce) { heroSlides(false); return; }
    if (title) splitChars(title);
    var tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
    if (title) {
      tl.fromTo(title.querySelectorAll('.ch'), { opacity: 0, yPercent: 110, rotate: 8 }, { opacity: 1, yPercent: 0, rotate: 0, duration: .8, stagger: .04 });
    }
    tl.to('.hero__kicker', { opacity: 1, y: 0, duration: .6 }, title ? '-=.9' : 0)
      .fromTo('.hero__sub', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .7 }, '-=.4')
      .fromTo('.hero__cta', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .7 }, '-=.5');
    var badge = document.querySelector('.badge');
    if (badge) {
      tl.fromTo(badge, { opacity: 0, scale: .3, rotate: -90 }, { opacity: 1, scale: 1, rotate: 0, duration: 1, ease: 'back.out(1.8)' }, '-=.6');
      var bn = badge.querySelector('[data-badge]');
      if (bn) { var o = { v: 0 }; tl.to(o, { v: 43, duration: 1.6, ease: 'power2.out', onUpdate: function () { bn.textContent = Math.round(o.v); } }, '<.2'); }
    }
    heroSlides(true);
  }

  /* ---- ヒーロー写真の切り替え（ゆっくり寄りながら） ---- */
  function heroSlides(anim) {
    var slides = [].slice.call(document.querySelectorAll('.hero__slide'));
    var dots = [].slice.call(document.querySelectorAll('.hero__dots i'));
    if (!slides.length) return;
    var cur = 0;
    function zoom(s) {
      var img = s.querySelector('img');
      if (anim && img) gsap.fromTo(img, { scale: 1.16 }, { scale: 1.02, duration: 8, ease: 'none' });
    }
    function show(n) {
      var prev = slides[cur]; cur = n; var next = slides[cur];
      dots.forEach(function (d, i) { d.classList.toggle('is-on', i === cur); });
      if (anim) {
        gsap.set(next, { zIndex: 2 }); gsap.set(prev, { zIndex: 1 });
        gsap.fromTo(next, { opacity: 0 }, { opacity: 1, duration: 1.6, ease: 'power2.inOut', onComplete: function () { prev.classList.remove('is-on'); gsap.set(prev, { opacity: 0 }); } });
        next.classList.add('is-on');
      } else {
        slides.forEach(function (s, i) { s.classList.toggle('is-on', i === cur); });
      }
      zoom(next);
    }
    dots.forEach(function (d, i) { d.classList.toggle('is-on', i === 0); });
    zoom(slides[0]);
    if (slides.length > 1 && !reduce) setInterval(function () { show((cur + 1) % slides.length); }, 6500);
  }

  if (!hasG || reduce) return;

  /* ===== ここから下はスクロールの演出 ===== */
  document.addEventListener('DOMContentLoaded', function () {

    // ヒーロー：写真が沈む・文字が少し上へ
    var hero = document.querySelector('.hero');
    if (hero) {
      gsap.to('.hero__media', { yPercent: 22, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero__in', { yPercent: -12, opacity: .2, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
    }
    var pg = document.querySelector('.pg__ph img');
    if (pg) gsap.fromTo(pg, { yPercent: -8 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: '.pg', start: 'top top', end: 'bottom top', scrub: true } });

    // ふわっと出る
    gsap.utils.toArray('.js-up').forEach(function (el) {
      gsap.to(el, { opacity: 1, y: 0, duration: .9, ease: 'power3.out', delay: (+el.getAttribute('data-d') || 0), scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
    });

    // 写真の窓が開く＋軽いパララックス
    gsap.utils.toArray('.js-clip').forEach(function (el) {
      gsap.fromTo(el, { clipPath: 'inset(0% 0% 100% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.3, ease: 'power4.inOut', scrollTrigger: { trigger: el, start: 'top 85%', once: true } });
      var img = el.querySelector('img');
      if (img && !el.closest('.sv__card')) {
        gsap.fromTo(img, { scale: 1.18, yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } });
      }
    });

    // 流れる大きな文字（スクロールの速さで速くなる）
    gsap.utils.toArray('.marquee').forEach(function (m) {
      var track = m.querySelector('.marquee__track');
      var dir = m.getAttribute('data-dir') === 'r' ? 1 : -1;
      var tw = gsap.fromTo(track, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: 26, ease: 'none', repeat: -1 });
      ScrollTrigger.create({
        trigger: m, start: 'top bottom', end: 'bottom top',
        onUpdate: function (self) {
          var v = Math.min(Math.abs(self.getVelocity()) / 220, 7);
          gsap.to(tw, { timeScale: 1 + v, duration: .2, overwrite: true });
          gsap.to(tw, { timeScale: 1, duration: 1.2, delay: .25 });
        }
      });
    });

    // チェックリスト：1つずつチェックが付く
    gsap.utils.toArray('.ck__item').forEach(function (li) {
      ScrollTrigger.create({ trigger: li, start: 'top 72%', once: true, onEnter: function () { li.classList.add('is-on'); } });
    });
    // 背景をはうシロアリ
    gsap.utils.toArray('.crawl').forEach(function (c, i) {
      gsap.to(c, { x: (i % 2 ? -1 : 1) * 140, y: -60 - i * 20, rotate: (i % 2 ? -20 : 20), duration: 6 + i, ease: 'sine.inOut', yoyo: true, repeat: -1 });
    });
    // キャラがぴょこっと出る
    gsap.utils.toArray('.js-pop').forEach(function (el) {
      gsap.fromTo(el, { scale: 0, rotate: -30, transformOrigin: '50% 100%' }, { scale: 1, rotate: 0, duration: .9, ease: 'back.out(2.2)', scrollTrigger: { trigger: el.parentNode, start: 'top 80%', once: true } });
    });
    var cb = document.querySelector('.cta__bug');
    if (cb) gsap.to(cb, { y: 0, yPercent: 0, duration: 1, ease: 'back.out(1.6)', scrollTrigger: { trigger: '.cta', start: 'top 70%', once: true } });

    // 5年保証のスタンプ：ドンと押される
    gsap.utils.toArray('.stamp').forEach(function (st) {
      var ink = st.parentNode.querySelector('.stamp-ink');
      var tl = gsap.timeline({ scrollTrigger: { trigger: st, start: 'top 78%', once: true } });
      tl.fromTo(st, { opacity: 0, scale: 1.9, rotate: -30 }, { opacity: 1, scale: 1, rotate: -8, duration: .45, ease: 'power4.in' })
        .to(st.parentNode, { x: 6, duration: .05, yoyo: true, repeat: 5, ease: 'none' })
        .set(st.parentNode, { x: 0 });
      if (ink) tl.fromTo(ink, { opacity: .9, scale: .7 }, { opacity: 0, scale: 1.5, duration: .8, ease: 'power2.out' }, '-=.3');
    });

    // 施工の流れ：線が伸びて順に灯る
    gsap.utils.toArray('.flow').forEach(function (fl) {
      var line = fl.querySelector('.flow__line');
      if (line) gsap.fromTo(line, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: fl, start: 'top 65%', end: 'bottom 65%', scrub: true } });
      gsap.utils.toArray(fl.querySelectorAll('.flow__step')).forEach(function (s) {
        ScrollTrigger.create({ trigger: s, start: 'top 66%', onEnter: function () { s.classList.add('is-lit'); }, onLeaveBack: function () { s.classList.remove('is-lit'); } });
      });
    });

    // 羽アリカレンダー：帯が伸びる
    gsap.utils.toArray('.cal__bar').forEach(function (b, i) {
      gsap.fromTo(b, { scaleX: 0 }, { scaleX: 1, duration: 1.1, delay: i * .35, ease: 'power3.out', scrollTrigger: { trigger: b.closest('.cal'), start: 'top 75%', once: true } });
    });

    // 選ばれる理由の数字がふわっと
    gsap.utils.toArray('.rs__no, .rd__num').forEach(function (n) {
      gsap.fromTo(n, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 90%', once: true } });
    });

    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });
})();

/* ---- 数字で見る：カウントアップ＋下線（指定コード） ---- */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.addEventListener('DOMContentLoaded', function () {
    var items = [].slice.call(document.querySelectorAll('.nm__item'));
    if (!items.length || reduce || !window.gsap || !window.ScrollTrigger) return;
    items.forEach(function (it, i) {
      var b = it.querySelector('[data-cn]'), bar = it.querySelector('.nm__bar');
      var end = +b.getAttribute('data-cn'), o = { v: 0 };
      b.textContent = '0';
      if (bar) gsap.set(bar, { scaleX: 0 });
      var tl = gsap.timeline({ delay: i * .12, scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } });
      tl.to(o, { v: end, duration: end > 10 ? 2.2 : 1.2, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); } });
      if (bar) tl.to(bar, { scaleX: 1, duration: 1.2, ease: 'power3.out' }, '<.2');
    });
  });
})();
