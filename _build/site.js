{
  const d = document.documentElement;
  // language switch
  const btns = document.querySelectorAll('.lang button');
  const setLang = (l) => {
    d.dataset.lang = l; d.lang = l;
    btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.l === l)));
    try { localStorage.setItem('lang', l); } catch (e) {}
    document.querySelectorAll('img[data-alt-ko]').forEach(i => { i.alt = l === 'ko' ? i.dataset.altKo : i.dataset.altEn; });
  };
  // top bar: one highlight box that slides to whichever item is current
  const barWrap = document.querySelector('.bar .wrap');
  let pill = null, pillReady = false;
  const movePill = () => {
    if (!pill) return;
    const cur = barWrap.querySelector('.brand.on, .nav a.on');
    if (!cur) { pill.style.opacity = '0'; return; }
    const w = barWrap.getBoundingClientRect(), r = cur.getBoundingClientRect();
    pill.style.transform = `translate(${r.left - w.left}px, ${r.top - w.top}px)`;
    pill.style.width = r.width + 'px'; pill.style.height = r.height + 'px';
    pill.style.opacity = '1';
    if (!pillReady) { pillReady = true; requestAnimationFrame(() => requestAnimationFrame(() => pill.classList.add('go'))); }
  };
  if (barWrap) {
    pill = document.createElement('span');
    pill.className = 'pill'; pill.setAttribute('aria-hidden', 'true');
    barWrap.prepend(pill);
    document.querySelector('.bar').classList.add('has-pill');
    window.addEventListener('resize', movePill);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(movePill);
  }

  btns.forEach(b => b.addEventListener('click', () => { setLang(b.dataset.l); movePill(); }));
  setLang(d.dataset.lang || 'ko');
  movePill();

  // filters
  const fb = document.querySelectorAll('.filters .fb button');
  const fBar = document.querySelector('.filters'), fo = document.querySelector('.filters .fo');
  const setOpen = (o) => { if (fo) { fBar.classList.toggle('open', o); fo.setAttribute('aria-expanded', String(o)); } };
  const list = document.querySelector('.tl');
  let older = !list || !list.classList.contains('short');
  const rows = document.querySelectorAll('.lst tbody tr');
  const tiles = document.querySelectorAll('.tile');
  const years = document.querySelectorAll('.yr');
  const rail = document.querySelectorAll('.rail a');
  const applyFilter = (f) => {
    fb.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === f)));
    if (fo) fo.querySelector('b').innerHTML = document.querySelector('.filters .fb [data-f="' + f + '"]').innerHTML;
    if (list) { list.classList.toggle('short', f === 'all' && !older); list.classList.toggle('open', f === 'all' && older); }
    const al = document.querySelector('.all-line');
    if (al) al.hidden = f !== 'all';
    tiles.forEach(t => { t.hidden = !(f === 'all' || t.dataset.c === f); });
    rows.forEach(r => { r.hidden = !(f === 'all' || r.dataset.c === f); });
    years.forEach(y => {
      const any = y.querySelectorAll('.tile:not([hidden])').length;
      y.hidden = !any;
      const n = y.querySelector('.yr-h .n');
      if (n) n.textContent = any;
      const a = document.querySelector('.rail a[href="#' + y.id + '"]');
      if (a) a.hidden = !any;
    });
  };
  const pickFilter = (f) => {
    setOpen(false);
    applyFilter(f);
    // always jump back to the start of the timeline, just under the sticky bars
    const tl = document.querySelector('.tl'), bar = document.querySelector('.bar'), fl = document.querySelector('.filters');
    if (tl) {
      const y = tl.getBoundingClientRect().top + window.scrollY - (bar ? bar.offsetHeight : 0) - (fl ? fl.offsetHeight : 0);
      if (Math.abs(window.scrollY - y) > 4) window.scrollTo({ top: Math.max(0, y), behavior: 'smooth' });
    }
  };
  fb.forEach(b => b.addEventListener('click', () => pickFilter(b.dataset.f)));
  if (fo) {
    fo.addEventListener('click', () => {
      const o = !fBar.classList.contains('open');
      setOpen(o);
      // opened low on the screen: bring all the choices into view
      const d = document.getElementById('fb').getBoundingClientRect().bottom - window.innerHeight;
      if (o && d > 0) window.scrollBy({ top: d + 8, behavior: 'smooth' });
    });
    // a tap beside the open choices only closes them; it does not open the project underneath
    document.addEventListener('click', e => {
      if (!fBar.classList.contains('open') || fBar.contains(e.target)) return;
      if (!e.target.closest('.bar')) { e.preventDefault(); e.stopPropagation(); }
      setOpen(false);
    }, true);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && fBar.classList.contains('open')) { setOpen(false); fo.focus(); } });
  }
  const moreB = document.querySelector('.more:not(.end) button'), lessB = document.querySelector('.more.end button');
  const setOlder = (o) => {
    older = o;
    list.classList.toggle('short', !o); list.classList.toggle('open', o);
    moreB.setAttribute('aria-expanded', String(o));
    try { o ? sessionStorage.setItem('older', '1') : sessionStorage.removeItem('older'); } catch (e) {}
  };
  if (moreB) {
    moreB.setAttribute('aria-expanded', String(older));
    moreB.addEventListener('click', () => setOlder(!older));
    // closing from the end of the list: return to the button that opens it
    lessB.addEventListener('click', () => {
      setOlder(false);
      moreB.focus({ preventScroll: true });
      moreB.scrollIntoView({ block: 'center', behavior: 'instant' });
    });
  }

  // year rail: shown once the category bar is stuck under the top bar, highlight by scroll position
  const railEl = document.querySelector('.rail'), tl = document.querySelector('.tl');
  const barEl = document.querySelector('.bar'), flEl = document.querySelector('.filters');
  const hlSec = document.getElementById('hl');
  if (railEl && tl && years.length) {
    let lockId = null, lockT = 0;
    const setOn = (id) => rail.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + id));
    const update = () => {
      const barH = barEl ? barEl.offsetHeight : 0, flH = flEl ? flEl.offsetHeight : 0;
      const stuck = flEl ? flEl.getBoundingClientRect().top <= barH + 1 : true;
      const inTl = tl.getBoundingClientRect().bottom > window.innerHeight * 0.5;
      const inHl = hlSec ? hlSec.getBoundingClientRect().top <= barH + 1 : false;
      railEl.classList.toggle('show', (stuck || inHl) && inTl);
      if (lockId && Date.now() < lockT) { setOn(lockId); return; }
      lockId = null;
      const line = barH + flH + window.innerHeight * 0.25;
      let cur = null;
      years.forEach(y => { if (y.offsetHeight && (!cur || y.getBoundingClientRect().top <= line)) cur = y; });
      if (hlSec && cur && cur.getBoundingClientRect().top > line) cur = hlSec;
      if (cur) setOn(cur.id);
    };
    let raf = 0;
    window.addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; update(); }); }, { passive: true });
    window.addEventListener('resize', update);
    rail.forEach(a => a.addEventListener('click', ev => {
      const y = document.querySelector(a.getAttribute('href'));
      if (!y) return;
      ev.preventDefault();
      if (y.classList.contains('old') && list.classList.contains('short')) setOlder(true);
      const barH = barEl ? barEl.offsetHeight : 0, flH = flEl ? flEl.offsetHeight : 0;
      const top = y.getBoundingClientRect().top + window.scrollY - barH - (y === hlSec ? 0 : flH) + 2;
      lockId = y.id; lockT = Date.now() + 1200; setOn(lockId);
      window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
    }));
    update();
  }

  // archive view: grid or list
  const vb = document.querySelectorAll('.filters .vw button');
  if (vb.length && tl) {
    const setView = (v) => {
      tl.classList.toggle('list', v === 'list');
      vb.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
      try { localStorage.setItem('view', v); } catch (e) {}
    };
    vb.forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
    let v0 = 'grid'; try { v0 = localStorage.getItem('view') === 'list' ? 'list' : 'grid'; } catch (e) {}
    setView(v0);
    // "All work" lands on the project's card; in list view, land on its row instead
    const m = /^#p-([\w-]+)$/.exec(location.hash), row = m && v0 === 'list' && tl.querySelector('.lst a[href="work/' + m[1] + '.html"]');
    if (row) row.closest('tr').scrollIntoView({ block: 'center', behavior: 'instant' });
  }

  // case study: highlight the current step in the side list
  const toc = document.querySelectorAll('.toc a');
  if (toc.length) {
    const secs = [...toc].map(a => document.querySelector(a.getAttribute('href')));
    const upd = () => {
      const line = (barEl ? barEl.offsetHeight : 0) + window.innerHeight * 0.3;
      let cur = 0;
      secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top <= line) cur = i; });
      toc.forEach((a, i) => a.classList.toggle('on', i === cur));
    };
    let r2 = 0;
    window.addEventListener('scroll', () => { if (!r2) r2 = requestAnimationFrame(() => { r2 = 0; upd(); }); }, { passive: true });
    upd();
  }

  // home page: highlight Work, About or Contact in the top menu by scroll position
  const navA = document.querySelector('.nav a[href$="#about"]'), navC = document.querySelector('.nav a[href$="#contact"]');
  const navW = document.querySelector('.nav a[href$="#work"]'), navH = document.querySelector('.nav a[href$="#highlights"]');
  const secA = document.getElementById('about'), secC = document.getElementById('contact');
  const secH = document.querySelector('.hls'), secW = document.getElementById('work'), brand = document.querySelector('.brand');
  if (navA && navC && navW && secA && secC) {
    const spy = () => {
      const line = (barEl ? barEl.offsetHeight : 0) + window.innerHeight * 0.3;
      const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4;
      let cur = brand;
      if (secH && secH.getBoundingClientRect().top <= line) cur = navH || navW;
      if (secW && secW.getBoundingClientRect().top <= line) cur = navW;
      if (secA.getBoundingClientRect().top <= line) cur = navA;
      if (atEnd || secC.getBoundingClientRect().top <= line) cur = navC;
      [brand, navH, navW, navA, navC].forEach(a => {
        if (!a) return;
        a.classList.toggle('on', a === cur);
        if (a === cur) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
      });
      movePill();
    };
    let r3 = 0;
    window.addEventListener('scroll', () => { if (!r3) r3 = requestAnimationFrame(() => { r3 = 0; spy(); }); }, { passive: true });
    window.addEventListener('resize', spy);
    spy();
  }

  // home: finished products beside the intro, one after another
  const stage = document.querySelector('.stage');
  if (stage) {
    const shots = [...stage.querySelectorAll('.shot')], btn = document.querySelector('.stage-b');
    const still = matchMedia('(prefers-reduced-motion: reduce)');
    let cur = 0, paused = false, seen = false, t = 0;
    const load = (s) => { const i = s.querySelector('img'); if (i.dataset.src) { i.src = i.dataset.src; delete i.dataset.src; } return i.decode ? i.decode().catch(() => {}) : Promise.resolve(); };
    const wait = () => {
      clearTimeout(t);
      if (paused || !seen || document.hidden || still.matches) return;
      load(shots[(cur + 1) % shots.length]);
      t = setTimeout(async () => {
        const n = (cur + 1) % shots.length;
        await load(shots[n]);
        if (!paused && !stage.matches(':hover') && !stage.contains(document.activeElement)) { shots[cur].classList.remove('on'); shots[n].classList.add('on'); cur = n; }
        wait();
      }, 5500);
    };
    const start = () => {
      btn.hidden = still.matches;
      // not on screen on narrow pages, so nothing is loaded or moved there
      new IntersectionObserver(en => { seen = en[0].isIntersecting; wait(); }).observe(stage);
    };
    document.addEventListener('visibilitychange', wait);
    still.addEventListener('change', () => { btn.hidden = still.matches; wait(); });
    btn.addEventListener('click', () => { paused = !paused; btn.setAttribute('aria-pressed', paused); wait(); });
    if (document.readyState === 'complete') start(); else window.addEventListener('load', start);
  }

  // videos that play by themselves: a pause button, and they stay still for people who asked for less motion
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.vid .vp').forEach(b => {
    const v = b.parentNode.querySelector('video');
    const show = () => b.setAttribute('aria-pressed', String(v.paused));
    const stop = () => { v.autoplay = false; v.pause(); };
    const rest = () => { if (calm.matches) stop(); };
    v.addEventListener('play', show); v.addEventListener('pause', show);
    b.addEventListener('click', () => { if (v.paused) v.play().catch(() => {}); else stop(); });
    calm.addEventListener('change', rest);
    rest(); show(); b.hidden = false;
  });

  // lightbox
  const lb = document.querySelector('.lb');
  if (lb) {
    const li = lb.querySelector('img');
    const close = () => { lb.classList.remove('open'); li.removeAttribute('src'); li.alt = ''; };
    document.querySelectorAll('[data-lb]').forEach(a => a.addEventListener('click', ev => {
      ev.preventDefault(); li.src = a.getAttribute('href'); li.alt = a.querySelector('img')?.alt || ''; lb.classList.add('open');
    }));
    lb.addEventListener('click', ev => { if (ev.target !== li) close(); });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape') close(); });
  }
}
// footer year stays current on its own
{const y=document.getElementById('yr');if(y)y.textContent=Math.max(+y.textContent,new Date().getFullYear())}
