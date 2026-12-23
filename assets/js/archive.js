import { t } from './i18n.js';
import { viewerPlayback } from './viewer-playback.js';

/* Archivo: grilla de todos los trabajos por año y un visor a pantalla completa.
   El mismo visor abre los proyectos de la página de Motion: sirve cualquier enlace con data-arch
   cuyo trabajo esté en el JSON #archivo-data de la página.
   - Con mouse, el cuadro reproduce su loop mientras el puntero está encima.
   - Al elegir un trabajo, el visor se abre desde ese cuadro y muestra todas sus piezas (fotos y
     clips) en una fila que se recorre con flechas, teclado, rueda o el dedo.
   Sin JavaScript, cada cuadro lleva a su publicación (Instagram o Behance). */

const BASE = '/assets/archivo/';

const normalize = (text) => text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').trim();

function initFilters(links, data) {
  const section = document.querySelector('#archivo');
  const tools = section.querySelector('.arch__tools');
  const input = tools.querySelector('input');
  const select = tools.querySelector('select');
  const reset = tools.querySelector('button');
  const total = section.querySelector('.arch__total');
  const initial = total.textContent;
  const empty = section.querySelector('.arch__empty');
  const years = [...section.querySelectorAll('.arch__year')];
  const cards = links.map((link) => {
    const { arch, category = '' } = link.dataset;
    const work = data[arch];
    return { item: link.closest('.arch__item'), category,
      text: normalize([work.title, work.kind, work.year, category, arch.replaceAll('-', ' ')].join(' ')) };
  });
  if (select) {
    const categories = new Set(cards.map((card) => card.category).filter(Boolean));
    [...categories].sort((a, b) => a.localeCompare(b, document.documentElement.lang)).forEach((name) => select.add(new Option(name, name)));
  }
  let refreshTimer;
  const update = () => {
    const words = normalize(input.value).split(/\s+/);
    let count = 0;
    for (const card of cards) {
      card.item.hidden = Boolean(select?.value && select.value !== card.category)
        || !words.every((word) => card.text.includes(word));
      if (!card.item.hidden) count++;
    }
    years.forEach((year) => { year.hidden = !year.querySelector('.arch__item:not([hidden])'); });
    empty.hidden = count > 0;
    reset.disabled = !input.value && !select?.value;
    total.textContent = reset.disabled ? initial : `${count} ${t('de', 'of')} ${cards.length}`;
    clearTimeout(refreshTimer);
    refreshTimer = setTimeout(() => window.ScrollTrigger?.refresh(), 120);
  };
  tools.hidden = false;
  total.setAttribute('role', 'status');
  input.addEventListener('input', update);
  select?.addEventListener('change', update);
  reset.addEventListener('click', () => {
    input.value = '';
    if (select) select.value = '';
    input.focus({ preventScroll: true });
    update();
  });
  if (input.value || select?.value) update();
}

