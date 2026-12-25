"""Inventario local. Sólo informa, nunca borra archivos."""
from build import PAGES, ROOT, catalog, read

assets = ROOT / 'assets'
sources = [ROOT / page for page in PAGES] + list((ROOT / 'en').glob('*.html'))
sources += list((assets / 'js').glob('*.js')) + list((assets / 'css').glob('*.css'))
text = '\n'.join(p.read_text() for p in sources)
used = set()
for page in PAGES:
    for slug, work in read(catalog(page)).items():
        for item in work['items']:
            for field in ('src', 'video'):
                if field in item:
                    used.add(assets / 'archivo' / slug / item[field])

extensions = {'.mp4', '.jpg', '.jpeg', '.webp', '.png', '.woff2', '.svg', '.avif', '.webm'}
candidates = [p for p in assets.rglob('*') if p.suffix.lower() in extensions
              and p.is_file() and p not in used and p.name not in text]
print('Archivos del catálogo:', len(used), '·', sum(p.stat().st_size for p in used), 'bytes')
print('Sin referencia directa:', len(candidates), '·', sum(p.stat().st_size for p in candidates), 'bytes')
for path in sorted(candidates):
    print(path.relative_to(ROOT))
