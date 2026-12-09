(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const WA = '919830391947';

  // header: solid after scroll (pages with a dark hero start transparent)
  const hdr = $('.hdr');
  if (hdr && !hdr.classList.contains('hdr--solid')) {
    const onScroll = () => hdr.classList.toggle('is-solid', scrollY > 40);
    onScroll();
    addEventListener('scroll', onScroll, { passive: true });
  }

  // products mega menu
  const drop = $('.nav__drop');
  if (drop) {
    const btn = $('button', drop);
    const set = (open) => { drop.classList.toggle('open', open); btn.setAttribute('aria-expanded', open); };
    btn.addEventListener('click', () => set(!drop.classList.contains('open')));
    drop.addEventListener('mouseenter', () => matchMedia('(hover:hover)').matches && set(true));
    drop.addEventListener('mouseleave', () => set(false));
    document.addEventListener('keydown', (e) => e.key === 'Escape' && set(false));
    document.addEventListener('click', (e) => !drop.contains(e.target) && set(false));
  }

  // mobile drawer
  const drawer = $('.drawer');
  if (drawer) {
    const burger = $('.burger');
    const set = (open) => {
      drawer.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', open);
      document.body.style.overflow = open ? 'hidden' : '';
      if (open) $('.drawer__close').focus(); else burger.focus();
    };
    burger.addEventListener('click', () => set(true));
    $('.drawer__close').addEventListener('click', () => set(false));
    document.addEventListener('keydown', (e) => e.key === 'Escape' && drawer.classList.contains('open') && set(false));
  }

  // filter pills (product grid + gallery)
  $$('[data-filter-group]').forEach((group) => {
    const items = $$(group.dataset.filterGroup);
    $$('button', group).forEach((b) => b.addEventListener('click', () => {
      $$('button', group).forEach((x) => x.setAttribute('aria-pressed', x === b));
      const f = b.dataset.f;
      items.forEach((el) => el.classList.toggle('is-hidden', f !== 'all' && el.dataset.cat !== 'all' && !el.dataset.cat.split(' ').includes(f)));
    }));
  });

  // reveal on scroll + counters
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const count = (el) => {
    const end = +el.dataset.count, suf = el.dataset.suffix || '';
    if (reduce) { el.textContent = end.toLocaleString('en-IN') + suf; return; }
    const t0 = performance.now(), dur = 1600;
    const tick = (t) => {
      const p = Math.min((t - t0) / dur, 1), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
      el.textContent = v.toLocaleString('en-IN') + suf;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  const io = new IntersectionObserver((ents) => ents.forEach((e) => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    if (e.target.dataset.count) count(e.target);
    io.unobserve(e.target);
  }), { rootMargin: '0px 0px -8% 0px' });
  // stagger siblings: each .rv gets its index among .rv siblings (capped)
  $$('.rv').forEach((el) => {
    const sib = [...el.parentElement.children].filter((c) => c.classList.contains('rv'));
    if (sib.length > 1) el.style.setProperty('--i', Math.min(sib.indexOf(el), 6));
  });
  // headings reveal word by word: text words become masked spans, an <em> stays one unit so its gradient survives
  if (!reduce) $$('main h2:not(.no-split)').forEach((h) => {
    let i = 0;
    const wrap = (node) => { const w = document.createElement('span'); w.className = 'w'; const s = document.createElement('span'); s.style.setProperty('--wi', i++); s.append(node); w.append(s); return w; };
    [...h.childNodes].forEach((n) => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((t) => frag.append(/^\s*$/.test(t) ? document.createTextNode(t) : wrap(document.createTextNode(t))));
        n.replaceWith(frag);
      } else if (n.nodeName === 'EM') {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((t) => { if (/^\s*$/.test(t)) frag.append(document.createTextNode(t)); else { const em = document.createElement('em'); em.textContent = t; frag.append(wrap(em)); } });
        n.replaceWith(frag);
      } else if (n.nodeName !== 'BR') n.replaceWith(wrap(n.cloneNode(true)));
    });
    h.classList.add('wsplit');
  });
  $$('.rv, [data-count], .wsplit').forEach((el) => io.observe(el));

  // hero: rotating headline slides + content drifts up and fades as the page scrolls over it
  const hero = $('.hero-pin');
  if (hero) {
    const slides = $$('.slide', hero), dots = $$('.dots button', hero);
    let cur = 0, timer;
    const show = (n) => {
      slides[cur].classList.remove('on'); slides[cur].classList.add('out'); dots[cur]?.classList.remove('on');
      const prev = slides[cur]; setTimeout(() => prev.classList.remove('out'), 800);
      cur = (n + slides.length) % slides.length;
      slides[cur].classList.add('on'); dots[cur]?.classList.add('on');
    };
    const auto = () => { clearInterval(timer); if (!reduce && slides.length > 1) timer = setInterval(() => show(cur + 1), 5000); };
    dots.forEach((d, i) => d.addEventListener('click', () => { show(i); auto(); }));
    dots[0]?.classList.add('on'); auto();
  }

  // scroll engine: one rAF-throttled pass drives progress bar, hero zoom/dim, panel fly-in and parallax
  if (!reduce) {
    const bar = document.createElement('div'); bar.className = 'progress'; document.body.append(bar);
    const content = hero && $('.hero__content', hero), media = hero && ($('.hero__media', hero) || $(':scope > img, :scope > video', hero)), vid = hero && $('video', hero);
    const sol = $('.sol'), scards = sol ? $$('.scard', sol).slice(0, 6) : [], solHead = sol && $('.sol__in > div', sol);
    const par = $$('[data-speed]');
    let ticking = false;
    const frame = () => {
      ticking = false;
      const y = scrollY, vh = innerHeight;
      bar.style.transform = `scaleX(${y / Math.max(1, document.documentElement.scrollHeight - vh)})`;
      if (hero) {
        const p = Math.min(y / Math.min(hero.offsetHeight, vh), 1);
        content.style.transform = `translateY(${p * -90}px)`;
        content.style.opacity = 1 - p * 1.3;
        media.style.transform = `scale(${1 + p * .18})`;
        hero.style.setProperty('--dim', p * .55);
        if (vid) (p >= 1 ? vid.pause() : vid.paused && vid.play().catch(() => {}));
      }
      if (sol) {
        // 0 when the panel's top is at the bottom of the screen, 1 once it has risen 70% of the way up
        const q = Math.min(Math.max((vh - sol.getBoundingClientRect().top) / (vh * .7), 0), 1);
        scards.forEach((c, i) => {
          const k = Math.min(Math.max(q * 1.4 - i * .1, 0), 1), e = 1 - Math.pow(1 - k, 3);
          c.style.transform = `translateX(${(1 - e) * (180 + i * 40)}px) rotate(${(1 - e) * 4}deg)`;
          c.style.opacity = e;
        });
        if (solHead) { solHead.style.transform = `translateY(${(1 - q) * 60}px)`; solHead.style.opacity = Math.min(q * 1.5, 1); }
      }
      par.forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        const off = (r.top + r.height / 2 - vh / 2) * +el.dataset.speed;
        el.style.translate = `0 ${off.toFixed(1)}px`;
      });
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }, { passive: true });
    addEventListener('resize', frame);
    frame();
  }

  // carousels: arrow buttons + gentle autoplay that pauses on hover/focus/touch
  $$('[data-carousel]').forEach((wrap) => {
    const track = $('.track', wrap);
    const step = () => (track.firstElementChild?.getBoundingClientRect().width || 300) + 16;
    const go = (dir) => {
      const end = track.scrollLeft + track.clientWidth >= track.scrollWidth - 8;
      if (dir > 0 && end) track.scrollTo({ left: 0 }); else track.scrollBy({ left: dir * step() });
    };
    $$('.arrows button', wrap).forEach((b, i) => b.addEventListener('click', () => go(i ? 1 : -1)));
    if (reduce) return;
    let hold = false;
    ['mouseenter', 'focusin', 'touchstart'].forEach((ev) => track.addEventListener(ev, () => (hold = true), { passive: true }));
    ['mouseleave', 'focusout'].forEach((ev) => track.addEventListener(ev, () => (hold = false)));
    setInterval(() => !hold && !document.hidden && go(1), 2000);
  });

  // background videos: only play while visible, never for reduced motion
  $$('video[data-bg]').forEach((v) => {
    if (reduce) { v.removeAttribute('autoplay'); v.pause(); return; }
    new IntersectionObserver(([e]) => (e.isIntersecting ? v.play().catch(() => {}) : v.pause())).observe(v);
  });

  // product sub-nav highlight
  const pnav = $$('.pnav a');
  if (pnav.length) {
    const map = new Map(pnav.map((a) => [a.hash.slice(1), a]));
    const so = new IntersectionObserver((ents) => ents.forEach((e) => {
      if (e.isIntersecting) { pnav.forEach((a) => a.classList.remove('is-on')); map.get(e.target.id)?.classList.add('is-on'); }
    }), { rootMargin: '-45% 0px -50% 0px' });
    map.forEach((_, id) => { const s = document.getElementById(id); s && so.observe(s); });
  }

  // lightbox
  const lb = $('.lb');
  if (lb) {
    const img = lb.appendChild(document.createElement('img'));
    $$('[data-lb]').forEach((a) => a.addEventListener('click', (e) => {
      e.preventDefault(); img.src = a.href; img.alt = $('img', a)?.alt || ''; lb.classList.add('open'); $('button', lb).focus();
    }));
    const close = () => lb.classList.remove('open');
    lb.addEventListener('click', (e) => e.target !== img && close());
    document.addEventListener('keydown', (e) => e.key === 'Escape' && close());
  }

  // enquiry forms: post to contact.php, fall back to WhatsApp with the same details
  const waText = (f) => {
    const d = new FormData(f), lines = ['Hello GreenLeap, I have an enquiry:'];
    for (const [k, v] of d) if (v && k !== 'company' && k !== 'page') lines.push(`${k[0].toUpperCase() + k.slice(1)}: ${v}`);
    return `https://wa.me/${WA}?text=${encodeURIComponent(lines.join('\n'))}`;
  };
  $$('form.js-enquiry').forEach((f) => {
    const st = $('.form__status', f);
    $('.js-wa', f)?.addEventListener('click', () => {
      if (!f.reportValidity()) return;
      open(waText(f), '_blank', 'noopener');
    });
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!f.reportValidity()) return;
      const btn = $('button[type=submit]', f);
      btn.disabled = true; st.className = 'form__status'; st.textContent = 'Sending…';
      try {
        const r = await fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || !j.ok) throw new Error(j.error || 'send failed');
        f.reset(); st.classList.add('ok'); st.textContent = 'Thank you, your enquiry is in. We reply within one business day.';
      } catch {
        st.classList.add('err');
        st.innerHTML = `We couldn’t send that just now. <a class="link" href="${waText(f)}" target="_blank" rel="noopener">Send it on WhatsApp instead</a>`;
      } finally { btn.disabled = false; }
    });
  });

  const y = $('#year'); if (y) y.textContent = new Date().getFullYear();
})();
