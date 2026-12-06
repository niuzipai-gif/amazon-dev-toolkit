# Immutable Feishu template specification

Feishu and Word are separate containers. Copy the canonical Feishu document structure; never rebuild it from the Word table shape. When the user supplies a concrete live Feishu URL, fetch that URL immediately before writing and treat its current block tree as authoritative over an older hard-coded reference.

## Canonical templates

- UK: `<UK_TEMPLATE_URL>`
- EU six-country: `<EU_TEMPLATE_URL>`
- US bilingual template supplied by the user: `<US_TEMPLATE_URL>`

Fetch the selected source with `lark-cli docs +fetch --doc <URL> --detail full --as user` immediately before writing. Treat the fetched block tree as authoritative if Feishu changes its serialization.

## UK contract

- Baseline verified 2026-08-21 at revision 43: exactly 40 top-level blocks.
- Exactly one 2×4 table: header row plus one product row.
- Exactly two `商品名称（75字符）` blocks and two `商品亮点（125字符）` blocks: one Chinese pair and one English pair. Preserve the fetched template's `标题：` label if it is present; do not remove a live-template label based on an older migration rule.
- Preserve the document title, country/account/specification order, Chinese and English sections, five bullets per language, category/keyword labels, and existing blank-paragraph positions.
- Preserve heading levels and the purple highlight colour `rgba(147,90,246,0.55)` used by the template.
- Do not copy Word's three-row variation skeleton into Feishu.

## EU six-country contract

- Baseline verified 2026-08-21 at revision 16: exactly 104 top-level blocks and one 4×8 table (header, two SKU rows, price row).
- Exactly seven `商品名称（75字符）` blocks and seven `商品亮点（125字符）` blocks: Chinese plus DE/FR/IT/ES/NL/BE. Preserve the fetched template's labels and heading blocks exactly; do not remove `标题：` if it exists in the selected live source.
- Use the six-country canonical document's current full block sequence and language order. The Chinese section must end with its required keyword line before `三、其他`; if the fetched legacy source lacks that line, insert it there and keep every other block in place.
- The table is an 8-column country table: blank, 中文, 德国, 法国, 意大利, 西班牙, 荷兰, 比利时. It has a header row, one row per real SKU, and a price row; do not collapse the red/black SKUs into one cell.
- Preserve the language order: 德语, 法语, 意大利语, 西班牙语, 荷兰语, 比利时语（荷兰语）. The Chinese block has Item Name, Item Highlights, five bullets, and Chinese keywords; each external-language block has category, Item Name, Item Highlights, five bullets, keywords, and the template's blank paragraph.
- Belgium is written in native Belgian Dutch (`nl-BE`) by default. Its actual storefront is `amazon.com.be`; category verification is independent from NL and FR. Keep an observed French category path when requested while preserving Dutch copy.
- Do not copy Word's 5×8 table into Feishu unless the canonical Feishu source itself has that shape.

### EU-only product-manual extension

When the canonical EU template lacks the required Chinese keyword block, insert exactly two normal paragraphs (`关键词：` and the Chinese-only list) before `三、其他`; this is a controlled content extension and not a custom chapter. For a validated final whose launch scope contains EU, including a mixed EU + UK release, the only other allowed structural extension is one `产品说明书：` anchor with exactly one attached final PDF directly below it and before `一、尺寸`. The PDF is the validated six-language EN/DE/IT/FR/ES/NL customer manual described in [eu-product-manual-workflow.md](eu-product-manual-workflow.md). An EU review draft may defer the manual extension while package contents or instructions are unsettled. The PDF is not a research appendix and must not be left at the end of the document.

Do not add either EU extension to UK-only, US-only, or another pure non-EU delivery. When comparing an EU document against its original template, preserve every original block; the controlled exceptions are only the missing Chinese keyword pair and, for a validated final, the correctly placed manual anchor-plus-one-file pair. Check their positions and the file name during live readback.

## US bilingual Feishu contract

The current US route is Feishu-only and uses the user-supplied bilingual parent template above. Baseline fetched 2026-08-22 at revision 7: 42 top-level blocks including the title block, 41 body blocks excluding the title, one 2×4 variation table with a header row and one product row, and six blank paragraphs. Re-fetch before every write because the live source may change.

Preserve this block order and the source's formatting:

1. document title;
2. highlighted `h2` `上架国家：<country>`;
3. `账号：` paragraph and account-value paragraph;
4. highlighted `h3` `尺寸：`;
5. dimension, weight, cost, and lead-time paragraphs;
6. one 2×4 table with `变体 / 中文 / 英文 / 售价`;
7. `h1` `二、中文`;
8. `h3` `标题：`, Chinese `商品名称（75字符）`, Chinese `商品亮点（125字符）`, one blank paragraph;
9. `h3` `五点描述：`, five Chinese bullet paragraphs, one blank paragraph;
10. `h3` `关键词：`, Chinese keyword paragraph;
11. `h1` `三、英语`;
12. `h3` `类目：`, English category paragraph, one blank paragraph;
13. `h3` `标题：`, English `商品名称（75字符）`, English `商品亮点（125字符）`, one blank paragraph;
14. `h3` `五点描述：`, five English bullet paragraphs, one blank paragraph;
15. `h3` `关键词：`, English verified display-keyword paragraph, one final blank paragraph.

The literal `标题：` blocks are part of this live template and must remain. Do not add a research table, Search Terms appendix, QA section, callout, pending-fact chapter, or custom heading. Keep `backend_search_terms` as an internal/upload handoff field; do not print it into the strict template unless the live source explicitly contains such a field. For a single-SKU product, use one real row and do not fabricate extra variants.

## Verification

After writing, fetch the target with `--detail full` and compare against the canonical source:

1. Top-level block type sequence and count.
2. Table count, rows and columns.
3. Heading levels, highlight colours and blank-paragraph positions.
4. Chinese keyword line, language-section order and five-bullet counts. Every final keyword paragraph has 8–15 distinct qualified phrases; run `listing_field_gate.py` against the actual fetched XML and full market ledger. Compare every category to its own current accepted evidence under CATEGORY_SOURCE_AND_SELECTION_GATE_V2; retain reference versus account-selection status internally and explain it accurately in delivery.
5. Exact dual-field pair count and exact label presence/absence as in the fetched source; never impose a migration rule that changes the source template.
6. Absence of research, QA, evidence and Search Terms appendix blocks.
7. For EU, include the required Chinese keyword pair before `三、其他` if absent from the source. A validated EU final also requires the controlled product-manual extension: `产品说明书：`, exactly one attached final PDF, then `一、尺寸`; an EU review draft may defer it while package contents/instructions are unsettled. For pure non-EU scope, neither EU extension is allowed.

If DOCX is also delivered, compare normalized content field by field. Structural differences required by the two canonical templates are allowed; factual or copy differences are not.
