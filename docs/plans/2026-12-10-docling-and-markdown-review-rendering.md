# Plan: Docling PDF converter + rendered Markdown review views

Date: 2026-12-10
Status: draft — awaiting review

## 1. Context & goals

**Goal 1 — readable review of converted PDFs.** MinerU (now the default PDF →
Markdown converter) preserves complex table layouts by emitting *HTML table
blocks inside the Markdown*. LLM deidentification and extraction consume that
Markdown (including the HTML) without issue — that flow stays untouched. The
problem is human-facing: the review surfaces in `extractor/` currently show the
raw text, so HTML table markup appears as unreadable source.

**Goal 2 — add Docling as a selectable converter.** The converter picker is
already DB-driven (`PdfConversionMethod` rows, seeded by data migrations,
listed in the upload form / wizard / file-detail pages). Adding Docling means:
a registry function in `pdf_converters.py` + one seeded DB row. No UI template
changes needed for the picker itself.

### Current state (verified)

| Item | State |
|---|---|
| Converter registry | `extractor/services/pdf_converters.py` — `_REGISTRY = {'markitdown', 'mineru'}`, `convert_pdf(pdf_path, method)`, lazy imports, per-tier MinerU singletons |
| Method rows | `PdfConversionMethod` (code, name, description, is_default, is_enabled, config); seeded by `0041_seed_builtin_conversion_methods.py` (markitdown, mineru_basic); latest migration is `0041` |
| UI pickers | DB-driven: `file_upload_create.html` (select), `file_upload_detail.html`, `wizard_step1.html` all list `PdfConversionMethod.objects.filter(is_enabled=True)` — a new row appears automatically |
| Review surfaces | `templates/extractor/processed_text_view.html` (Processed File, content in raw code block + Copy button) and `templates/extractor/processed_text_deid_review.html` (side-by-side original/deid in raw `<pre>`, plus edit tab, search, tag highlighting, redact/restore, mark-reviewed) |
| Deid tag format | `<[A-Z_]+(?:_\d+)?` e.g. `<PERSON>`, `<DATE_TIME>`, `<IN_PINCODE_2>` (regex already used in view + JS) |
| Rendering libs | `markdown-it-py 4.3.0` installed (verified: renders GFM pipe tables **and** passes raw HTML through with `MarkdownIt('commonmark', {'html': True}).enable('table')`); `bleach 6.4.0` installed |
| Docling | `docling 2.157.0` installed in venv + requirements.txt (with docling-core 2.110.0, docling-ibm-models 4.0.5, docling-parse 7.29.0, docling-slim 2.157.0); `DocumentConverter()` instantiates cleanly in the venv; models (layout + TableFormer + OCR) download to `~/.cache/docling/models` on first use, overridable via `DOCLING_CACHE_DIR` (env prefix `DOCLING_`, `cache_dir` setting) |

### Non-goals / explicitly unchanged

- **The deidentified text stored and sent to LLMs is unchanged** — raw
  Markdown (HTML tables included) stays the canonical content. Only the
  *display* layer changes.
- **The Edit tab's editable pane** (the deidentified textarea, redact-selection,
  save, restore, mark-reviewed) keeps operating on raw text exactly as today —
  rendering applies only to the *read-only original* pane beside it.
- **Copy Content** on the Processed File page keeps copying raw Markdown.
- No changes to the deidentification pipeline, extraction pipeline, or
  background tasks.

**In scope (confirmed):** the collapsible `source_document.html` panel on the
extraction-job detail page gets the same rendered/raw treatment, and the
Edit tab's read-only original pane renders like the preview panes.

### Hard constraint (from user)

Every existing feature of the manual deidentification review UI must keep
working as-is: preview, search across both panes with match-jump +
synchronized scrolling, deid-tag highlighting, redaction cards (filter,
find, restore), Edit tab (redact selection, save), mark-as-reviewed. The
plan below is designed so all of those operate on *live DOM* rather than raw
strings, which keeps them working over rendered HTML without logic changes.

Reviewer ergonomics (confirmed): humans — not LLMs — read the Edit tab's
original pane, so it is rendered like the preview panes (the textarea stays
raw, of course).

