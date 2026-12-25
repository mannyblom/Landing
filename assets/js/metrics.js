// Habilitar cada opción sólo cuando el proyecto de Vercel tenga el servicio activo.
const config = { analytics: false, events: false, speed: true };

function load(name, src) {
  window[name] ||= function () {
    (window[name + 'q'] ||= []).push(arguments);
  };
  const script = document.createElement('script');
  script.src = src;
  script.async = true;
  document.head.appendChild(script);
}

// Las rutas del portfolio no necesitan parámetros ni fragmentos para las métricas.
function clean(event) {
  const url = new URL(event.url, location.origin);
  return { ...event, url: url.origin + url.pathname };
}

function initMetrics() {
  if (location.hostname !== 'mannyblom.vercel.app' || navigator.globalPrivacyControl ||
      navigator.doNotTrack === '1') return;
  if (config.speed) {
    load('si', '/_vercel/speed-insights/script.js');
    window.si('beforeSend', clean);
  }
  if (!config.analytics) return;
  load('va', '/_vercel/insights/script.js');
  window.va('beforeSend', clean);
  if (!config.events) return;

  const context = {
    discipline: document.documentElement.classList.contains('theme-motion') ? 'motion' : 'film',
    language: document.documentElement.lang,
  };
  const track = (name, data) => window.va('event', { name, data: { ...context, ...data } });
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a, button');
    if (!link) return;
    if (link.matches('[data-arch], [data-example]')) {
      const source = link.closest('.brands') ? 'brands' : link.dataset.example ? 'services' : 'archive';
      track('Project click', { source, project: link.dataset.example || link.dataset.arch });
    } else if (link.matches('a[href="#contacto"]')) {
      track('Contact CTA', { source: link.closest('.hero') ? 'hero' : 'menu' });
    } else if (link.matches('.contact__value, [data-copy]')) {
      const channel = link.hasAttribute('data-copy') ? 'copy-email' :
        link.protocol === 'mailto:' ? 'email' : link.hostname === 'wa.me' ? 'whatsapp' : 'instagram';
      track('Contact click', { channel });
    } else if (link.matches('[data-v-share]')) {
      track('Share click', {});
    }
  });
}
initMetrics();
