"""
Tests for the PDF converter registry wiring, the uniform table
post-processor, and the seed migrations (0042 Docling, 0043 PyMuPDF,
0045 Docling TableFormer V2, 0046 MinerU standard).

Covers:
  * registry: every engine family (markitdown, mineru, docling, pymupdf)
    is registered
  * registry: an unknown method code raises an actionable PdfConversionError
  * uniform tables: the normalizer rewrites in-cell newlines to <br>,
    preserves markdown/deid tags byte-for-byte, counts merged cells, and
    flags unbalanced tags / uneven pipe rows
  * docling options: method-row config maps onto PdfPipelineOptions
    (TableFormer v1/v2, cell matching, table structure, heading hierarchy)
  * file_processor: a degraded table report sets the table_degraded
    processing warning and surfaces the issue details; a structured-JSON
    sidecar is persisted and recorded when the engine produces one
  * scenario regression: generated PDFs (extractor.services.table_fixtures)
    are converted by each installed engine; ground-truth cell values must
    all survive, structured JSON must be present for capable engines, and
    the calibrated per-engine structure expectations and the label-value
    pairing checker (Crystal-Reports 'Key : value' rows) are asserted
    against the measured behaviour
  * seed migrations: create the docling/pymupdf/docling_v2 rows, are
    idempotent, never clobber user-chosen default/name/config, and unseed
    removes

The scenario tests run real engine models. Set CHAVI_TEST_FAST=1 to skip
the heavy engines (docling, mineru) and keep markitdown + pymupdf.
"""
import importlib
import os
import re
import tempfile
import unittest

from django.apps import apps
from django.test import TestCase
from django.core.files.base import ContentFile

from extractor.models import FileUpload, PdfConversionMethod, ProcessedText
from extractor.services.pdf_converters import (
    PdfConversionError, _REGISTRY, convert_pdf, postprocess_markdown,
)

# Migration module names start with a digit; importlib handles that.
_docling_migration = importlib.import_module(
    'extractor.migrations.0042_seed_docling_conversion_method')
_pymupdf_migration = importlib.import_module(
    'extractor.migrations.0043_seed_pymupdf_conversion_method')
_docling_v2_migration = importlib.import_module(
    'extractor.migrations.0045_seed_docling_v2_conversion_method')
_mineru_standard_migration = importlib.import_module(
    'extractor.migrations.0046_seed_mineru_standard_conversion_method')


#: Engines to skip when CHAVI_TEST_FAST=1 (they load model weights).
_FAST_SKIP = os.environ.get('CHAVI_TEST_FAST') == '1'


def _engine_available(name):
    try:
        if name == 'markitdown':
            import markitdown  # noqa: F401
        elif name == 'pymupdf':
            import pymupdf4llm  # noqa: F401
        elif name == 'docling':
            import docling.document_converter  # noqa: F401
        elif name == 'mineru':
            import mineru.parser  # noqa: F401
        else:
            return False
    except ImportError:
        return False
    return True


def _skip_heavy(name):
    """skipUnless decorator: engine installed, and (for heavy engines)
    CHAVI_TEST_FAST not set."""
    heavy = name in ('docling', 'mineru')
    return unittest.skipUnless(
        _engine_available(name) and not (_FAST_SKIP and heavy),
        f'{name} not installed' + (' (or CHAVI_TEST_FAST=1)' if heavy else ''))


class _Method:
    """Duck-typed stand-in for PdfConversionMethod in pure converter calls."""

    def __init__(self, engine_code, config=None):
        self.engine_code = engine_code
        self.config = config or {}


class ConverterRegistryTests(TestCase):

    def test_all_engine_families_registered(self):
        for family in ('markitdown', 'mineru', 'docling', 'pymupdf'):
            self.assertIn(family, _REGISTRY)

    def test_unknown_method_code_raises_actionable_error(self):
        m = PdfConversionMethod.objects.create(code='weird', name='Weird')
        with self.assertRaises(PdfConversionError) as cm:
            convert_pdf('/tmp/does-not-matter.pdf', m)
        self.assertIn('no implementation', str(cm.exception))

    def test_docling_method_engine_code_resolves(self):
        m = PdfConversionMethod(code='docling', name='Docling')
        self.assertEqual(m.engine_code, 'docling')
        self.assertEqual(_REGISTRY[m.engine_code].__name__, 'convert_with_docling')

    def test_pymupdf_method_engine_code_resolves(self):
        m = PdfConversionMethod(code='pymupdf', name='PyMuPDF')
        self.assertEqual(m.engine_code, 'pymupdf')
        self.assertEqual(_REGISTRY[m.engine_code].__name__, 'convert_with_pymupdf')


