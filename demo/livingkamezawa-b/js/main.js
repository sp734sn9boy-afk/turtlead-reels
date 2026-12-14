/* リビング亀沢 見本B：動き（JSなし・動きを減らす設定でも全部読める） */
(function () {
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ヘッダー：少しスクロールしたら背景をつける
  var hd = d.querySelector('.hd');
  function onScroll() { if (hd) hd.classList.toggle('is-solid', window.scrollY > 40); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // メニューと相談ピル：外を押す・Escで閉じる、リンクで閉じる
  var dets = d.querySelectorAll('details.menu, details.ask');
  d.addEventListener('click', function (e) {
    dets.forEach(function (el) { if (el.open && !el.contains(e.target)) el.open = false; });
  });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') dets.forEach(function (el) { el.open = false; });
  });
  d.querySelectorAll('.menu__panel a').forEach(function (a) {
    a.addEventListener('click', function () { a.closest('details').open = false; });
  });
  var menu = d.querySelector('details.menu');
  if (menu) menu.addEventListener('toggle', function () { root.style.overflow = menu.open ? 'hidden' : ''; });

  // 見本のフォームは送信しない
  var form = d.querySelector('form[data-demo]');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var m = d.querySelector('.formmsg'); if (m) { m.classList.add('is-on'); m.focus(); }
  });

  if (reduce || !window.gsap || !window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);

  // なめらかなスクロール（PCのみ）
  if (window.Lenis && matchMedia('(pointer:fine)').matches) {
    var lenis = new Lenis({ lerp: 0.1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
  }

  // ヒーローの大きな文字：1行ずつせり上がる
  var heroLines = d.querySelectorAll('.hero__en .ln>span, .phead__en .ln>span');
  if (heroLines.length) gsap.from(heroLines, { yPercent: 110, duration: 1.4, ease: 'expo.out', stagger: 0.12, delay: 0.15 });
  var heroFade = d.querySelectorAll('.hero__row, .hero__bar, .phead__jp, .phead__lead, .crumb');
  if (heroFade.length) gsap.from(heroFade, { opacity: 0, y: 24, duration: 1.2, ease: 'power3.out', delay: 0.6, stagger: 0.08 });

  // 見出し：1行ずつせり上がる
  d.querySelectorAll('[data-lines]').forEach(function (el) {
    gsap.from(el.querySelectorAll('.ln>span'), {
      yPercent: 105, duration: 1.2, ease: 'expo.out', stagger: 0.1,
      scrollTrigger: { trigger: el, start: 'top 85%' }
    });
  });

  // ふわっと出る
  d.querySelectorAll('[data-fade]').forEach(function (el) {
    gsap.from(el, { opacity: 0, y: 40, duration: 1.2, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%' } });
  });

  // 写真がゆっくり大きく見える（中の写真を少し動かす）
  d.querySelectorAll('[data-parallax] img').forEach(function (img) {
    gsap.fromTo(img, { yPercent: -6, scale: 1.12 }, {
      yPercent: 6, scale: 1.12, ease: 'none',
      scrollTrigger: { trigger: img.closest('[data-parallax]'), start: 'top bottom', end: 'bottom top', scrub: true }
    });
  });

  // 写真の枠が開く（クリップパス）
  d.querySelectorAll('[data-clip]').forEach(function (el) {
    gsap.fromTo(el, { clipPath: 'inset(14% 10% 14% 10%)' }, {
      clipPath: 'inset(0% 0% 0% 0%)', ease: 'none',
      scrollTrigger: { trigger: el, start: 'top 95%', end: 'top 25%', scrub: true }
    });
  });
  var ex = d.querySelector('.expand');
  if (ex) {
    gsap.fromTo(ex.querySelector('.expand__ph'), { clipPath: 'inset(18% 22% 18% 22% round 4px)' }, {
      clipPath: 'inset(0% 0% 0% 0% round 0px)', ease: 'none',
      scrollTrigger: { trigger: ex, start: 'top 90%', end: 'top 5%', scrub: true }
    });
    gsap.from(ex.querySelectorAll('.expand__en .ln>span'), {
      yPercent: 110, duration: 1.3, ease: 'expo.out', stagger: 0.1,
      scrollTrigger: { trigger: ex, start: 'top 30%' }
    });
  }

  // 文章が1文字ずつ明るくなる
  d.querySelectorAll('[data-glow]').forEach(function (el) {
    var walk = function (node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = d.createDocumentFragment();
          n.textContent.split('').forEach(function (c) { var s = d.createElement('span'); s.className = 'ch'; s.textContent = c; frag.appendChild(s); });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
      });
    };
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ''));
    walk(el);
    gsap.fromTo(el.querySelectorAll('.ch'), { opacity: 0.16 }, {
      opacity: 1, stagger: 0.05, ease: 'none',
      scrollTrigger: { trigger: el, start: 'top 80%', end: 'bottom 45%', scrub: true }
    });
  });

  // 数字がゆっくり出る
  d.querySelectorAll('[data-count]').forEach(function (el) {
    var to = +el.getAttribute('data-count'), o = { v: 0 };
    gsap.to(o, {
      v: to, duration: 2.6, ease: 'power2.out',
      onUpdate: function () { el.textContent = Math.round(o.v); },
      scrollTrigger: { trigger: el, start: 'top 80%' }
    });
  });

  // 工事前→工事後：スクロールで切り替わる
  d.querySelectorAll('[data-ba]').forEach(function (sec) {
    var after = sec.querySelector('.ba__after'), line = sec.querySelector('.ba__line'), step = sec.querySelector('.ba__step');
    var pin = sec.hasAttribute('data-pin') && window.innerWidth >= 700;
    var tl = gsap.timeline({
      scrollTrigger: pin
        ? { trigger: sec, start: 'top top', end: '+=110%', scrub: 0.6, pin: sec.querySelector('.ba__pin') }
        : { trigger: sec, start: 'top 75%', end: 'bottom 40%', scrub: 0.6 },
      defaults: { ease: 'none' }
    });
    tl.fromTo(after, { clipPath: 'inset(0 0 0 100%)' }, { clipPath: 'inset(0 0 0 0%)' }, 0)
      .fromTo(line, { left: '100%' }, { left: '0%' }, 0);
    if (step) tl.fromTo(step, { '--p': 0 }, { '--p': 1 }, 0);
  });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