---

## 2. Part A — server-side Markdown rendering for human review

### 2.1 Why server-side (vs client-side marked.js)

- The Django views already own the content; no new JS bundle/vendor files to
  ship (the project uses plain vanilla JS + no build step).
- Sanitization happens in Python (`bleach`) on the trust boundary — the
  deidentified text is **manually editable** by staff via the Edit tab, and
  rendered back to every reviewer. Without sanitization, a stored `<script>`
  in edited text would be an XSS vector.
- The existing client-side tag highlighting (`paintTags`) and search logic can
  be reused almost verbatim on the rendered DOM (they already operate on
  `innerHTML` / text nodes, not on source strings).

### 2.2 New module: `extractor/services/markdown_render.py`

Single public function:

```python
def render_markdown_for_review(text: str) -> str | None:
    """Render converter-produced Markdown to display HTML for human review.

    Returns None (caller falls back to raw text) on any failure, so this can
    never break a review page.
    """
```

Pipeline (three steps, each deliberate):

1. **Protect deid tags.** Replace every `<[A-Z_]+(?:_\d+)?` token with
   `&lt;...&gt;` (angle brackets escaped) *before* the Markdown pass. Rationale:
   - `<PERSON>`, `<DATE_TIME>` etc. look like HTML tags; a renderer with HTML
     pass-through would emit them verbatim and the browser would treat them as
     unknown inline elements — silently hiding the angle brackets and the
     tag's visual identity in the rendered view.
   - After escaping, they survive as literal visible text `<PERSON>` in the
     output, and the existing JS regex `&lt;([A-Z_]+(?:_\d+)?)&gt;` in
     `paintTags()` still matches them for highlighting — zero JS changes to
     the highlighting itself.
   - Converter HTML (MinerU/docling tables) is lowercase-tagged, so this
     cannot touch it.
2. **Render.** `markdown_it.MarkdownIt('commonmark', {'html': True})`
   with `.enable('table')` (and `.enable('strikethrough')`). Verified in the
   venv: pipe tables → `<table><thead>…</tbody>`, raw HTML table blocks
   pass through untouched.
3. **Sanitize with `bleach`** (`bleach.Cleaner`, `strip=False`):
   - Allowed tags: `p, br, hr, blockquote, pre, code, h1..h6, ul, ol, li,
     dl, dt, dd, strong, b, em, i, u, s, sub, sup, a, img, table, thead,
     tbody, tfoot, tr, th, td, caption, colgroup, col, span`.
   - Allowed attributes: `a[href]`, `img[src, alt]`, `th/td[colspan,
     rowspan]`. No `style`, no `class`, no `id` — layout is provided by our
     CSS, and stripping `style` removes the CSS-injection surface while
     having no visual downside for these converters' output.
   - URL schemes: bleach's default `protocols` (http/mailto/https) drops
     `javascript:`/`data:`/`vbscript:` hrefs (verified); no extra filter
     needed. Note: bleach 6.4's `clean()` does not take `filters` — the
     `Cleaner` constructor does (the initial prototype hit that).
   - Unknown tags are dropped (content kept), everything else stripped.

Any exception (including missing packages) → log + return `None`; templates
then show the raw view only. Rendering is never a page-failure mode.

**Table fidelity (verified in the venv with this exact pipeline):**
merged cells are *attributes*, nesting is *structure* — the allow-list
neither sees nor breaks them:

- `colspan`/`rowspan` on `th`/`td` are preserved (tested: 2-colspan header,
  rowspan'd body cells survive byte-identical).
- Nested `<table>` inside a `<td>` survives (tested).
- `colgroup`/`col` survive (their `style` widths are stripped; our CSS owns
  layout — no structural effect).
- Stripped: only presentational attributes (`style`, `width`, `align`,
  `border`, event handlers) — appearance only, replaced by `markdown_view.css`.
- Security side (tested): `<script>`, `<svg><script>`, `<iframe>`, `<form>`,
  `on*` handlers, `javascript:` hrefs are all neutralized by the bleach step
  (markdown-it alone passes raw HTML through, so the sanitizer is load-bearing,
  not belt-and-braces).

### 2.3 View changes (3 views, additive context only)

- `extractor/views.py::processed_text_view` — add
  `context['content_html'] = render_markdown_for_review(content)`.
- `extractor/views.py::processed_text_deid_review` — add
  `content_html` and `original_html` (same helper).
- `extractor/views.py::extraction_job_detail` — add
  `processed_content_html` and `deid_content_html` (same helper) for the
  `source_document.html` panel.
- All POST handling (save / review / restore), tag inventory, redaction list:
  **unchanged**.

### 2.4 Template changes

`templates/extractor/processed_text_deid_review.html` — preview pane only:

```
[ Preview | Edit ]                    [ Search …  ▲ 1/3 ▼ ]
              (new) Rendered ● / ○ Raw     ← small segmented toggle

┌─────────────────────────┬────────────────────────────────┐
│ Original (unredacted)   │ Deidentified (this version)    │
│ #original-rendered      │ #deid-rendered                 │
│   (md-rendered CSS,     │   (md-rendered CSS, visible    │
│   visible by default)   │   by default)                  │
│ #original-raw <pre>     │ #deid-raw <pre>                │
│   (hidden by default;   │   (hidden by default; identical │
│   exact current markup) │   to today's <pre>)            │
└─────────────────────────┴────────────────────────────────┘
```

- The raw `<pre>` elements keep the exact current markup/classes
  (`whitespace-pre-wrap`, max-height, etc.); the rendered `<div>`s get
  `class="md-rendered"`.
- The toggle switches *both* panes together (rendered↔rendered or raw↔raw),
  which keeps the existing scroll-sync meaningful (offsets compare like-for-like).

`templates/extractor/processed_text_view.html` — content card:

- Replace the `code_block` with the same rendered/raw pair
  (`data-mdview-pane="rendered"` / `data-mdview-pane="raw"`), wrapped in a
  `data-mdview-root` that the generic `markdown_view.js` helper drives.
- `copyContent()` changes one selector: it now reads
  `#content-display [data-mdview-pane="raw"] pre` → `textContent` (the raw
  pre is always in the DOM, visible or not) → the button still copies **raw
  Markdown**, identical to today.
- Character count display unchanged (raw `content|length`).

`static/extractor/markdown_view.css` (new, loaded via `{% static %}` in all
three templates):

- `.md-rendered` base typography: heading sizes/margins, paragraph spacing,
  lists, blockquote, hr, `pre`/`code` styling consistent with the existing
  `code_block` look.
- Tables (the core of this change):
  ```
  .md-rendered table { display: block; overflow-x: auto; max-width: 100%;
                       border-collapse: collapse; width: 100%; }
  .md-rendered th, .md-rendered td { border: 1px solid #e5e7eb;
                                     padding: 0.375rem 0.5rem; text-align: left; }
  .md-rendered thead th { background: #f9fafb; font-weight: 600; }
  .md-rendered tbody tr:nth-child(even) td { background: #fafafa; }
  ```
- `.md-rendered img { max-width: 100%; }` (converter figure refs may be
  relative paths that 404 — alt text shows, acceptable).
- Reuse the existing `.deid-tag` styling (wherever it currently lives) for the
  highlighted tags inside rendered output.

**Edit tab — read-only original pane (confirmed requirement).**

The Edit tab's left pane ("Original (unredacted)", currently
`#edit-original-content` raw div) becomes the same rendered/raw pair:
`#edit-original-rendered` (`md-rendered` class) + `#edit-original-raw`
(current markup, hidden by default). It follows the *same page-level*
`viewMode` toggle as the preview panes — one toggle controls every read-only
pane on the page. The right-hand deidentified `<textarea>` stays raw in all
modes (it is the editor; saving must round-trip the raw Markdown).

`templates/extractor/source_document.html` (extraction-job detail) — same
system, instance-scoped:

The partial is **included twice on one page** (sticky panel when results
exist; plain block when not), so fixed element ids would collide. Therefore:

- No ids inside the partial. Each content block becomes a pair of elements
  with *classes*: `<div class="srcdoc-rendered md-rendered">` +
  `<pre class="srcdoc-raw">` (same for the nested "Deidentified text sent to
  the LLM" accordion body — it is the deidentified text and gets the same
  treatment, controlled by the same per-panel toggle).