class DoclingSeedMigrationTests(TestCase):

    def setUp(self):
        _docling_migration.unseed_docling(apps, None)

    def test_seed_creates_row(self):
        _docling_migration.seed_docling(apps, None)
        m = PdfConversionMethod.objects.get(code='docling')
        self.assertEqual(m.name, 'Docling (IBM)')
        self.assertTrue(m.is_enabled)
        self.assertFalse(m.is_default)
        self.assertEqual(m.config, {})
        self.assertIn('TableFormer', m.description)

    def test_seed_is_idempotent(self):
        _docling_migration.seed_docling(apps, None)
        _docling_migration.seed_docling(apps, None)
        self.assertEqual(
            PdfConversionMethod.objects.filter(code='docling').count(), 1)

    def test_seed_does_not_clobber_user_choices(self):
        _docling_migration.seed_docling(apps, None)
        m = PdfConversionMethod.objects.get(code='docling')
        m.is_default = True
        m.name = 'My Docling'
        m.config = {'custom': 1}
        m.save()
        _docling_migration.seed_docling(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.is_default)
        self.assertEqual(m.name, 'My Docling')
        self.assertEqual(m.config, {'custom': 1})

    def test_seed_fills_blank_description(self):
        _docling_migration.seed_docling(apps, None)
        m = PdfConversionMethod.objects.get(code='docling')
        m.description = ''
        m.save(update_fields=['description'])
        _docling_migration.seed_docling(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.description.strip())

    def test_unseed_removes_row(self):
        _docling_migration.seed_docling(apps, None)
        _docling_migration.unseed_docling(apps, None)
        self.assertFalse(
            PdfConversionMethod.objects.filter(code='docling').exists())


class PymupdfSeedMigrationTests(TestCase):
    """0043_seed_pymupdf_conversion_method: same guarantees as the Docling
    seed (idempotent, no clobber, unseed reverses)."""

    def setUp(self):
        _pymupdf_migration.unseed_pymupdf(apps, None)

    def test_seed_creates_row(self):
        _pymupdf_migration.seed_pymupdf(apps, None)
        m = PdfConversionMethod.objects.get(code='pymupdf')
        self.assertEqual(m.name, 'PyMuPDF (pymupdf4llm)')
        self.assertTrue(m.is_enabled)
        self.assertFalse(m.is_default)
        self.assertEqual(m.config, {})
        self.assertIn('pymupdf4llm', m.description)

    def test_seed_is_idempotent(self):
        _pymupdf_migration.seed_pymupdf(apps, None)
        _pymupdf_migration.seed_pymupdf(apps, None)
        self.assertEqual(
            PdfConversionMethod.objects.filter(code='pymupdf').count(), 1)

    def test_seed_does_not_clobber_user_choices(self):
        _pymupdf_migration.seed_pymupdf(apps, None)
        m = PdfConversionMethod.objects.get(code='pymupdf')
        m.is_default = True
        m.name = 'My PyMuPDF'
        m.config = {'use_ocr': True}
        m.save()
        _pymupdf_migration.seed_pymupdf(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.is_default)
        self.assertEqual(m.name, 'My PyMuPDF')
        self.assertEqual(m.config, {'use_ocr': True})

    def test_seed_fills_blank_description(self):
        _pymupdf_migration.seed_pymupdf(apps, None)
        m = PdfConversionMethod.objects.get(code='pymupdf')
        m.description = ''
        m.save(update_fields=['description'])
        _pymupdf_migration.seed_pymupdf(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.description.strip())

    def test_unseed_removes_row(self):
        _pymupdf_migration.seed_pymupdf(apps, None)
        _pymupdf_migration.unseed_pymupdf(apps, None)
        self.assertFalse(
            PdfConversionMethod.objects.filter(code='pymupdf').exists())


