from __future__ import annotations

import importlib.util
import os
import traceback

root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
errors = []
for dirpath, dirnames, filenames in os.walk(root):
    if any(part.startswith('.') for part in dirpath.split(os.sep)):
        continue
    if 'site-packages' in dirpath:
        continue
    for fn in filenames:
        if not fn.endswith('.py'):
            continue
        path = os.path.join(dirpath, fn)
        rel = os.path.relpath(path, root)
        if rel.startswith('scripts') and fn == 'verify_integration.py':
            continue
        if rel.startswith('tests'):
            continue
        if rel.startswith('dbt'):
            continue
        if '__pycache__' in dirpath:
            continue
        modname = rel[:-3].replace(os.sep, '.')
        try:
            spec = importlib.util.spec_from_file_location(modname, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception:
            errors.append((rel, traceback.format_exc()))

print('ERRORS:', len(errors))
for rel, tb in errors[:20]:
    print('---', rel)
    print(tb)
