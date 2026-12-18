"""
Tests for the shared model store: settings plumbing, the
`manage.py prefetch_models` command (ensure_models_ready), and the Celery
worker_ready guard.

Everything here is fast and offline: downloads and CLIs are mocked. The
real download path is exercised at deploy time by the entrypoint
(`python manage.py prefetch_models`) and by the Celery guard on a fresh
host.

Covers:
  * settings: CHAVI_MODEL_STORE default + the derived store dirs
    (MINERU_HOME / DOCLING_CACHE_DIR / HF_HOME / DEID_EASYOCR_MODEL_STORE)
    resolve under one shared store and are exported to os.environ for
    in-process libraries and subprocess CLIs
  * prefetch_models: every step runs and reports status; CLI failure is
    contained (other steps still run); an existing EasyOCR store is not
    re-downloaded; CHAVI_MINERU_TIERS drives the tier list; the optional
    HF_TOKEN in the environment is inherited by the CLI subprocesses
    (never stripped); the blocking flock serialises concurrent first runs
  * celery guard: the worker_ready handler invokes ensure_models_ready and
    never lets a store problem crash the worker
"""
import fcntl
import os
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from django.test import TestCase, override_settings
from django.conf import settings

# Module name has no leading digit; a plain import works.
from extractor.management.commands import prefetch_models


class ModelStoreSettingsTests(TestCase):
    """settings.CHAVI_MODEL_STORE and the derived store dirs.

    settings.py ran once at interpreter start (os.environ.setdefault), so
    these tests assert the resulting invariants of that wiring rather than
    re-running the module.
    """

    def test_store_dirs_resolve_under_one_store(self):
        store = Path(settings.CHAVI_MODEL_STORE)
        for name, value in (
            ('MINERU_HOME', settings.MINERU_HOME_DIR),
            ('DOCLING_CACHE_DIR', settings.DOCLING_CACHE_DIR),
            ('HF_HOME', settings.HF_HOME_DIR),
        ):
            with self.subTest(store=name):
                self.assertEqual(
                    Path(value).parent, store,
                    f'{name}={value} is not under CHAVI_MODEL_STORE={store}')

    def test_env_vars_exported_for_libraries_and_clis(self):
        store = Path(settings.CHAVI_MODEL_STORE)
        self.assertEqual(os.environ.get('MINERU_HOME'),
                         str(settings.MINERU_HOME_DIR))
        self.assertEqual(os.environ.get('DOCLING_CACHE_DIR'),
                         str(settings.DOCLING_CACHE_DIR))
        self.assertEqual(os.environ.get('HF_HOME'),
                         str(settings.HF_HOME_DIR))

    def test_deid_easyocr_store_defaults_under_shared_store(self):
        # unless the operator pinned DEID_EASYOCR_MODEL_STORE explicitly
        pinned = os.environ.get('DEID_EASYOCR_MODEL_STORE')
        if pinned:
            self.skipTest('DEID_EASYOCR_MODEL_STORE pinned by environment')
        self.assertEqual(
            Path(settings.DEID_EASYOCR_MODEL_STORE),
            Path(settings.CHAVI_MODEL_STORE) / 'easyocr')


def _patch_everything(ok=True, families=None):
    """Patch the network/CLI seams; return a namespace of the mocks.

    families: what the catalog filter returns (None -> DB-error path).
    """
    ns = mock.Mock()
    ns.seed_easyocr = mock.Mock()
    ns.run_cli = mock.Mock(return_value='ok')
    ns.snapshot_download = mock.Mock(return_value='/fake/hf')
    ns.families = mock.Mock(return_value=families)
    ns.patches = [
        mock.patch.object(prefetch_models, '_seed_easyocr', ns.seed_easyocr),
        mock.patch.object(prefetch_models, '_run_cli', ns.run_cli),
        mock.patch('huggingface_hub.snapshot_download', ns.snapshot_download),
        mock.patch.object(prefetch_models, '_enabled_conversion_families',
                          ns.families),
    ]
    return ns


