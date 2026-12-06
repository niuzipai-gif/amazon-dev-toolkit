# Immutable UK Word template specification

Authoritative asset: `../assets/sample-uk-listing-template.docx`

Use only when `template_id` is `uk`. Explicit EU requests use `eu-template-spec.md` and must never reach this asset.

- SHA-256: `F3CED3CE94879C44FE7920B5F84FCAEE64127B2B01797B280A66BE05680B5506`
- Text-blanked shape fingerprint: `439494F0DC8FFFFFC22A7A4FFC2EF23008B913C82C1897BA3FF6A76972ED2B84`
- A4 portrait: 11905 × 16840 twips
- CJK font 等线; Latin font Arial
- Body 11 pt, 1.2 line spacing, 6 pt before/after
- Main title 26 pt bold, 24 pt before/after
- `上架国家` 16 pt bold, purple `935af6`, outline level 1
- `尺寸` 15 pt bold, purple `935af6`, outline level 2
- Major headings `二、中文` and `三、英语`: 18 pt bold, outline level 0, 19 pt before and 7 pt after

## Exact body order

The body contains `9 paragraphs -> 1 table -> 23 paragraphs -> sectPr`, 32 top-level paragraphs total.

1. document title
2. `上架国家：<marketplace>`
3. `账号：`
4. account value
5. `尺寸：`
6. `长宽高（cm）：<value>`
7. `重量（g）：<value>`
8. `成本（元）：<value>`
9. `备货周期：<value>`
10. table `变体 | 中文 | 英文 | 售价`, exactly three data rows in strict mode
11. `二、中文`
12. `商品名称（75字符）：<Chinese item_name>` in one normal run
13. `商品亮点（125字符）：<Chinese item_highlights>` in one normal run
14. `五点描述：`
15–19. exactly five Chinese bullets, each two runs: bold `【lead】`, then normal body
20. Chinese `关键词：` on its own line, with only the label bold
21. Chinese display keywords joined with `、`
22. `三、英语`
23. category: bold `类目`, then normal `：<path>`
24. English `商品名称（75字符）：<item_name>`, with the label bold
25. English `商品亮点（125字符）：<item_highlights>`
26. `五点描述：` on its own line, with only the label bold
27–31. exactly five English bullets, one normal run each
32. English `关键词：` on its own line, with only the label bold
33. English display keywords joined with `、`

`english.backend_search_terms` is a separate input used only for byte validation and backend handoff. It is not printed into this Word template and must not be substituted for paragraph 33.

The table is 4 × 4, fixed layout, widths `1500 / 1500 / 2280 / 1500 dxa`, centered 11 pt text. Empty headers/footers and relationships remain untouched.

The strict mother template has three data rows. When the product has fewer variants, unused rows must say `不适用 / N/A`; never invent a colour/theme/SKU. More than three variants cannot be represented without changing structure and is therefore a blocker pending explicit permission for an extended template or a separate variation sidecar.

## Preservation rule

Only the existing `w:t` values may change. Do not assign `paragraph.text` or `cell.text`, add/delete runs, recreate the document, or add sections. The structural validator blanks all text, canonicalizes `document.xml`, and requires its SHA-256 shape fingerprint to equal the mother template.

Different copy length can change wrapping and page count even when format is intact. Render the output in Word/LibreOffice for the final visual check.

## Category and keyword final gate

Apply [category-keyword-gates.md](category-keyword-gates.md). Each external-language block requires fresh `category_evidence` from its own storefront and 8–15 selected qualified display phrases, with `keyword_evidence` and `keyword_shortfall` source records. UK Chinese keywords also contain 8–15 phrases. Backend Search Terms always obey at most 249 UTF-8 bytes or a stricter live field limit, even when the configured limit is null. These evidence fields stay in JSON/working context and are not printed into the immutable template. Insufficient evidence/count means review draft, never a passing final.

Bundled input examples illustrate field shapes and sample selections within the 8–15 range only. Their `category_evidence.front_end_status` is deliberately `not_checked`; sample terms have no traffic proof and their keyword-evidence metrics/timestamps are deliberately null. Replace them with current product/site evidence before validation. Never reuse examples as verified research.
