// 外囿木工 見本：全ページ共通の動き（GSAP 3.12.5 + ScrollTrigger）
// 動きを減らす設定の人・GSAPが読めないときは、全部ひらいた状態で見せる
(function () {
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ok = !reduce && window.gsap && window.ScrollTrigger;

  // ヘッダー：少し下がったら和紙色に
  var hd = document.querySelector('.hd');
  function onS() { if (hd) hd.classList.toggle('is-s', window.scrollY > 40); }
  window.addEventListener('scroll', onS, { passive: true }); onS();

  // メニュー（障子が左右から閉まる）
  var btn = document.querySelector('.hd__menu'), menu = document.getElementById('menu');
  if (btn && menu) {
    var close = menu.querySelector('.menu__close');
    function setOpen(o) {
      menu.classList.toggle('is-open', o);
      menu.setAttribute('aria-hidden', o ? 'false' : 'true');
      btn.setAttribute('aria-expanded', o ? 'true' : 'false');
      doc.style.overflow = o ? 'hidden' : '';
      if (o) { setTimeout(function () { close.focus(); }, 300); } else { btn.focus({ preventScroll: true }); }
    }
    btn.addEventListener('click', function () { setOpen(true); });
    close.addEventListener('click', function () { setOpen(false); });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    window.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('is-open')) setOpen(false); });
  }

  // 施工の様子：写真を大きく見る
  var mado = document.getElementById('mado');
  if (mado && mado.showModal) {
    document.querySelectorAll('.wk button').forEach(function (b) {
      b.addEventListener('click', function () {
        var li = b.closest('.wk');
        mado.querySelector('img').src = li.querySelector('img').src;
        mado.querySelector('img').alt = li.querySelector('img').alt;
        mado.querySelector('h2').textContent = li.querySelector('h2').textContent;
        mado.querySelector('p').textContent = li.querySelector('p').textContent;
        mado.showModal();
      });
    });
    mado.querySelector('.mado__x').addEventListener('click', function () { mado.close(); });
    mado.addEventListener('click', function (e) { if (e.target === mado) mado.close(); });
  }

  // 困りごとのマス：動かない設定でも明るくしておく
  if (!ok) {
    doc.classList.remove('is-js');
    document.querySelectorAll('.masu li').forEach(function (l) { l.classList.add('is-on'); });
    return;
  }

  doc.classList.add('is-js');
  gsap.registerPlugin(ScrollTrigger);

  // 組子の線を「引く」準備
  function prep(paths) {
    paths.forEach(function (p) { var L = p.getTotalLength ? p.getTotalLength() : 600; p.style.strokeDasharray = L; p.style.strokeDashoffset = L; });
    return paths;
  }

  // ---- 最初の画面：障子が左右に開く ----
  var hero = document.querySelector('.hero, .ph-hd');
  if (hero) {
    var big = hero.classList.contains('hero');
    var km = prep(gsap.utils.toArray(hero.querySelectorAll('.shoji .km')));
    var tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
    tl.to(km, { strokeDashoffset: 0, duration: big ? 1.1 : 0.7, stagger: 0.05, ease: 'power2.inOut' }, 0)
      .from(hero.querySelectorAll('.hero__mon img'), { autoAlpha: 0, scale: 0.9, duration: 0.6, stagger: 0.12 }, 0.1)
      .to('.hero__mon', { autoAlpha: 0, duration: 0.35 }, big ? 1.35 : 0.8)
      .to(hero.querySelector('.hero__to--l'), { xPercent: -101, duration: big ? 1.5 : 1.1, ease: 'power3.inOut' }, big ? 1.45 : 0.85)
      .to(hero.querySelector('.hero__to--r'), { xPercent: 101, duration: big ? 1.5 : 1.1, ease: 'power3.inOut' }, '<')
      .fromTo(hero.querySelector('.hero__ph img'), { scale: 1.22 }, { scale: 1.04, duration: 3.4, ease: 'power2.out' }, '<')
      .from(hero.querySelectorAll('.hero__kicker, .pan, .lab'), { autoAlpha: 0, x: -16, duration: 0.6 }, '-=2.2')
      .from(hero.querySelectorAll('h1 .ch'), { yPercent: 70, autoAlpha: 0, rotate: 6, duration: 0.6, stagger: 0.035 }, '-=2.0')
      .from(hero.querySelectorAll('.hero__sub, .lead'), { autoAlpha: 0, y: 16, duration: 0.7 }, '-=0.8')
      .from(hero.querySelectorAll('.hero__btns .btn'), { autoAlpha: 0, y: 18, duration: 0.6, stagger: 0.1 }, '-=0.4')
      .from(hero.querySelectorAll('.hero__tags li'), { autoAlpha: 0, duration: 0.5, stagger: 0.08 }, '-=0.3')
      .from(hero.querySelectorAll('.hero__tate, .hero__jitsu'), { autoAlpha: 0, y: -20, duration: 0.8 }, '-=0.6')
      ;
    // 念のため：タイムラインが止まっても、少しあとに必ず開ききる
    gsap.delayedCall(big ? 3.4 : 2.4, function () { doc.classList.add('is-akeru'); });
    // 写真はずっとゆっくり寄っていく
    gsap.to(hero.querySelector('.hero__ph img'), { scale: 1.13, duration: 16, ease: 'sine.inOut', repeat: -1, yoyo: true, delay: 4.8 });
    // スクロールで写真が少し遅れてついてくる
    gsap.to(hero.querySelector('.hero__ph'), { yPercent: 16, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to(hero.querySelector('.hero__txt'), { yPercent: -10, autoAlpha: 0.2, ease: 'none', scrollTrigger: { trigger: hero, start: 'center top', end: 'bottom top', scrub: true } });
  }

  // ---- 見出し：一文字ずつ ----
  gsap.utils.toArray('main .h2, .tate, .sv h2').forEach(function (h) {
    var chs = h.querySelectorAll('.ch');
    if (!chs.length) return;
    gsap.from(chs, { autoAlpha: 0, yPercent: 60, duration: 0.55, stagger: 0.04, ease: 'power3.out', scrollTrigger: { trigger: h, start: 'top 86%' } });
  });

  // ---- ふわっと出る ----
  gsap.utils.toArray('[data-rv]').forEach(function (el) {
    gsap.from(el, { y: 30, autoAlpha: 0, duration: 0.9, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%' } });
  });

  // ---- 組子の区切り線：線が引かれていく ----
  gsap.utils.toArray('.kumiko, .toi__kumiko').forEach(function (s) {
    var ps = prep(gsap.utils.toArray(s.querySelectorAll('.km')));
    gsap.to(ps, { strokeDashoffset: 0, duration: 1.6, stagger: 0.12, ease: 'power2.inOut', scrollTrigger: { trigger: s, start: 'top 90%' } });
  });

  // ---- 困りごと：障子のマスに順に明かりがつく ----
  var masu = gsap.utils.toArray('.masu li');
  if (masu.length) {
    ScrollTrigger.create({ trigger: '.masu', start: 'top 75%', once: true, onEnter: function () {
      masu.forEach(function (l, i) { setTimeout(function () { l.classList.add('is-on'); }, 180 * i); });
      gsap.from(masu, { scale: 0.94, autoAlpha: 0, duration: 0.6, stagger: 0.12, ease: 'back.out(1.6)' });
    } });
  }

  // ---- 写真：障子が開いて写真が見える ----
  gsap.utils.toArray('.hiraki').forEach(function (h) {
    var img = h.querySelector('img');
    gsap.timeline({ scrollTrigger: { trigger: h, start: 'top 80%' } })
      .to(h.querySelector('.hiraki__l'), { xPercent: -101, duration: 1.2, ease: 'power3.inOut' }, 0)
      .to(h.querySelector('.hiraki__r'), { xPercent: 101, duration: 1.2, ease: 'power3.inOut' }, 0)
      .fromTo(img, { scale: 1.25 }, { scale: 1, duration: 2, ease: 'power2.out' }, 0.1);
  });

  // ---- 仕事カード・施工写真：順に出る ----
  ScrollTrigger.batch('.dekiru__l > li, .works__g > li, .kokoro__l > li, .nenpyo li, .toku__l > li, .area__ken li', {
    start: 'top 88%', once: true,
    onEnter: function (els) { gsap.from(els, { y: 50, autoAlpha: 0, duration: 0.9, stagger: 0.14, ease: 'power3.out', overwrite: true }); }
  });

  // ---- 写真の視差 ----
  gsap.utils.toArray('.omise__ph img').forEach(function (img) {
    gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: img.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
  });
  gsap.utils.toArray('.anshin__bg').forEach(function (bg) {
    gsap.fromTo(bg, { yPercent: -8 }, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: bg.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  // ---- 数字が数えあがる（1967・約60年） ----
  gsap.utils.toArray('[data-kazu]').forEach(function (b) {
    var end = +b.getAttribute('data-kazu'), from = +(b.getAttribute('data-from') || 0), o = { v: from }, t = b.firstChild;
    t.nodeValue = from;
    gsap.to(o, { v: end, duration: 1.8, ease: 'power2.out', scrollTrigger: { trigger: b, start: 'top 88%' }, onUpdate: function () { t.nodeValue = Math.round(o.v); } });
  });

  // ---- 仕事のようす：写真の列がスクロールで横へ流れる ----
  gsap.utils.toArray('.yousu__row').forEach(function (r) {
    gsap.fromTo(r, { x: 0 }, { x: function () { return -Math.max(0, r.scrollWidth - r.parentNode.clientWidth + 20); }, ease: 'none', scrollTrigger: { trigger: r, start: 'top 95%', end: 'bottom 10%', scrub: 0.6, invalidateOnRefresh: true } });
  });

  // ---- ご依頼の流れ：線が下へのびていく ----
  gsap.utils.toArray('.nagare').forEach(function (n) {
    gsap.to(n.querySelector('.nagare__sen i'), { scaleY: 1, ease: 'none', scrollTrigger: { trigger: n, start: 'top 70%', end: 'bottom 70%', scrub: true } });
    n.querySelectorAll('li').forEach(function (li) {
      gsap.timeline({ scrollTrigger: { trigger: li, start: 'top 78%' } })
        .from(li.querySelector('.nagare__ic'), { scale: 0, rotate: -90, duration: 0.6, ease: 'back.out(2)' })
        .from(li.querySelector('div'), { autoAlpha: 0, x: 24, duration: 0.6 }, 0.15);
    });
  });

  // 木札：トップの最初の画面（電話ボタンがある所）では隠し、過ぎたら下から出す
  var fudas = document.querySelectorAll('.fuda, .ita'), bigHero = document.querySelector('.hero');
  if (fudas.length && bigHero) {
    var setF = function (h) { fudas.forEach(function (f) { f.classList.toggle('is-hide', h); }); };
    setF(window.scrollY < bigHero.offsetHeight * 0.3);
    ScrollTrigger.create({ trigger: bigHero, start: 'top top', end: '30% top', onLeave: function () { setF(false); }, onEnterBack: function () { setF(true); } });
  }
  // 木札はたまにゆれる
  document.querySelectorAll('.fuda a').forEach(function (a) { a.classList.add('yure'); });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
