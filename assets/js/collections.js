import { t } from './i18n.js';

export function period(slugs, data) {
  const years = slugs.map(slug => data[slug].year);
  const start = Math.min(...years);
  const end = Math.max(...years);
  return start === end ? String(end) : start + '–' + end;
}

export function projectCount(n) {
  return n + ' ' + (n === 1 ? t('proyecto', 'project') : t('proyectos', 'projects'));
}

export function buildCollections(links, data) {
  const groups = new Map();
  for (const link of links) {
    const slug = link.dataset.arch;
    const name = data[slug].title;
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(link);
  }
  const collections = [];
  for (const members of groups.values()) {
    const slugs = members.map(link => link.dataset.arch);
    const featured = slugs.find(slug => data[slug].cover);
    const item = members[0].closest('.arch__item').cloneNode(true);
    const link = item.querySelector('a');
    const poster = data[featured]?.items.find(piece => piece.src === data[featured].cover);
    if (poster) {
      const base = '/assets/archivo/' + featured + '/';
      link.querySelector('img').src = base + poster.src;
      const video = link.querySelector('video');
      if (video && poster.video) video.dataset.src = base + poster.video;
      else video?.remove();
    }
    link.href = '#proyecto/' + slugs[0];
    link.removeAttribute('target');
    link.querySelector('.arch__kind').textContent = projectCount(slugs.length) + ' · ' + period(slugs, data);
    collections.push({ slugs, item, link, featured });
  }
  collections.sort((a, b) => {
    const byYear = data[b.slugs[0]].year - data[a.slugs[0]].year;
    const rank = group => data[group.featured]?.priority ?? Infinity;
    return byYear || rank(a) - rank(b);
  });
  return collections;
}

export function campaignLabel(work) {
  const parts = work.kind.split(' · ');
  const name = parts.length > 1 ? parts.slice(1).join(' · ') : work.kind;
  return name.includes(String(work.year)) ? name : name + ' · ' + work.year;
}
