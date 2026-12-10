"""
Tests for the PDF converter registry wiring and the Docling seed migration
(0042_seed_docling_conversion_method).

Covers:
  * registry: every engine family (markitdown, mineru, docling) is registered
  * registry: an unknown method code raises an actionable PdfConversionError
  * seed migration: creates the docling row, is idempotent, never clobbers
    user-chosen default/name/config, and unseed removes it
"""
import importlib

from django.apps import apps
from django.test import TestCase

from extractor.models import PdfConversionMethod
from extractor.services.pdf_converters import (
    PdfConversionError, _REGISTRY, convert_pdf,
)

# Migration module names start with a digit; importlib handles that.
_docling_migration = importlib.import_module(
    'extractor.migrations.0042_seed_docling_conversion_method')


class ConverterRegistryTests(TestCase):

    def test_all_engine_families_registered(self):
        for family in ('markitdown', 'mineru', 'docling'):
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
