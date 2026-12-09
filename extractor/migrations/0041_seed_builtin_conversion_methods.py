from django.db import migrations


def seed_methods(apps, schema_editor):
    """Seed the built-in conversion methods.

    Idempotent: keyed on the unique `code`, safe to re-run (e.g. on
    restored databases). New engines seed the same way from a later
    data migration.
    """
    Method = apps.get_model('extractor', 'PdfConversionMethod')

    builtins = [
        {
            'code': 'markitdown',
            'name': 'MarkItDown (built-in)',
            'description': (
                'Fast text-layer extraction (pdfminer + pdfplumber). Good '
                'for clean single-column documents; weaker on pages that '
                'mix tables and text or use sectioned/multi-column layouts.'
            ),
            'is_default': True,
            'is_enabled': True,
            'config': {},
        },
        {
            'code': 'mineru_basic',
            'name': 'MinerU (Basic)',
            'description': (
                'Layout-model parsing (ONNX): page layout, reading order and '
                'table structure detection, with OCR fallback for scanned '
                'pages. Better than MarkItDown on mixed table/text and '
                'sectioned documents; slower (CPU) and needs the MinerU '
                'basic-tier models (seeded into the Docker image, or '
                'downloaded on first use).'
            ),
            'is_default': False,
            'is_enabled': True,
            'config': {'tier': 'basic'},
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


def unseed_methods(apps, schema_editor):
    Method = apps.get_model('extractor', 'PdfConversionMethod')
    Method.objects.filter(code__in=['markitdown', 'mineru_basic']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('extractor', '0040_pdfconversionmethod_fileupload_conversion_method_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_methods, unseed_methods,
                             elidable=True),
    ]
