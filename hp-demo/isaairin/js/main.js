// 伊佐愛林有限会社 見本（turtle ad 2026-12）
// ・最初：深い緑の幕に年輪の線が描かれ、ロゴが出る → 幕が左右に開く → キャッチが下からせり上がる
// ・トップ写真はゆっくり寄っていく（本物の現場写真）
// ・スクロール：見出しが行ごとにせり上がる／写真が窓のように開く／数字が数え上がる
//   大きな英字が横に流れる（スクロールの速さで速くなる）／「伐ったら植える」の図が順に光る
// ・動きを減らす設定の人・GSAPが読めないときは、全部見えたまま
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  setTimeout(function () { var l = document.querySelector('.loader'); if (l) l.remove(); }, 4500);

  var lastY = 0;
  function onScroll() {
    var y = window.scrollY, hd = document.querySelector('.hd');
    if (hd) {
      hd.classList.toggle('is-solid', y > 40);
      if (!root.classList.contains('menu-open')) hd.classList.toggle('is-hide', y > 500 && y > lastY + 4);
      if (y < lastY - 4) hd.classList.remove('is-hide');
    }
    var fb = document.querySelector('.fixbar');
    if (fb) fb.classList.toggle('is-on', y > Math.min(window.innerHeight * .5, 360));
    var p = document.querySelector('.prog');
    if (p) { var h = document.documentElement.scrollHeight - window.innerHeight; p.style.transform = 'scaleX(' + (h > 0 ? y / h : 0) + ')'; }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  document.addEventListener('DOMContentLoaded', function () {
    onScroll();
    menu(); faq(); forms();
    var loader = document.querySelector('.loader');
    if (reduce || !window.gsap || !window.ScrollTrigger) {
      if (loader) loader.remove();
      root.classList.add('no-gsap');
      document.querySelectorAll('.cyc__node,.cyc__step').forEach(function (n) { n.classList.add('is-on'); });
      return;
    }
    gsap.registerPlugin(ScrollTrigger);

    // ---- 最初の幕（1回だけ） ----
    var tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
    var seen = false;
    try { seen = sessionStorage.getItem('isaairin-intro') === '1'; sessionStorage.setItem('isaairin-intro', '1'); } catch (e) {}
    if (loader && !seen) {
      tl.to('.loader__ring circle', { strokeDashoffset: 0, duration: 1.1, stagger: .08, ease: 'power2.inOut' })
        .from('.loader__pro', { opacity: 0, y: 10, duration: .5 }, '-=.8')
        .from('.loader__logo', { opacity: 0, y: 16, clipPath: 'inset(0 100% 0 0)', duration: .8, ease: 'power3.out' }, '-=.6')
        .from('.loader__en', { opacity: 0, duration: .4 }, '-=.3')
        .to('.loader__c', { opacity: 0, scale: .96, duration: .3, delay: .15 })
        .to('.loader__p--l', { xPercent: -101, duration: 1, ease: 'power4.inOut' }, '-=.05')
        .to('.loader__p--r', { xPercent: 101, duration: 1, ease: 'power4.inOut', onComplete: function () { loader.remove(); } }, '<');
    } else if (loader) loader.remove();
    var start = (loader && !seen) ? '-=.55' : .1;
    var q = function (s) { return gsap.utils.toArray(s); };

    // ---- トップ／採用のヒーロー ----
    var lines = q('.hero__title .ln > span, .rhero__t .ln > span');
    if (lines.length) {
      tl.from(lines, { yPercent: 120, duration: 1.3, stagger: .13 }, start)
        .from(q('.hero__en'), { opacity: 0, x: -30, duration: .9 }, '<.2')
        .from(q('.hero__sub, .rhero__s, .tags--hero'), { opacity: 0, y: 24, duration: .9, stagger: .08 }, '<.3')
        .from(q('.hero__btns .btn, .rhero__btns .btn'), { opacity: 0, y: 24, duration: .8, stagger: .1 }, '<.15')
        .from(q('.hero__badge'), { scale: 0, rotate: -90, duration: 1.1, ease: 'back.out(1.6)' }, '<')
        .from(q('.hero__scroll, .hero__real'), { opacity: 0, duration: .8 }, '<.2');
    }
    if (document.querySelector('.hero__bg img')) {
      gsap.fromTo('.hero__bg img', { scale: 1.22 }, { scale: 1.04, duration: 14, ease: 'power1.out' });
      gsap.to('.hero__bg', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero__body', { yPercent: -14, opacity: .15, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    }
    if (document.querySelector('.rhero__bg img')) {
      tl.from('.rhero__bg img', { scale: 1.25, duration: 3, ease: 'power2.out' }, 0)
        .from('.rhero__word', { xPercent: -15, opacity: 0, duration: 1.8, ease: 'power3.out' }, .2);
      gsap.to('.rhero__bg', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.rhero', start: 'top top', end: 'bottom top', scrub: true } });
    }

    // ---- 下層ページの見出し ----
    if (document.querySelector('.phero')) {
      tl.from('.phero__en .ln > span', { yPercent: 110, duration: 1.3 }, start)
        .from('.phero__jp, .phero__lead, .crumb, .sdgs-badge', { opacity: 0, y: 20, duration: .9, stagger: .08 }, '<.35')
        .from('.phero__img img', { scale: 1.3, duration: 2.6, ease: 'power2.out' }, 0);
      gsap.to('.phero__img', { yPercent: 14, ease: 'none', scrollTrigger: { trigger: '.phero', start: 'top top', end: 'bottom top', scrub: true } });
    }

    // ---- 見出し：行ごとにせり上がる ----
    q('[data-lines]').forEach(function (h) {
      var l = h.querySelectorAll('.ln > span'); if (!l.length) return;
      gsap.from(l, { yPercent: 120, duration: 1.15, stagger: .12, ease: 'power4.out', scrollTrigger: { trigger: h, start: 'top 88%', once: true } });
    });
    q('.eyebrow').forEach(function (e) {
      if (e.closest('.hero, .rhero')) return;
      gsap.from(e, { opacity: 0, x: -24, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: e, start: 'top 92%', once: true } });
    });

    // ---- 写真：窓が開くように ----
    q('[data-reveal]').forEach(function (p) {
      var img = p.querySelector('img'), dir = p.getAttribute('data-reveal');
      var from = dir === 'l' ? 'inset(0 100% 0 0)' : dir === 'r' ? 'inset(0 0 0 100%)' : 'inset(100% 0 0 0)';
      var t = gsap.timeline({ scrollTrigger: { trigger: p, start: 'top 88%', once: true } });
      t.fromTo(p, { clipPath: from }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.35, ease: 'power4.inOut', clearProps: 'clipPath' });
      if (img) t.from(img, { scale: 1.25, duration: 2, ease: 'power3.out' }, '<');
    });
    q('[data-para]').forEach(function (el) {
      var amt = +el.getAttribute('data-para') || 10;
      gsap.fromTo(el, { yPercent: -amt }, { yPercent: amt, ease: 'none', scrollTrigger: { trigger: el.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 文・カード：ふわっと上がる ----
    ScrollTrigger.batch('[data-up]', {
      start: 'top 92%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 40, duration: 1, stagger: .1, ease: 'power3.out', overwrite: true }); }
    });

    // ---- 3本柱の大きな漢字 ----
    q('.pl__k').forEach(function (k) {
      gsap.from(k, { yPercent: 30, opacity: 0, duration: 1.4, ease: 'power3.out', scrollTrigger: { trigger: k.parentNode, start: 'top 80%', once: true } });
    });

    // ---- 数字が数え上がる ----
    q('.num').forEach(function (it, i) {
      var b = it.querySelector('[data-count]'); if (!b) return;
      var end = +b.dataset.count, s = +(b.dataset.from || 0), o = { v: s };
      b.textContent = s;
      gsap.to(o, { v: end, duration: 2.2, delay: i * .12, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); }, scrollTrigger: { trigger: it.parentNode, start: 'top 85%', once: true } });
    });

    // ---- 横に流れる大きな文字 ----
    q('.marquee').forEach(function (m) {
      var tr = m.querySelector('.marquee__track');
      tr.innerHTML = tr.innerHTML + tr.innerHTML;
      var dir = m.dataset.dir === 'r' ? 1 : -1;
      var tw = gsap.fromTo(tr, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: +(m.dataset.speed || 40), ease: 'none', repeat: -1 });
      ScrollTrigger.create({ trigger: m, start: 'top bottom', end: 'bottom top', onUpdate: function (self) {
        var v = Math.min(Math.abs(self.getVelocity()) / 200, 6);
        gsap.to(tw, { timeScale: 1 + v, duration: .2, overwrite: true });
        gsap.to(tw, { timeScale: 1, duration: 1.2, delay: .2 });
      } });
    });

    // ---- 透かしの英字：横に動く ----
    q('.ghost, .ft__ghost, .recin__word, .svc__no').forEach(function (g, i) {
      gsap.fromTo(g, { xPercent: i % 2 ? -8 : 6 }, { xPercent: i % 2 ? 4 : -6, ease: 'none', scrollTrigger: { trigger: g.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 「伐ったら植える」の図：スクロールで順に光る ----
    var steps = q('.cyc__step'), nodes = q('.cyc__node'), svg = document.querySelector('.cyc__svg');
    if (steps.length && svg) {
      var setCur = function (n) {
        steps.forEach(function (s, k) { s.classList.toggle('is-on', k <= n); s.classList.toggle('is-cur', k === n); });
        nodes.forEach(function (s, k) { s.classList.toggle('is-on', k <= n); s.classList.toggle('is-cur', k === n); });
        svg.style.setProperty('--arc', n < 0 ? 100 : 100 - Math.min(100, (n / 4) * 100));
      };
      setCur(-1);
      steps.forEach(function (s, i) {
        ScrollTrigger.create({ trigger: s, start: 'top 62%', end: 'bottom 62%',
          onEnter: function () { setCur(i); }, onEnterBack: function () { setCur(i); },
          onLeaveBack: function () { if (i === 0) setCur(-1); } });
      });
      gsap.from('.cyc__center', { scale: .6, opacity: 0, transformOrigin: '200px 200px', duration: 1.2, ease: 'back.out(1.6)', scrollTrigger: { trigger: svg, start: 'top 80%', once: true } });
    }

    // ---- 作業の流れ・チェック：1行ずつ順に出る／大きな漢字がふわっと ----
    q('.flow ol, .checks').forEach(function (l) {
      gsap.from(l.children, { opacity: 0, x: -18, duration: .7, stagger: .12, ease: 'power3.out', scrollTrigger: { trigger: l, start: 'top 85%', once: true } });
    });
    q('.card3__k').forEach(function (k) {
      gsap.from(k, { opacity: 0, scale: .6, rotate: -8, duration: 1.2, ease: 'back.out(1.7)', scrollTrigger: { trigger: k.parentNode, start: 'top 85%', once: true } });
    });

    // ---- 採用：成長の線が伸びる ----
    var gl = document.querySelector('.gr__line i');
    if (gl) gsap.fromTo(gl, { scale: 0 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: '.gr', start: 'top 75%', end: 'bottom 60%', scrub: true } });

    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });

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
        if (window.ScrollTrigger) setTimeout(function () { ScrollTrigger.refresh(); }, 500);
      });
    });
  }

  function forms() {
    document.querySelectorAll('form[data-sample]').forEach(function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var m = f.querySelector('.form__msg');
        if (m) { m.classList.add('is-on'); m.focus(); } else alert('見本のため送信されません');
      });
    });
  }
})();
