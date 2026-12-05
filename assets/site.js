{
  const d = document.documentElement;
  // language switch
  const btns = document.querySelectorAll('.lang button');
  const setLang = (l) => {
    d.dataset.lang = l; d.lang = l;
    btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.l === l)));
    try { localStorage.setItem('lang', l); } catch (e) {}
  };
  btns.forEach(b => b.addEventListener('click', () => setLang(b.dataset.l)));
  setLang(d.dataset.lang || 'ko');

  // filters
  const fb = document.querySelectorAll('.filters button');
  const tiles = document.querySelectorAll('.tile');
  const years = document.querySelectorAll('.yr');
  const rail = document.querySelectorAll('.rail a');
  const applyFilter = (f) => {
    fb.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === f)));
    tiles.forEach(t => { t.hidden = !(f === 'all' || t.dataset.c === f); });
    years.forEach(y => {
      const any = y.querySelector('.tile:not([hidden])');
      y.hidden = !any;
      const a = document.querySelector('.rail a[href="#' + y.id + '"]');
      if (a) a.hidden = !any;
    });
  };
  fb.forEach(b => b.addEventListener('click', () => {
    applyFilter(b.dataset.f);
    // always jump back to the start of the timeline, just under the sticky bars
    const tl = document.querySelector('.tl'), bar = document.querySelector('.bar'), fl = document.querySelector('.filters');
    if (tl) {
      const y = tl.getBoundingClientRect().top + window.scrollY - (bar ? bar.offsetHeight : 0) - (fl ? fl.offsetHeight : 0);
      if (Math.abs(window.scrollY - y) > 4) window.scrollTo({ top: Math.max(0, y), behavior: 'smooth' });
    }
  }));

  // year rail highlight
  if (years.length && 'IntersectionObserver' in window) {
    const yo = new IntersectionObserver((es) => {
      es.forEach(en => {
        if (en.isIntersecting) rail.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id));
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    years.forEach(y => yo.observe(y));
  }

  // show the year rail only while the timeline is on screen
  const railEl = document.querySelector('.rail'), tl = document.querySelector('.tl');
  if (railEl && tl && 'IntersectionObserver' in window) {
    new IntersectionObserver(es => railEl.classList.toggle('show', es[0].isIntersecting), { rootMargin: '-30% 0px -30% 0px' }).observe(tl);
  }

  // lightbox
  const lb = document.querySelector('.lb');
  if (lb) {
    const li = lb.querySelector('img');
    const close = () => { lb.classList.remove('open'); li.removeAttribute('src'); };
    document.querySelectorAll('[data-lb]').forEach(a => a.addEventListener('click', ev => {
      ev.preventDefault(); li.src = a.getAttribute('href'); lb.classList.add('open');
    }));
    lb.addEventListener('click', ev => { if (ev.target !== li) close(); });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape') close(); });
  }
}