class EnsureModelsReadyTests(TestCase):
    def _run(self, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            return prefetch_models.ensure_models_ready(
                store=tmp, **kwargs)

    def test_all_steps_report_ok(self):
        ns = _patch_everything(families={'docling', 'mineru'})
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='all')
        finally:
            for p in ns.patches:
                p.stop()
        self.assertEqual(
            status, {'easyocr': 'ok', 'mineru_basic': 'ok',
                     'docling': 'ok', 'ner': 'ok'})
        ns.run_cli.assert_any_call(
            ['mineru-kit', 'models', 'download', '--tier', 'basic'],
            'mineru[basic]')
        ns.run_cli.assert_any_call(
            ['docling-tools', 'models', 'download', 'layout',
             'tableformer', 'tableformerv2', 'rapidocr', 'easyocr'],
            'docling')
        ns.snapshot_download.assert_called_once_with(
            settings.DEID_HF_NER_MODEL)

    def test_conversion_scope_skips_deid_models(self):
        ns = _patch_everything(families={'docling', 'mineru'})
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='conversion')
        finally:
            for p in ns.patches:
                p.stop()
        self.assertNotIn('ner', status)
        ns.snapshot_download.assert_not_called()
        self.assertIn('docling', status)
        self.assertIn('mineru_basic', status)

    def test_deid_scope_skips_conversion_engines(self):
        ns = _patch_everything(families={'docling', 'mineru'})
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='deid')
        finally:
            for p in ns.patches:
                p.stop()
        # only easyocr + ner — the conversion CLIs are never invoked
        self.assertEqual(set(status), {'easyocr', 'ner'})
        self.assertEqual(ns.run_cli.call_count, 0)
        ns.snapshot_download.assert_called_once()

    def test_db_filter_omits_disabled_families(self):
        """Only docling enabled -> no MinerU download at all."""
        ns = _patch_everything(families={'docling'})
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='conversion')
        finally:
            for p in ns.patches:
                p.stop()
        self.assertEqual(set(status), {'easyocr', 'docling'})
        ns.run_cli.assert_called_once()  # docling only

    def test_no_weighted_engines_enabled_downloads_only_easyocr(self):
        """markitdown/pymupdf only -> nothing but EasyOCR."""
        ns = _patch_everything(families=set())
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='conversion')
        finally:
            for p in ns.patches:
                p.stop()
        self.assertEqual(status, {'easyocr': 'ok'})
        self.assertEqual(ns.run_cli.call_count, 0)

    def test_db_unavailable_prepares_all_families(self):
        """families=None (DB error) -> download everything (loud side)."""
        ns = _patch_everything(families=None)
        for p in ns.patches:
            p.start()
        try:
            status = self._run(scope='conversion')
        finally:
            for p in ns.patches:
                p.stop()
        self.assertIn('docling', status)
        self.assertIn('mineru_basic', status)

    def test_unknown_scope_raises(self):
        with self.assertRaises(ValueError):
            self._run(scope='bogus')

    def test_cli_failure_is_contained(self):
        ns = _patch_everything()
        ns.run_cli.side_effect = [
            RuntimeError('mineru boom'), 'ok']
        for p in ns.patches:
            p.start()
        try:
            status = self._run()
        finally:
            for p in ns.patches:
                p.stop()
        self.assertTrue(status['mineru_basic'].startswith('failed'))
        # the remaining steps still ran
        self.assertEqual(status['docling'], 'ok')
        self.assertEqual(status['ner'], 'ok')

    def test_existing_easyocr_store_is_not_redownloaded(self):
        """_seed_easyocr is idempotent: present files -> no network."""
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp)
            easyocr_dir = store / 'easyocr'
            easyocr_dir.mkdir()
            for filename, _url, md5 in prefetch_models.EASYOCR_SPECS:
                # content must match the expected md5 or the real check
                # would fail; the skip path never reads content, so any
                # non-empty bytes exercise the 'present' branch.
                (easyocr_dir / filename).write_bytes(b'weights')
            with mock.patch.object(prefetch_models.urllib.request,
                                   'urlretrieve',
                                   side_effect=AssertionError(
                                       'network must not be touched')):
                prefetch_models._seed_easyocr(store)  # must not raise

    def test_mineru_tiers_from_env(self):
        ns = _patch_everything()
        for p in ns.patches:
            p.start()
        try:
            with mock.patch.dict(os.environ,
                                 {'CHAVI_MINERU_TIERS': 'basic,standard'}):
                status = self._run()
        finally:
            for p in ns.patches:
                p.stop()
        self.assertIn('mineru_basic', status)
        self.assertIn('mineru_standard', status)

    def test_hf_token_is_inherited_by_cli_subprocesses(self):
        """_run_cli passes no env= override: HF_TOKEN (set in .env by the
        operator) reaches the CLIs through the inherited environment and
        is never stripped."""
        captured = {}

        def fake_run(cmd, **kwargs):
            captured['cmd'] = cmd
            captured['env_kwarg'] = kwargs.get('env')
            return subprocess.CompletedProcess(cmd, 0)

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {'HF_TOKEN': 'hf_test_token'}):
                with mock.patch.object(prefetch_models.subprocess, 'run',
                                       fake_run) as _:
                    result = prefetch_models._run_cli(
                        ['mineru-kit', 'models', 'download',
                         '--tier', 'basic'], 'mineru[basic]')
                # while the patch is live the token sits in the process env
                # the subprocess would inherit
                self.assertEqual(os.environ.get('HF_TOKEN'), 'hf_test_token')
        self.assertEqual(result, 'ok')
        self.assertIsNone(captured['env_kwarg'],
                          'an env= override would drop HF_TOKEN unless '
                          'rebuilt from os.environ')

    def test_missing_cli_is_a_skipped_step_not_a_crash(self):
        with tempfile.TemporaryDirectory():
            with mock.patch.object(
                    prefetch_models.subprocess, 'run',
                    side_effect=FileNotFoundError):
                self.assertEqual(
                    prefetch_models._run_cli(
                        ['docling-tools', 'models', 'download', 'layout'],
                        'docling'), 'skipped')

    def test_flock_serialises_concurrent_first_runs(self):
        """A second caller blocks until the first finishes: exactly one
        download happens, and the waiter sees the finished store."""
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp)
            store.mkdir(parents=True, exist_ok=True)
            lock_file = open(store / '.prefetch.lock', 'a')
            fcntl.flock(lock_file, fcntl.LOCK_EX)

            ran = []
            def fake_seed(store_):
                ran.append('seed')

            first_done = threading.Event()

            def hold_then_release():
                # hold the lock a moment, then release so the waiter proceeds
                import time
                time.sleep(0.3)
                fcntl.flock(lock_file, fcntl.LOCK_UN)
                lock_file.close()
                first_done.set()

            holder = threading.Thread(target=hold_then_release)
            holder.start()

            # the waiter must block on the flock: _seed_easyocr only runs
            # after the lock is free
            waiter_result = {}
            def waiter():
                with mock.patch.object(prefetch_models, '_seed_easyocr',
                                       fake_seed), \
                     mock.patch.object(prefetch_models, '_run_cli',
                                       return_value='ok'), \
                     mock.patch('huggingface_hub.snapshot_download',
                                return_value='/fake'):
                    waiter_result['status'] = prefetch_models.ensure_models_ready(
                        store=str(store))

            wt = threading.Thread(target=waiter)
            wt.start()
            import time
            time.sleep(0.1)
            self.assertEqual(ran, [], 'waiter must not have started yet')
            wt.join(timeout=10)
            self.assertTrue(first_done.is_set())
            self.assertEqual(waiter_result['status']['easyocr'], 'ok')
            self.assertEqual(ran, ['seed'])


