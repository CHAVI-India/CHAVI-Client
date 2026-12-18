"""Regression PDF fixture generator for the table-parsing acceptance tests.

Builds a small suite of PDFs, each stressing one table topology, so the
converter registry + uniform-table post-processor can be scored cell by
cell. PDFs are generated in-memory with PyMuPDF (no binary fixtures in the
repo), which also keeps ground truth exact: the builder knows the intended
grid, so a test can compare detected structure against it.

Scenarios (see SCENARIOS at the bottom):
  1. two_level_header   - table with a two-level merged header
  2. vertical_rowspans  - table with vertical rowspans
  3. multiline_cells    - table with multi-line text in several cells
  4. nested_tables      - table with nested tables
  5. empty_irregular    - table with empty cells and irregular rows
  6. cross_page         - table continuing across multiple PDF pages
  7. narrative_numeric  - table mixing narrative text and numeric values
  8. borderless         - table with no visible cell borders
  9. label_value        - Crystal-Reports-style 'Key : value' report rows,
                          with several colon-placement variants

Each builder returns a dict:
  {'doc': fitz.Document, 'expected': {...}}
where 'expected' carries the ground-truth a scorer/test can assert on.
"""

from __future__ import annotations

import pymupdf as fitz  # PyMuPDF 2.x import name (fitz alias is deprecated)

_PAGE_W, _PAGE_H = 595, 842  # A4
_MARGIN = 72
_FONT = "helv"
_FSIZE = 9

#: The 'Key : value' pairs used by the label_value fixture; tests use
#: these to check that key/value pairing survives conversion.
LABEL_VALUE_ENTRIES = [
    ("Patient ID", "84213"),
    ("MRN", "AB-9917"),
    ("Age", "56"),
    ("Admit Date", "2026-01-04"),
]


def _new_page(doc, first=False):
    if first:
        return doc.new_page(width=_PAGE_W, height=_PAGE_H)
    return doc.new_page(width=_PAGE_W, height=_PAGE_H)


def _text(page, x, y, s, size=_FSIZE):
    page.insert_text((x, y), s, fontsize=size, fontname=_FONT)


def _text_width(s, size=_FSIZE):
    return fitz.get_text_length(s, fontsize=size, fontname=_FONT)


class Table:
    """A drawn table with explicit control over grid lines and spans.

    `drop_h` / `drop_v` are sets of (r, c) tuples identifying which internal
    grid lines to omit, producing merged cells:
      drop_h contains (r, c)  -> the horizontal line at row r spanning
                                 column c is not drawn (vertical merge).
      drop_v contains (c, r)  -> the vertical line at column c spanning
                                 row r is not drawn (horizontal merge).
    """

    def __init__(self, page, x0, y0, col_widths, row_heights):
        self.page = page
        self.x0 = x0
        self.y0 = y0
        self.col_widths = list(col_widths)
        self.row_heights = list(row_heights)
        self.ncols = len(self.col_widths)
        self.nrows = len(self.row_heights)
        self.drop_h = set()
        self.drop_v = set()
        self.cells = {}   # (r, c) -> text
        self.cell_spans = {}  # (r, c) -> (colspan, rowspan)

    # -- geometry helpers ---------------------------------------------
    def _col_x(self, c):
        return self.x0 + sum(self.col_widths[:c])

    def _row_y(self, r):
        return self.y0 + sum(self.row_heights[:r])

    def height(self):
        return sum(self.row_heights)

    # -- structure -----------------------------------------------------
    def merge_h(self, r, c, span):
        """Merge `span` columns at row r starting at column c (drop the
        internal vertical lines)."""
        for i in range(1, span):
            self.drop_v.add((c + i, r))
        return self

    def merge_v(self, c, r, span):
        """Merge `span` rows in column c starting at row r (drop the
        internal horizontal lines)."""
        for i in range(1, span):
            self.drop_h.add((r + i, c))
        return self

    def cell(self, r, c, text, colspan=1, rowspan=1):
        self.cells[(r, c)] = text
        if colspan > 1 or rowspan > 1:
            self.cell_spans[(r, c)] = (colspan, rowspan)
        if colspan > 1:
            self.merge_h(r, c, colspan)
        if rowspan > 1:
            self.merge_v(c, r, rowspan)
        return self

    # -- draw ----------------------------------------------------------
    def draw(self):
        p = self.page
        # Outer + internal vertical lines.
        for c in range(self.ncols + 1):
            for r in range(self.nrows):
                if c in (0, self.ncols) or (c, r) not in self.drop_v:
                    x = self._col_x(c)
                    p.draw_line((x, self._row_y(r)),
                                (x, self._row_y(r + 1)), width=0.7)
        # Outer + internal horizontal lines.
        for r in range(self.nrows + 1):
            for c in range(self.ncols):
                if r in (0, self.nrows) or (r, c) not in self.drop_h:
                    y = self._row_y(r)
                    p.draw_line((self._col_x(c), y),
                                (self._col_x(c + 1), y), width=0.7)
        # Cell text (top-left of the merged region, with small padding).
        pad = 4
        for (r, c), text in self.cells.items():
            _text(p, self._col_x(c) + pad, self._row_y(r) + pad + _FSIZE, text)
        return self

    def bottom_y(self):
        return self.y0 + self.height()


