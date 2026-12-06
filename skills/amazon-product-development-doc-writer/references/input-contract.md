# Input Contract

## Short invocation

The user may write only:

`用 $amazon-product-development-doc-writer 老样子做英国站这个产品的开发文档到飞书。`

or:

`老样子做开发文档，产品图、竞品ASIN和利润图见附件，1688链接留空。`

Treat either as authorization to research, draft, create the Feishu document, and verify it.

## Inputs to recover from context

| Input | Source order | Missing behaviour |
|---|---|---|
| Product name and form | latest user text, product preview, supplier images | use a short working name; mark uncertain details `待确认` |
| Marketplace | explicit request, recent thread context | ask only if genuinely ambiguous; never assume US |
| Competitor ASINs | latest request, recent accepted replacements | use the newest corrected ASIN list |
| Product configuration | accepted colour, size, component decisions | do not reopen settled decisions |
| Profit figures | latest profit screenshot | copy exactly and label absent advertising cost |
| Supplier links | user-provided links | leave `1688链接：待补充` |
| Output target | user's Feishu request or established workflow | Feishu is primary; local draft is backup |

## Canonical templates

- Current hand-edited benchmark: `<DEV_DOC_BENCHMARK_URL>`
- Legacy Feishu template: `<LEGACY_DEV_TEMPLATE_URL>`
- Blank section skeleton: `references/blank-development-doc-template.md` (the original company DOCX sample was removed before publishing)

Always read the current hand-edited benchmark before writing. It is the house-style authority: seven numbered chapters, the inline competitor block, seven-image/four-table visual grouping when inputs are available, and a 3,205–4,807 visible-character gate. The older Wiki and DOCX are fallback assets only and must not restore the removed `我们的优势` chapter or the old eight-section rule.
