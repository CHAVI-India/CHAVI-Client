"""PDF -> Markdown converter registry.

A PdfConversionMethod row (DB) selects a converter implementation by its
`code` family: 'markitdown' -> markitdown, 'mineru_basic'/'mineru_standard'
-> MinerU (tier taken from the row's config, default 'basic'), 'docling' ->
Docling, 'pymupdf' -> PyMuPDF (via pymupdf4llm).

Adding a new engine = write a converter function here and register its code
family in _REGISTRY, then add a PdfConversionMethod row (a data migration
keeps new installs in step). Callers (file_processor) never import the
engine packages directly.

All engines are lazily imported: a missing package must not break the rest
of the app, and the user gets an actionable error (install instruction) in
the processing result instead of an import crash at app start.

Uniform table representation: every engine emits tables as HTML <table>
blocks (Docling/MinerU already do; PyMuPDF is told to via table_output), so
the deid pipeline, the LLM extraction stage and the review renderer all see
the same table markup regardless of which engine produced the document.
"""

from logging import getLogger

import re
from html.parser import HTMLParser

log = getLogger(__name__)

#: Valid MinerU tiers (must stay in sync with mineru's Tier literal).
MINERU_TIERS = ('basic', 'standard', 'advanced', 'flash')


class ConversionOutput:
    """What a registry converter produces.

    markdown: the canonical text artifact (stored, deid'd, fed to the LLM).
    structured_json: the engine's lossless structured form, when it has
    one (DoclingDocument dict, MinerU middle JSON, PyMuPDF layout JSON).
    Persisted alongside the markdown so machines can consume the table/
    cell semantics a markdown serialization cannot fully carry. None when
    the engine has no structured output (MarkItDown).
    """

    __slots__ = ('markdown', 'structured_json')

    def __init__(self, markdown, structured_json=None):
        self.markdown = markdown
        self.structured_json = structured_json


class PdfConversionError(Exception):
    """Raised when a converter cannot run or is not installed/configured.

    The message is surfaced verbatim in the upload's processing result, so
    it should tell the operator what to do.
    """


# ---------------------------------------------------------------------------
# Converter implementations
# ---------------------------------------------------------------------------

def convert_with_markitdown(pdf_path, method) -> ConversionOutput:
    """MarkItDown (pdfminer + pdfplumber). Fast, no model weights needed.

    No structured output: MarkItDown is text-only (structured_json=None).
    """
    try:
        from markitdown import MarkItDown
    except ImportError as e:
        raise PdfConversionError(
            "MarkItDown is not installed in this environment "
            f"({e}). Install it with: pip install markitdown"
        ) from e

    result = MarkItDown().convert(str(pdf_path))
    return ConversionOutput(result.text_content or '')


_MINERU_PARSERS = {}


def _mineru_parser(tier: str, parse_mode: str = 'auto', image_analysis: bool = True):
    """One shared MinerUParser per (tier, parse_mode, image_analysis).
    Models load once per process."""
    key = (tier, parse_mode, image_analysis)
    parser = _MINERU_PARSERS.get(key)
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
        parser = MinerUParser(tier=tier, parse_mode=parse_mode,
                              image_analysis=image_analysis)
        _MINERU_PARSERS[key] = parser
    return parser