def _doc():
    return fitz.open()


# ---------------------------------------------------------------------------
# Scenario builders
# ---------------------------------------------------------------------------

def two_level_header():
    """Two-level header: top row '2026 Results' spans all four columns,
    second row holds the real column labels. Body: 3 data rows."""
    doc = _doc()
    page = _new_page(doc, first=True)
    cw = [90, 80, 80, 80]
    rh = [18] * 5
    t = Table(page, _MARGIN, 120, cw, rh)
    t.cell(0, 0, "2026 Results", colspan=4)
    for c, label in enumerate(["Test", "Q1", "Q2", "Q3"]):
        t.cell(1, c, label)
    body = [
        ("Sodium", "139", "141", "140"),
        ("Potassium", "3.9", "4.0", "3.9"),
        ("Glucose", "95", "99", "97"),
    ]
    for i, row in enumerate(body):
        for c, val in enumerate(row):
            t.cell(2 + i, c, val)
    t.draw()
    return {"doc": doc, "expected": {
        "rows": 5, "cols": 4,
        "header_top": "2026 Results",
        "headers": ["Test", "Q1", "Q2", "Q3"],
        "body": body,
        "merged": [("2026 Results", "rowspan=1 colspan=4")],
    }}


def vertical_rowspans():
    """Left column 'Panel' has vertical rowspans grouping the rows below it."""
    doc = _doc()
    page = _new_page(doc, first=True)
    cw = [110, 90, 70]
    rh = [18] * 5
    t = Table(page, _MARGIN, 120, cw, rh)
    for c, h in enumerate(["Panel", "Value", "Unit"]):
        t.cell(0, c, h)
    # 'Chemistry' spans rows 1..2 in col 0; 'Hematology' spans rows 3..4.
    t.cell(1, 0, "Chemistry", rowspan=2)
    t.cell(1, 1, "95")
    t.cell(1, 2, "mg/dL")
    t.cell(2, 1, "1.1")
    t.cell(2, 2, "mg/dL")
    t.cell(3, 0, "Hematology", rowspan=2)
    t.cell(3, 1, "14.2")
    t.cell(3, 2, "g/dL")
    t.cell(4, 1, "250")
    t.cell(4, 2, "K/uL")
    t.draw()
    return {"doc": doc, "expected": {
        "rows": 5, "cols": 3,
        "rowspans": {"Chemistry": 2, "Hematology": 2},
        "values": ["95", "1.1", "14.2", "250"],
    }}


def multiline_cells():
    """Several cells hold multi-line text (wrapped inside the cell)."""
    doc = _doc()
    page = _new_page(doc, first=True)
    cw = [120, 160]
    rh = [18, 54, 54]
    t = Table(page, _MARGIN, 120, cw, rh)
    t.cell(0, 0, "Field")
    t.cell(0, 1, "Note")
    t.cell(1, 0, "Allergy")
    # Multi-line cell: the converter must keep this inside one cell.
    page.insert_textbox(
        fitz.Rect(t._col_x(1) + 4, t._row_y(1) + 4,
                  t._col_x(2) - 4, t._row_y(2) - 4),
        "Penicillin\nReaction: rash\n2024-01-10",
        fontsize=_FSIZE, fontname=_FONT)
    t.cell(2, 0, "Condition")
    page.insert_textbox(
        fitz.Rect(t._col_x(1) + 4, t._row_y(2) + 4,
                  t._col_x(2) - 4, t._row_y(3) - 4),
        "Hypertension\nStage 1\non therapy",
        fontsize=_FSIZE, fontname=_FONT)
    t.draw()
    return {"doc": doc, "expected": {
        "rows": 3, "cols": 2,
        "multiline": {
            "Allergy": "Penicillin\nReaction: rash\n2024-01-10",
            "Condition": "Hypertension\nStage 1\non therapy",
        },
    }}


