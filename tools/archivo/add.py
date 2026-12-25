"""Uso: python3 add.py trabajo index.html año slug ... [--sacar slug:01,04]"""
from pathlib import Path
from catalogo import MEDIA, arguments, catalog, commit_local, read

args, drop = arguments()
work, page, year, *slugs = args
config = {e['slug']: e for e in read(Path(work) / 'config.json')}
data = read(catalog(page))
pending = {}
for slug in slugs:
    if slug in data or (MEDIA / slug).exists():
        raise SystemExit(f'{slug} ya existe')
    folder = Path(work) / 'out' / slug
    entry = config[slug]
    project = {k: entry[k] for k in ('title', 'kind', 'category', 'role', 'cover', 'priority') if k in entry}
    project.update(year=int(year), href=entry.get('href', ''), items=[])
    for item in read(folder / 'items.json'):
        if Path(item['src']).stem in drop.get(slug, []):
            continue
        project['items'].append({k: item[k] for k in ('src', 'w', 'h', 'video')})
        for name in (item['src'], item['video']):
            pending[MEDIA / slug / name] = folder / name
    data[slug] = project
commit_local(page, data, pending)
