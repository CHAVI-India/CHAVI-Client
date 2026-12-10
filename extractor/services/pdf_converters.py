"""PDF -> Markdown converter registry.

A PdfConversionMethod row (DB) selects a converter implementation by its
`code` family: 'markitdown' -> markitdown, 'mineru_basic'/'mineru_standard'
-> MinerU (tier taken from the row's config, default 'basic'), 'docling' ->
Docling.

Adding a new engine = write a converter function here and register its code
family in _REGISTRY, then add a PdfConversionMethod row (a data migration
keeps new installs in step). Callers (file_processor) never import the
engine packages directly.

All engines are lazily imported: a missing package must not break the rest
of the app, and the user gets an actionable error (install instruction) in
the processing result instead of an import crash at app start.
"""

from logging import getLogger

log = getLogger(__name__)

#: Valid MinerU tiers (must stay in sync with mineru's Tier literal).
MINERU_TIERS = ('basic', 'standard', 'advanced', 'flash')


class PdfConversionError(Exception):
    """Raised when a converter cannot run or is not installed/configured.

    The message is surfaced verbatim in the upload's processing result, so
    it should tell the operator what to do.
    """


# ---------------------------------------------------------------------------
# Converter implementations
# ---------------------------------------------------------------------------

def convert_with_markitdown(pdf_path, method) -> str:
    """MarkItDown (pdfminer + pdfplumber). Fast, no model weights needed."""
    try:
        from markitdown import MarkItDown
    except ImportError as e:
        raise PdfConversionError(
            "MarkItDown is not installed in this environment "
            f"({e}). Install it with: pip install markitdown"
        ) from e

    result = MarkItDown().convert(str(pdf_path))
    return result.text_content or ''


_MINERU_PARSERS = {}


def _mineru_parser(tier: str):
    """One shared MinerUParser per tier (models load once per process)."""
    parser = _MINERU_PARSERS.get(tier)
    if parser is None:
        try:
            from mineru.parser import MinerUParser
        except ImportError as e:
            raise PdfConversionError(
                "MinerU is not installed in this environment "
                f"({e}). Install it with: pip install 'mineru>=4,<5' "
                "(Python 3.11-3.14). In Docker, rebuild the image so "
                "requirements.txt is reinstalled."
            ) from e
        parser = MinerUParser(tier=tier)
        _MINERU_PARSERS[tier] = parser
    return parser


def convert_with_mineru(pdf_path, method) -> str:
    """MinerU layout-model parsing (ONNX).

    tier comes from the method row's config ('mineru_basic' -> 'basic');
    unknown/missing tiers fall back to 'basic'. On CPU the 'basic' tier
    (ONNX) works; 'standard'/'advanced' want a GPU (see MinerU docs).
    Model weights live in MINERU_HOME (default ~/.mineru) and are seeded
    into the Docker image; on a bare install they download from
    HuggingFace on first use.
    """
    tier = (method.config or {}).get('tier', 'basic')
    if tier not in MINERU_TIERS:
        log.warning(f"Unknown MinerU tier {tier!r}; using 'basic'")
        tier = 'basic'

    parser = _mineru_parser(tier)
    try:
        result = parser.parse(str(pdf_path))
    except Exception as e:
        raise PdfConversionError(
            f"MinerU (tier={tier}) failed to parse the PDF: {e}. "
            "Check the server log for details; the model weights live in "
            "MINERU_HOME (seeded into the Docker image) — if they are "
            "missing, re-run the model download step (e.g. "
            f"`mineru-kit models download --tier {tier}`). Falling back to "
            "MarkItDown may work for text-layer PDFs."
        ) from e
    return result.markdown()


_DOCLING_CONVERTER = None


def _docling_converter():
    """One shared DocumentConverter per process (models load once)."""
    global _DOCLING_CONVERTER
    if _DOCLING_CONVERTER is None:
        try:
            from docling.document_converter import DocumentConverter
        except ImportError as e:
            raise PdfConversionError(
                "Docling is not installed in this environment "
                f"({e}). Install it with: pip install docling. In Docker, "
                "rebuild the image so requirements.txt is reinstalled."
            ) from e
        _DOCLING_CONVERTER = DocumentConverter()
    return _DOCLING_CONVERTER


def convert_with_docling(pdf_path, method) -> str:
    """Docling (IBM): layout model + TableFormer table structure + OCR.

    Output is Markdown; simple tables come out as pipe tables, tables with
    merged cells are flattened (Docling behaviour) — both render correctly
    in the review views. Layout/table/OCR models download to
    ~/.cache/docling on first use (prefetch: `docling-tools models
    download`; the cache dir is overridable via DOCLING_CACHE_DIR, which
    the Docker image sets to the pre-seeded store).
    """
    converter = _docling_converter()
    try:
        result = converter.convert(str(pdf_path))
    except Exception as e:
        raise PdfConversionError(
            f"Docling failed to parse the PDF: {e}. The models download to "
            "~/.cache/docling on first use (prefetch with `docling-tools "
            "models download`); in Docker they are pre-seeded and "
            "DOCLING_CACHE_DIR points at the store. Check the server log "
            "for details."
        ) from e
    return result.document.export_to_markdown()


_REGISTRY = {
    'markitdown': convert_with_markitdown,
    'mineru': convert_with_mineru,
    'docling': convert_with_docling,
}

#: Registry families that are known but need no per-method config checks.
_KNOWN_FAMILIES = frozenset(_REGISTRY)


def convert_pdf(pdf_path, method) -> str:
    """Convert `pdf_path` to markdown using `method` (PdfConversionMethod).

    Raises PdfConversionError (actionable) when the implementation is
    missing from this deployment or the engine fails.
    """
    if method is None:
        raise PdfConversionError("No conversion method selected.")
    converter = _REGISTRY.get(method.engine_code)
    if converter is None:
        raise PdfConversionError(
            f"Conversion method '{method.code}' has no implementation in "
            "this deployment (known: "
            f"{', '.join(sorted(_KNOWN_FAMILIES))}). Add a converter to "
            "extractor/services/pdf_converters.py."
        )
    return converter(pdf_path, method)


def default_method():
    """The site's default method, or None when the DB has no rows at all
    (fresh install before migration 0041 — caller should fall back to
    MarkItDown so uploads keep working)."""
    from extractor.models import PdfConversionMethod
    return (PdfConversionMethod.objects
            .filter(is_default=True, is_enabled=True)
            .order_by('-updated_at').first())


def resolve_method(explicit=None, file_upload=None):
    """Pick the method to use: explicit choice > upload's saved choice >
    DB default > first enabled > None (caller uses built-in MarkItDown)."""
    if explicit is not None:
        return explicit
    if file_upload is not None and file_upload.conversion_method_id:
        m = file_upload.conversion_method
        if m is not None and m.is_enabled:
            return m
    d = default_method()
    if d is not None:
        return d
    from extractor.models import PdfConversionMethod
    return PdfConversionMethod.objects.filter(is_enabled=True).order_by('code').first()
