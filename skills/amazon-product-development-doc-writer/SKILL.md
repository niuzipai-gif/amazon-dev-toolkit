---
name: amazon-product-development-doc-writer
description: Use when creating, rebuilding, revising, or publishing an Amazon product development document, 选品开发文档, 产品开发报告, 竞品开发分析, or when the user says 老样子做开发文档, 按模板做开发文档, or 开发文档到飞书.
---

# Amazon Product Development Doc Writer

Produce an evidence-backed product decision document that matches the user's latest hand-edited Feishu standard. It is a complete development record, not a one-page executive summary and not a generic market report.

## Non-negotiable living standard

- Use the hand-edited benchmark document as the highest-priority house style: `<DEV_DOC_BENCHMARK_URL>`. Re-read its latest revision before changing this contract or drafting a materially different product.
- The benchmark contains **4,006 visible non-whitespace characters**. Final documents must contain **3,205–4,807 visible characters** (80%–120% of the benchmark). This is a hard completion gate, not a target that may be waived for convenience.
- Use seven numbered chapters in this order: `一、发现过程`、`二、销量好的原因`、`三、核心关键词`、`四、所在的类目`、`五、我们怎么做`、`六、利润分析`、`七、供应商选择`. Keep the unnumbered `竞品分析` inside chapter two. Do not recreate the removed `我们的优势` chapter; integrate advantages into the discovery, competitor, and product-plan logic.
- Preserve the benchmark's visual argument when source material exists: three competitor images, three matching highlighted judgements, competitor table, keyword table, product preview and component table, profit image and table, and supplier images beside their paragraphs. The benchmark has seven images and four decision tables.
- Do not replace the full document with a shorter boss brief. If the user asks for a summary, provide it separately while preserving the development document.

Read [references/development-doc-contract.md](references/development-doc-contract.md) before drafting or materially revising a document.

## Writing rules

- Write in direct Chinese from the product developer's point of view. Preserve the user's discovery route, corrections, product choices, and blunt judgement; remove repetition, not reasoning.
- Use bold only for the product decision, the opportunity gap, or another sentence the boss must see. Do not bold whole paragraphs.
- Each numbered chapter needs at least two complete, topic-relevant sentences, but total document depth and evidence coverage are more important than equal chapter length. Category and profit chapters may be short; competitor, keyword, and product-plan chapters carry most of the detail.
- Keep all decision-changing evidence: exact product form, marketplace, recent listing proof, price/rating, sales or rank signal, keyword demand, component plan, profit inputs, supplier facts, and unresolved boundaries. Do not collapse a competitor row to one metric.
- Mark unavailable evidence `待验证` or missing supplier links `待补充`. Do not hide uncertainty, but do not add long generic risk essays.
- Keep evidence and interpretation together. State what an ASIN proves and what it cannot prove; adjacent products never become direct sales proof for the final product.
- 开发文档正文不放“测试项｜必须确认｜不通过怎么办”表格、样品验收清单、失败处置表或改成段落的同类检查流程。“我们怎么做”写具体产品方案、规格、组件、差异化及包装；测试方法、验收标准和失败处置留在内部工作记录，只有用户另行明确要求专项验收方案时才单独交付。事实或成本缺口仍在对应字段简短标注，不编造已验证结论；项目进度以用户确认的实际状态为准，不自动追加暂停量产或先验收再下大货的固定结尾。

**REQUIRED SUB-SKILLS:** Use `sellersprite-skills` for Amazon evidence and `lark-doc` for Feishu delivery. Use `documents:documents` only when a local DOCX is requested or required as backup.

## 文档库交付位置（MY_LIBRARY_DELIVERY_V1）

- 新建开发文档必须直接创建到用户的“我的文档库”（个人 Wiki `my_library`）根节点；不得先在默认 Drive 根目录、临时位置或其他知识库创建后再让用户手动转移。
- 创建前以 user 身份解析 `my_library` 的真实 `space_id`，仅用于本次回读比对，不得硬编码用户专属数字。创建时必须显式使用 `lark-cli docs +create --as user --parent-position my_library`。
- 默认不根据同名上架文档、历史目录或推测自动嵌套。只有用户明确指定父 Wiki 节点时才改用该父级；已有文档修订必须原地完成，不得复制、重建或移动。
- 创建后用 `docs +fetch` 回读正文，再用 `lark-cli wiki +node-get --as user --node-token <docx_token> --obj-type docx` 验证：`space_id` 等于本次解析的“我的文档库”，默认根节点的 `parent_node_token` 为空且标题精确匹配。位置创建或回读失败时停止报告，不得退回到默认 Drive 根目录。

