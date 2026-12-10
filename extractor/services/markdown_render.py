"""Server-side Markdown -> HTML rendering for human review.

The canonical content (what is stored, what the deid pipeline and LLM
extraction consume) stays raw Markdown — including the HTML table blocks
MinerU/Docling emit for complex tables. Only the *display* layer for human
reviewers is rendered:

- `extractor:processed_text_view` (Processed File content card)
- `extractor:processed_text_deid_review` (preview + edit-tab original pane)
- `extractor:extraction_job_detail` (Source Document panel)

Pipeline (order matters):

1. Protect deid tags. Deid tags look like HTML tags (`<PERSON>`,
   `<DATE_TIME_2>`). With raw-HTML pass-through, a renderer would emit them
   verbatim and the browser would treat them as unknown inline elements —
   hiding the angle brackets. Escaping them first keeps them visible as
   literal text, and the review page's existing `paintTags()` regex
   (`&lt;([A-Z_]+(?:_\\d+)?)&gt;`) still matches them for highlighting.
   Converter table markup is lowercase-tagged, so this cannot touch it.
2. Render with markdown-it (GFM tables + raw HTML pass-through).
3. Sanitize with bleach (allow-list). Load-bearing, not belt-and-braces:
   markdown-it passes raw `<script>` etc. through, and the deid text is
   manually editable by staff and rendered back to other reviewers.

`render_markdown_for_review()` never raises: any failure returns None and
the caller falls back to the raw text view, so rendering can never break a
review page.
"""

import logging
import re

log = logging.getLogger(__name__)

#: Deid tags: `<PERSON>`, `<DATE_TIME>`, `<IN_PINCODE_2>` …
#: (same shape the deid review view/JS uses).
DEID_TAG_RE = re.compile(r'<([A-Z_]+(?:_\d+)?)>')

#: Allowed tags for review output. Tables may be nested (HTML structure, not
#: a tag) and merged cells are attributes, so neither is affected by the
#: allow-list.
_ALLOWED_TAGS = (
    'p', 'br', 'hr', 'blockquote', 'pre', 'code',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'ul', 'ol', 'li', 'dl', 'dt', 'dd',
    'strong', 'b', 'em', 'i', 'u', 's', 'sub', 'sup', 'span',
    'a', 'img',
    'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td',
    'caption', 'colgroup', 'col',
)

_ALLOWED_ATTRS = {
    'a': ['href'],
    'img': ['src', 'alt'],
    'th': ['colspan', 'rowspan'],
    'td': ['colspan', 'rowspan'],
}

def _protect_deid_tags(text: str) -> str:
    return DEID_TAG_RE.sub(lambda m: f'&lt;{m.group(1)}&gt;', text)


def _render_html(text: str) -> str:
    try:
        import markdown_it
        import bleach
    except ImportError as e:  # pragma: no cover - deps are pinned
        log.warning('Markdown rendering unavailable (%s); using raw text.', e)
        return None
    md = markdown_it.MarkdownIt('commonmark', {'html': True}) \
        .enable('table').enable('strikethrough')
    html = md.render(_protect_deid_tags(text))
    # protocols defaults to http/mailto/https, so javascript:/data:/vbscript:
    # hrefs are dropped by bleach itself; no extra URL filter needed.
    cleaner = bleach.Cleaner(
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRS,
        strip=False,  # keep inner text when a tag is dropped
    )
    return cleaner.clean(html)


def render_markdown_for_review(text) -> str | None:
    """Render converter-produced Markdown to display HTML for human review.

    Returns sanitized HTML, or None when rendering is unavailable/failed
    (caller falls back to the raw-text view).
    """
    if not text:
        return ''
    try:
        return _render_html(text)
    except Exception:
        log.exception('Markdown render failed; falling back to raw text')
        return None
