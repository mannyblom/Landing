import { t } from './i18n.js';
/* El póster se muestra hasta que el reel entra en pantalla. Sin JS quedan los controles nativos. */
export function initShowreelPlayback() {
  const section = document.querySelector('[data-showreel]');
  const video = section?.querySelector('video');
  const toggle = section?.querySelector('[data-showreel-toggle]');
  if (!video || !toggle || !('IntersectionObserver' in window)) return;

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  let userPaused = reduce.matches;
  let inView = false;

  video.controls = false;
  toggle.hidden = false;
  const label = () => {
    toggle.textContent = video.paused ? t('Reproducir', 'Play') : t('Pausar', 'Pause');
  };
  const sync = () => {
    if (!inView || userPaused || document.hidden || document.querySelector('[data-viewer][open]')) video.pause();
    else video.play().catch(label);
  };
  document.addEventListener('visibilitychange', sync);
  document.querySelector('[data-viewer]')?.addEventListener('toggle', sync);
  video.addEventListener('play', label);
  video.addEventListener('pause', label);
  label();
  toggle.addEventListener('click', () => {
    userPaused = !video.paused;
    sync();
  });
  reduce.addEventListener('change', () => {
    if (reduce.matches) {
      userPaused = true;
      sync();
    }
  });
  new IntersectionObserver(([entry]) => {
    inView = entry.intersectionRatio >= 0.05;
    sync();
  }, { threshold: 0.05 }).observe(video);
}

export function initShowreelMotion({ gsap }) {
  const section = document.querySelector('[data-showreel]');
  if (!section) return undefined;
  const frame = section.querySelector('.showreel__frame');
  const video = section.querySelector('video');
  const gut = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--gut')) || 24;
  const tl = gsap.timeline({
    scrollTrigger: { trigger: section, start: 'top bottom', end: 'top top', scrub: 0.8, invalidateOnRefresh: true },
  });
  tl.fromTo(frame, { clipPath: () => `inset(0px ${gut() + window.innerWidth * 0.08}px round 24px)` }, { clipPath: 'inset(0px 0px round 0px)', ease: 'none' }, 0)
    .fromTo(video, { scale: 1.2 }, { scale: 1, ease: 'none' }, 0);
  return () => {
    if (tl.scrollTrigger) tl.scrollTrigger.kill();
    tl.kill();
    gsap.set([frame, video], { clearProps: 'all' });
  };
}