class DoclingV2SeedMigrationTests(TestCase):
    """0045_seed_docling_v2_conversion_method: seeds the opt-in TableFormer
    V2 row with config {'tableformer': 'v2'}; same guarantees as the other
    seeds."""

    def setUp(self):
        _docling_v2_migration.unseed_docling_v2(apps, None)

    def test_seed_creates_row_with_v2_config(self):
        _docling_v2_migration.seed_docling_v2(apps, None)
        m = PdfConversionMethod.objects.get(code='docling_v2')
        self.assertEqual(m.name, 'Docling (TableFormer V2)')
        self.assertTrue(m.is_enabled)
        self.assertFalse(m.is_default)
        self.assertEqual(m.config, {'tableformer': 'v2'})
        # engine_code resolves to the shared docling implementation
        self.assertEqual(m.engine_code, 'docling')

    def test_seed_is_idempotent(self):
        _docling_v2_migration.seed_docling_v2(apps, None)
        _docling_v2_migration.seed_docling_v2(apps, None)
        self.assertEqual(
            PdfConversionMethod.objects.filter(code='docling_v2').count(), 1)

    def test_seed_does_not_clobber_user_choices(self):
        _docling_v2_migration.seed_docling_v2(apps, None)
        m = PdfConversionMethod.objects.get(code='docling_v2')
        m.is_default = True
        m.config = {'tableformer': 'v2', 'do_cell_matching': False}
        m.save()
        _docling_v2_migration.seed_docling_v2(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.is_default)
        self.assertEqual(
            m.config, {'tableformer': 'v2', 'do_cell_matching': False})

    def test_unseed_removes_row(self):
        _docling_v2_migration.seed_docling_v2(apps, None)
        _docling_v2_migration.unseed_docling_v2(apps, None)
        self.assertFalse(
            PdfConversionMethod.objects.filter(code='docling_v2').exists())


class MinerUStandardSeedMigrationTests(TestCase):
    """0046_seed_mineru_standard_conversion_method: seeds the opt-in
    standard-tier row with config {'tier': 'standard'}; same guarantees
    as the other seeds."""

    def setUp(self):
        _mineru_standard_migration.unseed_mineru_standard(apps, None)

    def test_seed_creates_row_with_standard_config(self):
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        m = PdfConversionMethod.objects.get(code='mineru_standard')
        self.assertEqual(m.name, 'MinerU (Standard tier)')
        self.assertTrue(m.is_enabled)
        self.assertFalse(m.is_default)
        self.assertEqual(m.config, {'tier': 'standard'})
        # engine_code resolves to the shared mineru implementation
        self.assertEqual(m.engine_code, 'mineru')

    def test_seed_is_idempotent(self):
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        self.assertEqual(
            PdfConversionMethod.objects.filter(
                code='mineru_standard').count(), 1)

    def test_seed_does_not_clobber_user_choices(self):
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        m = PdfConversionMethod.objects.get(code='mineru_standard')
        m.is_default = True
        m.config = {'tier': 'standard', 'parse_mode': 'txt'}
        m.save()
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        m.refresh_from_db()
        self.assertTrue(m.is_default)
        self.assertEqual(m.config, {'tier': 'standard', 'parse_mode': 'txt'})

    def test_unseed_removes_row(self):
        _mineru_standard_migration.seed_mineru_standard(apps, None)
        _mineru_standard_migration.unseed_mineru_standard(apps, None)
        self.assertFalse(
            PdfConversionMethod.objects.filter(
                code='mineru_standard').exists())