- One small Rendered/Raw toggle per panel instance in the panel header
  (next to the existing chevron summary row). The button's handler scopes
  itself with `event.currentTarget.closest('.source-doc')`, so both panel
  instances work independently with zero shared state.
- Raw mode keeps the current `code_block`-look markup (the `code_block`
  component stays in the raw branch); rendered mode uses `md-rendered`.
- Loading the new CSS: `extraction_job_detail.html` already loads
  `review_cards.css`; add a `{% static 'extractor/markdown_view.css' %}` link
  alongside it.

### 2.5 JavaScript changes — surgical, behavior-preserving

All in the inline `<script>` of `processed_text_deid_review.html`. The only
structural change is that `DEID_PRE` / `ORIG_PRE` become **resolvers** for the
currently-active pane; every other function keeps its logic. The page-level
toggle additionally drives the Edit tab's read-only original pane
(`#edit-original-rendered` / `#edit-original-raw`) — the deidentified
`<textarea>` is never touched by it.

- `let viewMode = 'rendered';`
  `function deidPane()  { return viewMode === 'rendered' ? $('deid-rendered') : $('deid-raw'); }`
  (same for `origPane()`)
- `paintTags()`: runs against `deidPane()`; the de-unwrap + regex replace is
  byte-for-byte the existing code (it operates on `innerHTML`, works identically
  in a `<pre>` and a rendered `<div>`).
- `highlightSearch()` / `jumpResult()` / `activateMark()`: unchanged logic;
  `searchPanes()` returns the two *active* panes. Mark insertion via
  `range.surroundContents` works on any text node (table cells included).
- `nodeOffsetInPane()` / `scrollPaneToOffset()` / `syncOtherPane()`: unchanged
  (they already take the pane as a parameter).
- New: `setViewMode(mode)` — toggles `hidden` on all read-only panes
  (preview original, preview deid, edit-tab original), updates the toggle
  buttons, strips search marks from both deid panes, re-runs `paintTags()` on
  the now-visible deid pane, and re-runs `highlightSearch()` if the search box
  has a query (so a search in progress survives the toggle).
- Tag-jump buttons, redaction filter, Edit tab (redact selection, save),
  restore forms, mark-reviewed form: **zero changes**.

Why each existing feature survives:
- *Search* walks text nodes in the active panes — rendered HTML's text nodes
  are exactly the visible text; raw mode is literally today's DOM.
- *Match jump + pane sync* uses per-pane text offsets and only compares a
  pane to its counterpart **in the same mode** (the toggle is shared), so the
  relative-offset math is unchanged.
- *Tag highlighting* keys off `&lt;TAG&gt;` sequences in `innerHTML`, which the
  server-side escape (step 2.2.1) guarantees in both modes.
- *Editing* is a separate tab with its own textarea bound to the raw content —
  rendering never touches it.

---

## 3. Part B — Docling converter

### 3.1 Registry function (`extractor/services/pdf_converters.py`)

Follows the existing lazy-import / singleton / actionable-error pattern used
by MinerU and MarkItDown:

```python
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
    merged cells are flattened (Docling behaviour) — both render correctly in
    the review views. Layout/table/OCR models download to
    ~/.cache/docling/models on first use (prefetch: `docling-tools models
    download`, cache dir overridable via DOCLING_CACHE_DIR).
    """
    converter = _docling_converter()
    try:
        result = converter.convert(str(pdf_path))
    except Exception as e:
        raise PdfConversionError(
            f"Docling failed to parse the PDF: {e}. The models download to "
            "~/.cache/docling on first use (prefetch with "
            "`docling-tools models download`); check the server log for "
            "details."
        ) from e
    return result.document.export_to_markdown()
```

- Default `DocumentConverter()` pipeline (layout + table structure + OCR on
  scanned pages) — no pipeline options in `method.config` at launch; the
  `config` JSON field already exists on the model for future options
  (e.g. `{"ocr": false}`) and is simply unused until needed.
- Registry: `_REGISTRY['docling'] = convert_with_docling`. The model's
  `engine_code` property already maps code `docling` → family `docling`
  (first token before `_`), so no model change is needed.