def convert_with_mineru(pdf_path, method) -> ConversionOutput:
    """MinerU layout-model parsing (ONNX).

    tier comes from the method row's config ('mineru_basic' -> 'basic');
    unknown/missing tiers fall back to 'basic'. 'basic' is the
    CPU-friendly tier (small ONNX models, no VLM); 'standard'/'advanced'
    add a VLM for tables/formulas/complex regions — they run on CPU too
    (bundled llama.cpp) but are the slow tiers, and want a GPU for
    practical use. parse_mode ('auto'|'txt'|'ocr') and image_analysis
    are configurable in the row's config. Model weights live in the
    shared model store (MINERU_HOME, default CHAVI_MODEL_STORE/mineru —
    see chavi_client/settings.py) and are prepared by
    `manage.py prefetch_models`; on a bare install they download from
    HuggingFace on first use.

    Returns the markdown plus the MinerU middle JSON (the lossless
    structured intermediate) as structured_json.
    """
    tier = (method.config or {}).get('tier', 'basic')
    if tier not in MINERU_TIERS:
        log.warning(f"Unknown MinerU tier {tier!r}; using 'basic'")
        tier = 'basic'
    cfg = method.config or {}
    parse_mode = cfg.get('parse_mode', 'auto')
    image_analysis = bool(cfg.get('image_analysis', True))

    parser = _mineru_parser(tier, parse_mode=parse_mode,
                            image_analysis=image_analysis)
    try:
        result = parser.parse(str(pdf_path))
    except Exception as e:
        raise PdfConversionError(
            f"MinerU (tier={tier}) failed to parse the PDF: {e}. "
            "Check the server log for details; the model weights live in "
            "the shared model store (MINERU_HOME) — if they are missing, "
            "run `python manage.py prefetch_models` (add 'standard' to "
            f"CHAVI_MINERU_TIERS for the standard tier). Falling back to "
            "MarkItDown may work for text-layer PDFs."
        ) from e
    return ConversionOutput(result.markdown(), result.to_json())


_DOCLING_CONVERTERS = {}


def _docling_pipeline_options(config):
    """PdfPipelineOptions from a method row's config.

    Keys (all optional):
      tableformer: 'v1' (default — proven data-preserving on the
                   regression fixtures) or 'v2' (TableFormer V2; newer
                   model — note: on the two_level_header fixture it drops
                   the merged top-header band, so it stays opt-in until
                   the Docling merged-cell work matures)
      do_cell_matching: bool (default True)
      do_table_structure: bool (default True)
      heading_hierarchy: bool (default True) — infer heading levels from
                   bookmarks/numbering/style so the markdown carries a
                   section hierarchy (helps human review and LLM
                   section awareness; rule-based, negligible cost)
    """
    from docling.datamodel.pipeline_options import (
        HeadingHierarchyOptions, PdfPipelineOptions,
        TableStructureOptions, TableStructureV2Options,
    )
    cfg = config or {}
    do_cell_matching = bool(cfg.get('do_cell_matching', True))
    do_table_structure = bool(cfg.get('do_table_structure', True))
    heading_hierarchy = bool(cfg.get('heading_hierarchy', True))
    if str(cfg.get('tableformer', 'v1')).lower() == 'v2':
        table_structure_options = TableStructureV2Options(
            do_cell_matching=do_cell_matching)
    else:
        table_structure_options = TableStructureOptions(
            do_cell_matching=do_cell_matching)
    return PdfPipelineOptions(
        do_table_structure=do_table_structure,
        table_structure_options=table_structure_options,
        heading_hierarchy_options=HeadingHierarchyOptions(
            enabled=heading_hierarchy),
    )


def _docling_converter(config=None):
    """One shared DocumentConverter per distinct config (models load once
    per process, per config)."""
    cfg = config or {}
    key = (str(cfg.get('tableformer', 'v1')).lower(),
           bool(cfg.get('do_cell_matching', True)),
           bool(cfg.get('do_table_structure', True)),
           bool(cfg.get('heading_hierarchy', True)))
    converter = _DOCLING_CONVERTERS.get(key)
    if converter is None:
        try:
            from docling.datamodel.base_models import InputFormat
            from docling.document_converter import (
                DocumentConverter, PdfFormatOption)
        except ImportError as e:
            raise PdfConversionError(
                "Docling is not installed in this environment "
                f"({e}). Install it with: pip install docling. In Docker, "
                "rebuild the image so requirements.txt is reinstalled."
            ) from e
        converter = DocumentConverter(format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=_docling_pipeline_options(cfg)),
        })
        _DOCLING_CONVERTERS[key] = converter
    return converter


