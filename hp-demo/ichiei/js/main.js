// 一栄工務店 見本（turtle ad 2026-12）
// ・最初：黒い幕に i マークと工事テープ → 幕が上下に開く → キャッチが下からせり上がる
// ・トップ写真はゆっくり寄りながら切り替わる（本物の現場写真2枚）
// ・スクロール：見出しが行ごとにせり上がる／写真が窓のように開く／数字が数え上がる
//   大きな英字が横に流れる（スクロールの速さで速くなる）／背景がゆっくり動く／採用の線が伸びる
// ・動きを減らす設定の人・GSAPが読めないときは、全部見えたまま
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 念のため：幕が4秒たっても残っていたら外す
  setTimeout(function () { var l = document.querySelector('.loader'); if (l) l.remove(); }, 4000);

  var lastY = 0;
  function onScroll() {
    var y = window.scrollY, hd = document.querySelector('.hd');
    if (hd) {
      hd.classList.toggle('is-solid', y > 40);
      if (!root.classList.contains('menu-open')) hd.classList.toggle('is-hide', y > 500 && y > lastY + 4);
      if (y < lastY - 4) hd.classList.remove('is-hide');
    }
    var on = y > Math.min(window.innerHeight * .6, 420);
    document.querySelectorAll('.fixbar,.rbadge').forEach(function (el) { el.classList.toggle('is-on', on); });
    var p = document.querySelector('.prog');
    if (p) { var h = document.documentElement.scrollHeight - window.innerHeight; p.style.transform = 'scaleX(' + (h > 0 ? y / h : 0) + ')'; }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  document.addEventListener('DOMContentLoaded', function () {
    onScroll();
    menu(); faq(); forms(); lightbox();

    var slides = [].slice.call(document.querySelectorAll('.hero__slide'));
    var loader = document.querySelector('.loader');
    if (reduce || !window.gsap || !window.ScrollTrigger) {
      if (loader) loader.remove();
      heroCap(0);
      return;
    }
    gsap.registerPlugin(ScrollTrigger);

    // ---- 最初の幕 ----
    var tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
    var seen = false;
    try { seen = sessionStorage.getItem('ichiei-intro') === '1'; sessionStorage.setItem('ichiei-intro', '1'); } catch (e) {}
    if (loader && !seen) {
      tl.from('.loader__mark', { opacity: 0, y: 20, duration: .5 })
        .to('.loader__bar', { scaleX: 1, duration: .7, ease: 'power2.inOut' }, '-=.1')
        .to('.loader__c', { opacity: 0, duration: .25 })
        .to('.loader__p--t', { yPercent: -101, duration: .9, ease: 'power4.inOut' }, '-=.05')
        .to('.loader__p--b', { yPercent: 101, duration: .9, ease: 'power4.inOut', onComplete: function () { loader.remove(); } }, '<');
    } else if (loader) loader.remove();

    var start = (loader && loader.isConnected && !seen) ? '-=.5' : .1;
    var lines = document.querySelectorAll('.hero__title .ln > span, .rhero__t .ln > span');
    if (lines.length) tl.from(lines, { yPercent: 120, duration: 1.3, stagger: .14 }, start);
    var q = function (s) { return gsap.utils.toArray(s); };
    if (lines.length) tl.from(q('.hero__en, .rhero__flag'), { opacity: 0, x: -30, duration: .9 }, '<.2')
      .from(q('.hero__sub, .rhero__s'), { opacity: 0, y: 24, duration: .9 }, '<.3')
      .from(q('.hero__btns .btn, .rhero__btns .btn'), { opacity: 0, y: 24, duration: .8, stagger: .1 }, '<.15')
      .from(q('.hero__side, .hero__scroll, .hero__tape'), { opacity: 0, duration: .8 }, '<.1');
    if (document.querySelector('.rhero__word')) tl.from('.rhero__word', { xPercent: -20, opacity: 0, duration: 1.8, ease: 'power3.out' }, .2);
    if (document.querySelector('.rhero__bg img')) tl.from('.rhero__bg img', { scale: 1.25, duration: 2.6, ease: 'power2.out' }, 0);

    // 下層ページの見出し
    if (document.querySelector('.phero')) {
      tl.from('.phero__en .ln > span', { yPercent: 110, duration: 1.3, stagger: .1 }, .1)
        .from('.phero__jp, .phero__lead, .crumb', { opacity: 0, y: 20, duration: .9, stagger: .08 }, '<.4')
        .fromTo('.phero__img', { clipPath: 'inset(100% 0 0 0)' }, { clipPath: 'inset(0% 0 0 0)', duration: 1.4, ease: 'power4.inOut', clearProps: 'clipPath' }, '<.1')
        .from('.phero__img img', { scale: 1.3, duration: 2.2, ease: 'power2.out' }, '<');
      gsap.to('.phero__img img', { yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.phero__img', start: 'top bottom', end: 'bottom top', scrub: true } });
    }

    // ---- トップの写真：ゆっくり寄りながら切り替わる ----
    if (slides.length) {
      var cur = 0;
      var show = function (i, d) {
        slides.forEach(function (s, k) { s.classList.toggle('is-on', k === i); });
        heroCap(i, d);
        gsap.fromTo(slides[i].querySelector('img'), { scale: 1.18, xPercent: i % 2 ? 2 : -2 }, { scale: 1.02, xPercent: 0, duration: d + 1.6, ease: 'none' });
      };
      show(0, 7);
      (function loop() { setTimeout(function () { cur = (cur + 1) % slides.length; show(cur, 6); loop(); }, cur === 0 ? 7000 : 6000); })();
      gsap.to('.hero__slides', { yPercent: 16, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero__body', { yPercent: -18, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    }
    if (document.querySelector('.rhero__bg')) gsap.to('.rhero__bg', { yPercent: 14, ease: 'none', scrollTrigger: { trigger: '.rhero', start: 'top top', end: 'bottom top', scrub: true } });

    // ---- 見出し：行ごとにせり上がる ----
    gsap.utils.toArray('[data-lines]').forEach(function (h) {
      var l = h.querySelectorAll('.ln > span'); if (!l.length) return;
      gsap.from(l, { yPercent: 120, duration: 1.15, stagger: .12, ease: 'power4.out', scrollTrigger: { trigger: h, start: 'top 88%', once: true } });
    });
    gsap.utils.toArray('.eyebrow').forEach(function (e) {
      if (e.closest('.hero, .rhero')) return;
      gsap.from(e, { opacity: 0, x: -24, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: e, start: 'top 90%', once: true } });
    });

    // ---- 写真：下から窓が開くように ----
    gsap.utils.toArray('[data-reveal]').forEach(function (p) {
      var img = p.querySelector('img');
      var dir = p.getAttribute('data-reveal');
      var from = dir === 'l' ? 'inset(0 100% 0 0)' : dir === 'r' ? 'inset(0 0 0 100%)' : 'inset(100% 0 0 0)';
      var t = gsap.timeline({ scrollTrigger: { trigger: p, start: 'top 86%', once: true } });
      t.fromTo(p, { clipPath: from }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.35, ease: 'power4.inOut', clearProps: 'clipPath' });
      if (img) t.from(img, { scale: 1.25, duration: 2, ease: 'power3.out' }, '<');
    });
    // ---- 写真：ゆっくり動く ----
    gsap.utils.toArray('[data-para]').forEach(function (el) {
      var amt = +el.getAttribute('data-para') || 10;
      gsap.fromTo(el, { yPercent: -amt }, { yPercent: amt, ease: 'none', scrollTrigger: { trigger: el.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 文・カード：ふわっと上がる ----
    ScrollTrigger.batch('[data-up]', {
      start: 'top 90%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 44, duration: 1, stagger: .1, ease: 'power3.out', overwrite: true }); }
    });

    // ---- 数字が数え上がる ----
    gsap.utils.toArray('.num').forEach(function (it, i) {
      var b = it.querySelector('[data-count]'), bar = it.querySelector('.num__bar');
      var t = gsap.timeline({ delay: i * .12, scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } });
      if (b) {
        var end = +b.dataset.count, s = +(b.dataset.from || 0), o = { v: s };
        b.textContent = s;
        t.to(o, { v: end, duration: 2, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); } });
      }
      if (bar) { gsap.set(bar, { scaleX: 0 }); t.to(bar, { scaleX: 1, duration: 1.2, ease: 'power3.out' }, b ? '<.2' : 0); }
    });

    // ---- 横に流れる大きな文字 ----
    gsap.utils.toArray('.marquee').forEach(function (m) {
      var tr = m.querySelector('.marquee__track');
      var html = tr.innerHTML; tr.innerHTML = html + html.replace(/<span class="marquee__item"/g, '<span class="marquee__item" aria-hidden="true"');
      var dir = m.dataset.dir === 'r' ? 1 : -1;
      var tw = gsap.fromTo(tr, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: +(m.dataset.speed || 36), ease: 'none', repeat: -1 });
      ScrollTrigger.create({ trigger: m, start: 'top bottom', end: 'bottom top', onUpdate: function (self) {
        var v = Math.min(Math.abs(self.getVelocity()) / 200, 6);
        gsap.to(tw, { timeScale: 1 + v, duration: .2, overwrite: true });
        gsap.to(tw, { timeScale: 1, duration: 1.2, delay: .2 });
      } });
    });

    // ---- 透かしの英字：スクロールで横に動く ----
    gsap.utils.toArray('.ghost, .ft__ghost, .rec__word, .case__no').forEach(function (g, i) {
      gsap.fromTo(g, { xPercent: i % 2 ? -10 : 8 }, { xPercent: i % 2 ? 4 : -8, ease: 'none', scrollTrigger: { trigger: g.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 強み：大きな番号が回り込む ----
    gsap.utils.toArray('.why__no').forEach(function (n) {
      gsap.from(n, { yPercent: 60, rotate: -8, opacity: 0, duration: 1.2, ease: 'power4.out', scrollTrigger: { trigger: n, start: 'top 88%', once: true } });
    });

    // ---- 採用：成長の線が伸びる ----
    var gl = document.querySelector('.growth__line i');
    if (gl) gsap.fromTo(gl, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: '.growth', start: 'top 70%', end: 'bottom 60%', scrub: true } });

    // ---- 工事テープ：伸びる ----
    gsap.utils.toArray('.hazard').forEach(function (h) {
      gsap.fromTo(h, { scaleX: 0, transformOrigin: '0 50%' }, { scaleX: 1, duration: 1.2, ease: 'power3.inOut', scrollTrigger: { trigger: h, start: 'top 95%', once: true } });
    });

    // 画像の読み込みで高さが変わったら計算し直す
    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });

  function heroCap(i, d) {
    var s = document.querySelectorAll('.hero__slide')[i], n = document.querySelector('.hero__count b'), c = document.querySelector('.hero__cap'), bar = document.querySelector('.hero__bar i');
    if (!s || !n) return;
    n.textContent = ('0' + (i + 1)).slice(-2);
    if (c) c.textContent = s.dataset.cap || '';
    if (bar && d) { root.style.setProperty('--dur', d + 's'); bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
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
        else alert('見本のため送信されません');
      });
    });
  }

  function lightbox() {
    var lb = document.querySelector('.lb'); if (!lb) return;
    var last;
    document.querySelectorAll('[data-lb]').forEach(function (el) {
      el.addEventListener('click', function () {
        last = el;
        var img = el.querySelector('img');
        lb.querySelector('img').src = img.src; lb.querySelector('img').alt = img.alt;
        lb.querySelector('figcaption').textContent = el.getAttribute('data-lb');
        lb.classList.add('is-open'); lb.querySelector('button').focus();
      });
    });
    function close() { lb.classList.remove('is-open'); if (last) last.focus(); }
    lb.querySelector('button').addEventListener('click', close);
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('is-open')) close(); });
  }
})();