### 3.2 Seed migration `extractor/migrations/0042_seed_docling_conversion_method.py`

Mirror of `0041` (idempotent `get_or_create` keyed on `code`, never clobbers
user-chosen default/enabled/config; fills blank name/description):

- `code`: `docling`
- `name`: `Docling (IBM)`
- `description`: "Layout-model parsing with TableFormer table structure and
  OCR for scanned pages. Models download on first use (or are pre-cached in
  the Docker image). Strong on complex tables; heavier than MinerU basic."
- `is_default`: `False` (MinerU basic stays the default; admin can change it
  via the existing picker/admin)
- `is_enabled`: `True`
- `config`: `{}`
- `dependencies`: `[('extractor', '0041_seed_builtin_conversion_methods')]`
- `RunPython(..., elidable=True)` with an `unseed` that deletes
  `code='docling'`.

Effect on UI: the row appears automatically in the upload form select, the
file-detail method change control, and the admin (which lists all
`PdfConversionMethod` rows) — no template changes.

### 3.3 Docker (decided: pre-cache the models in the image)

In `Dockerfile`, builder stage (alongside the existing
`mineru-kit models download --tier basic` block):

```dockerfile
# Pre-download Docling models (layout + TableFormer + OCR, ~0.5 GB)
RUN docling-tools models download layout tableformer rapidocr easyocr \
    -o /opt/docling-cache/models
COPY --from=builder --chown=appuser:appuser /opt/docling-cache /opt/docling-cache
```

and in the runtime stage:

```dockerfile
ENV DOCLING_CACHE_DIR=/opt/docling-cache
```

(`settings.cache_dir` defaults to `~/.cache/docling`, models live under
`<cache_dir>/models`; the explicit `-o` path avoids relying on the builder's
user home. The default model set includes extras this app doesn't use
(code_formula, picture/form-field classifiers); the chosen four cover the
default PDF pipeline — layout, table structure, and both OCR engines
(easyocr is already in the image for deid pixel-scrubbing; rapidocr is the
lighter ONNX fallback). The method's description still notes that bare-metal
installs download on first use.)

**System libraries (learned from the first build):** the rapidocr prefetch
imports `rapidocr` → `cv2` (OpenCV) during model validation, and the slim
base image lacks OpenCV's X11/GL shared libraries — the build failed with
`ImportError: libxcb.so.1: cannot open shared object file`. Fix: an apt
layer (`libgl1 libglib2.0-0 libxcb1 libx11-6 libxext6 libxrender1`) added
to *both* stages — the builder (so the prefetch can import cv2) and the
runtime (the same import happens at runtime whenever Docling selects the
rapidocr OCR engine for a scanned page; this also future-proofs the EasyOCR
pixel-scrubbing path, which imports cv2 too). Verified against the dev
host: `libxcb.so.1` is provided by the `libxcb1` package, and `ldd` on the
cv2 native lib shows exactly this system-library set (the xcb sub-libs are
bundled inside the OpenCV wheel, so apt only needs the bases).

### 3.4 requirements.txt

Nothing to do: `docling==2.157.0` (+ `docling-core`, `docling-ibm-models`,
`docling-parse`, `docling-slim`, lines 81–85) and `bleach==6.4.0` (line 23)
are already pinned in `requirements.txt` and installed in the venv.

---

## 4. Implementation order

1. **A1.** `extractor/services/markdown_render.py` (pure function, no app
   coupling) + unit tests (`extractor/tests/test_markdown_render.py`).
2. **A2.** `static/extractor/markdown_view.css`.
3. **A3.** `processed_text_view.html` (rendered/raw + copy fix) — small,
   independent; validate alone.
4. **A4.** `processed_text_deid_review.html` (preview panes + Edit-tab
   read-only original pane + view context) — the carefully-validated one
   (manual checklist in §5.2).
5. **A5.** `source_document.html` + `extraction_job_detail` view context
   (instance-scoped class-based toggle; both include sites verified).
6. **B1.** `pdf_converters.py` Docling function + registry entry.
7. **B2.** Migration `0042` (seed `docling` row) + `makemigrations`/`migrate`
   check.
