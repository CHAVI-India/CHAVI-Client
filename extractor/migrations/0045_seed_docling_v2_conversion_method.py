from django.db import migrations


def seed_docling_v2(apps, schema_editor):
    """Seed a Docling method row that selects TableFormer V2.

    Kept separate from the default 'docling' row (TableFormer V1) because
    on the regression fixtures V2 currently drops the merged top-header
    band of a two-level table, while V1 preserves it. V2 is opt-in until
    the Docling merged-cell work matures; switching a document to it is a
    per-upload choice in the UI. Idempotent and no-clobber, like 0041/0042
    /0043.
    """
    Method = apps.get_model('extractor', 'PdfConversionMethod')

    builtins = [
        {
            'code': 'docling_v2',
            'name': 'Docling (TableFormer V2)',
            'description': (
                'Docling with the TableFormer V2 table-structure model. '
                'Newer model than the default Docling row; on the bundled '
                'regression fixtures it currently drops the merged '
                'top-header band of a two-level table, so it is opt-in. '
                'Also runs cell matching, table structure and heading-'
                'hierarchy inference, and stores a lossless JSON sidecar.'
            ),
            'is_default': False,
            'is_enabled': True,
            'config': {'tableformer': 'v2'},
        },
    ]

    for data in builtins:
        code = data['code']
        obj, _created = Method.objects.get_or_create(
            code=code, defaults={k: v for k, v in data.items() if k != 'code'})
        if not _created:
            changed = False
            if not (obj.name or '').strip():
                obj.name = data['name']
                changed = True
            if not (obj.description or '').strip():
                obj.description = data['description']
                changed = True
            if changed:
                obj.save(update_fields=['name', 'description'])


def unseed_docling_v2(apps, schema_editor):
    Method = apps.get_model('extractor', 'PdfConversionMethod')
    Method.objects.filter(code='docling_v2').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('extractor', '0044_structured_file_path'),
    ]

    operations = [
        migrations.RunPython(seed_docling_v2, unseed_docling_v2, elidable=True),
    ]
