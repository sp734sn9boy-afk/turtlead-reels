/* イサムカーショップ 見本HP：動き（GSAP＋ScrollTrigger） */
(function () {
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* スマホのメニュー */
  var burger = $('.burger'), drawer = $('.drawer');
  if (burger && drawer) {
    var setMenu = function (open) {
      drawer.classList.toggle('is-open', open);
      drawer.setAttribute('aria-hidden', open ? 'false' : 'true');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      burger.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
    };
    burger.addEventListener('click', function () { setMenu(!drawer.classList.contains('is-open')); });
    $$('a', drawer).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }

  /* GSAP が読めない・動きを減らす設定 → 全部見える状態で止める */
  if (reduce || !window.gsap || !window.ScrollTrigger) {
    doc.classList.remove('js');
    $$('.flow').forEach(function (f) { f.style.setProperty('--p', 1); });
    return;
  }
  gsap.registerPlugin(ScrollTrigger);
  var E = 'power3.out';

  /* ── トップ：シャッターが上がる → 写真 → 文字 ── */
  var hero = $('.hero');
  if (hero) {
    var slides = $$('.slide', hero), bars = $$('.hero__bars b', hero), gl = $$('.gleam i', hero);
    var cur = 0, HOLD = 6, SL = 16;
    var kb = function (i) {
      gsap.fromTo(slides[i].querySelector('img'), { scale: 1.02 }, { scale: 1.14, duration: HOLD + 3, ease: 'none', overwrite: true });
    };
    var bar = function (i) {
      bars.forEach(function (b, n) { if (n !== i) gsap.set(b, { scaleY: 0 }); });
      gsap.fromTo(bars[i], { scaleY: 0 }, { scaleY: 1, duration: HOLD, ease: 'none', overwrite: true });
    };
    /* つやの光の筋が斜めに走って、次の写真に替わる */
    var poly = function (a, b) {
      return 'polygon(' + a + '% 0,' + b + '% 0,' + (b - SL) + '% 100%,' + (a - SL) + '% 100%)';
    };
    var go = function () {
      var nx = (cur + 1) % slides.length, from = slides[cur], to = slides[nx], st = { x: 0 };
      to.classList.add('is-next'); kb(nx); bar(nx);
      gsap.to(st, {
        x: 100 + SL + 14, duration: 1.25, ease: 'power2.inOut',
        onUpdate: function () {
          var x = st.x, o = Math.sin(Math.min(1, x / (100 + SL)) * Math.PI);
          to.style.clipPath = 'polygon(0 0,' + x + '% 0,' + (x - SL) + '% 100%,0 100%)';
          gl[0].style.clipPath = poly(x - 13, x + 1); gl[0].style.opacity = 0.2 * o;
          gl[1].style.clipPath = poly(x - 1.6, x + 0.5); gl[1].style.opacity = 0.75 * o;
        },
        onComplete: function () {
          from.classList.remove('is-on'); to.classList.remove('is-next'); to.classList.add('is-on');
          to.style.clipPath = ''; gl[0].style.opacity = 0; gl[1].style.opacity = 0; cur = nx;
        }
      });
    };
    var timer = null;
    var startLoop = function () { if (!timer) timer = setInterval(function () { if (!document.hidden) go(); }, HOLD * 1000); };

    var sh = $('.shutter', hero);
    gsap.set('.hero__ttl .ln__i', { yPercent: 108 });
    gsap.set(['.hero__en', '.hero__lead', '.tags li', '.hero__bars'], { autoAlpha: 0, y: 18 });
    gsap.set(slides[0].querySelector('img'), { scale: 1.2 });
    var tl = gsap.timeline({ delay: 0.3 });
    tl.to(sh, { yPercent: -101, duration: 1.25, ease: 'power3.inOut' }, 0)
      .to('.shutter__logo', { y: -40, autoAlpha: 0, duration: 0.5, ease: 'power2.in' }, 0)
      .to(slides[0].querySelector('img'), { scale: 1.02, duration: 1.7, ease: 'power2.out' }, 0.15)
      .to('.hero__en', { autoAlpha: 1, y: 0, duration: 0.7, ease: E }, 0.75)
      .to('.hero__ttl .ln__i', { yPercent: 0, duration: 1.05, ease: 'power4.out', stagger: 0.14 }, 0.8)
      .to('.hero__lead', { autoAlpha: 1, y: 0, duration: 0.8, ease: E }, 1.35)
      .to('.tags li', { autoAlpha: 1, y: 0, duration: 0.6, ease: E, stagger: 0.09 }, 1.55)
      .to('.hero__bars', { autoAlpha: 1, y: 0, duration: 0.6, ease: E }, 1.6)
      .add(function () { sh.style.display = 'none'; kb(0); bar(0); startLoop(); }, 1.9);
  }

  /* ── 下のページの頭：小さなシャッター ── */
  var ph = $('.phead');
  if (ph) {
    gsap.set('.phead__ttl .ln__i', { yPercent: 108 });
    gsap.set(['.phead__en', '.phead__lead'], { autoAlpha: 0, y: 16 });
    gsap.timeline({ delay: 0.15 })
      .to('.phead .shutter', { yPercent: -102, duration: 0.95, ease: 'power3.inOut' }, 0)
      .fromTo('.phead__ph img', { scale: 1.18 }, { scale: 1.02, duration: 1.8, ease: 'power2.out' }, 0.1)
      .to('.phead__en', { autoAlpha: 1, y: 0, duration: 0.6, ease: E }, 0.5)
      .to('.phead__ttl .ln__i', { yPercent: 0, duration: 0.95, ease: 'power4.out', stagger: 0.12 }, 0.55)
      .to('.phead__lead', { autoAlpha: 1, y: 0, duration: 0.7, ease: E }, 0.95)
      .to('.phead__ph img', { scale: 1.1, duration: 14, ease: 'none' }, 1.9);
  }

  /* ── 見出しの行：下からせり上がる ── */
  $$('.sh__ttl, .cta__ttl, .rec__ttl, .recb__ttl, .sv__ttl, .loc__ttl').forEach(function (h) {
    if (h.closest('.svc')) return;
    var li = $$('.ln__i', h); if (!li.length) return;
    gsap.set(li, { yPercent: 108 });
    ScrollTrigger.create({ trigger: h, start: 'top 88%', once: true, onEnter: function () {
      gsap.to(li, { yPercent: 0, duration: 0.95, ease: 'power4.out', stagger: 0.12 });
    } });
  });

  /* ── ふわっと出る ── */
  gsap.set('.rv', { autoAlpha: 0, y: 26 });
  ScrollTrigger.batch('.rv', { start: 'top 90%', once: true, onEnter: function (els) {
    gsap.to(els, { autoAlpha: 1, y: 0, duration: 0.85, ease: E, stagger: 0.09, overwrite: true });
  } });

  /* ── 3つの強み：大きな数字がせり上がる（数えない） ── */
  var str = $('.str__l');
  if (str) {
    gsap.set('.str__n b', { yPercent: 104 });
    gsap.set('.str__i h3, .str__i p', { autoAlpha: 0, y: 20 });
    gsap.set('.str__i', { '--bw': 0 });
    ScrollTrigger.create({ trigger: str, start: 'top 80%', once: true, onEnter: function () {
      gsap.to('.str__n b', { yPercent: 0, duration: 1.15, ease: 'power4.out', stagger: 0.16 });
      gsap.to('.str__i h3', { autoAlpha: 1, y: 0, duration: 0.8, ease: E, stagger: 0.16, delay: 0.35 });
      gsap.to('.str__i p', { autoAlpha: 1, y: 0, duration: 0.8, ease: E, stagger: 0.16, delay: 0.5 });
    } });
  }
  $$('.sv__n b').forEach(function (b) {
    gsap.set(b, { yPercent: 104 });
    ScrollTrigger.create({ trigger: b.parentNode, start: 'top 88%', once: true, onEnter: function () { gsap.to(b, { yPercent: 0, duration: 1.1, ease: 'power4.out' }); } });
  });

  /* ── 仕事の一覧：青い面が幕のように入る → 写真の帯が開く ── */
  var svc = $('.svc');
  if (svc) {
    var sli = $$('.sh__ttl .ln__i', svc), strips = $$('.strip', svc);
    gsap.set('.svc__bg', { scaleX: 0 });
    gsap.set(sli, { yPercent: 108 });
    gsap.set($$('.sh__en, .svc__note, .center', svc), { autoAlpha: 0 });
    gsap.set(strips, { clipPath: 'inset(0 100% 0 0)' });
    gsap.set($$('.strip__ph img', svc), { scale: 1.25 });
    gsap.set($$('.strip__tx, .strip__ar', svc), { autoAlpha: 0, x: -24 });
    ScrollTrigger.create({ trigger: svc, start: 'top 72%', once: true, onEnter: function () {
      gsap.timeline()
        .to('.svc__bg', { scaleX: 1, duration: 1.0, ease: 'power3.inOut' }, 0)
        .to($$('.sh__en', svc), { autoAlpha: 1, duration: 0.5 }, 0.55)
        .to(sli, { yPercent: 0, duration: 0.95, ease: 'power4.out', stagger: 0.12 }, 0.6)
        .to($$('.svc__note, .center', svc), { autoAlpha: 1, duration: 0.6 }, 1.2);
    } });
    strips.forEach(function (s) {
      ScrollTrigger.create({ trigger: s, start: 'top 86%', once: true, onEnter: function () {
        var d = svc.dataset.in ? 0 : 0.75; svc.dataset.in = 1;
        gsap.to(s, { clipPath: 'inset(0 0% 0 0)', duration: 1.0, ease: 'power3.inOut', delay: d });
        gsap.to(s.querySelector('img'), { scale: 1, duration: 1.6, ease: 'power2.out', delay: d });
        gsap.to($$('.strip__tx, .strip__ar', s), { autoAlpha: 1, x: 0, duration: 0.8, ease: E, delay: d + 0.45, stagger: 0.08 });
      } });
    });
  }

  /* ── 写真の上の小さなシャッターが上がる ── */
  $$('.shut').forEach(function (s) {
    var c = s.querySelector('.shut__c'), im = s.querySelector('img'); if (!c) return;
    gsap.set(im, { scale: 1.16 });
    ScrollTrigger.create({ trigger: s, start: 'top 84%', once: true, onEnter: function () {
      gsap.to(c, { yPercent: -104, duration: 1.05, ease: 'power3.inOut' });
      gsap.to(im, { scale: 1, duration: 1.7, ease: 'power2.out' });
    } });
  });

  /* ── 車検の流れ：線が伸びて、黄色い印が進む ── */
  $$('.flow').forEach(function (f) {
    gsap.fromTo(f, { '--p': 0 }, { '--p': 1, ease: 'none', scrollTrigger: { trigger: f, start: 'top 78%', end: 'bottom 55%', scrub: 0.6 } });
  });

  /* ── 在庫：写真がゆっくりずれる ── */
  var stock = $('.stock__ph');
  if (stock) gsap.fromTo(stock, { yPercent: -7 }, { yPercent: 7, ease: 'none', scrollTrigger: { trigger: '.stock', start: 'top bottom', end: 'bottom top', scrub: true } });

  /* ── 電話の帯：番号がせり上がる ── */
  var ct = $('.cta__tel b');
  if (ct) {
    gsap.set('.cta__tel i', { scale: 0 });
    ScrollTrigger.create({ trigger: '.cta', start: 'top 75%', once: true, onEnter: function () {
      gsap.to('.cta__tel i', { scale: 1, duration: 0.7, ease: 'power3.out', delay: 0.5 });
    } });
  }

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
