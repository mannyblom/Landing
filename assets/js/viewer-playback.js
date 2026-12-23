import { t } from './i18n.js';
/* Un control por visor. Se conserva la pausa elegida al avanzar entre piezas. */
export function viewerPlayback(dialog, stage, reduce) {
  const button = dialog.querySelector('[data-v-play]');
  const visible = new Set();
  let paused = reduce.matches;

  function sync() {
    const label = paused ? t('Reproducir videos', 'Play videos') : t('Pausar videos', 'Pause videos');
    button.title = label;
    button.setAttribute('aria-label', label);
    button.textContent = paused ? '▶' : 'Ⅱ';
    for (const video of visible) {
      if (paused || document.hidden || !dialog.open) {
        video.pause();
        continue;
      }
      if (!video.src) video.src = video.dataset.src;
      video.play().catch((error) => {
        if (error.name === 'NotAllowedError' && visible.has(video) && !paused) {
          paused = true;
          sync();
        }
      });
    }
  }
  const observer = new IntersectionObserver((entries) => {
    for (const { target, intersectionRatio } of entries) {
      if (!stage.contains(target) || !dialog.open) continue;
      if (intersectionRatio >= 0.6) visible.add(target);
      else {
        visible.delete(target);
        target.pause();
      }
    }
    sync();
  }, { root: stage, threshold: 0.6 });

  button.addEventListener('click', () => { paused = !paused; sync(); });
  reduce.addEventListener('change', () => {
    paused = reduce.matches;
    sync();
  });
  document.addEventListener('visibilitychange', sync);
  return {
    clear() {
      observer.disconnect();
      visible.forEach((video) => video.pause());
      visible.clear();
    },
    observe() {
      const videos = stage.querySelectorAll('video');
      button.hidden = !videos.length;
      videos.forEach((video) => observer.observe(video));
      sync();
    },
  };
}
