from django.db import migrations


def seed_docling(apps, schema_editor):
    """Seed the Docling conversion method.

    Idempotent: keyed on the unique `code`, safe to re-run (e.g. on restored
    databases). Follows the same pattern as 0041 (built-in methods).
    """
    Method = apps.get_model('extractor', 'PdfConversionMethod')

    builtins = [
        {
            'code': 'docling',
            'name': 'Docling (IBM)',
            'description': (
                'Layout-model parsing with TableFormer table structure and '
                'OCR for scanned pages. Strong on complex tables and '
                'sectioned/multi-column layouts; heavier than MarkItDown. '
                'Models download on first use (or are pre-seeded in the '
                'Docker image via DOCLING_CACHE_DIR).'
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


def unseed_docling(apps, schema_editor):
    Method = apps.get_model('extractor', 'PdfConversionMethod')
    Method.objects.filter(code='docling').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('extractor', '0041_seed_builtin_conversion_methods'),
    ]

    operations = [
        migrations.RunPython(seed_docling, unseed_docling, elidable=True),
    ]
