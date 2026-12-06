# Development Document Contract

## Benchmark and length

The current authority is the user's hand-edited Feishu document:

`<DEV_DOC_BENCHMARK_URL>`

Its latest accepted form contains 4,006 visible non-whitespace characters, seven numbered chapters, seven images, and four decision tables. A finished development document must contain 3,205–4,807 visible characters. Count with `scripts/validate_development_doc.py`; do not estimate length by page count or raw XML size.

## Fixed structure

Put `目标国家：<站点>` at the top in a highlighted callout. Use these numbered headings exactly once and in this order:

1. `一、发现过程`
2. `二、销量好的原因`
3. `三、核心关键词`
4. `四、所在的类目`
5. `五、我们怎么做`
6. `六、利润分析`
7. `七、供应商选择`

Place one unnumbered `竞品分析` heading inside chapter two, after the screenshot judgements and SellerSprite demand paragraph. Do not add `我们的优势`; place advantages beside the evidence that proves them. Put cautions and pending checks in the relevant chapter instead of adding risk, conclusion, or source chapters.

## Writing density and tone

- Write direct Chinese in the user's product-development voice: what was first found, what looked weak or promising, what was combined, and why the final product was chosen.
- Keep the reasoning chain but remove duplicated explanations. A table should hold dense facts; the surrounding prose should state the decision, not restate every cell.
- Each numbered chapter must contain at least two complete, heading-relevant sentences. Chapter lengths are intentionally uneven: chapter two, chapter three, and chapter five carry most detail; category and profit may be concise.
- Bold the final product judgement, the opportunity gap, and at most a few decisive conclusions. Do not bold long paragraphs.
- Preserve exact figures and user-confirmed choices. Use `待验证` and `待补充` only for genuinely unresolved fields.

## Section requirements

### 一、发现过程

Use three to five short paragraphs. Start with the original product and its weakness, continue with the newer product/theme evidence, and state the combination decision in the user's voice. Bold the final positioning sentence. Place the three numbered competitor screenshots in one grid, then end with one or two short statements defining the market gap and the selling logic being borrowed.

### 二、销量好的原因

Place one highlighted callout per competitor screenshot. Each callout says what that ASIN proves and, when needed, what it does not prove. Follow with one compact SellerSprite paragraph containing the decisive marketplace/month data; a short label such as `卖家精灵的数据描述（可看可不看）` is acceptable.

Add the unnumbered `竞品分析` heading and go directly into the comparison table. Use the six benchmark columns:

`ASIN / 角色 | 上架时间 | 价格 / 评分 | 销量 / 排名 | 产品事实 | 对本项目的结论`

Keep one row per ASIN. Do not reduce a row to one metric and do not add a second prose summary that repeats the table.

### 三、核心关键词

Open with one compact paragraph defining marketplace, month, core function intent, theme intent, and mismatch control. Use the table:

`词 | 月搜索量 | 购买率 | 用法`

For a scoped edit, retain the existing table layout and replace only authorized keyword/usage content; do not rebuild surrounding sections. Separate the original query from natural copy and the research pool from the first enabled test. Normally retain four to seven decision-relevant terms; do not fill every role merely to reach a count. Use the `用法` column to distinguish priority launch candidates, bounded exploration, page-only coverage and exclusions. Follow [新品关键词决策规则 V2](../../sellersprite-skills/references/new-product-keyword-strategy.md): a core candidate needs product-fit, target-market demand support and a checked buying intent; large accessory/gift demand alone cannot qualify it. Keep irrelevant terms outside the accepted pool and label any retained counterexample as excluded. After the table, give one title skeleton paragraph and one concise ad-group action paragraph, with the primary intent and known gaps. No own-ad report is needed to propose prelaunch hypotheses; do not invent CVR, profitable bids or orders. Detailed evidence and learning plans stay in internal records.

### 四、所在的类目

Give the recommended category path and Best Sellers link. Explain the choice in one additional sentence only when components could pull the product into another category. Add a category/keyword-search screenshot or a precise placeholder when it is part of the evidence; do not expand this chapter with generic category theory.

### 五、我们怎么做

Use three concise paragraphs for the final SKU, buyer-facing information hierarchy, price, and instruction/packaging requirement. Insert the user's product-main-image preview, then use the component table:

`组件 | 已确定方案 | 开发要求 / 边界`

List every included component, colour/order choice, card, and packaging line that changes sourcing or customer understanding. Materials, compatibility, memory, drivers, certifications, and durability remain unclaimed until confirmed.

Do not add test/acceptance/failure-response tables, sampling checklists, or equivalent step-by-step paragraphs to the development document. Keep test methods and acceptance procedures in internal working notes; provide a separate acceptance plan only when the user explicitly requests one. Preserve concise unresolved fact labels and the user's actual project status; do not append a generic production-stop instruction.

### 六、利润分析

Insert the original profit screenshot and use a compact table for price, purchase and head freight, commission and FBA, net profit and margin, ROI, package size, and weight. Copy screenshot values exactly. Add at most one short sensitivity callout for excluded advertising, promotion, or return costs; do not bury the table under several explanatory paragraphs.

### 七、供应商选择

Use one supplier/component paragraph per source and keep its image nearby. Preserve provided Douyin, 1688, or other supplier links exactly; write `链接：待补充` when absent. Explain price, visible product facts, and only the unresolved fields that can change production or claims. Keep sampling and acceptance checklists outside this document, even when sampling remains unresolved; provide them separately only on explicit request.

## Visual contract

When all standard inputs are available, preserve this seven-image/four-table sequence:

1. Three competitor screenshots in the discovery grid.
2. Competitor table after the three matching callouts.
3. Keyword table in chapter three.
4. Product preview and component table in chapter five.
5. Profit screenshot and profit table in chapter six.
6. Supplier images beside their paragraphs in chapter seven.

If media is unavailable, use one grey centred placeholder naming the exact missing image. Keep research dumps, source lists, QA notes, and discarded alternatives outside the final document.
