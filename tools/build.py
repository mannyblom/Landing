"""Genera las cuatro páginas estáticas desde plantillas y catálogos."""
import argparse
import json
import re
from html import escape
from itertools import groupby
from pathlib import Path
from urllib.parse import urlsplit

import english

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
PAGES = {'index.html': 'film', 'motion.html': 'motion'}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Clave duplicada: {key}')
        result[key] = value
    return result


def catalog(page):
    return TOOLS / 'catalog' / (PAGES[page] + '.json')


def read(path):
    return json.loads(path.read_text(), object_pairs_hook=unique)


def validate(page, data, pending):
    covers = set()
    for slug, work in data.items():
        def require(ok, field):
            if not ok:
                raise ValueError(f'{slug}: revisar {field}')

        require(re.fullmatch('[a-z0-9-]+', slug), 'slug')
        require(type(work['year']) is int and 1000 <= work['year'] <= 9999, 'year')
        require(work['title'].strip() and work['kind'].strip(), 'title/kind')
        href = urlsplit(work.get('href', ''))
        require(not work.get('href') or (href.scheme == 'https' and href.hostname), 'href')
        if page == 'index.html':
            require(work.get('category') in english.TEXT, 'category y traducción')
        if 'role' in work:
            require(work['role'] in english.TEXT, 'role y traducción')
        require(work['items'], 'items')
        for item in work['items']:
            require(all(type(item[k]) is int and item[k] > 0 for k in ('w', 'h')), 'w/h')
            for name in [item['src']] + ([item['video']] if 'video' in item else []):
                require(re.fullmatch(r'[\w-]+\.[\w]+', name), name)
                path = ROOT / 'assets/archivo' / slug / name
                require(pending.get(path, path).is_file(), path)
        for field in ('preview', 'poster'):
            if field in work:
                path = (ROOT / work[field]).resolve()
                require(ROOT / 'assets' in path.parents and path.is_file(), field)
        if 'cover' in work:
            require(work['cover'] in [i['src'] for i in work['items']], 'cover')
            require(work['title'] not in covers, 'más de una portada por marca')
            covers.add(work['title'])
        if 'priority' in work:
            require('cover' in work and type(work['priority']) is int, 'priority')


def render(page, data, en):
    motion = page == 'motion.html'
    html = (TOOLS / 'pages' / page).read_text()
    html = english.translate(html, motion) if en else english.contact_links(html, motion, False)
    prefix = '/' if en else ''
    label = '(ver el trabajo completo)'
    grid, viewer, links = [], {}, {}
    for year, slugs in groupby(data, key=lambda slug: data[slug]['year']):
        grid.append(f'''      <div class="arch__year">
        <h3 class="arch__y">{year}</h3>
        <ul class="arch__grid">''')
        for slug in slugs:
            work = data[slug].copy()
            category = work.pop('category', '')
            first = work['items'][0]
            base = f'assets/archivo/{slug}/'
            poster = prefix + work.pop('poster', base + first['src'])
            preview = work.pop('preview', base + first['video'] if first.get('video') else '')
            links[slug] = escape(work.get('href') or prefix + base + first.get('video', first['src']))
            if en:
                work['kind'] = english.translate_kind(work['kind'])
                if 'role' in work:
                    work['role'] = english.TEXT[work['role']]
                if category:
                    category = english.TEXT[category]
            viewer[slug] = work
            attr = f' data-category="{escape(category)}"' if category else ''
            video = ''
            if preview:
                video = f'<video muted loop playsinline preload="none" data-src="{escape(prefix + preview)}" aria-hidden="true" tabindex="-1"></video>'
            n = len(work['items'])
            unit = 'item' if en else 'pieza'
            grid.append(f'''          <li class="arch__item">
            <a class="arch__link" href="{links[slug]}" target="_blank" rel="noopener"{attr} data-arch="{slug}">
              <span class="arch__media"><img src="{escape(poster)}" loading="lazy" decoding="async" alt="">{video}</span>
              <span class="arch__title">{escape(work['title'])}</span>
              <span class="arch__kind">{escape(work['kind'])} · {n} {unit}{'s' if n != 1 else ''}</span>
              <span class="sr-only">{english.TEXT[label] if en else label}</span>
            </a>
          </li>''')
        grid.append('        </ul>\n      </div>')
    years = sorted({w['year'] for w in data.values()})
    period = str(years[0]) if len(years) == 1 else f'{years[0]}–{years[-1]}'
    noun = 'project' if en else ('proyecto' if motion else 'trabajo')
    total = f"{len(data)} {noun}{'s' if len(data) != 1 else ''} · {period}"
    html = re.sub(r'href="{{LINK}}" data-example="([^"]+)"',
                  lambda m: f'href="{links[m[1]]}" data-example="{m[1]}"', html)
    payload = json.dumps(viewer, ensure_ascii=False, indent=2).replace('<', r'\u003c')
    html = html.replace('<!doctype html>', '<!doctype html>\n<!-- Generated by tools/build.py -->')
    for key, value in [('TOTAL', total), ('GRID', '\n'.join(grid)), ('DATA', payload)]:
        token = '{{' + key + '}}'
        if html.count(token) != 1:
            raise ValueError(f'{page}: revisar {token}')
        html = html.replace(token, value)
    return html


def generate(page, data, pending=None):
    validate(page, data, pending or {})
    ordered = dict(sorted(data.items(), key=lambda pair: -pair[1]['year']))
    return {ROOT / page: render(page, ordered, False), ROOT / 'en' / page: render(page, ordered, True)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs = {}
    for page in PAGES:
        data = read(catalog(page))
        outputs.update(generate(page, data))
        print(PAGES[page], len(data), 'proyectos,', len({w['title'] for w in data.values()}), 'marcas')
    for path, html in outputs.items():
        if args.check:
            if not path.exists() or path.read_text() != html:
                raise SystemExit(f'{path} desactualizado. Ejecutá python3 tools/build.py')
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(html)


if __name__ == '__main__':
    main()