class TableNormalizerTests(TestCase):
    """postprocess_markdown(): the uniform-table representation rules."""

    def test_empty_input(self):
        text, rep = postprocess_markdown('')
        self.assertEqual(text, '')
        self.assertFalse(rep['degraded'])

    def test_newlines_in_html_cells_become_br(self):
        md = ('<table><tr><td>line one\nline two</td>'
              '<td>42</td></tr></table>')
        text, rep = postprocess_markdown(md)
        self.assertIn('<td>line one<br>line two</td>', text)
        self.assertEqual(rep['newlines_in_cells'], 1)
        self.assertEqual(rep['tables'], [{'rows': 1, 'cells': 2,
                                          'merged_cells': 0}])
        self.assertFalse(rep['degraded'])

    def test_markdown_and_deid_tags_preserved_byte_for_byte(self):
        md = ('# Heading\n\nSome <PERSON> text and 3 < 5 math.\n\n'
              '<table><tr><td>a</td></tr></table>\n\n&copy; footer\n')
        text, rep = postprocess_markdown(md)
        self.assertEqual(text, md)
        self.assertFalse(rep['degraded'])
        self.assertEqual(rep['tables'], [{'rows': 1, 'cells': 1,
                                          'merged_cells': 0}])

    def test_merged_cells_counted(self):
        md = ('<table><tr><th colspan="3">Top</th></tr>'
              '<tr><td rowspan="2">Side</td><td>a</td><td>b</td></tr>'
              '<tr><td>c</td><td>d</td></tr></table>')
        _text, rep = postprocess_markdown(md)
        self.assertEqual(rep['tables'][0]['merged_cells'], 2)
        self.assertEqual(rep['tables'][0]['rows'], 3)

    def test_nested_tables_counted_separately(self):
        md = ('<table><tr><td>outer'
              '<table><tr><td>inner</td></tr></table>'
              '</td></tr></table>')
        _text, rep = postprocess_markdown(md)
        self.assertEqual(len(rep['tables']), 2)
        self.assertFalse(rep['degraded'])

    def test_stray_table_end_tag_flagged(self):
        _text, rep = postprocess_markdown('before </table> after')
        self.assertTrue(rep['degraded'])
        self.assertTrue(any('stray </table>' in i for i in rep['issues']))

    def test_mismatched_cell_tag_flagged(self):
        _text, rep = postprocess_markdown(
            '<table><tr><td>a</td><th>b</th></td></tr></table>')
        self.assertTrue(rep['degraded'])

    def test_uneven_pipe_table_flagged(self):
        md = ('| a | b |\n|---|---|\n| 1 | 2 |\n| 3 |\n')
        _text, rep = postprocess_markdown(md)
        self.assertTrue(rep['degraded'])
        self.assertTrue(any('pipe table with uneven rows' in i
                            for i in rep['issues']))

    def test_even_pipe_table_not_flagged(self):
        md = ('| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n')
        _text, rep = postprocess_markdown(md)
        self.assertFalse(rep['degraded'])
        self.assertEqual(rep['pipe_tables'][0]['columns'], 2)

    def test_escaped_pipes_not_counted(self):
        md = ('| a | b |\n|---|---|\n| x \\| y | 2 |\n')
        _text, rep = postprocess_markdown(md)
        self.assertFalse(rep['degraded'])

    def test_normalization_is_idempotent(self):
        md = ('<table><tr><td>one\ntwo</td><td>x</td></tr></table>\n')
        once, _ = postprocess_markdown(md)
        twice, rep2 = postprocess_markdown(once)
        self.assertEqual(twice, once)
        self.assertEqual(rep2['newlines_in_cells'], 0)
        self.assertFalse(rep2['degraded'])


class DoclingOptionsTests(TestCase):
    """_docling_pipeline_options(): method-row config -> PdfPipelineOptions.
    No model loading: pure option construction."""

    def _opts(self, config=None):
        if not _engine_available('docling'):
            self.skipTest('docling not installed')
        from extractor.services.pdf_converters import (
            _docling_pipeline_options)
        return _docling_pipeline_options(config)

    def test_defaults_are_data_preserving(self):
        opts = self._opts({})
        self.assertEqual(
            opts.table_structure_options.kind, 'docling_tableformer')
        self.assertTrue(opts.table_structure_options.do_cell_matching)
        self.assertTrue(opts.do_table_structure)
        self.assertTrue(opts.heading_hierarchy_options.enabled)

    def test_v2_selects_tableformer_v2(self):
        opts = self._opts({'tableformer': 'v2'})
        self.assertEqual(
            opts.table_structure_options.kind, 'docling_tableformer_v2')

    def test_toggles_propagate(self):
        opts = self._opts({'do_cell_matching': False,
                           'do_table_structure': False,
                           'heading_hierarchy': False})
        self.assertFalse(opts.table_structure_options.do_cell_matching)
        self.assertFalse(opts.do_table_structure)
        self.assertFalse(opts.heading_hierarchy_options.enabled)


