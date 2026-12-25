/* Punto de entrada. La página está completa sin este archivo: el movimiento solo se suma.
   GSAP (gsap, ScrollTrigger, SplitText, Observer) se carga antes, desde assets/vendor/gsap-3.15.1. */
import { initNav } from './nav.js';
import { initClock } from './clock.js';
import { initContact } from './contact.js';
import { initAnchors } from './anchors.js';
import { initHero } from './hero.js';
import { initTransition } from './transition.js';
import { initArchive, initArchiveMotion } from './archive.js';
import { initShowreelPlayback, initShowreelMotion } from './showreel.js';
import { initStatement } from './statement.js';
import { initMarquee } from './marquee.js';

const root = document.documentElement;
const { gsap, ScrollTrigger, SplitText, Observer } = window;
const ready = () => root.classList.add('is-ready');
initNav(gsap);
initTransition(gsap);
initClock();
initContact();
initArchive(gsap);
initShowreelPlayback();
initAnchors();

if (!gsap || !ScrollTrigger || !SplitText || !Observer) {
  ready();
} else {
  gsap.registerPlugin(ScrollTrigger, SplitText, Observer);
  ScrollTrigger.config({ ignoreMobileResize: true });

  const MOTION = '(prefers-reduced-motion: no-preference)';
  const FINE = '(hover: hover) and (pointer: fine)';
  if (!window.matchMedia(MOTION).matches) ready();

  // Se espera a la tipografía (máximo 1,5 s) para medir y partir el texto con la fuente real.
  const fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  const timeout = new Promise((resolve) => setTimeout(resolve, 1500));

  Promise.race([fonts, timeout]).then(() => {
    const mm = gsap.matchMedia();

    mm.add({ motion: MOTION, fine: FINE }, (ctx) => {
      const { motion, fine } = ctx.conditions;
      if (!motion) { ready(); return undefined; }
      const cleanups = [
        initHero({ gsap, SplitText, ScrollTrigger, fine }),
        initStatement({ gsap, SplitText }),
        initArchiveMotion({ gsap, ScrollTrigger, SplitText }),
        initShowreelMotion({ gsap }),
        initMarquee({ gsap, Observer, ScrollTrigger }),
      ];
      return () => cleanups.forEach((fn) => typeof fn === 'function' && fn());
    });

    ScrollTrigger.refresh();
  });
}