def convert_with_docling(pdf_path, method) -> ConversionOutput:
    """Docling (IBM): layout model + TableFormer table structure + OCR.

    Output is Markdown with HTML <table> blocks; simple tables come out
    as pipe tables. Merged-cell handling depends on the table model
    (config {'tableformer': 'v1' | 'v2'}): V1 (default) preserves merged
    bands but duplicates spanned values; V2 is cleaner but currently drops
    merged top-header bands on the regression fixtures (see the seeded
    'docling_v2' method row). The DoclingDocument is also exported as
    lossless JSON (structured_json) for machine consumers. Layout/table/
    OCR models live in the shared model store (DOCLING_CACHE_DIR, default
    CHAVI_MODEL_STORE/docling — see chavi_client/settings.py) and are
    prepared by `manage.py prefetch_models`; on a bare install they
    download on first use. An optional HF_TOKEN in the environment is
    used for the download (blank = anonymous).
    """
    converter = _docling_converter(getattr(method, 'config', None))
    try:
        result = converter.convert(str(pdf_path))
    except Exception as e:
        raise PdfConversionError(
            f"Docling failed to parse the PDF: {e}. The models live in "
            "the shared model store (DOCLING_CACHE_DIR) — if they are "
            "missing, run `python manage.py prefetch_models` (an optional "
            "HF_TOKEN in the environment is used for the HuggingFace "
            "download). Check the server log for details."
        ) from e
    doc = result.document
    markdown = doc.export_to_markdown()
    try:
        # docling >= 2.1xx: export_to_dict (no export_to_json anymore)
        import json as _json
        structured = _json.dumps(doc.export_to_dict(), ensure_ascii=False)
    except (AttributeError, TypeError):
        structured = doc.export_to_json()
    return ConversionOutput(markdown, structured)


def convert_with_pymupdf(pdf_path, method) -> ConversionOutput:
    """PyMuPDF (via pymupdf4llm): fast text-layer extraction, no model
    weights to download, pure Python + MuPDF. Good for clean text-layer
    PDFs and the cheapest engine to run.

    Tables are rendered as HTML <table> blocks (table_output='html', the
    default) to match the Docling/MinerU representation, so downstream
    sees one table markup. The parsed layout document is also exported as
    structured JSON (structured_json) from the same single parse. OCR is
    off by default (text layer only) — enable it via config {'use_ocr':
    True} for scanned pages (uses RapidOCR/Tesseract).

    Note: with pymupdf_layout installed (the default here) PyMuPDF's
    layout model drives table detection; the table_strategy/wrap knobs
    only apply to the legacy RAG path, so they are not honoured on the
    layout path.
    """
    try:
        from pymupdf4llm.helpers.document_layout import parse_document
    except ImportError as e:
        raise PdfConversionError(
            "PyMuPDF is not installed in this environment "
            f"({e}). Install it with: pip install 'pymupdf4llm' "
            "(pulls in pymupdf + pymupdf_layout). In Docker, rebuild the "
            "image so requirements.txt is reinstalled."
        ) from e

    cfg = (method.config or {}) if method is not None else {}
    table_output = cfg.get('table_output', 'html')   # 'html' | 'markdown'
    use_ocr = bool(cfg.get('use_ocr', False))
    ocr_language = cfg.get('ocr_language', 'eng')

    # Parse once; derive both the markdown and the structured layout JSON
    # from the same ParsedDocument so the two artifacts agree and the
    # layout model runs a single time. render_html_tables mirrors
    # table_output='html'.
    try:
        parsed = parse_document(
            str(pdf_path),
            use_ocr=use_ocr,
            ocr_language=ocr_language,
            render_html_tables=(table_output == 'html'),
            show_progress=False,
        )
        markdown = parsed.to_markdown() or ''
        structured = parsed.to_json()
    except Exception as e:
        raise PdfConversionError(
            f"PyMuPDF failed to parse the PDF: {e}. Check the server log "
            "for details. PyMuPDF reads the text layer by default; "
            "scanned/image-only PDFs need Docling or MinerU (OCR), or set "
            "this method's config to {\"use_ocr\": true}."
        ) from e
    return ConversionOutput(markdown, structured)