class TableFidelityWiringTests(TestCase):
    """file_processor._process_pdf: a degraded table report must surface as
    the table_degraded processing warning plus an operator-facing detail."""

    def setUp(self):
        import os as _os
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        import pymupdf as _fitz
        doc = _fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 100), 'hello world', fontsize=10)
        pdf_name = 'sample.pdf'
        with open(_os.path.join(self._tmp.name, pdf_name), 'wb') as f:
            f.write(doc.tobytes())
        doc.close()
        from django.test import override_settings
        self._override = override_settings(MEDIA_ROOT=self._tmp.name)
        self._override.enable()
        self.addCleanup(self._override.disable)
        self.upload = FileUpload.objects.create(
            original_filename='sample.pdf',
            file=ContentFile(open(_os.path.join(self._tmp.name, pdf_name), 'rb').read(), pdf_name))
        self.method, _created = PdfConversionMethod.objects.get_or_create(
            code='pymupdf', defaults={'name': 'PyMuPDF'})

    def _run_with_converter(self, fake_converter):
        from extractor.services import pdf_converters, file_processor
        original = pdf_converters._REGISTRY['pymupdf']
        pdf_converters._REGISTRY['pymupdf'] = fake_converter
        try:
            return file_processor.FileProcessorService._process_pdf(
                self.upload, user=None, method=self.method)
        finally:
            pdf_converters._REGISTRY['pymupdf'] = original

    def test_degraded_table_sets_warning(self):
        broken = ('| a | b |\n|---|---|\n| 1 | 2 |\n| 3 |\n')
        result = self._run_with_converter(lambda p, m: broken)
        self.assertTrue(result['success'])
        pt = ProcessedText.objects.get(file_upload=self.upload)
        self.assertEqual(pt.processing_warning, 'table_degraded')
        self.assertTrue(any('Table structure check flagged' in w
                            for w in result['warnings']))

    def test_clean_table_sets_no_warning(self):
        clean = ('| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n')
        result = self._run_with_converter(lambda p, m: clean)
        self.assertTrue(result['success'])
        pt = ProcessedText.objects.get(file_upload=self.upload)
        self.assertEqual(pt.processing_warning, '')
        self.assertEqual(result['warnings'], [])

    def test_structured_json_sidecar_written(self):
        """A converter that yields structured JSON gets a persisted sidecar
        recorded on the ProcessedText row (structured_file_path)."""
        from extractor.services.pdf_converters import ConversionOutput
        payload = '{"pages": []}'

        def fake(p, m):
            return ConversionOutput('some markdown', payload)

        result = self._run_with_converter(fake)
        self.assertTrue(result['success'])
        pt = ProcessedText.objects.get(file_upload=self.upload)
        self.assertIsNotNone(pt.structured_file_path)
        self.assertTrue(pt.structured_file_path.endswith('.json'))
        import os as _os
        from django.conf import settings
        abs_path = _os.path.join(settings.MEDIA_ROOT, pt.structured_file_path)
        self.assertTrue(_os.path.exists(abs_path))
        with open(abs_path, encoding='utf-8') as f:
            self.assertEqual(f.read(), payload)
        # The markdown itself is still stored separately.
        self.assertIsNotNone(pt.processed_file_path)
        self.assertNotEqual(pt.structured_file_path, pt.processed_file_path)

    def test_text_only_engine_has_no_sidecar(self):
        """MarkItDown (structured_json=None) leaves structured_file_path null."""
        result = self._run_with_converter(lambda p, m: 'plain text')
        self.assertTrue(result['success'])
        pt = ProcessedText.objects.get(file_upload=self.upload)
        self.assertIsNone(pt.structured_file_path)
        self.assertIsNotNone(pt.processed_file_path)


# ---------------------------------------------------------------------------
# Scenario regression suite: generated complex-table PDFs x installed engines
# ---------------------------------------------------------------------------

