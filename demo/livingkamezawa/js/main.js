/* リビング亀沢 見本サイト 共通の動き（合同会社turtle ad） */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var G = window.gsap, ST = window.ScrollTrigger;
  var useMotion = !!(G && ST && !reduce);
  if (!useMotion) root.classList.remove('motion');
  if (useMotion) G.registerPlugin(ST);

  function $(s, c) { return (c || d).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); }

  /* ---- 電話・LINEのクリック計測 ---- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-track]');
    if (!a || typeof window.gtag !== 'function') return;
    var t = a.getAttribute('data-track');
    window.gtag('event', t === 'tel' ? 'tel_click' : 'line_click', { page: d.body.getAttribute('data-page'), demo: 'livingkamezawa' });
  });

  /* ---- ヘッダー：スクロールで白地＋影 ---- */
  var hd = $('.hd');
  function onScroll() { if (hd) hd.classList.toggle('is-scrolled', window.scrollY > 10); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---- メニュー（下から上がるシート） ---- */
  var sheet = $('#sheet'), menuBtn = $('.btn-menu'), lastFocus = null;
  function openSheet() {
    lastFocus = d.activeElement;
    sheet.classList.add('is-open'); sheet.setAttribute('aria-hidden', 'false');
    menuBtn.setAttribute('aria-expanded', 'true');
    d.body.style.overflow = 'hidden';
    setTimeout(function () { var b = $('.btn-close', sheet); if (b) b.focus(); }, 60);
  }
  function closeSheet() {
    sheet.classList.remove('is-open'); sheet.setAttribute('aria-hidden', 'true');
    menuBtn.setAttribute('aria-expanded', 'false');
    d.body.style.overflow = '';
    if (lastFocus) lastFocus.focus();
  }
  if (sheet && menuBtn) {
    menuBtn.setAttribute('role', 'button');
    menuBtn.addEventListener('click', function (e) { e.preventDefault(); openSheet(); });
    $$('[data-close]', sheet).forEach(function (b) { b.addEventListener('click', closeSheet); });
    d.addEventListener('keydown', function (e) {
      if (!sheet.classList.contains('is-open')) return;
      if (e.key === 'Escape') closeSheet();
      if (e.key === 'Tab') {
        var f = $$('a,button', sheet); var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && d.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && d.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    // 下に指で引くと閉じる
    var panel = $('.sheet__panel', sheet), y0 = null;
    panel.addEventListener('touchstart', function (e) { y0 = panel.scrollTop <= 0 ? e.touches[0].clientY : null; }, { passive: true });
    panel.addEventListener('touchmove', function (e) { if (y0 !== null && e.touches[0].clientY - y0 > 90) { y0 = null; closeSheet(); } }, { passive: true });
  }

  /* ---- 見本のフォーム：送信しない ---- */
  $$('[data-demo-form]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var m = $('.form__msg', f);
      m.textContent = 'このページは見本のため、送信されません。本番では、この内容がリビング亀沢に届きます。';
      m.classList.add('is-on');
    });
  });

  /* ---- 施工事例：種類で絞る ---- */
  var cases = $('[data-cases]');
  $$('.filter button').forEach(function (b, i, all) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-f');
      all.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var shown = [];
      $$('.case', cases).forEach(function (c) {
        var on = f === 'all' || c.getAttribute('data-cat') === f;
        c.classList.toggle('is-hidden', !on);
        if (on) shown.push(c);
      });
      if (useMotion) {
        G.fromTo(shown, { opacity: 0, y: 14 }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .45, stagger: .06, ease: 'power2.out' });
        ST.refresh();
      }
    });
  });

  /* ---- 水位のビフォーアフター ---- */
  function setLv(box, v) {
    box.style.setProperty('--lv', v);
    var wl = $('.wl', box);
    if (wl) wl.classList.toggle('is-on', v > 1 && v < 99);
  }
  $$('[data-ba]').forEach(function (box) {
    var fig = box.closest('.ba'), btn = $('.ba__tog', fig), lab = btn && $('span', btn);
    var st = null, showingAfter = true;
    if (useMotion) {
      var o = { v: 0 };
      setLv(box, 0); showingAfter = false;
      if (lab) lab.textContent = '工事後を見る';
      st = G.to(o, {
        v: 100, ease: 'none',
        onUpdate: function () { setLv(box, o.v); showingAfter = o.v > 50; if (lab) lab.textContent = showingAfter ? '工事前を見る' : '工事後を見る'; if (btn) btn.setAttribute('aria-pressed', showingAfter ? 'false' : 'true'); },
        scrollTrigger: { trigger: box, start: 'top 82%', end: 'bottom 45%', scrub: .6 }
      });
    }
    if (btn) btn.addEventListener('click', function () {
      if (st) { st.scrollTrigger.kill(); st.kill(); st = null; }
      showingAfter = !showingAfter;
      var to = showingAfter ? 100 : 0;
      btn.setAttribute('aria-pressed', showingAfter ? 'false' : 'true');
      if (lab) lab.textContent = showingAfter ? '工事前を見る' : '工事後を見る';
      if (useMotion) {
        var cur = { v: parseFloat(box.style.getPropertyValue('--lv')) || (showingAfter ? 0 : 100) };
        G.to(cur, { v: to, duration: .9, ease: 'power2.inOut', onUpdate: function () { setLv(box, cur.v); } });
      } else setLv(box, to);
    });
  });

  /* ---- トップ：写真の小窓（キッチン→お風呂→トイレ） ---- */
  var bam = $('[data-bam]');
  if (bam) {
    var pairs = [
      ['img/r-kitchen-k7-before.jpg', 'img/r-kitchen-k7-after.jpg', '霧島市 K様邸・キッチン'],
      ['img/r-bath-i1-before.jpg', 'img/r-bath-i1-after.jpg', '霧島市 I様邸・浴室'],
      ['img/r-wc-k6-before.jpg', 'img/r-wc-k6-after.jpg', '湧水町 K様邸・トイレ']
    ];
    pairs.forEach(function (p) { [p[0], p[1]].forEach(function (s) { var im = new Image(); im.src = s; }); });
    var bB = $('.bam__before', bam), bA = $('.bam__after', bam), tag = $('.bam__tag', bam), cap = $('.bam__cap');
    var k = 0;
    function label(after) { tag.textContent = after ? '工事後' : '工事前'; tag.classList.toggle('is-after', after); }
    function rise(delay) {
      var o = { v: 0 }; setLv(bam, 0); label(false);
      G.to(o, { v: 100, duration: 1.5, delay: delay || 1.1, ease: 'power1.inOut', onUpdate: function () { setLv(bam, o.v); if (o.v > 55) label(true); } });
    }
    if (useMotion) {
      rise(1.4);
      setInterval(function () {
        if (d.hidden) return;
        k = (k + 1) % pairs.length;
        G.to(bam, { opacity: 0, duration: .3, onComplete: function () {
          bB.src = pairs[k][0]; bA.src = pairs[k][1]; cap.textContent = pairs[k][2];
          setLv(bam, 0); label(false);
          G.to(bam, { opacity: 1, duration: .3 }); rise(.6);
        } });
      }, 5200);
    } else {
      // 動きを減らす設定の人は、タップで前後を切り替え
      var after = true;
      bam.style.cursor = 'pointer';
      bam.addEventListener('click', function () { after = !after; setLv(bam, after ? 100 : 0); label(after); });
    }
  }

  if (!useMotion) return;

  /* ===== ここから下は GSAP の動き ===== */

  /* 最初のしずく：ロゴのマークに落ちて波紋が2つ */
  var logoSvg = $('.hd .logo__mark');
  if (logoSvg) {
    var tl0 = G.timeline({ delay: .15 });
    tl0.fromTo($('.drop', logoSvg), { y: -6, opacity: 0 }, { y: 13, opacity: 1, duration: .45, ease: 'power2.in' })
      .to($('.drop', logoSvg), { opacity: 0, duration: .08 })
      .fromTo($('.dot', logoSvg), { scaleY: 1, transformOrigin: '50% 50%' }, { scaleY: .78, duration: .1, yoyo: true, repeat: 1 }, '<')
      .fromTo($$('.ripple', logoSvg), { attr: { r: 4 }, opacity: .9 }, { attr: { r: 16 }, opacity: 0, duration: .9, stagger: .18, ease: 'power2.out' }, '<');
  }

  /* 見出しが湯気のように出る（ぼかし→くっきり） */
  var h1lines = $$('.hero h1 .ln');
  if (h1lines.length) {
    G.fromTo(h1lines, { opacity: 0, y: 12, filter: 'blur(8px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .8, stagger: .12, delay: .5, ease: 'power2.out', clearProps: 'filter' });
  }
  var heroBits = $$('[data-hero]');
  if (heroBits.length) {
    G.fromTo(heroBits, { opacity: 0, y: 14, filter: 'blur(6px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .8, stagger: .1, delay: h1lines.length ? .95 : .3, ease: 'power2.out', clearProps: 'filter' });
  }

  /* 流れてくる要素 */
  var rises = $$('[data-rise]').filter(function (el) { return !el.closest('[data-hero]'); });
  G.set(rises, { opacity: 0, y: 14, filter: 'blur(8px)' });
  ST.batch(rises, {
    start: 'top 88%',
    onEnter: function (b) { G.to(b, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .8, stagger: .09, ease: 'power2.out', overwrite: true, clearProps: 'filter' }); }
  });
  root.classList.remove('motion');

  /* 価格カード：順番に少し弾んで出る＋数え上がり */
  var pops = $$('[data-pop]');
  if (pops.length) {
    G.set(pops, { opacity: 0, y: 26, scale: .96 });
    ST.create({ trigger: pops[0].parentNode, start: 'top 82%', once: true, onEnter: function () {
      G.to(pops, { opacity: 1, y: 0, scale: 1, duration: .7, stagger: .1, ease: 'back.out(1.6)' });
    } });
  }
  $$('[data-count]').forEach(function (el) {
    var end = parseInt(el.getAttribute('data-count'), 10), yen = el.textContent.indexOf('¥') === 0;
    var o = { n: 0 };
    function fmt(n) { n = Math.round(n); return (yen ? '¥' : '') + n.toLocaleString('ja-JP'); }
    el.textContent = fmt(0);
    ST.create({ trigger: el, start: 'top 90%', once: true, onEnter: function () {
      G.to(o, { n: end, duration: end > 1000 ? 1.4 : 1.1, ease: 'power2.out', delay: .15, onUpdate: function () { el.textContent = fmt(o.n); } });
    } });
  });

  /* 写真の窓：中の写真が少しだけ上下にずれる */
  $$('[data-parallax]').forEach(function (w) {
    var img = $('img', w);
    G.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: w, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  /* 年表・流れ：水の線がのびる */
  $$('[data-tl]').forEach(function (t) {
    var bar = $('.tl__bar', t);
    G.fromTo(bar, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: t, start: 'top 75%', end: 'bottom 60%', scrub: .5 } });
  });

  /* 最後の呼びかけ：波紋 */
  $$('.cta__rings circle').forEach(function (c, i) {
    G.fromTo(c, { scale: .6, opacity: .9, transformOrigin: '50% 50%' }, { scale: 1.15, opacity: 0, duration: 3.2, repeat: -1, delay: i * 1.05, ease: 'power1.out' });
  });

  window.addEventListener('load', function () { ST.refresh(); });
})();