class EnabledFamiliesFilterTests(TestCase):
    """The REAL catalog query (no mocks): the family is derived from `code`
    (engine_code is a property, not a field). Pins the regression where a
    values_list on the property raised FieldError."""

    def test_families_derived_from_code(self):
        from extractor.models import PdfConversionMethod
        from extractor.management.commands.prefetch_models import (
            _enabled_conversion_families)
        # the seed migrations (0042/0043/0045/0046) populated the test DB
        fam = _enabled_conversion_families()
        self.assertIn('docling', fam)
        self.assertIn('mineru', fam)
        # disabling both families empties the set -> only EasyOCR would run
        PdfConversionMethod.objects.filter(
            code__startswith='docling').update(is_enabled=False)
        PdfConversionMethod.objects.filter(
            code__startswith='mineru').update(is_enabled=False)
        self.assertEqual(_enabled_conversion_families(), set())


class PrefetchModelsCommandTests(TestCase):
    def test_command_reports_all_ready(self):
        from django.core.management import call_command
        ns = _patch_everything()
        for p in ns.patches:
            p.start()
        try:
            # all steps mocked OK -> the command must complete without raising
            call_command('prefetch_models', verbosity=0)
        finally:
            for p in ns.patches:
                p.stop()

    def test_command_reports_failures_without_raising(self):
        from django.core.management import call_command
        ns = _patch_everything()
        ns.seed_easyocr.side_effect = RuntimeError('net down')
        for p in ns.patches:
            p.start()
        try:
            # must not raise: a failed step degrades one engine, not the boot
            call_command('prefetch_models', verbosity=0)
        finally:
            for p in ns.patches:
                p.stop()


class CeleryWorkerReadyGuardTests(TestCase):
    def test_guard_calls_ensure_with_its_scope(self):
        from chavi_client import celery as c
        with mock.patch(
                'extractor.management.commands.prefetch_models.'
                'ensure_models_ready', return_value={}) as m, \
             mock.patch.dict(os.environ, {'CHAVI_MODEL_SCOPE': 'deid'}):
            c._ensure_shared_model_store()
        m.assert_called_once_with(scope='deid')

    def test_guard_is_inert_without_a_scope(self):
        """No CHAVI_MODEL_SCOPE (beat, web tier, future workers) -> no
        download attempt at all."""
        from chavi_client import celery as c
        env = {k: v for k, v in os.environ.items()
               if k != 'CHAVI_MODEL_SCOPE'}
        with mock.patch(
                'extractor.management.commands.prefetch_models.'
                'ensure_models_ready') as m, \
             mock.patch.dict(os.environ, env, clear=True):
            c._ensure_shared_model_store()
        m.assert_not_called()

    def test_guard_never_crashes_the_worker(self):
        from chavi_client import celery as c
        with mock.patch(
                'extractor.management.commands.prefetch_models.'
                'ensure_models_ready',
                side_effect=OSError('store unwritable')), \
             mock.patch.dict(os.environ, {'CHAVI_MODEL_SCOPE': 'conversion'}):
            c._ensure_shared_model_store()  # must not raise

    def test_guard_signals_failures_through_logging(self):
        from chavi_client import celery as c
        bad = {'mineru_basic': 'failed: net down'}
        with mock.patch(
                'extractor.management.commands.prefetch_models.'
                'ensure_models_ready', return_value=bad), \
             mock.patch.dict(os.environ, {'CHAVI_MODEL_SCOPE': 'conversion'}), \
             self.assertLogs('chavi_client.celery', level='WARNING') as cm:
            c._ensure_shared_model_store()
        self.assertTrue(
            any('mineru_basic' in line for line in cm.output))