## Existing-document keyword edits

When the user requests only keyword/advertising changes, fetch the latest target,
reuse valid same-market evidence, and preserve its existing chapter structure,
images, tables, product facts and other countries. Do not force a five-section
document into this skill's seven-section new-document contract or rewrite it to
meet a whole-document character target. Validate the changed keyword logic and
the protected blocks after readback; this does not certify the whole document.
Keep four roles explicit, with the source, intent and decisive reason beside
the word; do not copy the complete research pool into the body.

## Input handling

Use the current conversation and attachments first. Do not ask the user to repeat confirmed product choices, colours, dimensions, ASINs, supplier facts, profit figures, or target marketplace. User-confirmed facts override image inference; verify only fields that remain unconfirmed.

Minimum workable brief: target marketplace, product concept or images, competitor ASINs, and a profit screenshot when profit is evaluated. Missing optional supplier links stay `待补充`.

Read [references/input-contract.md](references/input-contract.md) for source priority and invocation defaults.

## 评论证据门（REVIEW_EVIDENCE_GATE_V1）

仅当竞品痛点、买家预期、改良方案、退货预防或产品页信息优先级以评论为依据时，调用 `amazon-review-evidence-analysis` 并遵循其消费者接入合同。先声明站点、ASIN、父子体/变体范围、星级、来源、请求与实际条数和 `collection_status`；将 `SAMPLED`、`PAGE_LIMITED`、`BLOCKED` 写成边界，而非“主要原因”。

竞品评论不能成为本品事实；本品声明仍须由已确认的产品事实、测试或品牌确认支持。评论证据只能形成可测试的改良假设或样品停止条件，不能替代新品簇、同形态竞争、利润、合规/IP 或发布门禁。

## Workflow

1. Lock the marketplace and research month. Never use another marketplace as proof for the target site.
2. Read the latest benchmark document and inspect the current conversation before research. For an existing-document edit, reuse confirmed evidence and do not rerun completed research without a real gap.
3. Build a fact ledger separating user-confirmed facts, visible supplier facts, live Amazon facts, SellerSprite estimates, and pending items.
4. Verify each competitor to the complete table fields: role, listing date/age, price/rating, sales/rank signal, product fact, and project conclusion. Preserve conflicts as `待验证`.
5. Research one comparable SellerSprite month for the target marketplace. For new or not-yet-finalized products, read [新品关键词决策规则 V2](../sellersprite-skills/references/new-product-keyword-strategy.md): verify the main buying task against independent same-form competitors and local search results; separate launch-priority candidates, exploration, page-only coverage and exclusions. Keep accessory demand separate from the complete product. Missing own-ad reports do not block prelaunch research; metrics and bids remain unproven where unavailable. A request to improve future methods does not authorize revisiting historical products.
6. Draft only the seven fixed chapters. Follow [references/development-doc-contract.md](references/development-doc-contract.md) and [references/research-contract.md](references/research-contract.md).
7. Build the visual sequence in the benchmark order. When revising an existing Feishu document, preserve and move existing resource blocks instead of re-uploading them.
8. Run the validator before publication:

```powershell
python scripts/validate_development_doc.py <draft.md|html|xml|docx> --marketplace US
```

9. 对新文档，直接用 `docs +create --as user --parent-position my_library` 发布到“我的文档库”根节点；除非用户明确指定父 Wiki 节点，不得先建到别处再移动。既有文档按用户指定原地修订。回读整篇正文和 Wiki 位置，验证目标国家行、七章、内嵌竞品块、ASIN、链接、四组决策表、图片位置、3,205–4,807 字符门槛以及 `my_library` 的 `space_id`/父级。

## Completion gate

Do not claim completion until the validator passes, Feishu readback proves the final blocks and length exist, and the Wiki readback for any new document proves it is in “我的文档库”. Keep research scratch files, source dumps, and QA notes outside the development document.
