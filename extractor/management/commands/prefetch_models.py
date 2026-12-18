"""Download every locally-run model into the shared model store.

One shared store (settings.CHAVI_MODEL_STORE) holds all model weights so
every Django worker, Celery worker and the beat process see the same
files — downloaded once, never re-downloaded per container/worker.

ON-DEMAND, PER-SCOPE: downloads are scoped to what the caller actually
runs, so a deployment only pays for the models it uses:
  scope 'conversion'  — EasyOCR + the docling/mineru families ENABLED in
                        the PdfConversionMethod catalog (markitdown and
                        pymupdf need no weights at all)
  scope 'deid'        — EasyOCR + the NER model (DEID_HF_NER_MODEL)
  scope 'all'         — both (explicit pre-warm)

Who triggers it:
  * Celery workers: the worker_ready guard (chavi_client/celery.py) reads
    CHAVI_MODEL_SCOPE from the environment — 'conversion' for the default
    queue, 'deid' for the deid queue, unset -> no download. This happens
    at worker start, BEFORE any task runs: no first-task download latency,
    and a network failure is visible in the worker log, not inside a
    patient's job.
  * Explicit pre-warm: `manage.py prefetch_models` (default scope 'all',
    still DB-filtered; --no-db-filter forces every family). Optionally
    run at deploy via CHAVI_PREFETCH_ON_BOOT=1 in .env.

HuggingFace access: an optional HF_TOKEN in the environment is used by
every HF download (blank = anonymous). Per-config UI tokens (deid
hf_token, embedding api_key) still take precedence where set.

Concurrency: a blocking flock on <store>/.prefetch.lock serialises
simultaneous first runs (two workers starting together) so exactly one
process downloads and the rest wait, then see the finished store.

The command exits 0 even when a step fails (it logs which) — a missing
model degrades only that engine, with an actionable error at use time;
the deployment should still boot.
"""
import fcntl
import hashlib
import logging
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from zipfile import ZipFile

from django.conf import settings
from django.core.management.base import BaseCommand

logger = logging.getLogger(__name__)

# EasyOCR ships its weights as GitHub release zips (not HuggingFace), so no
# token applies. (filename, url, md5-of-the-extracted-pth).
EASYOCR_SPECS = [
    ("craft_mlt_25k.pth",
     "https://github.com/JaidedAI/EasyOCR/releases/download/pre-v1.1.6/craft_mlt_25k.zip",
     "2f8227d2def4037cdb3b34389dcf9ec1"),
    ("english_g2.pth",
     "https://github.com/JaidedAI/EasyOCR/releases/download/v1.3/english_g2.zip",
     "5864788e1821be9e454ec108d61b887d"),
]

# Docling models downloaded into DOCLING_CACHE_DIR (shared store).
DOCLING_MODELS = ["layout", "tableformer", "tableformerv2", "rapidocr", "easyocr"]

# Scopes: which model sets a caller might need. 'conversion' = what the
# default Celery queue runs (PDF conversion + OCR of scanned PDFs);
# 'deid' = what the dedicated deid queue runs; 'all' = both (explicit
# pre-warm). EasyOCR is needed by both (scanned-PDF OCR + pixel scrubbing).
SCOPES = ('all', 'conversion', 'deid')

# Engine families that need model weights (markitdown and pymupdf do not —
# they are pure text-layer/PyMuPDF extraction, no downloads).
_WEIGHTED_FAMILIES = ('docling', 'mineru')


def _enabled_conversion_families() -> set | None:
    """Which conversion engine families are enabled in the method catalog.

    Returns a subset of _WEIGHTED_FAMILIES, or None when the DB is
    unavailable — callers treat None as 'no filtering' (prepare the full
    set: downloading extra weights is recoverable, a missing one is not).
    """
    try:
        from extractor.models import PdfConversionMethod
        # engine_code is a property (code.split('_')[0]); query on `code`
        # and derive the family the same way.
        rows = (
            PdfConversionMethod.objects.filter(is_enabled=True)
            .values_list('code', flat=True)
        )
        families = {c.split('_')[0] for c in rows}
        return families & set(_WEIGHTED_FAMILIES)
    except Exception as e:  # DB not ready / table missing
        logger.warning(
            "Could not read the conversion method catalog (%s); preparing "
            "all weighted engines instead of filtering by enabled rows.", e)
        return None

