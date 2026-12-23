// 一栄工務店 見本 v2「図面とコンクリート」（turtle ad 2026-12）
// ・最初：白い紙に青い線で図面の枠が描かれる → マーク → 幕が上へ抜ける
// ・トップ：見出しが左から描かれる／写真が中央の線から開き、白黒→色が戻る／寸法線が伸びる／表題欄が順に出る
//   パソコンではマウスに合わせて方眼の十字線と座標が動く
// ・スクロール：方眼が浮かぶ／寸法線が描かれる／トンボが出る／写真がクリップで開いて色が戻る
//   数字が目盛りのように数え上がる／目盛りの帯がスクロールに合わせて流れる／成長の線が伸びる
// ・動きを減らす設定の人・GSAPが読めないときは、全部見えたまま（色もついたまま）
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 念のため：幕が4秒たっても残っていたら外す
  setTimeout(function () { var l = document.querySelector('.loader'); if (l) l.remove(); }, 4000);

  var lastY = 0;
  function onScroll() {
    var y = window.scrollY, hd = document.querySelector('.hd');
    if (hd) {
      if (!root.classList.contains('menu-open')) hd.classList.toggle('is-hide', y > 500 && y > lastY + 4);
      if (y < lastY - 4) hd.classList.remove('is-hide');
    }
    var fab = document.querySelector('.fab');
    if (fab) fab.classList.toggle('is-on', y > Math.min(window.innerHeight * .6, 420));
    var p = document.querySelector('.prog i');
    if (p) { var h = document.documentElement.scrollHeight - window.innerHeight; p.style.transform = 'scaleX(' + (h > 0 ? y / h : 0) + ')'; }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  document.addEventListener('DOMContentLoaded', function () {
    onScroll();
    menu(); faq(); forms(); lightbox();

    var loader = document.querySelector('.loader');
    if (reduce || !window.gsap || !window.ScrollTrigger) {
      if (loader) loader.remove();
      return;
    }
    gsap.registerPlugin(ScrollTrigger);
    root.classList.add('motion');
    var q = function (s, c) { return gsap.utils.toArray(s, c); };

    // ---- 最初の幕：青い線で枠が描かれる ----
    var tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
    var seen = false;
    try { seen = sessionStorage.getItem('ichiei2-intro') === '1'; sessionStorage.setItem('ichiei2-intro', '1'); } catch (e) {}
    if (loader && !seen) {
      var rect = loader.querySelector('rect');
      var len = 2 * (198 + 118);
      gsap.set(rect, { strokeDasharray: len, strokeDashoffset: len });
      tl.to(rect, { strokeDashoffset: 0, duration: .8, ease: 'power2.inOut' })
        .from('.loader__mark', { opacity: 0, scale: .85, duration: .45 }, '-=.25')
        .from('.loader__t', { opacity: 0, y: 8, duration: .4 }, '<.1')
        .to('.loader__in', { opacity: 0, duration: .25, delay: .15 })
        .to(loader, { clipPath: 'inset(0 0 100% 0)', duration: .8, ease: 'power4.inOut', onComplete: function () { loader.remove(); } });
    } else if (loader) loader.remove();
    var start = (loader && loader.isConnected && !seen) ? '-=.45' : .1;

    // ---- 最初の画面（トップ・採用） ----
    if (document.querySelector('.hero')) {
      var hl = q('.hero__title .ln > span');
      tl.fromTo(hl, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: 1.1, stagger: .16, ease: 'power3.inOut', clearProps: 'clipPath' }, start)
        .from(q('.hero__code, .hero__en, .rhero__flag, .hero .crumb'), { opacity: 0, x: -20, duration: .8, stagger: .08 }, '<')
        .fromTo('.hero__fig', { clipPath: 'inset(0 50% 0 50%)' }, { clipPath: 'inset(0 0% 0 0%)', duration: 1.4, ease: 'power4.inOut', clearProps: 'clipPath' }, '<.25')
        .from('.hero__fig img', { scale: 1.25, duration: 2.4, ease: 'power2.out' }, '<')
        .add(function () { var f = document.querySelector('.hero__fig'); if (f) f.classList.add('is-color'); }, '-=1.4')
        .fromTo('.hero__dimx .dim__l', { scaleX: 0 }, { scaleX: 1, duration: 1.1, ease: 'power3.inOut' }, '<-.2')
        .fromTo('.hero__dimy .dim__l', { scaleY: 0 }, { scaleY: 1, duration: 1.1, ease: 'power3.inOut' }, '<')
        .from(q('.hero__pic .dim__t, .hero__fig .fig__cap, .hero__fig .real'), { opacity: 0, duration: .6, stagger: .1 }, '<.5')
        .from(q('.hero__pic .tb'), { scale: 0, rotate: 90, duration: .7, stagger: .06, ease: 'back.out(2)' }, '<')
        .from(q('.hero__sub, .hero__btns .btn'), { opacity: 0, y: 22, duration: .8, stagger: .1 }, '<-.4')
        .from('.hero > .gridbg', { opacity: 0, duration: 1.4, ease: 'power1.out' }, 0);
      if (q('.tblock > div').length) tl.from(q('.tblock > div'), { opacity: 0, y: 16, duration: .6, stagger: .08 }, '-=1.2');
      gsap.to('.hero__fig img', { yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero > .gridbg', { backgroundPosition: '-1px -61px', ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      crosshair();
    }

    // ---- 下層ページの最初の画面 ----
    if (document.querySelector('.phero')) {
      tl.from('.phero__en .ln > span', { yPercent: 105, duration: 1.2, ease: 'power4.out' }, start)
        .from(q('.crumb, .phero__code, .phero__jp, .phero__lead'), { opacity: 0, x: -16, duration: .8, stagger: .07 }, '<.15')
        .fromTo('.phero__pic .dim__l', { scaleX: 0 }, { scaleX: 1, duration: 1.1, ease: 'power3.inOut' }, '<')
        .from('.phero__pic .dim__t', { opacity: 0, duration: .5 }, '<.6')
        .from(q('.phero__pic .tb'), { scale: 0, rotate: 90, duration: .7, stagger: .06, ease: 'back.out(2)' }, '<');
      gsap.to('.phero__fig img', { yPercent: 7, ease: 'none', scrollTrigger: { trigger: '.phero', start: 'top top', end: 'bottom top', scrub: true } });
    }

    // ---- 見出し：左から描かれるように ----
    q('[data-lines]').forEach(function (h) {
      var l = h.querySelectorAll('.ln > span'); if (!l.length) return;
      gsap.fromTo(l, { clipPath: 'inset(-10% 100% -10% 0)', x: -12 }, { clipPath: 'inset(-10% 0% -10% 0)', x: 0, duration: 1, stagger: .14, ease: 'power3.inOut', clearProps: 'clipPath,transform', scrollTrigger: { trigger: h, start: 'top 88%', once: true } });
    });
    // ---- 番号枠：線が引かれてから文字 ----
    q('.lbl').forEach(function (e) {
      var t = gsap.timeline({ scrollTrigger: { trigger: e, start: 'top 90%', once: true } });
      t.fromTo(e, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .7, ease: 'power3.inOut', clearProps: 'clipPath' })
        .from(e.children, { opacity: 0, duration: .4, stagger: .1 }, '-=.2');
    });

    // ---- 写真：クリップで開いて、白黒→色が戻る ----
    q('[data-reveal]').forEach(function (p) {
      if (p.closest('.hero')) return;
      var img = p.querySelector('img'), d = p.getAttribute('data-reveal');
      var from = d === 'l' ? 'inset(0 100% 0 0)' : d === 'r' ? 'inset(0 0 0 100%)' : 'inset(0 50% 0 50%)';
      var inner = p.querySelector('.fig__in');
      var t = gsap.timeline({ scrollTrigger: { trigger: p, start: 'top 86%', once: true } });
      if (!p.closest('.phero')) t.fromTo(inner, { clipPath: from }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.3, ease: 'power4.inOut', clearProps: 'clipPath' });
      else t.fromTo(inner, { clipPath: 'inset(0 50% 0 50%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'power4.inOut', clearProps: 'clipPath', delay: .3 });
      if (img) t.from(img, { scale: 1.22, duration: 2, ease: 'power3.out' }, '<');
      var tbs = p.querySelectorAll('.tb');
      if (tbs.length && !p.closest('.phero')) t.from(tbs, { scale: 0, rotate: 90, duration: .6, stagger: .06, ease: 'back.out(2)' }, '<.6');
      ScrollTrigger.create({ trigger: p, start: 'top 62%', once: true, onEnter: function () { p.classList.add('is-color'); } });
    });

    // ---- 寸法線：描かれる ----
    q('.dim').forEach(function (d) {
      if (d.closest('.hero, .phero')) return;
      var l = d.querySelector('.dim__l'), t = d.querySelector('.dim__t'), v = d.classList.contains('dim--v');
      var tt = gsap.timeline({ scrollTrigger: { trigger: d, start: 'top 90%', once: true } });
      tt.fromTo(l, v ? { scaleY: 0 } : { scaleX: 0 }, v ? { scaleY: 1, duration: 1.2, ease: 'power3.inOut' } : { scaleX: 1, duration: 1.2, ease: 'power3.inOut' });
      tt.fromTo(d, { borderColor: 'transparent' }, { borderColor: 'currentColor', duration: .3, clearProps: 'borderColor' }, '-=.3');
      if (t) tt.from(t, { opacity: 0, duration: .5 }, '-=.4');
    });
    // ---- トンボ（写真以外） ----
    q('.contact__tel').forEach(function (c) {
      gsap.from(c.querySelectorAll('.tb'), { scale: 0, rotate: 90, duration: .7, stagger: .06, ease: 'back.out(2)', scrollTrigger: { trigger: c, start: 'top 88%', once: true } });
    });

    // ---- 方眼：浮かび上がって、ゆっくり動く ----
    q('.sec > .gridbg, .bp__grid, .join__grid, .phero > .gridbg').forEach(function (g) {
      gsap.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 1.4, ease: 'power1.out', scrollTrigger: { trigger: g.parentNode, start: 'top 80%', once: true } });
      gsap.fromTo(g, { backgroundPosition: '-1px 23px' }, { backgroundPosition: '-1px -97px', ease: 'none', scrollTrigger: { trigger: g.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 文・カード：ふわっと ----
    ScrollTrigger.batch('[data-up]', {
      start: 'top 90%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 36, duration: .9, stagger: .1, ease: 'power3.out', overwrite: true }); }
    });

    // ---- 数字：目盛りのように数え上がる ----
    q('.num').forEach(function (it, i) {
      var b = it.querySelector('[data-count]'), bar = it.querySelector('.num__scale i');
      var t = gsap.timeline({ delay: i * .12, scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } });
      if (bar) { gsap.set(bar, { scaleX: 0 }); t.to(bar, { scaleX: 1, duration: 2, ease: 'steps(20)' }, 0); }
      if (b) {
        var end = +b.dataset.count, s = +(b.dataset.from || 0), o = { v: s };
        b.textContent = s;
        t.to(o, { v: end, duration: 2, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); } }, 0);
      } else {
        t.from(it.querySelector('.num__v'), { clipPath: 'inset(0 100% 0 0)', duration: 1.2, ease: 'power3.inOut', clearProps: 'clipPath' }, 0);
      }
    });

    // ---- 目盛りの帯：スクロールに合わせて流れる ----
    q('.ruler').forEach(function (r) {
      var dir = r.dataset.dir === 'r' ? 1 : -1;
      var txt = r.querySelector('.ruler__txt'), tick = r.querySelector('.ruler__tick');
      var st = { trigger: r, start: 'top bottom', end: 'bottom top', scrub: .6 };
      gsap.fromTo(txt, { xPercent: dir < 0 ? 0 : -40 }, { xPercent: dir < 0 ? -40 : 0, ease: 'none', scrollTrigger: st });
      gsap.fromTo(tick, { backgroundPositionX: '0px, 50px, 0px' }, { backgroundPositionX: (dir * 400) + 'px, ' + (50 + dir * 400) + 'px, ' + (dir * 400) + 'px', ease: 'none', scrollTrigger: st });
    });

    // ---- 理由・実績の番号 ----
    q('.why__no, .case__no').forEach(function (n) {
      gsap.from(n, { clipPath: 'inset(0 100% 0 0)', duration: 1, ease: 'power3.inOut', clearProps: 'clipPath', scrollTrigger: { trigger: n, start: 'top 88%', once: true } });
    });
    // ---- 未経験OKのはんこ ----
    q('.stamp').forEach(function (s) {
      gsap.from(s, { scale: 1.8, opacity: 0, rotate: -18, duration: .6, ease: 'back.out(1.6)', scrollTrigger: { trigger: s, start: 'top 85%', once: true } });
    });
    // ---- 仕事の流れ：番号の箱が順に ----
    q('.flow__n').forEach(function (n, i) {
      gsap.from(n, { scale: 0, duration: .6, delay: i * .08, ease: 'back.out(2)', scrollTrigger: { trigger: '.flow', start: 'top 82%', once: true } });
    });

    // ---- 採用：成長の線が伸びる ----
    var gl = document.querySelector('.growth__line i');
    if (gl) gsap.fromTo(gl, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: '.growth', start: 'top 70%', end: 'bottom 60%', scrub: true } });

    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });

  // パソコン：最初の画面で方眼の十字線と座標がマウスについてくる
  function crosshair() {
    var hero = document.querySelector('.hero'), cr = document.querySelector('.hero__cross');
    if (!hero || !cr || !window.matchMedia('(pointer:fine)').matches) return;
    var cx = cr.querySelector('.hero__cx'), cy = cr.querySelector('.hero__cy'), xy = cr.querySelector('.hero__xy');
    var sx = gsap.quickTo(cx, 'x', { duration: .35, ease: 'power3' }), sy = gsap.quickTo(cy, 'y', { duration: .35, ease: 'power3' });
    var lx = gsap.quickTo(xy, 'x', { duration: .35, ease: 'power3' }), ly = gsap.quickTo(xy, 'y', { duration: .35, ease: 'power3' });
    hero.addEventListener('mousemove', function (e) {
      var r = hero.getBoundingClientRect(), x = Math.round(e.clientX - r.left), y = Math.round(e.clientY - r.top);
      sx(x); sy(y); lx(x + 10); ly(y + 10);
      xy.textContent = 'X ' + ('000' + x).slice(-4) + ' / Y ' + ('000' + y).slice(-4);
    });
  }

  function menu() {
    var mb = document.querySelector('.menu-btn'); if (!mb) return;
    function set(open) {
      root.classList.toggle('menu-open', open);
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
      mb.querySelector('.sr').textContent = open ? 'メニューを閉じる' : 'メニューを開く';
      mb.querySelector('b').textContent = open ? 'CLOSE' : 'MENU';
    }
    mb.addEventListener('click', function () { set(!root.classList.contains('menu-open')); });
    document.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) { set(false); mb.focus(); } });
  }

  function faq() {
    document.querySelectorAll('.faq__q').forEach(function (q) {
      var a = document.getElementById(q.getAttribute('aria-controls'));
      q.setAttribute('aria-expanded', 'false'); a.hidden = true; a.style.height = '0px';
      q.addEventListener('click', function () {
        var open = q.getAttribute('aria-expanded') !== 'true';
        q.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (open) {
          a.hidden = false; a.style.height = '0px';
          requestAnimationFrame(function () { a.style.height = a.scrollHeight + 'px'; });
          a.addEventListener('transitionend', function f() { a.style.height = 'auto'; a.removeEventListener('transitionend', f); });
          if (reduce) a.style.height = 'auto';
        } else {
          a.style.height = a.scrollHeight + 'px';
          requestAnimationFrame(function () { a.style.height = '0px'; });
          a.addEventListener('transitionend', function f() { a.hidden = true; a.removeEventListener('transitionend', f); });
          if (reduce) a.hidden = true;
        }
      });
    });
  }

  function forms() {
    document.querySelectorAll('form[data-sample]').forEach(function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var m = f.querySelector('.form__msg');
        if (m) { m.classList.add('is-on'); m.focus(); }
      });
    });
  }

  function lightbox() {
    var lb = document.querySelector('.lb'); if (!lb) return;
    var last;
    function open(el) {
      last = el;
      var img = el.querySelector('img');
      lb.querySelector('img').src = img.src; lb.querySelector('img').alt = img.alt;
      lb.querySelector('figcaption').textContent = el.getAttribute('data-lb');
      lb.classList.add('is-open'); lb.querySelector('button').focus();
    }
    document.querySelectorAll('[data-lb]').forEach(function (el) {
      el.addEventListener('click', function () { open(el); });
      el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(el); } });
    });
    function close() { lb.classList.remove('is-open'); if (last) last.focus(); }
    lb.querySelector('button').addEventListener('click', close);
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('is-open')) close(); });
  }
})();