from extractor.services import table_fixtures  # noqa: E402
from extractor.services import pdf_converters  # noqa: E402
from extractor.services.table_fixtures import (  # noqa: E402
    LABEL_VALUE_ENTRIES,
)

#: Ground-truth strings that must survive in every engine's output for each
#: fixture (cell-recall floor: if a future engine version starts dropping
#: cells, these fail).
_EXPECTED_VALUES = {
    'two_level_header': [
        '2026 Results', 'Test', 'Q1', 'Q2', 'Q3',
        'Sodium', '139', '141', '140', 'Potassium', '3.9', '4.0',
        'Glucose', '95', '99', '97',
    ],
    'vertical_rowspans': [
        'Panel', 'Value', 'Unit', 'Chemistry', '95', '1.1', 'mg/dL',
        'Hematology', '14.2', '250', 'K/uL',
    ],
    'multiline_cells': [
        'Field', 'Note', 'Allergy', 'Penicillin', 'Reaction: rash',
        '2024-01-10', 'Condition', 'Hypertension', 'Stage 1', 'on therapy',
    ],
    'nested_tables': [
        'Summary', 'Code', 'Name', 'Detail', 'A1', 'First', 'A2', 'Second',
    ],
    'empty_irregular': ['A', 'B', 'C', 'D', 'x1', 'y', 'p', 'q', 'm'],
    'cross_page': [
        'Item', 'Qty', 'Price', 'Widget', '10.00', 'Gadget', '25.00',
        'Doohickey', '5.50', 'Gizmo', '99.99',
    ],
    'narrative_numeric': [
        'Finding', 'Value', 'Flag', 'Elevated on review', '182',
        'Within normal range', '4.4', 'Borderline low', '0.9',
    ],
    'borderless': [
        'Patient', 'City', 'Alpha', '42', 'Springfield', 'Bravo', '55',
        'Shelbyville', 'Charlie', '63', 'Northtown',
    ],
    'label_value': [
        'Patient ID', '84213', 'MRN', 'AB-9917', 'Admit Date', '2026-01-04',
    ],
}

_VARIANT_MARKERS = ('Variant A', 'Variant B', 'Variant C', 'Variant D')


def _variant_region(text, marker):
    """The slice of `text` belonging to one label_value variant region."""
    idx = text.find(marker)
    if idx < 0:
        return None
    end = len(text)
    for other in _VARIANT_MARKERS:
        if other == marker:
            continue
        j = text.find(other, idx + len(marker))
        if j != -1 and j < end:
            end = j
    return text[idx:end]