# Optional per-run progress callback: callback(step, status) where status
# is a short string ('ok', 'skipped', 'failed: ...').
def _default_mineru_tiers():
    raw = os.environ.get('CHAVI_MINERU_TIERS', 'basic')
    tiers = [t.strip() for t in raw.split(',') if t.strip()]
    return tiers or ['basic']


def _seed_easyocr(store: Path):
    """Download+verify the EasyOCR weights into <store>/easyocr."""
    dest_dir = store / 'easyocr'
    dest_dir.mkdir(parents=True, exist_ok=True)
    for filename, url, md5 in EASYOCR_SPECS:
        dest = dest_dir / filename
        if dest.is_file():
            logger.info("easyocr: %s present — skipping", filename)
            continue
        last_err = None
        for attempt in range(1, 5):
            try:
                tmp = dest_dir / f".tmp-{filename}"
                urllib.request.urlretrieve(url, tmp)
                with ZipFile(tmp) as z:
                    bad = z.testzip()
                    if bad is not None:
                        raise IOError(f"corrupt zip member {bad}")
                    z.extract(filename, dest_dir)
                tmp.unlink()
                break
            except Exception as e:
                last_err = e
                logger.warning("easyocr: download attempt %s/4 failed for %s: %s",
                               attempt, filename, e)
                time.sleep(5 * attempt)
        else:
            raise RuntimeError(
                f"easyocr model download failed after 4 attempts: {filename} "
                f"from {url} (last error: {last_err})")
        with open(dest, 'rb') as f:
            got = hashlib.md5(f.read()).hexdigest()
        if got != md5:
            raise RuntimeError(f"md5 mismatch {dest}: {got} != {md5}")
        logger.info("easyocr: seeded %s (%d bytes)", filename,
                    dest.stat().st_size)


def _run_cli(cmd, label, on_missing='warn'):
    """Run a model-download CLI (mineru-kit / docling-tools). The tools are
    idempotent: they verify the cache and skip what exists. HF_TOKEN and
    the store dirs are already in os.environ (settings setdefault)."""
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=7200)
    except FileNotFoundError:
        if on_missing == 'fail':
            raise
        logger.warning("%s: CLI not installed (%s) — skipped", label, cmd[0])
        return 'skipped'
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or '').strip().splitlines()[-3:]
        raise RuntimeError(
            f"{label} download failed (exit {proc.returncode}): {' | '.join(tail)}")
    return 'ok'