_REGISTRY = {
    'markitdown': convert_with_markitdown,
    'mineru': convert_with_mineru,
    'docling': convert_with_docling,
    'pymupdf': convert_with_pymupdf,
}


# ---------------------------------------------------------------------------
# Uniform table representation: normalization + fidelity gate
# ---------------------------------------------------------------------------
#
# Engines disagree on how badly they break tables (wrapped cells, uneven
# pipe rows, stray tags). This layer applies one representation rule to
# every engine's output and produces a per-document table report so
# degraded structure is flagged instead of silently flowing into deid and
# LLM extraction:
#
#   1. HTML <table> blocks (the standard carrier for complex tables):
#      newlines inside <td>/<th> content become <br>, so a multi-line cell
#      stays inside its cell instead of being re-read as a new row. All
#      other content is emitted byte-for-byte (markdown, deid tags).
#   2. Pipe tables: a row whose pipe count differs from its neighbours is
#      the signature of a wrapped cell; such tables are flagged degraded.

class _TableNormalizer(HTMLParser):
    """Single-pass, stdlib-only rewriter for HTML table blocks embedded in
    markdown.

    - Newlines inside <td>/<th> content become <br> (one row stays on one
      line; multi-line cells keep their line breaks as <br>).
    - Everything outside cell content is emitted unchanged.
    - Records each table's structure (rows, cells, merged cells) and flags
      structural problems (stray/mismatched tags).
    """

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out = []
        self._table_depth = 0
        self._cell_stack = []  # open <td>/<th> tags (nested tables keep
        # both levels, so a stack, not a single flag)
        self._table_stack = []  # one counter dict per open <table>
        self.tables = []        # finished table reports (outermost last)
        self.issues = []
        self.newlines_in_cells = 0

    @property
    def _in_cell(self):
        return bool(self._cell_stack)

    # -- structure -------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self._table_depth += 1
            self._table_stack.append(
                {'rows': 0, 'cells': 0, 'merged_cells': 0})
        elif self._table_depth:
            if tag == 'tr':
                self._table_stack[-1]['rows'] += 1
            elif tag in ('td', 'th'):
                self._cell_stack.append(tag)
                self._table_stack[-1]['cells'] += 1
                for name, value in attrs:
                    if name in ('colspan', 'rowspan') and (value or '1') != '1':
                        self._table_stack[-1]['merged_cells'] += 1
        self.out.append(self.get_starttag_text() or f'<{tag}>')

    def handle_endtag(self, tag):
        if tag == 'table':
            if self._table_depth:
                self._table_depth -= 1
                self.tables.append(self._table_stack.pop())
            else:
                self.issues.append('stray </table> with no open <table>')
        elif tag in ('td', 'th'):
            if self._cell_stack and self._cell_stack[-1] == tag:
                self._cell_stack.pop()
            elif self._table_depth:
                self.issues.append(f'stray </{tag}> with no open <{tag}>')
        self.out.append(f'</{tag}>')

    # -- content -----------------------------------------------------------
    def handle_data(self, data):
        if self._in_cell and '\n' in data:
            self.newlines_in_cells += data.count('\n')
            data = data.replace('\n', '<br>')
        self.out.append(data)

    def handle_entityref(self, name):
        self.out.append(f'&{name};')

    def handle_charref(self, name):
        self.out.append(f'&#{name};')

    def handle_startendtag(self, tag, attrs):
        self.out.append(self.get_starttag_text() or f'<{tag}/>')

    def handle_comment(self, data):
        self.out.append(f'<!--{data}-->')

    def handle_decl(self, decl):
        self.out.append(f'<!{decl}>')

    def handle_pi(self, data):
        self.out.append(f'<?{data}>')

    def unknown_decl(self, data):
        self.out.append(f'<!{data}>')

    def get_text(self):
        return ''.join(self.out)


