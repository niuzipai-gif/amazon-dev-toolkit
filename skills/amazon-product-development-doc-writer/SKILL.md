---
name: amazon-product-development-doc-writer
description: "用于明确要求完整七章开发档案、深度调研记录或更新已有完整版飞书开发文档。普通简版开发文档交给 amazon-product-development-doc-writer-lite。"
---

# Amazon Product Development Doc Writer

## 执行前先看模式

按当前项目规则读取项目根的 toolkit.local.json。默认 training。缺配置、模式无效或用户要求演练时，只用题给资料和本地文件，禁用网页、外部接口、付费、消息和线上写入。缺证据标待核，不能假装已查或交付定稿。下文在线步骤仅供明确选择 business 的正式任务。个人配置只用于解析环境，不代表授权。收费先列数量和预计消耗等确认，不碰采购车、不外传内部资料。浏览器按项目规则使用本人已有登录态，遇验证即停。

Produce an evidence-backed product decision document that matches the user's latest hand-edited Feishu standard. It is a complete development record, not a one-page executive summary and not a generic market report.

## 立项前复核

按 amazon-patent-check 核目标站点、外观与商标。在第五章引用结论与证据，不增设章节。高风险停止或改设计，未覆盖、检索受阻或状态未核标证据不足，禁止定稿放行。第六章区分无广告基线与经营情景，按实际站点、类目、包装和可卖价测算。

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

## 文档库交付位置（MY_LIBRARY_DELIVERY_V3，2026-12-14 改）

用户 2026-12-14 明确的新归档习惯：**这台电脑产出的所有开发文档和上架文档统一归到「{{你的飞书归档分组名}}」父页面下，不放在 my_library 根节点，也不再放旧的「{{你的旧飞书分组名}}」**（旧 V1 根节点、V2 {{你的公司名}}分组都已作废）。上架文档同分组，规则见 `amazon-listing-doc-writer` 的 V3。

- 新建开发文档必须创建到用户“我的文档库”（个人 Wiki `my_library`）里的 **「{{你的飞书归档分组名}}」父页面**下，作为它的子节点；不得建在 my_library 根节点、默认 Drive 根目录、旧的{{你的公司名}}分组或其他知识库，也不得让用户手动转移。
- 父页面 token 每次创建前动态解析，不硬编码：`lark-cli wiki +node-list --space-id my_library --as user`，从返回节点里按标题精确匹配 `{{你的飞书归档分组名}}` 取其 `node_token`。同名节点多于一个时，取 `space_id` 为当前 my_library 的那个，并在回读时报告用了哪个。
- 创建命令用父 token：`lark-cli docs +create --as user --parent-token <父页面node_token>`，不要再带 `--parent-position my_library`（两者互斥）。创建前仍以 user 身份解析 `my_library` 的真实 `space_id` 用于回读校验，但不得把 `space_id` 或父页面 token 硬编码进 skill。
- 未经用户明确指定别的父页面，一律用「{{你的飞书归档分组名}}」；用户明确给出另一个父 Wiki 节点时才用该节点，并在回读时按用户指定的父级验收。
- 已有文档的定点修改只原地更新；本规则不要求把历史文档批量搬迁，除非用户在本次任务里明确要求归位。需要归位时用 `lark-cli wiki +move --as user --node-token <node_token> --target-parent-token <父页面node_token>`（移动只改位置不动正文）。
- 创建后除正文回读外，必须用 `lark-cli wiki +node-get --as user --node-token <docx_token> --obj-type docx` 回读位置：`space_id` 必须等于本次解析的 my_library 真实 `space_id`，`parent_node_token` 必须等于本次解析的「{{你的飞书归档分组名}}」`node_token`（或用户明确指定的父节点），标题必须精确匹配。创建或位置回读失败时停止报告，不得退回到根节点或旧的{{你的公司名}}分组。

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

9. 对新文档，先用 `wiki +node-list --space-id my_library` 动态解析「{{你的飞书归档分组名}}」父节点 token，再用 `docs +create --as user --parent-token <父节点token>` 发布到该父页面下（MY_LIBRARY_DELIVERY_V3，不是根节点、不是旧的{{你的公司名}}分组）；除非用户明确指定别的父 Wiki 节点。既有文档按用户指定原地修订。回读整篇正文和 Wiki 位置，验证目标国家行、七章、内嵌竞品块、ASIN、链接、四组决策表、图片位置、3,205–4,807 字符门槛，以及 `space_id` 与 `parent_node_token` 等于本次解析的 my_library / 父节点（不是根节点空值）。

## Completion gate

Do not claim completion until the validator passes, Feishu readback proves the final blocks and length exist, and the Wiki readback for any new document proves it is under the「{{你的飞书归档分组名}}」parent node in “我的文档库”（`parent_node_token` 非空且等于本次解析的父节点 token，MY_LIBRARY_DELIVERY_V3）. Keep research scratch files, source dumps, and QA notes outside the development document.