def ensure_models_ready(callback=None, tiers=None, store=None,
                        scope='all', filter_families=True) -> dict:
    """Download/verify the shared model store for a scope. Idempotent +
    flock-guarded.

    scope:
      'all'        — every model set (explicit pre-warm)
      'conversion' — EasyOCR + the docling/mineru families that are
                     ENABLED in the PdfConversionMethod catalog (on-demand:
                     a deployment that only uses markitdown/pymupdf
                     downloads nothing here)
      'deid'       — EasyOCR + the NER model

    filter_families=False skips the catalog lookup and prepares every
    weighted family (use when you intend to enable more engines later).

    Safe to call from Celery worker_ready: fast no-op when everything is
    in place, downloads what's missing otherwise. Never raises — problems
    are logged and returned in the status dict (key: status). A failing
    step degrades only that engine at use time.
    """
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}; expected one of {SCOPES}")
    store = Path(store or getattr(settings, 'CHAVI_MODEL_STORE', '.'))
    store.mkdir(parents=True, exist_ok=True)
    lock_path = store / '.prefetch.lock'
    lock_file = open(lock_path, 'a')
    fcntl.flock(lock_file, fcntl.LOCK_EX)
    status = {}
    try:
        def report(step, s):
            status[step] = s
            if callback:
                callback(step, s)

        # Filter the conversion families by the enabled catalog (only
        # relevant to scopes that include conversion engines).
        families = None
        if scope in ('all', 'conversion') and filter_families:
            families = _enabled_conversion_families()

        # 1. EasyOCR (GitHub, no HF involved) — needed by both scopes
        try:
            _seed_easyocr(store)
            report('easyocr', 'ok')
        except Exception as e:
            report('easyocr', f'failed: {e}')

        # 2. MinerU (HF) — per tier; only when a mineru row is enabled
        # (families None = DB unavailable -> prepare everything)
        if scope in ('all', 'conversion') and (
                families is None or 'mineru' in families):
            for tier in (tiers or _default_mineru_tiers()):
                key = f'mineru_{tier}'
                try:
                    report(key, _run_cli(
                        ['mineru-kit', 'models', 'download', '--tier', tier],
                        f'mineru[{tier}]'))
                except Exception as e:
                    report(key, f'failed: {e}')

        # 3. Docling (HF) — only when a docling row is enabled
        if scope in ('all', 'conversion') and (families is None or 'docling' in families):
            try:
                report('docling', _run_cli(
                    ['docling-tools', 'models', 'download'] + DOCLING_MODELS,
                    'docling'))
            except Exception as e:
                report('docling', f'failed: {e}')

        # 4. NER deid model (HF hub; lands in the shared HF_HOME)
        if scope in ('all', 'deid'):
            try:
                from huggingface_hub import snapshot_download
                snapshot_download(settings.DEID_HF_NER_MODEL)
                report('ner', 'ok')
            except Exception as e:
                report('ner', f'failed: {e}')

        # OpenMed PII NER (EXTRACTOR_DEID_OPENMED_MODEL): no stable
        # short-name -> HF repo API in the openmed package, so it
        # downloads on first use into the same shared HF cache (HF_HOME)
        # with the same HF_TOKEN. One worker pays; all others reuse.
        logger.info(
            "openmed NER model (if enabled) downloads on first use into "
            "the shared HF cache (%s)", store / 'hf')
        return status
    finally:
        fcntl.flock(lock_file, fcntl.LOCK_UN)
        lock_file.close()


class Command(BaseCommand):
    help = (
        'Download locally-run models (EasyOCR, MinerU, Docling, NER) into '
        'the shared model store (CHAVI_MODEL_STORE). Idempotent; safe to '
        'run repeatedly. Optional HF_TOKEN in the environment is used for '
        'HuggingFace downloads (blank = anonymous). By default only the '
        'engines enabled in the conversion-method catalog are prepared; '
        'use --no-db-filter to force every family.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--mineru-tiers', default=None,
            help="Comma-separated MinerU tiers to prepare "
                 "(default: CHAVI_MINERU_TIERS env or 'basic'). "
                 "'standard' downloads the multi-GB VLM bundle.")
        parser.add_argument(
            '--scope', default='all', choices=SCOPES,
            help="Which model sets to prepare (default: all — explicit "
                 "pre-warm; Celery workers use their own scope via "
                 "CHAVI_MODEL_SCOPE).")
        parser.add_argument(
            '--no-db-filter', action='store_true',
            help="Ignore the enabled-method catalog and prepare every "
                 "weighted family (docling + mineru) even if no such row "
                 "is currently enabled.")

    def handle(self, *args, **options):
        tiers = None
        if options['mineru_tiers']:
            tiers = [t.strip() for t in options['mineru_tiers'].split(',')
                     if t.strip()]
        self.stdout.write(
            f"Model store: {settings.CHAVI_MODEL_STORE}\n"
            f"Scope: {options['scope']}"
            f"{' (db filter off)' if options['no_db_filter'] else ''}\n"
            f"HF_TOKEN: {'set' if os.environ.get('HF_TOKEN') else 'not set (anonymous downloads)'}\n")

        def out(step, s):
            style = (self.style.SUCCESS if s in ('ok', 'skipped')
                     else self.style.ERROR)
            self.stdout.write(f"  {step}: {s}")

        status = ensure_models_ready(
            callback=out, tiers=tiers, scope=options['scope'],
            filter_families=not options['no_db_filter'])
        failed = {k: v for k, v in status.items() if v.startswith('failed')}
        if failed:
            self.stdout.write(self.style.WARNING(
                f"{len(failed)} step(s) failed — affected engines will "
                "report an actionable error on first use. Fix network/"
                "proxy/HF_TOKEN and re-run this command."))
        else:
            self.stdout.write(self.style.SUCCESS(
                "All models ready (or already present)."))