def nested_tables():
    """Outer 2x2 table; the top-right cell contains a nested 3x2 table."""
    doc = _doc()
    page = _new_page(doc, first=True)
    # Outer: 2 cols x 2 rows.
    outer = Table(page, _MARGIN, 120, [140, 200], [24, 130])
    outer.cell(0, 0, "Summary")
    outer.cell(0, 1, "")
    outer.cell(1, 0, "Detail")
    outer.cell(1, 1, "")
    outer.draw()
    # Nested table inside the top-right outer cell.
    nx = _MARGIN + 140 + 6
    ny = 120 + 6
    inner = Table(page, nx, ny, [70, 110], [16, 16, 16])
    inner.cell(0, 0, "Code")
    inner.cell(0, 1, "Name")
    inner.cell(1, 0, "A1")
    inner.cell(1, 1, "First")
    inner.cell(2, 0, "A2")
    inner.cell(2, 1, "Second")
    inner.draw()
    return {"doc": doc, "expected": {
        "outer": {"rows": 2, "cols": 2},
        "nested": {"rows": 3, "cols": 2, "values": ["A1", "First", "A2", "Second"]},
    }}


def empty_irregular():
    """Empty cells and an irregular row (a row with fewer filled cells)."""
    doc = _doc()
    page = _new_page(doc, first=True)
    cw = [90, 90, 90, 90]
    rh = [18] * 4
    t = Table(page, _MARGIN, 120, cw, rh)
    for c, h in enumerate(["A", "B", "C", "D"]):
        t.cell(0, c, h)
    # Row 1: two empty cells.
    t.cell(1, 0, "x1")
    t.cell(1, 1, "")
    t.cell(1, 2, "")
    t.cell(1, 3, "y")
    # Row 2: irregular - only first two columns carry data.
    t.cell(2, 0, "p")
    t.cell(2, 1, "q")
    t.cell(3, 0, "m")
    t.draw()
    return {"doc": doc, "expected": {
        "rows": 4, "cols": 4,
        "empties": [(1, 1), (1, 2)],
        "values": ["x1", "y", "p", "q", "m"],
    }}


def cross_page():
    """A table that starts on page 1 and continues on page 2 (header
    repeated on the continuation page, as real tables often do)."""
    doc = _doc()
    p1 = _new_page(doc, first=True)
    cw = [100, 90, 90]
    # Page 1: header + 2 rows, placed low on the page.
    t1 = Table(p1, _MARGIN, 640, cw, [18] * 3)
    for c, h in enumerate(["Item", "Qty", "Price"]):
        t1.cell(0, c, h)
    t1.cell(1, 0, "Widget")
    t1.cell(1, 1, "2")
    t1.cell(1, 2, "10.00")
    t1.cell(2, 0, "Gadget")
    t1.cell(2, 1, "1")
    t1.cell(2, 2, "25.00")
    t1.draw()
    # Page 2: repeated header + 2 more rows.
    p2 = _new_page(doc)
    t2 = Table(p2, _MARGIN, _MARGIN + 20, cw, [18] * 3)
    for c, h in enumerate(["Item", "Qty", "Price"]):
        t2.cell(0, c, h)
    t2.cell(1, 0, "Doohickey")
    t2.cell(1, 1, "4")
    t2.cell(1, 2, "5.50")
    t2.cell(2, 0, "Gizmo")
    t2.cell(2, 1, "1")
    t2.cell(2, 2, "99.99")
    t2.draw()
    return {"doc": doc, "expected": {
        "pages": 2,
        "rows": 6,  # 2 + 2 data rows + 2 header rows (repeated)
        "values": ["Widget", "Gadget", "Doohickey", "Gizmo"],
        "repeated_header": ["Item", "Qty", "Price"],
    }}


def narrative_numeric():
    """Mixes narrative (sentence) cells with numeric cells in one table."""
    doc = _doc()
    page = _new_page(doc, first=True)
    cw = [150, 90, 70]
    rh = [18] * 4
    t = Table(page, _MARGIN, 120, cw, rh)
    for c, h in enumerate(["Finding", "Value", "Flag"]):
        t.cell(0, c, h)
    t.cell(1, 0, "Elevated on review")
    t.cell(1, 1, "182")
    t.cell(1, 2, "H")
    t.cell(2, 0, "Within normal range")
    t.cell(2, 1, "4.4")
    t.cell(2, 2, "")
    t.cell(3, 0, "Borderline low")
    t.cell(3, 1, "0.9")
    t.cell(3, 2, "L")
    t.draw()
    return {"doc": doc, "expected": {
        "rows": 4, "cols": 3,
        "numeric": ["182", "4.4", "0.9"],
        "narrative": ["Elevated on review", "Within normal range",
                      "Borderline low"],
    }}


