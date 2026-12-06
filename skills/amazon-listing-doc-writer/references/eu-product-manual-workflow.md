# EU product-manual workflow

## Scope gate

This is an EU-only final-delivery requirement. Inspect the current listing's actual launch-country field immediately before creating an artifact. For a review draft whose package contents or instructions are not yet stable, defer both the manual PDF and its anchor/attachment until those facts are ready; this does not block the listing draft. A validated EU final must include the manual exactly as specified below.

| Actual launch scope | Manual action |
|---|---|
| One or more EU marketplaces/countries — review draft | If package contents or instructions are unsettled, defer the manual and its anchor/attachment; this does not block the listing draft. |
| One or more EU marketplaces/countries — validated final | Required: create exactly one final six-language PDF and attach it in the listing document. |
| Mixed EU + UK | Required: treat this exactly like EU scope; UK does not remove the manual requirement. |
| UK-only, US-only, or another pure non-EU scope | Forbidden: do not create a manual, anchor, or attachment. |
| Ambiguous/incomplete country scope | Stop and resolve the scope before drafting or attaching anything. |

## Required manual content

Build one customer-facing PDF in this fixed language order: **English, German, Italian, French, Spanish, Dutch**. Use a clear language label and separate section/page for each language. Each language must include, at minimum:

1. Product introduction;
2. Package contents;
3. Use instructions and safety notes.

Care, storage, disposal, troubleshooting, and confirmed technical details may be added where useful. Use the current product title, five bullets, packaging list, dimensions/specifications, and the confirmed fact ledger as the only product truth. Resolve a source conflict before producing the PDF.

Never invent material, dimensions, compatibility, performance, certifications, warranties, manufacturer/importer/EU responsible-person details, contact details, or included pieces. Do not copy a claim from a competitor, a similar SKU, or a different language block. When traceability details are absent, omit them rather than substituting placeholders as fact.

## Filename contract

The live Feishu listing-document title is the only manual naming source. Remove exactly one terminal `-上架文档` or `—上架文档` suffix from that title, then append `说明书.pdf`. For example, `幸运狗鱼钥匙扣—上架文档` becomes `幸运狗鱼钥匙扣说明书.pdf`.

Use that exact filename in all three places: the local final PDF, the Drive file title, and the visible Feishu `<source name>`. Do not add a brand, marketplace, language, date, version, status, `manual`, or other suffix. Re-fetch the current listing title immediately before naming; do not infer a shorter or translated product name.

When correcting an existing attachment, rename the underlying Drive file and update the one visible attachment resource to the same target filename. Preserve exactly one attachment under `产品说明书：`; do not append a second resource merely to change its name.

## PDF production and QA

Use the applicable PDF skill and bundled runtime. Generate the final PDF in the task's `output/pdf/` folder, then verify it before upload:

1. Extract text to confirm all six language labels and all required content groups are present;
2. inspect PDF metadata/page count and ensure it is readable and unencrypted;
3. render every page and visually check for clipped, overlapping, missing-glyph, or blank content;
4. preserve the final, validated title-derived PDF filename for Feishu readback.

Do not mark the listing complete if the PDF cannot be generated, validated, or attached.

## Feishu placement and live readback

The permitted EU-only product-manual extension is exactly one visible `产品说明书：` anchor and exactly one attached final PDF directly below it, before `一、尺寸`. It belongs after the launch/variant table shown by the live EU listing, not at the document end.

1. Fetch the live target with `--detail full` and identify the current `产品说明书：` and `一、尺寸` block IDs. If the anchor is missing in an EU-target document, insert the anchor in that position while preserving all unrelated live blocks.
2. Insert the local final file with `lark-cli docs +media-insert --type file`; this appends a new resource block.
3. Use `lark-cli docs +update --command block_move_after` to move that newly created resource block directly after the `产品说明书：` anchor. Do not use a generic append as a substitute for correct placement.
4. Fetch the live document again with `--detail full` and confirm that the anchor, one PDF resource block whose visible name exactly matches the Drive title and local `<简短产品名>说明书.pdf`, and `一、尺寸` occur in this exact order. Confirm unrelated listing text and table shape remain intact.

For mixed EU + UK documents, the manual still follows the EU-only placement rule. For UK-only, US-only, or other pure non-EU documents, do not introduce this anchor, attachment, or placement exception.