#: A pipe-table row: leading pipe, at least one more pipe, no leading tag.
_PIPE_ROW_RE = re.compile(r'^\s*\|.*\|\s*$')
#: A pipe-table separator row: |---|:---:|...
_PIPE_SEP_RE = re.compile(r'^\s*\|?[\s:|-]*-[\s:|-]*$')


def _pipe_table_report(lines):
    """Find pipe-table blocks and flag rows with inconsistent column counts.

    A row whose pipe count differs from its neighbours is the signature of
    a cell that wrapped onto extra lines. Returns a list of per-block
    reports: {'rows', 'columns', 'column_counts', 'uneven'}.
    """
    reports = []
    run = []

    def flush():
        if len(run) >= 2:
            counts = [len(re.findall(r'(?<!\\)\|', line)) for line in run]
            reports.append({
                'rows': len(run),
                'columns': max(counts) - 1,
                'column_counts': counts,
                'uneven': len(set(counts)) > 1,
            })

    for line in lines:
        if _PIPE_ROW_RE.match(line):
            run.append(line)
        else:
            flush()
            run = []
    flush()
    return reports


def postprocess_markdown(text: str):
    """Apply the uniform table representation to an engine's markdown.

    Returns (normalized_text, report). Report keys:
      'tables': [{'rows', 'cells', 'merged_cells'}, ...]  (HTML tables)
      'pipe_tables': [{'rows', 'columns', 'column_counts', 'uneven'}, ...]
      'newlines_in_cells': int   # newlines rewritten as <br>
      'issues': [str, ...]
      'degraded': bool           # True when structure cannot be trusted
    Never raises: a malformed table degrades the report, not the pipeline.
    """
    if not text:
        return '', {'tables': [], 'pipe_tables': [], 'newlines_in_cells': 0,
                    'issues': [], 'degraded': False}
    normalizer = _TableNormalizer()
    normalizer.feed(text)
    normalizer.close()
    normalized = normalizer.get_text()

    pipe_tables = _pipe_table_report(normalized.splitlines())
    issues = list(normalizer.issues)
    for t in pipe_tables:
        if t['uneven']:
            counts = sorted(set(t['column_counts']))
            issues.append(
                f'pipe table with uneven rows '
                f"({t['rows']} rows, pipe counts {counts}) — likely a "
                'wrapped or mis-parsed cell')

    return normalized, {
        'tables': normalizer.tables,
        'pipe_tables': pipe_tables,
        'newlines_in_cells': normalizer.newlines_in_cells,
        'issues': issues,
        'degraded': bool(issues),
    }


#: Registry families that are known but need no per-method config checks.
_KNOWN_FAMILIES = frozenset(_REGISTRY)


def convert_pdf_with_report(pdf_path, method):
    """Convert `pdf_path` to markdown using `method`, then apply the uniform
    table representation. Returns (markdown, report) where report is the
    postprocess_markdown() table-fidelity report. Raises PdfConversionError
    (actionable) when the implementation is missing or the engine fails.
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
    raw = converter(pdf_path, method)
    if isinstance(raw, str):  # defensive: registry returns ConversionOutput
        raw = ConversionOutput(raw)
    normalized, report = postprocess_markdown(raw.markdown)
    report['structured_json'] = raw.structured_json
    return normalized, report


def convert_pdf(pdf_path, method) -> str:
    """Convert `pdf_path` to markdown using `method` (PdfConversionMethod).

    Raises PdfConversionError (actionable) when the implementation is
    missing from this deployment or the engine fails.
    """
    return convert_pdf_with_report(pdf_path, method)[0]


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
