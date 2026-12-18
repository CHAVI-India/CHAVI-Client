import logging
import os

from celery import Celery
from celery.signals import worker_ready

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "chavi_client.settings")

app = Celery("chavi_client")

app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks()

logger = logging.getLogger(__name__)


@worker_ready.connect
def _ensure_shared_model_store(sender=None, **kwargs):
    """On-demand model preparation, scoped to this worker's queues.

    CHAVI_MODEL_SCOPE (set per service in docker-compose):
      'conversion' — default queue: EasyOCR + enabled docling/mineru
      'deid'       — deid queue: EasyOCR + NER
      unset/other  — no download (beat, web tier, future workers)

    The download happens HERE, at worker start, before any task runs —
    so no patient's job ever waits on a model download, and a network
    failure is visible in the worker log. flock-serialised with the
    entrypoint pre-warm and sibling workers; a fast no-op when the
    store is already populated. Never crashes the worker: a store
    problem degrades the affected engine with an actionable error on
    first use instead.
    """
    scope = os.environ.get('CHAVI_MODEL_SCOPE', '').strip()
    if scope not in ('conversion', 'deid'):
        return
    try:
        from extractor.management.commands.prefetch_models import (
            ensure_models_ready)
        status = ensure_models_ready(scope=scope)
        failed = {k: v for k, v in status.items() if v.startswith('failed')}
        if failed:
            logger.warning(
                "Model store steps failed on worker start (scope=%s): %s "
                "— affected engines will report details on first use; "
                "re-run `python manage.py prefetch_models --scope %s` "
                "after fixing network/HF_TOKEN.", scope, failed, scope)
    except Exception as e:  # noqa: BLE001 — worker startup must survive
        logger.warning("Shared model store check failed: %s", e)
