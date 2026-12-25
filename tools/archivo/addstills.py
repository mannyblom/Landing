"""Uso: python3 addstills.py trabajo index.html slug ... [--sacar slug:f02]"""
import re
from pathlib import Path
from catalogo import MEDIA, arguments, catalog, commit_local, read

args, drop = arguments()
work, page, *slugs = args
data = read(catalog(page))
pending = {}
for slug in slugs:
    folder = Path(work) / 'stills' / slug
    items = [i for i in data[slug]['items'] if not re.fullmatch(r'[fg]\d+\.webp', i['src'])]
    new = read(folder / 'items.json')
    if (folder / 'grid.json').exists():
        new += read(folder / 'grid.json')
    for item in new:
        name = item['src']
        if Path(name).stem not in drop.get(slug, []):
            items.append({k: item[k] for k in ('src', 'w', 'h')})
            pending[MEDIA / slug / name] = folder / name
    data[slug]['items'] = items
commit_local(page, data, pending)
