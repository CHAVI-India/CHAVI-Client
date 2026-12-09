"""One-shot dev utility: build local CSV stand-ins for the lookup data
migrations so test-DB builds don't hammer GitLab's rate-limited raw URLs.

1. Parses every migration that calls pd.read_csv(url).
2. Derives the original CSV columns each migration expects (constructor
   row['col'] references minus columns the migration computes itself).
3. Exports those columns from the dev database into
   scripts/_lookup_csv_cache/<name>.csv.
4. Patches pandas.read_csv to serve the local files by URL.

Then runs the requested tests through the Django test runner.
"""
import os
import re
import sys
import time
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chavi_client.settings')

CACHE_DIR = os.path.join(ROOT, 'scripts', '_lookup_csv_cache')
os.makedirs(CACHE_DIR, exist_ok=True)

import pandas as pd

URL_RE = re.compile(r"https://gitlab\.com/[^'\"]+")
MODEL_RE = re.compile(r"get_model\(\s*'(\w+)',\s*'(\w+)'\s*\)")
CONSTRUCTOR_RE = re.compile(r"(\w+)\s*=\s*row\[\s*['\"](\w+)['\"]\s*\]")
ROW_GET_RE = re.compile(r"row\.get\(\s*['\"](\w+)['\"]")
DERIVED_RE = re.compile(r"df\[\s*['\"](\w+)['\"]\s*\]\s*=")


def parse_migrations():
    """Return {url: (app_label, model_name, {csv_col: db_field})}."""
    mapping = {}
    for path in glob.glob(os.path.join(ROOT, '*', 'migrations', '*.py')):
        if path.endswith('__init__.py'):
            continue
        text = open(path).read()
        if 'pd.read_csv' not in text:
            continue
        urls = URL_RE.findall(text)
        models = MODEL_RE.findall(text)
        if not urls or not models:
            print(f'[warn] cannot parse {path}', flush=True)
            continue
        url = urls[0]
        app, model = models[0]
        constructor = CONSTRUCTOR_RE.findall(text)
        row_gets = ROW_GET_RE.findall(text)
        derived = set(DERIVED_RE.findall(text))
        db_by_csv = {}
        for db_field, csv_col in constructor:
            if csv_col in derived:
                continue  # migration computes this column itself
            db_by_csv[csv_col] = db_field
        for csv_col in row_gets:
            db_by_csv.setdefault(csv_col, csv_col)
        mapping[url] = (app, model, db_by_csv)
    return mapping


def export_csvs(mapping):
    import django
    django.setup()
    from django.apps import apps as dj_apps

    url_to_file = {}
    seen_keys = {}  # (app, model, cols) -> filename
    for url, (app, model, cols) in sorted(mapping.items()):
        key = (app, model, tuple(sorted(cols.items())))
        if key in seen_keys:
            url_to_file[url] = seen_keys[key]
            continue
        Model = dj_apps.get_model(app, model)
        qs = Model.objects.all()
        field_names = [f.name for f in Model._meta.get_fields()]
        valid_cols = {c: f for c, f in sorted(cols.items()) if f in field_names}
        for c, f in sorted(cols.items()):
            if f not in field_names:
                print(f'[warn] {app}.{model}: no field {f!r} for CSV col {c!r}; using empty', flush=True)
        rows = list(qs.values(*valid_cols.values())) if valid_cols else [{}]
        df = pd.DataFrame(
            [{c: (r.get(f) if f else None) for c, f in sorted(cols.items())} for r in rows])
        fname = os.path.basename(url.split('?')[0])
        if fname in set(url_to_file.values()):
            fname = fname.replace('.csv', f'_{len(url_to_file)}.csv')
        path = os.path.join(CACHE_DIR, fname)
        df.to_csv(path, index=False)
        url_to_file[url] = fname
        seen_keys[key] = fname
        print(f'[export] {app}.{model} -> {fname} ({len(df)} rows, cols={list(df.columns)})', flush=True)
    return url_to_file


def patch_read_csv(url_to_file):
    import pandas as pd
    orig = pd.read_csv

    resolved = {u: os.path.join(CACHE_DIR, f)
                for u, f in url_to_file.items()
                if os.path.exists(os.path.join(CACHE_DIR, f))}

    def read_csv(path, *args, **kwargs):
        if isinstance(path, str) and path in resolved:
            return orig(resolved[path], *args, **kwargs)
        return orig(path, *args, **kwargs)

    pd.read_csv = read_csv
    print(f'[patch] pd.read_csv -> local cache for {len(resolved)} URLs', flush=True)


def main():
    mapping = parse_migrations()
    print(f'[parse] {len(mapping)} URL-mapped migrations', flush=True)
    url_to_file = export_csvs(mapping)
    patch_read_csv(url_to_file)

    import django
    django.setup()
    from django.test.utils import get_runner
    from django.conf import settings

    labels = sys.argv[1:] or [
        'deidentification.tests.PatientListFilterTests',
        'deidentification.tests.DatetimeBoundParsingTests',
    ]
    TestRunner = get_runner(settings)
    runner = TestRunner(verbosity=2, interactive=False)
    failures = runner.run_tests(labels)
    sys.exit(bool(failures))


if __name__ == '__main__':
    main()