export function initArchive(gsap) {
  const dialog = document.querySelector('[data-viewer]');
  const dataEl = document.getElementById('archivo-data');
  if (!dialog || !dataEl || typeof dialog.showModal !== 'function') return;

  let data;
  try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }
  let order = [];
  const links = [...document.querySelectorAll('[data-arch]')].filter((l) => data[l.dataset.arch]);
  if (!links.length) return;
  initFilters(links, data);
  const mediaOf = (tile) => tile.querySelector('.arch__media, .film__media') || tile;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
  const animate = () => Boolean(gsap) && !reduce.matches;

  /* ---------- Vista previa al pasar el mouse ---------- */
  links.forEach((link) => {
    const video = link.querySelector('video[data-src]');
    if (!video) return;
    link.addEventListener('pointerenter', () => {
      if (!fine.matches || reduce.matches) return;
      if (!video.src) video.src = video.dataset.src;
      video.muted = true;
      const p = video.play();
      if (p && p.catch) p.catch(() => {});
      link.classList.add('is-previewing');
    });
    link.addEventListener('pointerleave', () => { video.pause(); link.classList.remove('is-previewing'); });
  });

  /* ---------- Visor ---------- */
  const root = document.documentElement;
  const stage = dialog.querySelector('[data-v-stage]');
  const el = (k) => dialog.querySelector(`[data-v-${k}]`);
  const title = el('title');
  const kind = el('kind');
  const year = el('year');
  const count = el('count');
  const ig = el('link');
  let current = null;
  let from = null; // el cuadro desde el que se abrió
  let slides = [];
  let index = 0;
  const playback = viewerPlayback(dialog, stage, reduce);
  let closing = false;
  let changeTween = null;
  let centers = [];
  let statusTimer;
  const projectHash = (slug) => '#proyecto/' + encodeURIComponent(slug);
  const status = el('status');
  el('share').addEventListener('click', async () => {
    const url = new URL(projectHash(current), location.href).href;
    try {
      await navigator.clipboard.writeText(url);
      status.textContent = t('Enlace copiado', 'Link copied');
      clearTimeout(statusTimer);
      statusTimer = setTimeout(() => { status.textContent = ''; }, 2200);
    } catch {
      window.prompt(t('Copiá el enlace del proyecto', 'Copy the project link'), url);
    }
  });

  const inset = (rect) => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    return `inset(${Math.max(0, rect.top)}px ${Math.max(0, w - rect.right)}px ${Math.max(0, h - rect.bottom)}px ${Math.max(0, rect.left)}px round 12px)`;
  };

  const updateCount = () => {
    count.textContent = `${index + 1} / ${slides.length}`;
    el('prev').setAttribute('aria-disabled', String(index === 0));
    el('next').setAttribute('aria-disabled', String(index === slides.length - 1));
  };

  // Cada trabajo se ve siempre desde su primera pieza. El salto es instantáneo: corta cualquier
  // desplazamiento suave que haya quedado en curso.
  const toStart = () => {
    stage.scrollTo({ left: 0, behavior: 'instant' });
    index = 0;
    updateCount();
  };

  const fill = (slug) => {
    const work = data[slug];
    current = slug;
    title.textContent = work.title;
    kind.textContent = work.kind;
    year.textContent = work.year;
    ig.href = work.href || '#';
    ig.hidden = !work.href; // un trabajo sin publicación no muestra el enlace
    el('role').textContent = work.role || '';
    status.textContent = '';
    playback.clear();
    stage.innerHTML = '';
    slides = work.items.map((item, i) => {
      const fig = document.createElement('figure');
      fig.className = 'viewer__slide';
      fig.style.setProperty('--r', (item.w / item.h).toFixed(4));
      const img = document.createElement('img');
      img.src = BASE + slug + '/' + item.src;
      img.width = item.w;
      img.height = item.h;
      img.alt = `${work.title}, ${t('pieza', 'item')} ${i + 1} ${t('de', 'of')} ${work.items.length}`;
      img.decoding = 'async';
      if (i > 2) img.loading = 'lazy';
      fig.appendChild(img);
      if (item.video) {
        const v = document.createElement('video');
        v.muted = true;
        v.loop = true;
        v.playsInline = true;
        v.preload = 'none';
        v.poster = img.src;
        v.dataset.src = BASE + slug + '/' + item.video;
        v.setAttribute('aria-hidden', 'true');
        fig.appendChild(v);
      }
      stage.appendChild(fig);
      return fig;
    });
    playback.observe();
    index = 0;
    if (dialog.open) measure();
    toStart();
  };

  // Centramos también los extremos para que cada flecha tenga un destino distinto.
  const measure = () => {
    if (!dialog.open || !slides.length) return;
    const half = stage.clientWidth / 2;
    stage.style.paddingLeft = Math.max(0, half - slides[0].offsetWidth / 2) + 'px';
    stage.style.paddingRight = Math.max(0, half - slides.at(-1).offsetWidth / 2) + 'px';
    centers = slides.map((slide) => slide.offsetLeft + slide.offsetWidth / 2 - half);
    stage.scrollTo({ left: centers[index], behavior: 'instant' });
  };
  new ResizeObserver(measure).observe(stage);

  // Durante el gesto no se fuerzan mediciones de cada pieza ni se anuncian pasos intermedios.
  let scrollTimer;
  stage.addEventListener('scroll', () => {
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(() => {
      if (!dialog.open || changeTween || closing) return;
      const left = stage.scrollLeft;
      const best = centers.reduce((a, x, i) => Math.abs(x - left) < Math.abs(centers[a] - left) ? i : a, 0);
      if (best !== index) { index = best; updateCount(); }
    }, 100);
  }, { passive: true });

  const goTo = (i) => {
    if (closing || changeTween || i < 0 || i >= slides.length || i === index) return;
    index = i;
    stage.scrollTo({ left: centers[index], behavior: reduce.matches ? 'instant' : 'smooth' });
    updateCount();
  };

  stage.addEventListener('blur', () => stage.removeAttribute('data-quiet-focus'));

  const open = (slug, tile, event) => {
    if (dialog.open) return;
    const direct = !event;
    if (!direct) history.pushState({ viewer: true }, '', projectHash(slug));
    // Desde Servicios se puede ver un ejemplo aunque el Archivo esté filtrado.
    order = links.filter((link) => direct || tile.dataset.example || !link.closest('[hidden]'))
      .map((link) => link.dataset.arch);
    el('next-work').hidden = order.length < 2;
    from = direct ? null : tile;
    links.forEach((link) => {
      if (link.classList.contains('is-previewing')) {
        link.querySelector('video')?.pause();
        link.classList.remove('is-previewing');
      }
    });
    fill(slug);
    // Safari puede mostrar :focus-visible incluso cuando el foco viene de un clic.
    stage.toggleAttribute('data-quiet-focus', direct || event.detail > 0);
    dialog.showModal();
    root.classList.add('viewer-open');
    measure();
    if (animate() && from) {
      const r = mediaOf(tile).getBoundingClientRect();
      gsap.fromTo(dialog, { clipPath: inset(r) }, { clipPath: 'inset(0px 0px 0px 0px round 0px)', duration: 0.8, ease: 'expo.inOut', clearProps: 'clipPath' });
      gsap.fromTo(slides, { autoAlpha: 0, x: 60 }, { autoAlpha: 1, x: 0, duration: 0.9, ease: 'expo.out', stagger: { amount: Math.min(0.3, slides.length * 0.06) }, delay: 0.35 });
      gsap.fromTo(dialog.querySelectorAll('.viewer__bar > *, .viewer__foot > *'), { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.6, ease: 'power3.out', stagger: 0.05, delay: 0.45 });
    }
    stage.focus({ preventScroll: true });
  };

  const close = () => {
    if (closing || !dialog.open) return;
    closing = true;
    changeTween?.kill();
    changeTween = null;
    clearTimeout(scrollTimer);
    playback.clear();
    const controls = dialog.querySelectorAll('.viewer__bar > *, .viewer__foot > *');
    gsap?.killTweensOf([dialog, ...slides, ...controls]);
    const finish = () => {
      dialog.close();
      closing = false;
      stage.replaceChildren();
      slides = [];
      gsap?.set(controls, { clearProps: 'opacity,visibility,transform' });
      root.classList.remove('viewer-open');
      if (from) from.focus({ preventScroll: true });
      else document.querySelector('.arch__tools input').focus();
      if (location.hash.startsWith('#proyecto/')) syncLocation();
    };
    if (animate() && from) {
      const r = mediaOf(from).getBoundingClientRect();
      gsap.to(dialog, { clipPath: inset(r), duration: 0.6, ease: 'expo.inOut', onComplete: () => { gsap.set(dialog, { clearProps: 'clipPath' }); finish(); } });
    } else finish();
  };

  links.forEach((link) => link.addEventListener('click', (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return; // abrir en otra pestaña sigue yendo a la publicación
    e.preventDefault();
    open(link.dataset.arch, link, e);
  }));
  document.querySelectorAll('[data-example]').forEach((link) => {
    link.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0 || !data[link.dataset.example]) return;
      e.preventDefault();
      open(link.dataset.example, link, e);
    });
  });
  // Un solo paso en el historial por visita al visor, incluso al cambiar de trabajo.
  function syncLocation() {
    if (closing) return;
    const tile = links.find((link) => projectHash(link.dataset.arch) === location.hash);
    if (!tile) { close(); return; }
    if (!dialog.open) open(tile.dataset.arch, tile);
    else if (current !== tile.dataset.arch) fill(tile.dataset.arch);
  }
  const requestClose = () => {
    if (closing) return;
    if (history.state?.viewer) history.back();
    else {
      history.replaceState(null, '', '#archivo');
      close();
    }
  };
  window.addEventListener('hashchange', syncLocation);
  syncLocation();
  el('close').addEventListener('click', requestClose);
  el('prev').addEventListener('click', () => goTo(index - 1));
  el('next').addEventListener('click', () => goTo(index + 1));
  el('next-work').addEventListener('click', () => {
    if (closing || changeTween || order.length < 2) return;
    const next = order[(order.indexOf(current) + 1) % order.length];
    const advance = () => {
      changeTween = null;
      if (closing || !dialog.open || location.hash !== projectHash(current)) return;
      history.replaceState(history.state, '', projectHash(next));
      fill(next);
      if (animate()) gsap.fromTo(slides, { autoAlpha: 0, x: 60 },
        { autoAlpha: 1, x: 0, duration: 0.8, ease: 'expo.out', stagger: { amount: 0.3 } });
    };
    if (!animate()) { advance(); return; }
    gsap.killTweensOf(slides);
    changeTween = gsap.to(slides, { autoAlpha: 0, x: -60, duration: 0.35, ease: 'power2.in',
      stagger: { amount: 0.15 }, onComplete: advance });
  });
  dialog.addEventListener('cancel', (e) => { e.preventDefault(); requestClose(); });
  dialog.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const targets = { ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: slides.length - 1 };
    if (Object.hasOwn(targets, e.key)) { e.preventDefault(); goTo(targets[e.key]); }
  });
  // La rueda vertical también recorre la fila.
  stage.addEventListener('wheel', (e) => {
    if (!e.ctrlKey && Math.abs(e.deltaY) > Math.abs(e.deltaX)) { stage.scrollLeft += e.deltaY; e.preventDefault(); }
  }, { passive: false });
}

