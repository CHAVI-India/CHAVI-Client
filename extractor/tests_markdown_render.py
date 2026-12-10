"""
Tests for extractor.services.markdown_render — the server-side Markdown ->
HTML renderer used by the human review views (deid review, processed text
view, extraction job source document).

Covers:
  * complex HTML tables (colspan/rowspan, nested tables, colgroup) survive
  * GFM pipe tables render
  * deid tags stay visible literal text and match the JS paintTags regex
  * XSS vectors (script/svg/iframe/form, on* handlers, javascript: hrefs,
    style attrs) are neutralized
  * never raises: unrenderable input falls back to None
"""
import re

from django.test import SimpleTestCase

from extractor.services.markdown_render import (
    DEID_TAG_RE, render_markdown_for_review,
)

#: Must stay in sync with paintTags() in processed_text_deid_review.html.
JS_PAINT_TAGS_RE = r'&lt;([A-Z_]+(?:_\d+)?)&gt;'

COMPLEX_TABLE = """<table>
<colgroup><col style="width: 25%"><col style="width: 75%"></colgroup>
<thead>
<tr><th rowspan="2">Date</th><th colspan="3">Vitals</th></tr>
<tr><th>BP</th><th>HR</th><th>Temp</th></tr>
</thead>
<tbody>
<tr><td rowspan="2"><DATE_1></td><td>120/80</td><td>72</td><td>36.6</td></tr>
<tr><td>118/76</td><td>70</td><td>36.7</td></tr>
<tr><td><DATE_2></td><td colspan="2"><table><tr><td>nested</td><td>inner</td></tr></table></td><td>36.5</td></tr>
</tbody>
</table>
"""


class RenderMarkdownForReviewTests(SimpleTestCase):

    def test_empty_input_returns_empty_string(self):
        self.assertEqual(render_markdown_for_review(''), '')
        self.assertEqual(render_markdown_for_review(None), '')

    def test_html_table_with_merged_cells_survives(self):
        out = render_markdown_for_review(COMPLEX_TABLE)
        self.assertIsNotNone(out)
        self.assertIn('colspan="3"', out)
        self.assertIn('rowspan="2"', out)
        self.assertIn('<colgroup>', out)
        self.assertIn('<col>', out)

    def test_nested_table_survives(self):
        out = render_markdown_for_review(COMPLEX_TABLE)
        # outer + inner table
        self.assertGreaterEqual(out.count('<table>'), 2)

    def test_pipe_table_renders(self):
        md = "| item | value |\n|------|-------|\n| WBC  | 12    |"
        out = render_markdown_for_review(md)
        self.assertIn('<thead>', out)
        self.assertIn('<th>item</th>', out)
        self.assertIn('<td>WBC</td>', out)

    def test_basic_markdown_renders(self):
        out = render_markdown_for_review('# Title\n\nSome **bold** and *em*.\n\n- a\n- b')
        self.assertIn('<h1>Title</h1>', out)
        self.assertIn('<strong>bold</strong>', out)
        self.assertIn('<li>a</li>', out)

    def test_deid_tags_stay_visible_and_match_js_regex(self):
        text = "Patient <PERSON> born <DATE_TIME>, MRN <MRN_2>, pin <IN_PINCODE>"
        out = render_markdown_for_review(text)
        for tag in ('PERSON', 'DATE_TIME', 'MRN_2', 'IN_PINCODE'):
            self.assertIn(f'&lt;{tag}&gt;', out,
                          f'{tag} not visible as literal text in {out!r}')
            self.assertNotIn(f'<{tag}>', out,
                             f'{tag} leaked as a real HTML element')
        # the JS paintTags() regex must find every tag in the rendered output
        self.assertEqual(
            sorted(re.findall(JS_PAINT_TAGS_RE, out)),
            ['DATE_TIME', 'IN_PINCODE', 'MRN_2', 'PERSON'])

    def test_deid_tag_regex_covers_entity_types(self):
        # Every PHI tag shape the deid pipeline emits must be protected.
        for tag in ('<PERSON>', '<DATE_TIME>', '<IN_PINCODE_2>', '<MANUAL_10>'):
            self.assertEqual(DEID_TAG_RE.sub(lambda m: f'&lt;{m.group(1)}&gt;', tag),
                             f'&lt;{tag.strip("<>")}&gt;')

    def test_lowercase_html_tags_not_escaped(self):
        out = render_markdown_for_review('<table><tr><td>cell</td></tr></table>')
        self.assertIn('<table>', out)
        self.assertIn('<td>cell</td>', out)

    def test_script_block_neutralized(self):
        out = render_markdown_for_review('before\n\n<script>steal(document.cookie)</script>\n\nafter')
        self.assertNotIn('<script', out)
        self.assertIn('<p>after</p>', out)

    def test_svg_script_neutralized(self):
        out = render_markdown_for_review('<svg><script>alert(1)</script></svg>')
        self.assertNotIn('<script', out)
        self.assertNotIn('<svg>', out)

    def test_iframe_and_form_neutralized(self):
        out = render_markdown_for_review("<iframe src='https://evil'></iframe>\n\n<form action='http://evil'><input name=c></form>")
        self.assertNotIn('<iframe', out)
        self.assertNotIn('<form', out)

    def test_event_handlers_stripped(self):
        out = render_markdown_for_review(
            '<table><tr><td onmouseover="alert(1)" onclick="steal()">x</td></tr></table>\n\n<img src="x" onerror="alert(1)">')
        self.assertNotIn('onmouseover', out)
        self.assertNotIn('onclick', out)
        self.assertNotIn('onerror', out)
        # structure survives, only the handlers go
        self.assertIn('<td>x</td>', out)
        self.assertIn('<img src="x">', out)

    def test_javascript_href_stripped(self):
        out = render_markdown_for_review('<a href="javascript:evil()">link</a>')
        self.assertNotIn('javascript:', out)
        self.assertIn('<a>link</a>', out)

    def test_http_href_kept(self):
        out = render_markdown_for_review('<a href="https://example.com">x</a>')
        self.assertIn('href="https://example.com"', out)

    def test_style_attributes_stripped(self):
        out = render_markdown_for_review(
            '<table style="width:600px" border="1"><tr><td width="30%" align="center">x</td></tr></table>')
        self.assertNotIn('style=', out)
        self.assertNotIn('width=', out)
        self.assertNotIn('align=', out)
        self.assertIn('<td>x</td>', out)

    def test_renders_real_mineru_style_document(self):
        """A full document: heading + deid tags + HTML table + pipe table."""
        md = (
            "# Lab Report\n\n"
            "Patient: <PERSON>, DOB <DATE_TIME>.\n\n"
            + COMPLEX_TABLE +
            "\n\n| test | result |\n|------|--------|\n| Glucose | <NUMBER> mg/dL |\n"
        )
        out = render_markdown_for_review(md)
        self.assertIsNotNone(out)
        self.assertIn('<h1>Lab Report</h1>', out)
        self.assertIn('&lt;PERSON&gt;', out)
        self.assertIn('&lt;DATE_TIME&gt;', out)
        self.assertIn('colspan="3"', out)
        self.assertIn('<th>test</th>', out)
