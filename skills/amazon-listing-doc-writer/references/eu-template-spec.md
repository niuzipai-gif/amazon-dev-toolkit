# Immutable EU Word template specification

Authoritative asset: `../assets/sample-eu-listing-template.docx`

- `template_id`: `eu`
- SHA-256: `A4041546030BD2A9E2029A7EE3E8861FE81E6833F452CA1F5FCA1D946F39CDF9`
- Text-blanked shape fingerprint: `2F43D513693AD09B5D37645407F61418CFF9C36FACF8139EBD41BA560A26D6C4`
- A4 portrait: 11905 × 16840 twips
- CJK font 等线; Latin font Arial
- Body 11 pt, 1.2 line spacing, 6 pt before/after
- Main title 26 pt bold; `上架国家` 16 pt and `尺寸` 15 pt with purple `935af6`
- Major headings `二、中文` and `三、其他`: 18 pt bold
- Language headings: 16 pt bold

## Exact body and table

The body is `9 paragraphs -> 1 table -> 83 paragraphs -> sectPr`, with 92 top-level paragraphs and one 5×8 fixed-layout table.

Before the table:

1. document title
2. `上架国家：欧盟`
3. `账号：`
4. account value
5. `尺寸：`
6. dimensions
7. weight
8. cost
9. lead time

The table is exactly:

- Header: blank, 中文, 德国, 法国, 意大利, 西班牙, 荷兰, 比利时
- Three variation rows: label + Chinese + DE/FR/IT/ES/NL/BE localized names
- Price row: 售价, blank, then DE/FR/IT/ES/NL/BE country prices
- Fixed grid widths: `700 / 850 / 1100 / 1200 / 1000 / 1000 / 1000 / 1000 dxa`

After the table:

- Paragraphs 9–17: `二、中文`, `商品名称（75字符）`, `商品亮点（125字符）`, `五点描述：`, exactly five Chinese bullets
- Paragraph 18: `三、其他`
- German paragraphs 19–31: language heading; category label and category on separate lines; Item Name; Item Highlights; exactly five bullets; keywords
- French paragraphs 32–43
- Italian paragraphs 44–55
- Spanish paragraphs 56–67
- Dutch paragraphs 68–79
- Belgian Dutch paragraphs 80–91; label is `比利时语（荷兰语）`

French, Italian, Spanish, Dutch, and Belgian Dutch keep their category label and path in the same paragraph. Every external-language bullet remains one normal-format run, matching the mother document.

## Data rules: review draft vs final

- `marketplace` canonicalizes to `欧盟`; EU is a document bundle, not a single SellerSprite marketplace.
- `locales` must contain exactly `de`, `fr`, `it`, `es`, `nl`, and `be`.
- Chinese and each locale must contain its own `item_name` (maximum 75 characters) and `item_highlights` (maximum 125 characters).
- Each locale needs its own category and five native bullets. A review draft may leave the keyword paragraph empty for any locale without qualified country-specific SellerSprite evidence or the permitted Google Trends shortfall verification; never fill it with candidate-unverified terms or another country's metrics.
- `prices` must contain a positive plain EUR amount for all six country locales for a validated final; omit currency symbols because the table already represents EU country pricing. In a review draft, fill only prices explicitly supplied for those countries and leave the other cells empty instead of copying or estimating a price.
- Internal preparation fields may say `待确认` or identify a user-provided estimate as a model value. Do not put pending facts or disclaimers in Item Name, Item Highlights, or bullets.
- Draft completeness does not imply final readiness. Use the delivery handoff to name `待事实确认`, `待流量验证`, or `待合规验证`; keep status and QA notes out of the fixed template body.
- Fewer than three variants use one complete unused row: `不适用 | 不适用 | N/A | N/A | N/A | N/A | N/A`.
- More than three variants is a template-boundary blocker.

Only existing `w:t` values may change. The validator locks the template SHA, full package member set, every immutable package part, body/table shape, and semantic equality against the exact JSON.

The sample content in the supplied mother document is not product truth: its header says `14×14×3.7 cm` while several sample bullets say `14×14×3.5 cm`, and one sample French variation is truncated. Replace all sample text from the confirmed fact ledger and enforce one verified dimension across Chinese and all six country languages.

## Category and keyword final gate

Apply [category-keyword-gates.md](category-keyword-gates.md). Each external-language block requires fresh `category_evidence` from its own storefront and 8–15 selected qualified display phrases, with `keyword_evidence` and `keyword_shortfall` source records. UK Chinese keywords also contain 8–15 phrases. Backend Search Terms always obey at most 249 UTF-8 bytes or a stricter live field limit, even when the configured limit is null. These evidence fields stay in JSON/working context and are not printed into the immutable template. Insufficient evidence/count means review draft, never a passing final.

Bundled input examples illustrate field shapes and sample selections within the 8–15 range only. Their `category_evidence.front_end_status` is deliberately `not_checked`; sample terms have no traffic proof and their keyword-evidence metrics/timestamps are deliberately null. Replace them with current product/site evidence before validation. Never reuse examples as verified research.
