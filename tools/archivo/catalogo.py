"""Operaciones compartidas por los importadores del Archivo."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import ROOT, catalog, generate, read

MEDIA = ROOT / 'assets/archivo'


def arguments():
    args = sys.argv[1:]
    drop = {}
    if '--sacar' in args:
        index = args.index('--sacar')
        for spec in args[index + 1:]:
            slug, ids = spec.split(':')
            drop[slug] = ids.split(',')
        args = args[:index]
    return args, drop


def commit_local(page, data, pending=None):
    outputs = generate(page, data, pending)
    for dest, source in (pending or {}).items():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    catalog(page).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    for path, content in outputs.items():
        path.write_text(content)
    print(page, len(data), 'proyectos. Actualizados ES y EN.')


if __name__ == '__main__':
    commit_local(sys.argv[1], json.load(sys.stdin))
