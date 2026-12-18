from django.db import migrations


def seed_pymupdf(apps, schema_editor):
    """Seed the PyMuPDF conversion method.

    Idempotent: keyed on the unique `code`, safe to re-run (e.g. on restored
    databases). Follows the same pattern as 0041 (built-in methods) and
    0042 (Docling).
    """
    Method = apps.get_model('extractor', 'PdfConversionMethod')

    builtins = [
        {
            'code': 'pymupdf',
            'name': 'PyMuPDF (pymupdf4llm)',
            'description': (
                'Fast text-layer extraction via pymupdf4llm with built-in '
                'table detection; no model weights, no downloads — the '
                'cheapest engine to run and fully offline. Tables are '
                'rendered as HTML blocks to match Docling/MinerU. No OCR by '
                'default, so scanned PDFs need Docling or MinerU instead '
                '(or set this method\'s config to {"use_ocr": true}).'
            ),
            'is_default': False,
            'is_enabled': True,
            'config': {},
        },
    ]

    for data in builtins:
        code = data['code']
        obj, _created = Method.objects.get_or_create(
            code=code, defaults={k: v for k, v in data.items() if k != 'code'})
        if not _created:
            # Never clobber a user-chosen default, enabled flag, or config;
            # only fill a blank name/description (e.g. restored DBs).
            changed = False
            if not (obj.name or '').strip():
                obj.name = data['name']
                changed = True
            if not (obj.description or '').strip():
                obj.description = data['description']
                changed = True
            if changed:
                obj.save(update_fields=['name', 'description'])


def unseed_pymupdf(apps, schema_editor):
    Method = apps.get_model('extractor', 'PdfConversionMethod')
    Method.objects.filter(code='pymupdf').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('extractor', '0042_seed_docling_conversion_method'),
    ]

    operations = [
        migrations.RunPython(seed_pymupdf, unseed_pymupdf, elidable=True),
    ]