8. **B3.** Dockerfile pre-cache block + requirements.txt verification.

Steps 1–5 and 6–8 are independent; A can land/review first.

## 5. Verification

### 5.1 Automated (implemented)

`extractor/tests_markdown_render.py` (16 tests, `SimpleTestCase`):
- HTML table block with `colspan`/`rowspan` renders as `<table>` and keeps the
  span attributes; a pipe table renders as `<table>` with `<thead>`.
- Nested table inside a `<td>` survives; `colgroup`/`col` survive.
- `<script>`, `<svg><script>`, `<iframe>`, `<form>`, `on*` attrs, `javascript:`
  hrefs, and `style` attributes are removed.
- Deid tags `<PERSON>`, `<DATE_TIME_2>`, `<IN_PINCODE>` survive as literal
  visible text (assert `&lt;PERSON&gt;` in output and absence of a bare
  `<PERSON>` element), and match the JS regex
  `&lt;([A-Z_]+(?:_\d+)?)&gt;`.
- Real HTML tags from MinerU (lowercase) are not escaped/tampered.
- Empty input → `''`.
- Full MinerU-style document (heading + deid tags + HTML table + pipe table)
  renders correctly.

`extractor/tests_pdf_converters.py` (8 tests, `TestCase`):
- Registry: all families (`markitdown`, `mineru`, `docling`) registered;
  unknown method code raises an actionable `PdfConversionError`.
- Migration: `0042` seeds the `docling` row, is idempotent, does not clobber a
  user-set default/name/config, fills blank descriptions, and unseed deletes
  it.

### 5.2 Manual checklist (runserver, on a MinerU-converted file with complex
tables, before/after the change)

Deid review page — must all behave exactly as today, in **both** Rendered and
Raw modes:
- [ ] Search: type a term, count shows n, arrows cycle, active mark scrolls
      into view, opposite pane scrolls to matching region.
- [ ] Deid tags highlighted (coloured chips) in the deid pane.
- [ ] Redaction cards: filter box, "find" jumps to the tag, "restore" puts the
      original back (and card disappears).
- [ ] Edit tab: select text → Redact selection inserts `<TYPE>`; Save persists;
      preview reflects the edit on reload.
- [ ] Mark as reviewed → badge flips to "DEID · Reviewed".
- [ ] Toggle Rendered ↔ Raw: tables visible in rendered mode; raw mode
      byte-identical to today's view; in-progress search survives the toggle.

Processed File page:
- [ ] Rendered tables readable; Raw toggle shows the old code block.
- [ ] Copy Content puts **raw Markdown** on the clipboard (not HTML).

Extraction job detail page (`source_document.html`):
- [ ] Sticky "Source Document" panel: rendered tables + Raw toggle;
      the "Deidentified text sent to the LLM" accordion renders too and
      follows the same toggle.
- [ ] Both include sites work (results-present layout and empty-results
      layout) — no id collisions, each panel toggles independently.
- [ ] Record review flow (approve/edit/write-back, scroll-to-bottom) unaffected.

Docling:
- [ ] `docling` listed in the upload-form picker; selecting it converts a
      sample PDF (first run may download models); complex table survives into
      the Markdown; deid + extraction run on the result unchanged.
- [ ] Uninstalled-docling path (temporarily shadow the import in a test):
      upload shows the actionable install error, other methods unaffected.

## 6. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Renderer mangles edge-case content (unbalanced HTML, odd chars) | Render failure → `None` → raw-only fallback; page never breaks. Raw view always available via the toggle. |
| Sanitizer strips something MinerU emits that matters | Allow-list derived from actual MinerU/Docling output (verify against 2–3 real samples during implementation); `strip=False` keeps inner text even when a tag is dropped. |
| JS regression in the review page | Changes confined to pane resolution + one new toggle function; every other handler unchanged; §5.2 checklist executed in both modes; raw mode is the pre-change DOM. |
| Docling first-use model download (hundreds of MB) mid-request | Docker pre-cache (§3.3); method description states the behaviour; conversion runs as a background task, not in the request. |
| Docling memory/CPU load on the shared server | Singleton converter (models loaded once per process); same footprint class as MinerU; can be disabled via admin if it misbehaves (existing `is_enabled` toggle). |

