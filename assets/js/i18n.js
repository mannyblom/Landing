// Textos que cambian después de cargar el HTML.
export const english = document.documentElement.lang === 'en';
export const t = (es, en) => english ? en : es;
