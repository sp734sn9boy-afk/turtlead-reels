// 一栄工務店 見本HP トップ「黒と銀」版の動き（2026-12-16）
// 1 開いたときの幕（CSSだけでも消える。GSAPがあれば上に抜ける）／2 トップの写真が5秒ごとにズームしながら切り替わる
// 3 大きな英字が下からせり上がり、線が伸びる／4 見出しが1字ずつ出る／5 写真が幕のように開く
// 6 英字の帯がスクロールで左右に流れる／7 数字が増える／8 上の帯が変わる
// 動きを減らす設定の人・GSAPが読めないときは、何も隠さない（最初から全部見える）
(function () {
  var d = document, root = d.documentElement;
  var q = function (s) { return d.querySelector(s); };
  var qa = function (s) { return Array.prototype.slice.call(d.querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 念のため：幕が4秒たっても残っていたら外す
  function makuNashi() { var o = q('.opening'); if (o) o.remove(); root.classList.remove('op'); }
  setTimeout(makuNashi, 4000);

  // 上の帯：一番上では透明、下では黒。下へスクロールで隠れ、上へで出る
  var hd = q('.hd'), lastY = 0;
  function onScroll() {
    var y = window.scrollY;
    if (hd) {
      hd.classList.toggle('is-top', y < 40);
      if (!root.classList.contains('menu-open')) hd.classList.toggle('is-hide', y > 600 && y > lastY + 4);
      if (y < lastY - 4) hd.classList.remove('is-hide');
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // メニュー
  var mb = q('.menu-btn');
  if (mb) {
    var set = function (open) {
      root.classList.toggle('menu-open', open);
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
      mb.querySelector('.sr').textContent = open ? 'メニューを閉じる' : 'メニューを開く';
      mb.querySelector('b').textContent = open ? 'CLOSE' : 'MENU';
    };
    mb.addEventListener('click', function () { set(!root.classList.contains('menu-open')); });
    qa('.nav a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) { set(false); mb.focus(); } });
  }

  // トップの写真の切り替え（GSAPがなくても切り替わる）
  var imgs = qa('.hero__slides img'), no = 0, kazu = q('.hero__kazu b');
  function zoom(img) { if (window.gsap && !reduce) gsap.fromTo(img, { scale: 1.16 }, { scale: 1.02, duration: 7, ease: 'none' }); }
  if (imgs.length > 1 && !reduce) {
    setInterval(function () {
      imgs[no].classList.remove('is-on');
      no = (no + 1) % imgs.length;
      imgs[no].classList.add('is-on');
      if (kazu) kazu.textContent = '0' + (no + 1);
      zoom(imgs[no]);
    }, 5000);
  }

  if (reduce || !window.gsap || !window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  // スマホ（指で操作する画面・幅900px以下）では、スクロールに合わせて動かす演出はしない（iPhoneでガクつくため 2026-12-23）
  var sumaho = window.matchMedia('(hover: none), (pointer: coarse), (max-width: 900px)').matches;
  ScrollTrigger.config({ ignoreMobileResize: true });

  // 1字ずつに分ける（読み上げ用に元の文は aria-label に残す）
  function wakeru(el) {
    if (!el.dataset.wake) {
      el.dataset.wake = '1';
      if (!el.hasAttribute('aria-label')) el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
      var w = d.createTreeWalker(el, NodeFilter.SHOW_TEXT), ns = [];
      while (w.nextNode()) ns.push(w.currentNode);
      ns.forEach(function (n) {
        if (!n.nodeValue.trim()) return;
        var f = d.createDocumentFragment();
        Array.from(n.nodeValue).forEach(function (c) {
          if (/\s/.test(c)) { f.appendChild(d.createTextNode(c)); return; }
          var s = d.createElement('span'); s.className = 'ch'; s.setAttribute('aria-hidden', 'true'); s.textContent = c; f.appendChild(s);
        });
        n.parentNode.replaceChild(f, n);
      });
    }
    return el.querySelectorAll('.ch');
  }

  var tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
  var op = root.classList.contains('op') ? q('.opening') : null;
  if (op) {
    // CSSの幕を、GSAPで上に抜く
    tl.to(op, { clipPath: 'inset(0 0 100% 0)', duration: .7, ease: 'power4.inOut', delay: 1.5 }).add(makuNashi);
  } else makuNashi();

  if (q('.hero')) {
    zoom(imgs[0]);
    var chs = qa('.hero__ttl .gyo').map(wakeru);
    tl.from('.hero__en .gyo > span', { yPercent: 105, duration: .85, stagger: .12, ease: 'power4.out' }, op ? '-=.35' : .15)
      .from('.hero__sen', { scaleX: 0, duration: .9, ease: 'power3.inOut' }, '-=.5')
      .from('.hero__tag span, .hero__en2', { y: 16, autoAlpha: 0, duration: .5, stagger: .08 }, '-=.6');
    chs.forEach(function (c, i) { tl.from(c, { yPercent: 110, autoAlpha: 0, duration: .55, stagger: .03 }, i ? '-=.45' : '<.1'); });
    tl.from('.hero__sub', { y: 22, autoAlpha: 0, duration: .7 }, '-=.3')
      .from('.hero__btns > *', { y: 18, autoAlpha: 0, duration: .55, stagger: .1 }, '-=.4')
      .from('.hero__real, .hero__kazu', { autoAlpha: 0, duration: .6 }, '-=.3');
    if (!sumaho) gsap.to('.hero__in', { yPercent: -24, autoAlpha: .25, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    if (!sumaho) gsap.to('.hero__slides', { yPercent: 16, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  }

  qa('[data-moji]').forEach(function (el) {
    gsap.from(wakeru(el), { yPercent: 100, autoAlpha: 0, duration: .6, stagger: .03, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 86%', once: true } });
  });
  qa('[data-fuwa]').forEach(function (el) {
    gsap.from(el, { y: 32, autoAlpha: 0, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
  });
  qa('[data-jun]').forEach(function (el) {
    gsap.from(el.children, { y: 40, autoAlpha: 0, duration: .8, stagger: .12, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 86%', once: true } });
  });

  // 写真が幕のように開く
  qa('.maku').forEach(function (el) {
    gsap.fromTo(el, { clipPath: 'polygon(0 0,18% 0,0 100%,0 100%)' }, { clipPath: 'polygon(0 0,100% 0,100% 100%,0 100%)', duration: 1.3, ease: 'power4.inOut', clearProps: 'clipPath', scrollTrigger: { trigger: el, start: 'top 85%', once: true } });
    var im = el.querySelector('img');
    if (!sumaho) if (im) gsap.fromTo(im, { scale: 1.2, yPercent: -5 }, { scale: 1.06, yPercent: 5, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } });
  });
  qa('.rec__bg img, .toi__bg img').forEach(function (im) {
    if (!sumaho) gsap.fromTo(im, { yPercent: -12 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: im.closest('section'), start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  // 英字の帯：左右に流れる
  if (!sumaho && q('.tetsu')) {
    var st = { trigger: '.tetsu', start: 'top bottom', end: 'bottom top', scrub: .6 };
    gsap.fromTo('.tetsu__ji:not(.tetsu__ji--2)', { xPercent: 4 }, { xPercent: -22, ease: 'none', scrollTrigger: st });
    gsap.fromTo('.tetsu__ji--2', { xPercent: -6 }, { xPercent: 14, ease: 'none', scrollTrigger: st });
  }
  qa('.rec__ji, .join__ji').forEach(function (j) {
    if (!sumaho) gsap.fromTo(j, { xPercent: 6 }, { xPercent: -8, ease: 'none', scrollTrigger: { trigger: j.parentNode, start: 'top bottom', end: 'bottom top', scrub: .6 } });
  });

  // 数字が増える
  qa('[data-count]').forEach(function (b) {
    var end = +b.dataset.count, s = +(b.dataset.from || 0), o = { v: s };
    gsap.fromTo(o, { v: s }, { v: end, duration: 2, ease: 'power2.out', immediateRender: false, onStart: function () { b.textContent = s; }, onUpdate: function () { b.textContent = Math.round(o.v); }, scrollTrigger: { trigger: b, start: 'top 88%', once: true } });
  });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