def _label_value_pairing_violations(text, entries):
    """Detect corrupted 'Key : value' pairing.

    A line holding a value must name its key: either on the same line
    ('Key ... : value' or a merged line containing both), or on the line
    above ('Key:' with the value wrapped onto the following line). Keys
    and values landing in separate line groups — the measured corruption
    of the padded-colon variant in MarkItDown and MinerU — violate this.
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    violations = []
    for key, value in entries:
        for i, ln in enumerate(lines):
            if value not in ln or key in ln:
                continue
            prev = lines[i - 1] if i > 0 else ''
            if key in prev:
                continue  # 'Key:' line with the value wrapped below it
            violations.append(
                f'value {value!r} has no {key!r} on its line or the line '
                'above it')
    return violations


class ScenarioRegressionTests(TestCase):
    """Acceptance suite over the generated complex-table fixtures.

    Calibrated 2026-12-17 (pymupdf 2.2 / docling 2.158 / mineru 4.x basic /
    markitdown 0.1.10). The invariants (non-empty output, ground-truth cell
    values all present) must hold for every installed engine. The
    `test_calibrated_structure_matrix` expectations and the label-value
    pairing pass/fail sets record the MEASURED per-engine behaviour —
    including known degradations — so an engine upgrade that fixes (or
    newly breaks) a scenario surfaces here for review instead of silently
    changing what deid and LLM extraction consume.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._tmp = tempfile.TemporaryDirectory()
        cls.paths = table_fixtures.build_suite(cls._tmp.name)
        cls._cache = {}

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()
        super().tearDownClass()

    # -- conversion helpers ----------------------------------------------
    def _converted(self, engine, fixture):
        """(markdown, table-report) for one engine + fixture, cached.

        The report dict also carries 'structured_json' (the engine's lossless
        sidecar, or None for text-only engines) so the sidecar invariant can
        be asserted without re-running the engine.
        """
        key = (engine, fixture)
        if key not in self._cache:
            if engine == 'pymupdf':
                text, report = pdf_converters.convert_pdf_with_report(
                    self.paths[fixture], _Method('pymupdf'))
                self._cache[key] = (text, report)
            elif engine == 'markitdown':
                out = pdf_converters.convert_with_markitdown(
                    self.paths[fixture], None)
                text, report = postprocess_markdown(out.markdown)
                report['structured_json'] = out.structured_json
                self._cache[key] = (text, report)
            elif engine == 'docling':
                conv = pdf_converters._docling_converter()
                result = conv.convert(self.paths[fixture])
                text, report = postprocess_markdown(
                    result.document.export_to_markdown())
                import json as _json
                report['structured_json'] = _json.dumps(
                    result.document.export_to_dict(), ensure_ascii=False)
                self._cache[key] = (text, report)
            elif engine == 'mineru':
                parsed = pdf_converters._mineru_parser('basic') \
                    .parse(self.paths[fixture])
                text, report = postprocess_markdown(parsed.markdown())
                report['structured_json'] = parsed.to_json()
                self._cache[key] = (text, report)
            else:
                raise ValueError(engine)
        return self._cache[key]

    def _engines(self, heavy=True):
        out = []
        for name in ('markitdown', 'pymupdf', 'docling', 'mineru'):
            if name in ('docling', 'mineru') and not heavy:
                continue
            if _engine_available(name) and not (_FAST_SKIP and name in
                                                ('docling', 'mineru')):
                out.append(name)
        return out

    # -- invariants: every engine, every fixture -------------------------
    def test_all_ground_truth_values_survive(self):
        for engine in self._engines():
            for fixture in _EXPECTED_VALUES:
                with self.subTest(engine=engine, fixture=fixture):
                    text, _rep = self._converted(engine, fixture)
                    self.assertTrue(text.strip(),
                                    f'{engine} produced no text for '
                                    f'{fixture}')
                    missing = [v for v in _EXPECTED_VALUES[fixture]
                               if v not in text]
                    self.assertEqual(
                        missing, [],
                        f'{engine} dropped cell value(s) {missing} from '
                        f'{fixture}')

    def test_stored_output_has_no_raw_newlines_in_html_cells(self):
        """The stored (post-processed) markdown must never contain a raw
        newline inside <td>/<th>: the signature of a cell that downstream
        text tools would read as a new row."""
        for engine in self._engines():
            for fixture in _EXPECTED_VALUES:
                with self.subTest(engine=engine, fixture=fixture):
                    _text, rep = self._converted(engine, fixture)
                    self.assertEqual(
                        rep['newlines_in_cells'], 0,
                        f'{engine}/{fixture}: {rep["newlines_in_cells"]} '
                        'newlines survived inside table cells')

    def test_structured_json_sidecar_presence(self):
        """Engines with a lossless structured form must expose it; the
        text-only engine must not. (This is what file_processor persists
        as the .json sidecar next to the markdown.)"""
        for engine in self._engines():
            # one fixture is enough: presence is an engine property
            _text, rep = self._converted(engine, 'two_level_header')
            structured = rep.get('structured_json')
            with self.subTest(engine=engine):
                if engine == 'markitdown':
                    self.assertIsNone(structured)
                else:
                    self.assertTrue(
                        structured and len(structured) > 50,
                        f'{engine} produced no structured JSON sidecar')
                    # and it must be valid JSON
                    import json as _json
                    _json.loads(structured)

    # -- calibrated structure expectations (measured behaviour) ----------
    def test_calibrated_structure_matrix(self):
        checks = []

        def check(engine, fixture, desc, pred):
            checks.append((engine, fixture, desc, pred))

        check('pymupdf', 'two_level_header',
              'merged top header degrades to empty cells (no colspan)',
              lambda t, r: (len(r['tables']) == 1
                            and r['tables'][0]['rows'] == 5
                            and r['tables'][0]['merged_cells'] == 0))
        check('pymupdf', 'multiline_cells',
              'multi-line cells stay inside one cell via <br>',
              lambda t, r: ('<br' in t and len(r['tables']) == 1
                            and r['tables'][0]['rows'] == 3))
        check('pymupdf', 'label_value',
              'no table detected; key/value rows merged into text lines',
              lambda t, r: (not r['tables'] and not r['pipe_tables']))
        check('mineru', 'two_level_header',
              'colspan preserved on the merged header',
              lambda t, r: ('colspan="4"' in t
                            and r['tables'] and r['tables'][0]['merged_cells'] >= 1))
        check('mineru', 'vertical_rowspans',
              'rowspan preserved on the panel column',
              lambda t, r: 'rowspan="2"' in t)
        check('mineru', 'cross_page',
              'table continues across the page break as one table '
              '(repeated header merged away)',
              lambda t, r: (len(r['pipe_tables']) == 1
                            and r['pipe_tables'][0]['rows'] == 6))
        check('docling', 'borderless',
              'borderless grid collapses to a single text line '
              '(structure lost)',
              lambda t, r: (not r['tables'] and not r['pipe_tables']
                            and 'Alpha' in t))
        check('markitdown', 'empty_irregular',
              'single-cell last row falls out of the table',
              lambda t, r: (len(r['pipe_tables']) == 1
                            and r['pipe_tables'][0]['rows'] == 4
                            and re.search(r'(?m)^\s*m\s*$', t)))
        check('markitdown', 'two_level_header',
              'merged header row separated above the table',
              lambda t, r: (len(r['pipe_tables']) == 1
                            and r['pipe_tables'][0]['rows'] == 5
                            and next((ln.strip() for ln in t.split('\n')
                                      if ln.strip()), '') == '2026 Results'))
        for engine, fixture, desc, pred in checks:
            if not _engine_available(engine):
                continue
            if _FAST_SKIP and engine in ('docling', 'mineru'):
                continue
            with self.subTest(engine=engine, fixture=fixture):
                text, rep = self._converted(engine, fixture)
                self.assertTrue(pred(text, rep),
                                f'calibration changed? {engine}/'
                                f'{fixture}: {desc}')

    # -- label-value pairing (Crystal-Reports 'Key : value' variants) ----
    # Calibrated pass/fail per variant (2026-12-17):
    #   markitdown: A ok, B ok, C CORRUPTED, D ok
    #   mineru:     A ok, B ok, C CORRUPTED, D ok
    #   docling:    A-D ok (lines merged, pairing stays adjacent)
    #   pymupdf:    A-D ok (lines merged, pairing stays adjacent)
    def test_label_value_pairing(self):
        expected = {
            'markitdown': {'Variant A': 0, 'Variant B': 0,
                           'Variant C': None, 'Variant D': 0},
            'mineru': {'Variant A': 0, 'Variant B': 0,
                       'Variant C': None, 'Variant D': 0},
            'docling': {'Variant A': 0, 'Variant B': 0,
                        'Variant C': 0, 'Variant D': 0},
            'pymupdf': {'Variant A': 0, 'Variant B': 0,
                        'Variant C': 0, 'Variant D': 0},
        }
        for engine, by_variant in expected.items():
            if not _engine_available(engine):
                continue
            if _FAST_SKIP and engine in ('docling', 'mineru'):
                continue
            with self.subTest(engine=engine):
                text, _rep = self._converted(engine, 'label_value')
                for marker, expectation in by_variant.items():
                    region = _variant_region(text, marker)
                    self.assertIsNotNone(
                        region, f'{engine}: {marker} region missing')
                    violations = _label_value_pairing_violations(
                        region, LABEL_VALUE_ENTRIES)
                    if expectation is None:
                        # Known-corrupted: the checker must catch it.
                        self.assertGreaterEqual(
                            len(violations), 1,
                            f'{engine}/{marker}: corruption no longer '
                            'detected — update the calibration')
                    else:
                        self.assertEqual(
                            violations, [],
                            f'{engine}/{marker}: pairing corrupted: '
                            f'{violations}')
