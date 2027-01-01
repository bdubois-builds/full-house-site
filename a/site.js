// The site works without this file. It adds: changing the sport on the first screen, the hundred people and their price, and the buttons beside the parts.
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const near = (el, f) => { const o = new IntersectionObserver(l => { if (l.some(x => x.isIntersecting)) { o.disconnect(); f(); } }, { rootMargin: '700px' }); o.observe(el); };     // pictures further down wait until somebody comes close

{ // the first screen: the same land, another sport
  const hero = $('.hero[data-sports]');
  if (hero) {
    const S = JSON.parse(hero.dataset.sports), lands = $('.lands'), nav = $$('.sports a'), have = id => $(`.land[data-land="${id}"]`), fetchLand = id => { if (have(id)) return have(id); const t = document.getElementById('land-' + id); lands.append(t.content.cloneNode(true)); return have(id); };
    const show = id => {
      const s = S[id], el = fetchLand(id), img = el.querySelector('img'); document.body.className = id; for (const a of nav) a.dataset.go === id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current');
      $('.say .lead').textContent = s.lead; const a = $('.get .ticket'), b = $('.say .second'); a.textContent = s.cta[0]; a.href = s.cta[1]; const n = $('.get small'); n.hidden = !s.note; n.textContent = s.note; b.textContent = s.second[0]; b.href = s.second[1];
      (img.decode ? img.decode().catch(() => {}) : Promise.resolve()).then(() => { if (document.body.className !== id) return; $$('.land').forEach(l => l.classList.toggle('on', l === el)); });
    };
    nav.forEach(a => a.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || e.shiftKey || a.hasAttribute('aria-current')) return; e.preventDefault(); show(a.dataset.go); }));
    const wake = ['pointermove', 'touchstart', 'scroll', 'keydown'], later = () => { wake.forEach(k => removeEventListener(k, later)); if (!navigator.connection?.saveData) Object.keys(S).forEach(fetchLand); }; wake.forEach(k => addEventListener(k, later, { passive: true })); nav.forEach(a => a.addEventListener('pointerenter', () => fetchLand(a.dataset.go)));
  }
}

{ // one hundred of the people who live around the stadium. The rule is the game's own: a fair price, what each can pay, the rain, and a way to get there
  const box = $('.crowd');
  if (box) {
    const T = JSON.parse($('#toy-words').textContent), P = JSON.parse($('#toy-people').textContent), price = $('#price'), on = { rain: $('#rain'), roof: $('#roof'), tram: $('#tram') }, FAIR = 20, say = (s, o) => s.replace(/\{(\w)\}|\{(\w+)\}/g, (_, a, b) => o[a || b]), num = n => String(n).replace(/\B(?=(\d{3})+$)/g, T.group), eur = n => say(T.money, { n: num(n) }), many = (l, n) => say(l[n === 1 ? 0 : 1], { n });
    near(box, () => box.classList.add('near')); let me = -1, best = null, was = ''; const wet = p => on.rain.checked ? (on.roof.checked ? 1.1 : 8.8) * p.frail : 0;
    const ask = (p, e) => { const way = p.home === 0 ? 'walk' : p.car ? 'car' : on.tram.checked ? 'tram' : null, x = e / (FAIR * p.pay) - 1, off = (x > 0 ? 52 : 29.6) * x; if (!way) return { no: 'way' }; if (p.love - wet(p) - off > 0) return { way }; return { no: wet(p) > 2 && p.love - off > 0 ? 'rain' : 'price' }; };
    const top = p => { const u = p.love - wet(p); return Math.max(0, Math.round(FAIR * p.pay * (1 + u / (u > 0 ? 52 : 29.6)))); };
    const tell = () => { const p = P[me]; if (!p) return T.tap; const r = ask(p, +price.value), o = { name: p.name, age: p.age, kind: T.kinds[p.kind], max: eur(top(p)) }; return r.way ? say(T.yes, { ...o, mode: T.mode[r.way] }) : say(T.no, { ...o, why: say(T.because[r.no], o) }); };
    const draw = () => {
      const e = +price.value, why = { price: 0, way: 0, rain: 0 }; let n = 0; P.forEach((p, i) => { const r = ask(p, e), c = box.children[i]; c.classList.toggle('off', !r.way); c.classList.toggle('me', i === me); r.way ? n++ : why[r.no]++; });
      const key = [on.rain.checked, on.roof.checked, on.tram.checked].join(); if (key !== was) { was = key; best = null; } if (!best || n * e > best[0]) best = [n * e, e];
      $('#priceout').textContent = eur(e); price.setAttribute('aria-valuetext', eur(e)); $('#come').textContent = many(T.come, n); $('#take').textContent = say(T.take, { m: eur(n * e) }); const l = Object.keys(why).filter(k => why[k]).map(k => many(T.why[k], why[k]));
      $('#why').textContent = (l.length ? l.join(', ') + '.' : T.all) + ' ' + say(T.best, { m: eur(best[0]), p: eur(best[1]) }); $('.ask').textContent = tell();
    };
    box.addEventListener('click', e => { // the nearest head, because the rows overlap
      let near = 1e9, i = -1; [...box.children].forEach((c, k) => { const r = c.getBoundingClientRect(), d = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.bottom + r.width * .72); if (d < near) { near = d; i = k; } }); me = me === i ? -1 : i; draw();
    });
    box.tabIndex = 0; box.setAttribute('role', 'group'); box.addEventListener('keydown', e => { const n = getComputedStyle(box).gridTemplateColumns.split(' ').length, s = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: n, ArrowUp: -n }[e.key]; if (!s) return; e.preventDefault(); me = Math.max(0, Math.min(P.length - 1, me < 0 ? 0 : me + s)); draw(); });
    price.addEventListener('input', draw); Object.values(on).forEach(q => q.addEventListener('change', draw)); draw();
  }
}

for (const r of $$('.reel')) { // forward and back, for a mouse
  const l = r.querySelector('ul'); r.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => l.scrollBy({ left: (i ? 1 : -1) * l.clientWidth * .8, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' })));
}

for (const s of $$('.screen')) { // one large button until the film runs
  const v = s.querySelector('video'), b = document.createElement('button'); b.type = 'button'; b.className = 'play'; b.setAttribute('aria-label', s.dataset.play); b.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3.2v17.6a1 1 0 0 0 1.5.86l15-8.8a1 1 0 0 0 0-1.72l-15-8.8A1 1 0 0 0 5 3.2z"/></svg>';
  near(v, () => { v.poster = v.dataset.poster; }); v.controls = false; s.append(b); b.addEventListener('click', () => { b.remove(); v.controls = true; v.play(); v.focus({ preventScroll: true }); });
}

// Safari on an iPhone paints the strips behind the clock and behind its buttons in the colour of the page itself: that is the colour of the part you are reading
const skin = new IntersectionObserver(l => { for (const x of l) if (x.isIntersecting) document.body.style.backgroundColor = x.target.matches('.hero') ? '' : getComputedStyle(x.target).backgroundColor; }, { rootMargin: '-50% 0px -50% 0px' });
$$('.hero,.band').forEach(b => skin.observe(b));
