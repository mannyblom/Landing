// Se ejecuta antes del primer render. La URL inglesa explícita y los proyectos
// compartidos tienen prioridad sobre la detección automática.
(() => {
  const key = 'mannyblom.language';
  const url = new URL(location.href);
  const english = document.documentElement.lang === 'en';
  const choice = url.searchParams.get('lang');
  if (choice === (english ? 'en' : 'es')) {
    try { localStorage.setItem(key, choice); } catch { /* Navegación privada */ }
    url.searchParams.delete('lang');
    history.replaceState(history.state, '', url);
    return;
  }
  if (english || url.hash.startsWith('#proyecto/')) return;
  let preferred;
  try { preferred = localStorage.getItem(key); } catch { /* Usar el idioma del navegador */ }
  const browser = navigator.languages?.[0] || navigator.language || 'es';
  if (preferred === 'en' || (!preferred && !/^es(-|$)/i.test(browser))) {
    url.pathname = document.documentElement.classList.contains('theme-motion') ? '/en/motion' : '/en';
    location.replace(url);
  }
})();