/* Aparición de la grilla al bajar (solo con movimiento permitido). */
export function initArchiveMotion({ gsap, ScrollTrigger, SplitText }) {
  const section = document.querySelector('#archivo');
  if (!section) return undefined;
  const years = [...section.querySelectorAll('.arch__y')];
  const splits = years.map((y) => SplitText.create(y, { type: 'chars', charsClass: 'arch__char', mask: 'chars' }));
  const triggers = [];
  splits.forEach((sp, i) => {
    gsap.set(sp.chars, { yPercent: 110 });
    triggers.push(ScrollTrigger.create({
      trigger: years[i],
      start: 'top 85%',
      once: true,
      onEnter: () => gsap.to(sp.chars, { yPercent: 0, duration: 1, ease: 'expo.out', stagger: 0.07 }),
    }));
  });
  const tiles = [...section.querySelectorAll('.arch__media')];
  gsap.set(tiles, { clipPath: 'inset(100% 0% 0% 0%)' });
  // Un observador para la grilla completa, incluso cuando se filtra por rubro.
  const reveal = new IntersectionObserver((entries) => {
    const entering = entries.filter((entry) => entry.isIntersecting).map((entry) => entry.target);
    if (!entering.length) return;
    entering.forEach((tile) => reveal.unobserve(tile));
    gsap.to(entering, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.1, ease: 'expo.out',
      stagger: 0.08, clearProps: 'clipPath' });
  });
  tiles.forEach((tile) => reveal.observe(tile));
  return () => {
    triggers.forEach((t) => t.kill());
    reveal.disconnect();
    gsap.killTweensOf(tiles);
    splits.forEach((sp) => sp.revert());
    gsap.set(tiles, { clearProps: 'clipPath' });
  };
}