def borderless():
    """A tabular arrangement with NO drawn cell borders - detection must
    rely on word/line alignment, not graphics."""
    doc = _doc()
    page = _new_page(doc, first=True)
    x0 = _MARGIN
    col_x = [x0, x0 + 130, x0 + 220]
    y = 140
    lines = [
        ("Patient", "Age", "City"),
        ("Alpha", "42", "Springfield"),
        ("Bravo", "55", "Shelbyville"),
        ("Charlie", "63", "Northtown"),
    ]
    for i, row in enumerate(lines):
        for c, val in enumerate(row):
            _text(page, col_x[c], y + i * 18, val)
    return {"doc": doc, "expected": {
        "rows": 4, "cols": 3,
        "headers": ["Patient", "Age", "City"],
        "values": ["Alpha", "42", "Bravo", "55", "Charlie", "63"],
    }}


def _label_value_lines(page, x0, y0, entries, mode, line_gap=16):
    """Draw Crystal-Reports-style 'Key : value' lines.

    mode:
      'aligned'   - keys right-aligned to a fixed colon column.
      'flush'     - colon immediately after each key (x varies).
      'padded'    - key, then a fixed pad of spaces, then the colon.
      'break'     - value on the following line after 'Key:'.
    """
    y = y0
    if mode in ("aligned", "padded"):
        colon_x = x0 + 140
    for key, val in entries:
        if mode == "aligned":
            kx = colon_x - 8 - _text_width(key)
            _text(page, kx, y, key)
            _text(page, colon_x, y, ":")
            _text(page, colon_x + 12, y, val)
        elif mode == "flush":
            _text(page, x0, y, key)
            kx2 = x0 + _text_width(key) + 6
            _text(page, kx2, y, ":")
            _text(page, kx2 + 12, y, val)
        elif mode == "padded":
            _text(page, x0, y, key)
            kx2 = x0 + max(_text_width(key), 120) + 6
            _text(page, kx2, y, ":")
            _text(page, kx2 + 12, y, val)
        elif mode == "break":
            _text(page, x0, y, key)
            _text(page, x0 + _text_width(key) + 6, y, ":")
            _text(page, x0 + 20, y + 14, val)
            y += 30  # extra room for the wrapped value line
        else:
            raise ValueError(mode)
        if mode != "break":
            y += line_gap


def label_value():
    """Crystal-Reports-style 'Key : value' report rows.

    Four variants, one per page region:
      p1 top    : aligned colon (fixed column)
      p1 middle : flush colon (x varies per key)
      p1 lower  : padded colon (key + pad + ':')
      p2        : value on the next line after 'Key:'
    """
    entries = LABEL_VALUE_ENTRIES
    doc = _doc()
    p1 = _new_page(doc, first=True)
    _text(p1, _MARGIN, 90, "Variant A: aligned colon", size=11)
    _label_value_lines(p1, _MARGIN, 115, entries, "aligned")
    _text(p1, _MARGIN, 230, "Variant B: flush colon", size=11)
    _label_value_lines(p1, _MARGIN, 255, entries, "flush")
    _text(p1, _MARGIN, 370, "Variant C: padded colon", size=11)
    _label_value_lines(p1, _MARGIN, 395, entries, "padded")

    p2 = _new_page(doc)
    _text(p2, _MARGIN, 90, "Variant D: value on next line", size=11)
    _label_value_lines(p2, _MARGIN, 115, entries, "break")
    return {"doc": doc, "expected": {
        "pages": 2,
        "entries": entries,
        "variants": ["aligned", "flush", "padded", "break"],
    }}


SCENARIOS = [
    ("two_level_header", "two-level merged header", two_level_header),
    ("vertical_rowspans", "vertical rowspans", vertical_rowspans),
    ("multiline_cells", "multi-line cells", multiline_cells),
    ("nested_tables", "nested tables", nested_tables),
    ("empty_irregular", "empty cells and irregular rows", empty_irregular),
    ("cross_page", "table spanning multiple pages", cross_page),
    ("narrative_numeric", "narrative + numeric mix", narrative_numeric),
    ("borderless", "no visible cell borders", borderless),
    ("label_value", "Crystal-Reports 'Key : value' variants", label_value),
]


def build_suite(output_dir):
    """Write all scenario PDFs to `output_dir`; returns {name: path}."""
    from pathlib import Path
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, _desc, builder in SCENARIOS:
        built = builder()
        path = out / f"{name}.pdf"
        built["doc"].save(str(path))
        built["doc"].close()
        paths[name] = str(path)
    return paths