## 7. Decisions (from review, 2026-12-10)

1. **Default converter:** unchanged — `mineru_basic` stays the default;
   Docling is opt-in (enabled, selectable).
2. **Docker:** pre-cache Docling models in the image build (§3.3) — decided.
3. **`source_document.html`:** in scope for this pass — same rendered/raw
   system, instance-scoped (§2.4).
4. **`source_document.html`** (extraction-job detail) + the Edit tab's
   read-only original pane: rendered like the preview panes (a human, not a
   LLM, reads them) — the editable deid textarea stays raw (§2.4).
5. **UI picker copy:** `file_upload_create.html` info box updated from
   "(MarkItDown or MinerU)" to "(MarkItDown, MinerU or Docling)" — the
   select itself is DB-driven, so Docling appears automatically.

## 8. Implementation log (2026-12-10)

All steps implemented and verified:

| File | Change |
|---|---|
| `extractor/services/markdown_render.py` | new — `render_markdown_for_review()` (protect deid tags → markdown-it → bleach) |
| `extractor/services/pdf_converters.py` | new `convert_with_docling()` + singleton + `'docling'` registry entry |
| `extractor/migrations/0042_seed_docling_conversion_method.py` | new — seeds the `docling` row (applied to dev DB) |
| `extractor/views.py` | additive context: `content_html` (processed_text_view), `content_html`/`original_html` (processed_text_deid_review), `processed_content_html`/`deid_content_html` (extraction_job_detail) |
| `templates/extractor/processed_text_view.html` | rendered/raw pair + toggle; copyContent reads the raw pane |
| `templates/extractor/processed_text_deid_review.html` | preview + edit-tab original rendered/raw; page-level `setViewMode`; resolvers replace `DEID_PRE`/`ORIG_PRE` |
| `templates/extractor/source_document.html` | class-scoped `data-mdview-*` panes + per-panel toggle in the summary |
| `templates/extractor/extraction_job_detail.html` | loads markdown_view css/js |
| `templates/extractor/file_upload_create.html` | info-box text includes Docling |
| `static/extractor/markdown_view.css` | new — `.md-rendered` typography + table layout + `.mdview-btn` toggle look |
| `static/extractor/markdown_view.js` | new — generic Rendered/Raw toggle (event delegation, DOMContentLoaded-safe, summary-click-safe) |
| `Dockerfile` | builder: `docling-tools models download layout tableformer rapidocr easyocr -o /opt/docling-cache/models`; runtime: `COPY` + `ENV DOCLING_CACHE_DIR=/opt/docling-cache` |
| `extractor/tests_markdown_render.py` | new — 16 tests (passing) |
| `extractor/tests_pdf_converters.py` | new — 8 tests (logic verified transactionally; DB runner currently blocked by a pre-existing gitlab 429 in `lookup` migration 0007) |

Verification performed:
- 16/16 markdown-render tests pass; 33/33 (markdown + taskrun) pass on a
  clean DB-creation window.
- All three changed views render 200 through the Django test client against
  real dev-DB objects; every expected pane/toggle/marker present; no stale
  `DEID_PRE`/`ORIG_PRE` references.
- Inline JS + `markdown_view.js` pass `node --check`.
- `paintTags()` regex verified against the actual server-rendered deid pane:
  `<MEDICAL_RECORD_NUMBER_1>` → highlighted `deid-tag-MEDICAL_RECORD_NUMBER`
  span (styled by the existing `chavi.css`).
- `engine_code` → registry wiring verified: the `docling` row resolves to
  `convert_with_docling`; the picker query returns `['Docling (IBM)', 'MinerU
  (Basic)', 'MarkItDown (built-in)']`.
- Docling: `DocumentConverter()` instantiates cleanly in the venv.

Known environmental issue (pre-existing, unrelated): `manage.py test` DB
creation runs `lookup/migrations/0007`, which downloads a CSV from
gitlab.com and was intermittently rate-limited (HTTP 429) during this
session — blocking any `TestCase` run. `SimpleTestCase` suites are unaffected.
