"""Seed the opt-in MinerU standard-tier row.

Mirrors 0042/0043/0045: only creates the row when absent, never
clobbers user-chosen fields, and is safe to run repeatedly.

The engine dispatch is unchanged: engine_code 'mineru' resolves to
convert_with_mineru, which reads tier from the row's config
({'tier': 'standard'}). 'standard' adds a VLM for tables/formulas/
complex regions — it runs on CPU (bundled llama.cpp) but is the slow
tier; use it per document class, not as the default.

Model bundle: the Docker image seeds only the 'basic' tier store
(small ONNX models) to keep the image slim; the standard bundle
(including the VLM, several GB) downloads on first use wherever
MINERU_HOME is writable. To pre-seed it in the image, add
`mineru-kit models download --tier standard` to the builder stage.
"""
from django.db import migrations


def seed_mineru_standard(apps, schema_editor):
    PdfConversionMethod = apps.get_model('extractor', 'PdfConversionMethod')
    method, created = PdfConversionMethod.objects.get_or_create(
        code='mineru_standard',
        defaults={
            'name': 'MinerU (Standard tier)',
            'is_enabled': True,
            'is_default': False,
            'config': {'tier': 'standard'},
        },
    )
    if not created:
        return
    # Never clobber user-chosen fields on a pre-existing row.
    # (engine_code is a derived property: 'mineru_standard' -> 'mineru'.)
    if 'tier' not in (method.config or {}):
        method.config = {'tier': 'standard'}
        method.save(update_fields=['config'])


def unseed_mineru_standard(apps, schema_editor):
    PdfConversionMethod = apps.get_model('extractor', 'PdfConversionMethod')
    PdfConversionMethod.objects.filter(code='mineru_standard').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('extractor', '0045_seed_docling_v2_conversion_method'),
    ]

    operations = [
        migrations.RunPython(
            seed_mineru_standard,
            reverse_code=unseed_mineru_standard,
        ),
    ]
