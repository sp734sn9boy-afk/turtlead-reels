// 株式会社 嘉和山業 見本（2026-12 作り直し版）
// ・最初の幕：森の緑の幕にロゴ → 幕が上へ縮んで引く（2回目からは出さない／4秒の保険）
// ・トップ：写真4枚がゆっくり寄りながら切り替わる、見出しは1字ずつせり上がる、山並みの線を描く
// ・スクロール：見出しは行ごとにせり上がる、写真は下から窓が開く、年輪の円を線で描く、数字が数え上がる、
//   大きな文字が横に流れる（スクロールの速さで速くなる）、仕事の流れはパソコンでは画面を止めて横に流れる
// ・動きを減らす設定の人には動かさない。JSが動かないときも全部見える
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.documentElement;

  // ---- ヘッダー：色がつく／下へで隠れ上へで出る ----
  var lastY = 0;
  function onScroll() {
    var hd = document.querySelector('.hd'); if (!hd) return;
    var y = window.scrollY;
    hd.classList.toggle('is-solid', y > 60);
    if (!root.classList.contains('menu-open')) {
      if (y > 500 && y > lastY + 4) hd.classList.add('is-hide');
      if (y < lastY - 4 || y < 200) hd.classList.remove('is-hide');
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  document.addEventListener('DOMContentLoaded', function () {
    onScroll();
    // 保険：幕が4秒たっても残っていたら外す
    setTimeout(function () { var cu = document.querySelector('.curtain'); if (cu) cu.remove(); }, 4000);

    // ---- メニュー ----
    var mb = document.querySelector('.menu-btn');
    if (mb) mb.addEventListener('click', function () {
      var open = root.classList.toggle('menu-open');
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
      mb.querySelector('.sr').textContent = open ? 'メニューを閉じる' : 'メニューを開く';
    });
    document.querySelectorAll('.nav a').forEach(function (a) {
      a.addEventListener('click', function () { root.classList.remove('menu-open'); if (mb) mb.setAttribute('aria-expanded', 'false'); });
    });

    // ---- よくある質問：なめらかに開閉 ----
    document.querySelectorAll('.qa').forEach(function (d) {
      var s = d.querySelector('summary'), a = d.querySelector('.qa__a');
      s.addEventListener('click', function (e) {
        if (reduce || !window.gsap) return;
        e.preventDefault();
        if (d.open) {
          gsap.to(a, { height: 0, duration: .45, ease: 'power3.inOut', onComplete: function () { d.open = false; a.style.height = ''; } });
        } else {
          d.open = true;
          gsap.fromTo(a, { height: 0 }, { height: a.scrollHeight, duration: .55, ease: 'power3.out', onComplete: function () { a.style.height = ''; } });
        }
      });
    });

    var slides = [].slice.call(document.querySelectorAll('.slide'));
    var curtain = document.querySelector('.curtain');
    if (reduce || !window.gsap || !window.ScrollTrigger) { if (curtain) curtain.remove(); heroCaption(0); return; }
    gsap.registerPlugin(ScrollTrigger);

    // ---- 見出し：1字ずつに分ける ----
    document.querySelectorAll('[data-chars]').forEach(function (el) {
      var t = el.textContent; el.setAttribute('aria-label', t);
      el.innerHTML = t.split('').map(function (c) { return '<span class="ch" aria-hidden="true">' + c + '</span>'; }).join('');
    });

    // ---- 線を描く準備 ----
    function prepLine(p) { var L = p.getTotalLength ? p.getTotalLength() : 1000; p.style.strokeDasharray = L + ' ' + L; p.style.strokeDashoffset = L; return p; }

    // ---- 最初の幕 ----
    var intro = gsap.timeline({ defaults: { ease: 'power4.out' } });
    var withCurtain = false;
    if (curtain) {
      var seen = false;
      try { seen = sessionStorage.getItem('kiwa-intro') === '1'; sessionStorage.setItem('kiwa-intro', '1'); } catch (e) {}
      if (seen) { curtain.remove(); }
      else {
        withCurtain = true;
        var cl = curtain.querySelector('.logo'), rings = [].slice.call(curtain.querySelectorAll('.curtain__rings circle')).map(prepLine);
        intro.fromTo(cl, { opacity: 0, scale: .55 }, { opacity: 1, scale: 1, duration: 1.0 })
             .to(rings, { strokeDashoffset: 0, duration: 1.1, stagger: .12, ease: 'power2.inOut' }, 0)
             .to(cl, { scale: 1.08, opacity: 0, duration: .35, ease: 'power2.in' }, '+=.1')
             .to(curtain, { scaleY: 0, duration: 1.0, ease: 'power4.inOut', onComplete: function () { curtain.remove(); } }, '-=.1');
      }
    }

    // ---- トップの見出しと線画 ----
    var t0 = withCurtain ? '-=.45' : .15;
    var heroLines = [].slice.call(document.querySelectorAll('.yama--hero .ln-draw')).map(prepLine);
    intro.from('.hero__title .ch', { yPercent: 115, duration: 1.3, stagger: .06 }, t0)
         .from('.hero__title .ln--sub > span', { yPercent: 115, duration: 1.1 }, '<.55')
         .to(heroLines, { strokeDashoffset: 0, duration: 2.6, stagger: .3, ease: 'power2.inOut' }, '<-.6')
         .from('.hero__kicker', { opacity: 0, y: 16, duration: 1 }, '<.1')
         .from('.hero__lead', { opacity: 0, y: 24, duration: 1.1 }, '<.2')
         .from('.hero__btns .btn', { opacity: 0, y: 24, duration: 1, stagger: .1 }, '<.15')
         .from('.hero__meta, .hero__scroll, .hero__note', { opacity: 0, duration: 1 }, '<.2');

    // ---- トップの写真：ゆっくり寄りながら切り替わる ----
    if (slides.length) {
      var cur = 0;
      var kb = function (i, d) {
        gsap.fromTo(slides[i].querySelector('img'), { scale: 1.16, xPercent: i % 2 ? 2 : -2 }, { scale: 1.02, xPercent: 0, duration: d + 1.6, ease: 'none' });
      };
      var show = function (i, d) {
        slides.forEach(function (s, k) { s.classList.toggle('is-on', k === i); });
        heroCaption(i, d); kb(i, d);
      };
      show(0, 7);
      (function loop() {
        setTimeout(function () {
          cur = (cur + 1) % slides.length;
          var img = slides[cur].querySelector('img'); if (img.loading === 'lazy') img.loading = 'eager';
          show(cur, 6); loop();
        }, cur === 0 ? 7000 : 6000);
      })();
      // 次の写真を先に読んでおく
      setTimeout(function () { slides.forEach(function (s) { var im = s.querySelector('img'); if (im.loading === 'lazy') im.loading = 'eager'; }); }, 2500);
      gsap.to('.hero__slides', { yPercent: 14, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero__body', { yPercent: -10, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    }

    // ---- 行ごとにせり上がる見出し ----
    gsap.utils.toArray('.h2').forEach(function (h) {
      var l = h.querySelectorAll('.ln > span'); if (!l.length) return;
      gsap.from(l, { yPercent: 115, duration: 1.2, stagger: .22, ease: 'power4.out', scrollTrigger: { trigger: h, start: 'top 86%', once: true } });
    });
    gsap.utils.toArray('.eyebrow').forEach(function (e) {
      gsap.from(e, { opacity: 0, x: -20, duration: 1, ease: 'power3.out', scrollTrigger: { trigger: e, start: 'top 90%', once: true } });
    });

    // ---- 写真：下から窓が開くように現れる ----
    gsap.utils.toArray('.pic').forEach(function (p) {
      if (p.closest('.hero') || p.classList.contains('recruit__bg') || p.classList.contains('step__pic')) return;
      reveal(p, { trigger: p, start: 'top 88%', once: true });
    });
    function reveal(p, st) {
      var img = p.querySelector('img');
      var tl = gsap.timeline({ scrollTrigger: st });
      tl.fromTo(p, { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'power4.inOut', clearProps: 'clipPath' });
      if (img && !p.classList.contains('step__pic')) tl.fromTo(img, { scale: 1.2 }, { scale: 1, duration: 2, ease: 'power3.out', clearProps: 'transform' }, '<');
      return tl;
    }
    function pop(im, st) { gsap.from(im, { scale: 0, rotate: -40, duration: .9, ease: 'back.out(1.8)', scrollTrigger: st }); }

    // ---- 文・カード：ふわっと上がる ----
    ScrollTrigger.batch('[data-up]', {
      start: 'top 92%', once: true,
      onEnter: function (els) { gsap.from(els, { opacity: 0, y: 40, duration: 1, stagger: .1, ease: 'power3.out', overwrite: true }); }
    });

    // ---- 年輪の円・山並み・地図の線を描く ----
    gsap.utils.toArray('.rings, .yama--contact, .area__map').forEach(function (svg) {
      var ps = [].slice.call(svg.querySelectorAll('.ln-draw')).map(prepLine);
      gsap.to(ps, { strokeDashoffset: 0, duration: 2.4, stagger: .18, ease: 'power2.inOut', scrollTrigger: { trigger: svg, start: 'top 80%', once: true },
        onComplete: function () { ps.forEach(function (p) { if (p.classList.contains('map__border')) { p.style.strokeDasharray = '6 6'; p.style.strokeDashoffset = 0; } }); } });
    });
    gsap.from('.map__pin', { scale: 0, transformOrigin: '50% 50%', opacity: 0, duration: .8, stagger: .15, ease: 'back.out(2)', scrollTrigger: { trigger: '.area__map', start: 'top 70%', once: true }, delay: .9 });
    gsap.utils.toArray('.rings').forEach(function (r) {
      gsap.to(r, { rotation: 40, transformOrigin: '50% 50%', ease: 'none', scrollTrigger: { trigger: r.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // ---- 数字：0から数え上がり、下の線が伸びる ----
    gsap.utils.toArray('.num').forEach(function (it, i) {
      var b = it.querySelector('[data-count]'), bar = it.querySelector('.num__bar');
      if (!b) { gsap.set(bar, { scaleX: 0 }); gsap.to(bar, { scaleX: 1, duration: 1.2, delay: i * .12 + .3, ease: 'power3.out', scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } }); return; }
      var end = +b.getAttribute('data-count'), o = { v: 0 };
      b.textContent = '0'; gsap.set(bar, { scaleX: 0 });
      var tl = gsap.timeline({ delay: i * .12, scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } });
      tl.to(o, { v: end, duration: end > 100 ? 2.4 : 1.6, ease: 'power2.out', onUpdate: function () { b.textContent = Math.round(o.v); }, onComplete: function () { b.textContent = end; } });
      tl.to(bar, { scaleX: 1, duration: 1.2, ease: 'power3.out' }, '<.2');
    });

    // ---- 年号・認定番号：数え上げず、正しい数字がまとめて下からせり上がる（途中で別の数字を見せない） ----
    gsap.utils.toArray('[data-rise]').forEach(function (b) {
      var t = b.textContent; b.setAttribute('aria-label', t);
      b.innerHTML = t.split('').map(function (c) { return '<span class="dg" aria-hidden="true"><span>' + c + '</span></span>'; }).join('');
      var it = b.closest('.num'), i = [].indexOf.call(it.parentNode.children, it);
      gsap.from(b.querySelectorAll('.dg > span'), { yPercent: 110, duration: 1.1, delay: i * .12, ease: 'power4.out', scrollTrigger: { trigger: it.parentNode, start: 'top 82%', once: true } });
    });

    // ---- 流れる大きな文字（スクロールの速さで最大6倍速く） ----
    gsap.utils.toArray('.marquee').forEach(function (m) {
      var tr = m.querySelector('.marquee__track');
      var dir = m.dataset.dir === 'r' ? 1 : -1;
      var tw = gsap.fromTo(tr, { xPercent: dir < 0 ? 0 : -50 }, { xPercent: dir < 0 ? -50 : 0, duration: 30, ease: 'none', repeat: -1 });
      ScrollTrigger.create({ trigger: m, start: 'top bottom', end: 'bottom top', onUpdate: function (self) {
        var v = Math.min(Math.abs(self.getVelocity()) / 200, 5);
        gsap.to(tw, { timeScale: 1 + v, duration: .2, overwrite: true });
        gsap.to(tw, { timeScale: 1, duration: 1.2, delay: .2 });
      } });
    });

    // ---- 背景写真がゆっくり動く ----
    [['.nums__bg', '.nums'], ['.reason__bg', '.reason'], ['.contact__bg', '.contact']].forEach(function (a) {
      if (!document.querySelector(a[0])) return;
      gsap.fromTo(a[0], { yPercent: -8 }, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: a[1], start: 'top bottom', end: 'bottom top', scrub: true } });
    });
    gsap.fromTo('.recruit__bg img', { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: '.recruit', start: 'top bottom', end: 'bottom top', scrub: true } });
    gsap.fromTo('.pic--about2', { yPercent: 18 }, { yPercent: -12, ease: 'none', scrollTrigger: { trigger: '.about', start: 'top bottom', end: 'bottom top', scrub: true } });
    gsap.from('.tachiki__stamp', { scale: 0, rotate: -90, duration: 1.1, ease: 'back.out(1.8)', scrollTrigger: { trigger: '.tachiki__pics', start: 'top 70%', once: true } });
    gsap.fromTo('.ft__ghost', { xPercent: 10 }, { xPercent: -4, ease: 'none', scrollTrigger: { trigger: '.ft', start: 'top bottom', end: 'bottom bottom', scrub: true } });
    gsap.from('.buy__i', { opacity: 0, y: 40, duration: .9, stagger: .12, ease: 'power3.out', scrollTrigger: { trigger: '.buy', start: 'top 85%', once: true } });

    // ---- 仕事の流れ：パソコンでは画面を止めて横に流す ----
    var mm = gsap.matchMedia();
    mm.add('(min-width: 900px)', function () {
      var flow = document.querySelector('.flow'), track = flow.querySelector('.flow__track');
      var dist = function () { return Math.max(0, track.scrollWidth - window.innerWidth); };
      var tw = gsap.to(track, { x: function () { return -dist(); }, ease: 'none',
        scrollTrigger: { trigger: flow, start: 'top top', end: function () { return '+=' + dist(); }, pin: true, scrub: 1, invalidateOnRefresh: true } });
      gsap.to('.flow__prog i', { scaleX: 1, ease: 'none', scrollTrigger: { trigger: flow, start: 'top top', end: function () { return '+=' + dist(); }, scrub: true } });
      // 各工程の写真は横に流れながら少しずれる。画面に入るところで窓が開く
      gsap.utils.toArray('.step').forEach(function (st) {
        var im = st.querySelector('.step__pic img');
        gsap.fromTo(im, { xPercent: -6, scale: 1.14 }, { xPercent: 6, scale: 1.14, ease: 'none', scrollTrigger: { trigger: st, containerAnimation: tw, start: 'left right', end: 'right left', scrub: true } });
        reveal(st.querySelector('.step__pic'), { trigger: st, containerAnimation: tw, start: 'left 85%', once: true });
        pop(st.querySelector('.step__real img'), { trigger: st, containerAnimation: tw, start: 'left 55%', once: true });
        gsap.fromTo(st.querySelector('.step__big'), { xPercent: 40 }, { xPercent: -40, ease: 'none', scrollTrigger: { trigger: st, containerAnimation: tw, start: 'left right', end: 'right left', scrub: true } });
      });
    });
    mm.add('(max-width: 899px)', function () {
      gsap.utils.toArray('.step').forEach(function (st) {
        var p = st.querySelector('.step__pic');
        var tl = reveal(p, { trigger: p, start: 'top 88%', once: true });
        tl.fromTo(p.querySelector('img'), { scale: 1.2 }, { scale: 1, duration: 2, ease: 'power3.out' }, 0);
        pop(st.querySelector('.step__real img'), { trigger: st.querySelector('.step__real'), start: 'top 92%', once: true });
      });
    });

    // 画像が読み込まれたら位置を計算し直す
    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  });

  // トップの写真の番号と説明
  function heroCaption(i, d) {
    var n = document.querySelector('.hero__count b'), c = document.querySelector('.hero__cap'), bar = document.querySelector('.hero__bar i');
    var s = document.querySelectorAll('.slide')[i]; if (!s || !n) return;
    n.textContent = ('0' + (i + 1)).slice(-2);
    if (c) c.textContent = s.dataset.cap || '';
    if (bar && d) { root.style.setProperty('--dur', d + 's'); bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
  }
})();
