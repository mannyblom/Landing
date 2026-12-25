"""Retira piezas del catálogo y conserva los archivos multimedia en disco.
Uso: python3 quitar.py index.html slug:3,5,12 ... [--todo slug]"""
import sys
from catalogo import catalog, commit_local, read

page, *args = sys.argv[1:]
data = read(catalog(page))
if '--todo' in args:
    index = args.index('--todo')
    for slug in args[index + 1:]:
        del data[slug]
    args = args[:index]
for spec in args:
    slug, nums = spec.split(':')
    indices = {int(n) for n in nums.split(',')}
    work = data[slug]
    if min(indices) < 1 or max(indices) > len(work['items']):
        raise SystemExit(f'{slug}: número fuera del visor')
    work['items'] = [item for n, item in enumerate(work['items'], 1) if n not in indices]
    if work.get('cover') not in [item['src'] for item in work['items']]:
        work.pop('cover', None)
        work.pop('priority', None)
commit_local(page, data)
