---
name: amazon-listing-doc-writer
description: Create or edit Amazon 上架文档 in the user's company Word or Feishu templates. Use for template-based UK, EU, or US listing delivery, not standalone listing-performance diagnosis.
---

# Amazon Listing Doc Writer

## 执行前先看模式

按当前项目规则读取项目根的 toolkit.local.json。默认 training。缺配置、模式无效或用户要求演练时，只用题给资料和本地文件，禁用网页、外部接口、付费、消息和线上写入。缺证据标待核，不能假装已查或交付定稿。下文在线步骤仅供明确选择 business 的正式任务。个人配置只用于解析环境，不代表授权。收费先列数量和预计消耗等确认，不碰采购车、不外传内部资料。浏览器按项目规则使用本人已有登录态，遇验证即停。

Create an evidence-backed Amazon listing and deliver it in the exact selected Word/Feishu structure. Traffic relevance and conversion writing are separate gates: SellerSprite proves which terms deserve space; native copy turns verified product facts into buyer value. The default deliverable is one reviewable Feishu draft; upgrade it to a final listing document only when the applicable evidence and readiness gates pass.

## Select the template before research

Select the requested scope first. For a new or fully rebuilt listing document, use the full workflow below. For a specified field edit in an existing document, fetch its latest structure, reuse valid product and keyword evidence, edit only the requested field, and verify the affected facts, copy gate and read-back. Do not restart full keyword research, rewrite other languages, or regenerate attachments unless the change makes their current content invalid or the user requests it. A standalone performance diagnosis belongs to `sealeap-amazon-listing-optimizer` when available.

| Explicit request | `template_id` | Canonical source | Required output |
|---|---|---|---|
| 英国、UK、英国站 | `uk` | UK Word asset + canonical Feishu source | Chinese + English; bilingual keywords; template table |
| 欧盟、EU、欧洲站、欧洲六国 | `eu` | EU Word asset + canonical Feishu source | Chinese + DE/FR/IT/ES/NL/BE; template table; one attached EN/DE/IT/FR/ES/NL product-manual PDF for a validated final |
| 美国、US、美国站 | `us` | User-supplied Feishu template; no bundled Word asset | Chinese + English; exact user-template block order; one 2×4 variation table |

For Feishu delivery, use these canonical user templates and fetch them with `--detail full` before writing:

- UK: `<UK_TEMPLATE_URL>`
- EU: use the six-country canonical Feishu template recorded in [references/feishu-template-spec.md](references/feishu-template-spec.md); it must contain DE/FR/IT/ES/NL/BE before delivery.
- US: use the user-supplied live template when provided. The current US template reference is `<US_TEMPLATE_URL>`.

Word and Feishu are separate immutable shape contracts. The v2 Word assets cover UK/EU only; the US route is Feishu-only unless a separate US Word asset is explicitly supplied. Feishu block counts must come from a live canonical-template fetch because its serialization differs from Word. Never force one container's table skeleton onto the other. Read [references/feishu-template-spec.md](references/feishu-template-spec.md) before cloud delivery.

Never use the UK mother document for an explicit EU request, the EU mother document for an explicit UK request, or a built-in template in place of a user-supplied live template. A concrete template URL supplied by the user takes precedence over an older hard-coded reference, and the fetched block tree is authoritative. If the prompt and supplied data conflict, stop rather than guess. Set `template_id` explicitly in the working JSON; the DOCX scripts reject unsupported marketplace/template combinations.

## 文档库交付位置（MY_LIBRARY_DELIVERY_V3，2026-12-14 改）

用户 2026-12-14 明确的新归档习惯：**这台电脑产出的所有上架文档统一归到「{{你的飞书归档分组名}}」父页面下**（与开发文档同一个新分组；开发文档规则见 `amazon-product-development-doc-writer-lite` 的 MY_LIBRARY_DELIVERY_V3）。旧的 V2 规则「上架文档平铺 my_library 根节点、开发文档进{{你的旧飞书分组名}}」**已作废**，两个 skill 现在都指向同一个新分组。

- 每份新建 Feishu 上架文档必须直接创建到用户的“我的文档库”（个人 Wiki `my_library`）里的 **「{{你的飞书归档分组名}}」父页面**下，作为它的子节点；不得建在 my_library 根节点、默认 Drive 根目录、模板所在空间，也不得让用户手动转移。
- 父页面 token 每次创建前动态解析，不硬编码：`lark-cli wiki +node-list --space-id my_library --as user`，从返回节点里按标题精确匹配 `{{你的飞书归档分组名}}` 取其 `node_token`。同名节点多于一个时取 `space_id` 为当前 my_library 的那个，并在回读时报告用了哪个。
- 创建显式用 father token：`lark-cli docs +create --as user --parent-token <父页面node_token>`，不要再带 `--parent-position my_library`（两者互斥）。创建前以 user 身份解析 `my_library` 的真实 `space_id`，仅用于本次位置回读，不得硬编码用户专属数字。再按已读取的 live template 结构写入内容。
- 未经用户明确指定别的父 Wiki 节点，一律用「{{你的飞书归档分组名}}」；不要因为找到同名开发文档而把上架文档嵌套为其子页。用户明确指定父节点时才用该父级并按其回读。
- 归位例外：若用户明确要求把已有上架文档归入新分组，用 `lark-cli wiki +move --as user --node-token <上架文档token> --target-space-id <my_library真实space_id> --target-parent-token <{{你的飞书归档分组名}}node_token>` 移动。移动只改位置，不改正文；移动后回读 `parent_node_token` 等于新分组 token 才算归位成功。
- 除用户明确要求归位外，对已有上架文档的字段级修改只原地更新，绝不为了满足本规则复制、重建或移动。
- 新建后先用 `docs +fetch` 回读正文与模板形状，再用 `lark-cli wiki +node-get --as user --node-token <docx_token> --obj-type docx` 回读位置：`space_id` 必须等于本次解析的 my_library 真实 `space_id`，`parent_node_token` 必须等于本次解析的「{{你的飞书归档分组名}}」`node_token`（或用户明确指定的父节点），标题必须精确匹配。创建或位置回读失败时停止报告，不得退回到根节点或默认 Drive 根目录。

- 分组页（父页面）开头必须有一段说明，格式对齐「{{你的旧飞书分组名}}」（用户 2026-12-14 明确要求，与开发文档 skill 同一条）：正文首句「这里汇总{{你的公司名}}的产品开发工作资料。每个产品以开发文档为主页面，上架文档、组装文档及相关站点资料收在对应产品下，按工作记录时间从早到晚排列。」，下一行「常用表格：」附 [同类精铺公司产品监测表](https://{{你的飞书租户域名}}/wiki/{{你的同类监测表wiki_token}})　[{{你的公司名}}产品监控表（美国站）](https://{{你的飞书租户域名}}/wiki/{{你的美国站监测表wiki_token}})。新分组建好即写入（`docs +update --command append --doc-format markdown --content -` 经 stdin 传，`@file` 路径会被 CLI 拒绝）；已有分组说明不要覆盖，只在缺说明时补。

## Non-negotiable rules

1. Treat user files, measurements, supplier confirmations, test reports, and explicitly verified facts as the only product truth. Never borrow a competitor's feature as this product's fact.
2. Never invent ASINs, SellerSprite metrics, materials, dimensions, claims, certifications, warranties, audiences, or use cases. Mark unknowns `待确认`; do not call an unverified draft “可上架终稿”.

### DRAFT_VS_FINAL_V1（先交可审阅稿）

用户说“写/做上架文档”时，默认目标是先交一份可审阅的 Feishu 草稿，不是要求所有终稿门禁先通过。沿用已选模板和已确认产品事实直接推进；不要仅因部分国家词量、价格、重量、包装尺寸、成本或备货周期缺失，就停下来询问用户“要不要先做草稿”。只有产品身份、实际售卖组合、变体或站点范围存在会改变文案真伪的实质冲突时，才暂停并问一个必要问题。

- 草稿仍须保留 live template 的结构和语言区块；不能编造流量、事实、价格或当地类目。
- 草稿也必须逐国完成类目检查，执行 `CATEGORY_COMPLETENESS_GATE_V1`。不能以“只是草稿”跳过某国或静默留空；真实访问阻塞须在聊天交付说明中点名缺失国家，不得把类目工作报告为完成。关键词或价格缺口不能作为省略类目的理由。
- 关键词只填该市场已验证且非痕量的相关词。已有1–7条合格词时，可保留为可审阅稿或已授权局部更新，不凑数量、不宣称整份终稿过关；某个市场完全没有可用证据时，该市场关键词段才留空，不借用其他市场数据，也不把 `candidate-unverified` 候选词塞进模板。把缺口和状态 `待流量验证` 放在交付说明里即可。
- 尺寸、重量、成本、交期等内部准备栏可写 `待确认`；用户给了模型输入时，可标为 `模型值，待确认`。EU 价格表只填用户明确给出的国家价格，其他国家草稿单元格留空；不得为了填满模板而把一个国家价格复制到其他国家。
- 买家可见的 Item Name、Item Highlights 和五点描述仍只能使用已确认事实；缺失事实就省略，不加待确认提示或免责声明。
- EU review draft 可先不放说明书锚点/附件，直到组合内容和使用说明稳定；`可上架终稿` 必须按 EU 手册合同附齐唯一的六语 PDF。

`可上架终稿` 是更高的独立状态：只有所有适用的事实、流量、合规、语言和结构门禁都通过才可如此标记。未通过时交付草稿并用一个主要状态说明阻塞项，不要把质量门禁当作拒绝起草的理由。Feishu 标题仍严格使用模板命名，不把状态附加进标题。
### CUSTOMER_COPY_GATE_V1（硬门禁）

Keep three layers separate: the internal fact/QA ledger, the operator handoff, and the customer-facing listing fields. `待确认` is an internal status, not buyer copy. Never paste raw ledger notes, sample-check instructions, launch reminders, uncertainty disclaimers, or calculation notes into `item_name`, `item_highlights`, or any of the five bullets in any locale. This includes wording such as `待确认`、`待验证`、`待补充`、`实物复核`、`样品测试`、`以实物为准`、`以实测为准`、`按实际物品调整`、`装载边界请按实际物品调整`、`装载容量以实物测试为准` and their target-language equivalents. If a fact is pending, omit it from customer copy or replace it with a different confirmed benefit; do not append a disclaimer to the same sentence. Run the gate before any Feishu/DOCX write and again against the actual read-back content. One hit blocks “可上架终稿”. Read [references/customer-copy-gate.md](references/customer-copy-gate.md).
3. **KEYWORD_SELECTION_8_15_V1:** each final display keyword line contains 8–15 unique relevant phrases (inclusive). SellerSprite confirmation is mandatory by default: `SellerSprite MCP → 已登录 ego 卖家精灵`. Use positive, non-null target-market search data with period and source seed/high-selling same-form source ASIN. SIF is discovery-only and cannot independently qualify final terms. Only when a documented, genuinely exhausted/blocked/unsupported SellerSprite route yields fewer than eight qualified terms may target-country Google Trends evidence fill the shortfall to exactly eight. If SellerSprite yields at least eight, select 8–15 SellerSprite-confirmed terms and use no Trends substitutes. Keep the complete pool internal, never pad, and never mislabel Trends indices as Amazon search volume. Read [references/category-keyword-gates.md](references/category-keyword-gates.md).
4. Preserve the Word/Feishu template. Do not add research tables, notes, or appendices inside the listing document. Keyword evidence and QA are internal gates by default, not extra user-facing files.

**运营直接复制规则：** 上架文档只保留模板必需标签和运营需要填写或复制的内容。类目只写类目路径，关键词只写选定词；标题、亮点、五点和这些字段均不附来源名称、链接、ASIN 取词说明、查询日期、搜索量、Google Trends/SellerSprite 标签、核验过程或 QA 备注，也不在文末另加来源段。来源与验证仍须真实完成并保留在内部工作记录；缺口如需向用户说明，放在聊天交付说明，不混入可复制字段。模板已有的账号、价格、尺寸、成本等运营信息以及产品图片、说明书附件照常保留，不以“只留内容”为由删除必需字段或把未知数据改成确定值。写入后回读全文，检查可复制字段和文末没有混入来源或过程说明。
5. Rewrite English for the target market; do not translate Chinese sentence by sentence.
6. Borrow Etsy's audience, gifting, scene, and emotional-value thinking only as conversion principles. Never apply Etsy's “about 14 words”, tags, image rules, or title pattern to Amazon.
7. Verify current marketplace/category policy when limits or compliance rules can change. Do not rely on remembered limits.
8. Use the company's fixed account map: UK=`UK-ACCOUNT`; EU=`EU-ACCOUNT` (the live EU template may render a country prefix or spacing around this value). Do not ask for or substitute another account. Change the map only when the company explicitly updates it.
9. For UK/US bilingual final output, both keyword lines contain 8–15 phrases with equal counts and an order-preserving Chinese mapping. A review draft or scoped field update may retain a smaller qualified subset with the same mapping; it is not a whole-document final. English phrases require SellerSprite evidence or the strictly conditional Google Trends fallback; the Chinese translation is not separate Chinese search-volume proof. Join display phrases with `、`.
10. For EU output, the Chinese section must also contain a `关键词：` line and a Chinese keyword list before `三、其他`. Build it from the confirmed product identity, the verified country keyword clusters, and the buyer brief. It is a Chinese merchandising/search mapping list for internal review, not a replacement for DE/FR/IT/ES/NL/BE SellerSprite evidence. Never omit it just because the Amazon marketplaces use local languages.
11. Do not confuse the complete keyword pool with Amazon backend Search Terms. The internal evidence ledger contains the full pool; each final template keyword paragraph shows 8–15 selected qualified phrases. Select by relevance, added intent and purchase/natural-traffic evidence before comparable search volume. The separate backend line must pass UTF-8 byte and repeated-word checks; use at most 249 bytes for this skill scope, or a stricter current field limit. Null/missing limits never disable the ceiling.
12. For this user's standard workflow, create or update one Feishu cloud document as the primary and normally only deliverable whenever user authentication is available. Every new document must be created directly under the `{{你的飞书归档分组名}}` parent page with `--parent-token <node_token>` resolved live from my_library; do not create at the root with `--parent-position my_library`, and do not create elsewhere and move afterward. Do not create a local DOCX backup, separate keyword-evidence file, or separate QA report unless the user explicitly asks for it or Feishu is unavailable. For an EU review draft, the manual and anchor may be deferred while package contents/instructions are unsettled; a validated EU final requires the manual PDF attached as specified below.
13. A Feishu listing document must mirror the selected live template's block order, heading levels, highlight style, blank paragraphs, table shape, labels, and language sections. Its title must be `<简短产品名>-上架文档`; when a paired development document exists, `<简短产品名>` must exactly match its `<简短产品名>-开发文档` prefix. Do not add site, status, specification or research-stage suffixes to either title. A user-supplied template is authoritative even when it contains labels that an older skill version called “legacy”, including `标题：`. For EU, the Chinese keyword line is required inside the Chinese section before `三、其他`; if the canonical template lacks it, insert exactly the two normal paragraphs `关键词：` and its Chinese-only list at that position. For US, preserve the supplied bilingual template's Chinese keyword line, English category line, and exact blank-paragraph positions. The Chinese keyword line only uses Chinese, and the English keyword line only uses English; do not add parentheses or mix languages, so either line can be copied directly into operations fields. For another target locale, its keyword line uses that locale only. Raw English `backend_search_terms` remains a separate machine-input field. The only controlled EU structural exceptions are the Chinese keyword pair when missing from the canonical source, and, for a validated EU final, the `产品说明书：` anchor plus one attached final PDF directly below it and before `一、尺寸`; the manual extension is not permitted for a pure non-EU delivery. Do not add research tables, Search Terms guidance, QA notes, pending-fact sections, callouts, or custom chapters to a strict template. Keep internal checks out of the document; do not generate separate artifacts by default.
14. A user's description of an ASIN as “direct competitor” is a research lead, not evidence. Assign competitor tier from the verified product form, function, buyer and occasion; record any downgrade.
15. Do not rank metrics from unlike periods in one monthly-search list. Normalize to the same marketplace and month/period, or show separate period tables with no combined ranking.
16. `keywords` means the verified display list shown in the template. `backend_search_terms` means the deduplicated space-separated backend selection used for byte validation. Both come from the evidence pool, but they are not interchangeable. The EU Chinese keyword line is a separate merchandising mapping list and must not be presented as SellerSprite traffic proof.
17. Every Chinese and target-locale listing block requires `item_name` and `item_highlights`. `item_name` has a fixed limit of 75 characters; `item_highlights` has a fixed limit of 125 characters. Count Unicode characters after trimming.
18. Never auto-split or truncate `item_name` / `item_highlights`. Rewrite both values from verified facts for each locale. Preserve the live template's literal labels and heading blocks exactly; do not silently remove `标题：` or similar labels merely because an older contract called them legacy. The validator must reject a missing required value field, not a source-template label that is intentionally present.
19. EU product-manual gate: for a review draft, defer the manual and its anchor/attachment if package contents or instructions are unsettled; this does not block drafting. Before calling an EU document a validated final, generate exactly one PDF in English, German, Italian, French, Spanish, and Dutch. Derive its filename from the current Feishu listing-document title: strip the exact `-上架文档` or `—上架文档` suffix and append `说明书.pdf`; do not add a brand, marketplace, language, date, version, or status suffix. It must be grounded only in the current product title, five bullets, packaging facts, and confirmed product ledger; place it at `产品说明书：` immediately before `一、尺寸`. For a pure non-EU scope (for example UK-only, US-only, or other non-EU-only), generate no manual and add no manual anchor or attachment. Read [references/eu-product-manual-workflow.md](references/eu-product-manual-workflow.md).

20. **CATEGORY_SOURCE_AND_SELECTION_GATE_V2:** 类目必须逐国取得真实完整路径、数字节点 ID、产品匹配依据及本次原始证据。严格区分竞品实际归属与本店后台可选：有当前店铺后台证据才可写 `seller_central_verified`；无权限时继续使用卖家精灵竞品详情＋节点交叉核对，或该国同形态竞品的亚马逊真实类目路径，状态只能是 `competitor_reference`。不得猜测、翻译拼接、跨国复制，或把 BSR 大类、产品类型、收费类目当作上架浏览节点。用户反馈后台找不到时必须重新核查；改成当地语言或补上节点 ID 不等于解决了后台可选性。交付说明逐国区分参考已核实与后台已验证，正文只留运营内容。详见 [references/category-keyword-gates.md](references/category-keyword-gates.md)。
21. **CATEGORY_COMPLETENESS_GATE_V1:** new/rebuilt listings and requests to complete/check all categories require an independent all-country check in both draft and final stages. Derive scope from the user request and live document/template, never from the already populated fields: EU=`DE,FR,IT,ES,NL,BE`; UK+EU requires all seven. Run `scripts/listing_field_gate.py --mode category-coverage` before writing (`phase=prewrite`) and on the actual full Feishu XML after writing (`phase=readback`). Empty values, omitted countries/labels, duplicate sections, wrong storefronts and mismatched paths fail. Do not consume the next product-title paragraph as a missing category. Keyword, price or manual gaps must not disable this category-only check; its pass is not whole-listing certification. A narrowly authorized unrelated edit remains bounded and must not claim all-country category completion.
22. For a whole-document final, additionally run the default `scripts/listing_field_gate.py` mode before writing and on actual Feishu read-back XML after writing. It checks the 8–15 display range, phrase-level SellerSprite provenance, the conditional Google Trends shortfall and separate backend byte limits, alongside category evidence. DOCX payload validation enforces the same applicable field gates. These checks validate recorded evidence; live observation remains mandatory.

## Workflow

## 评论证据门（REVIEW_EVIDENCE_GATE_V1）

仅当竞品痛点、买家预期、改良方案、退货预防或 Listing 信息优先级以评论为依据时，调用 `amazon-review-evidence-analysis`。先声明站点、ASIN、父子体/变体范围、星级、来源、请求与实际条数和 `collection_status`；`SAMPLED`、`PAGE_LIMITED`、`BLOCKED` 是限制，不是“主要原因”或已验证频率。

竞品评论不能成为本品事实；本品声明仍须由已确认的产品事实、测试或品牌确认支持。评论可用于决定买家问题、限制说明和信息顺序，但不能创造材质、性能、兼容性或认证宣称，也不能越过模板、合规或发布门禁。

### 1. Build the fact ledger

Extract marketplace, account/brand, product identity, included pieces, dimensions, weight, materials, variants, prices, costs, lead time, audience, scenes, and substantiated claims. Classify every item as `confirmed`, `pending`, or `forbidden inference`.

Resolve contradictions before final status. A dimensions conflict between a header and a bullet is an error, not a copy choice.

Images prove only directly visible form, count, printed text, included visible pieces, and observable construction. Blur, occlusion, material, durability, certification, compatibility, safety, and performance remain `pending` unless another source confirms them.

Read [references/copy-framework.md](references/copy-framework.md) for the writing logic and acceptance rubric.

### 1a. Verify each marketplace category

Apply CATEGORY_SOURCE_AND_SELECTION_GATE_V2 and CATEGORY_COMPLETENESS_GATE_V1 from [references/category-keyword-gates.md](references/category-keyword-gates.md) before inserting categories. First enumerate the complete required country set and inspect each actual category label/value, including empty paragraphs. Keep fresh evidence for every delivered marketplace. Verify again if the selected path changes; run the category-only gate before writing and against the actual full fetched XML afterward. In an existing document, replace only the necessary category value blocks and compare all protected blocks/resources with the fresh pre-write snapshot. Never rewrite unrelated copy to make a gate pass.

### 2. Build the buyer decision brief

Before drafting, define:

`buyer | recipient | purchase trigger | desired outcome | buyer state change | Listing promise | product mechanism | main hesitation | strongest confirmed proof | meaningful differentiator | visual scene | local vocabulary`

The **Listing promise** is the shortest truthful sentence that explains why the buyer should want this product now. Express the buyer state change as `before/problem -> product mechanism -> after/result`, then make the Item Name, Item Highlights and bullets reinforce that promise without repeating the same wording.

Separate buyer from recipient. A listing for a gift bought by a colleague and received by a retiree needs different wording from a self-purchase. Do not create a scene the product cannot support.

Read [references/country-conversion-playbook.md](references/country-conversion-playbook.md) for UK/DE/FR/IT/ES/NL/BE writing decisions.

### 3. Build the traffic evidence ledger

#### 3.1 Route and process keyword data

For new or not-yet-finalized products, first apply [新品关键词决策规则 V2](../sellersprite-skills/references/new-product-keyword-strategy.md). Keep a researched primary buying task and independently assign each term a launch-priority, exploration, page-only or excluded role. A source ASIN's ad rank, a high market purchase rate, a long phrase or a positive volume alone does not qualify a primary ad term. Check local search-result intent for decision-critical terms; preserve hypotheses and gaps outside final copy. The 8–15 display-field contract below does not require advertising all selected phrases or justify padding broad terms. If only ancillary/gift demand is verified, do not call core-product demand verified. Keep product facts naturally in title/bullets even when an exact descriptive phrase lacks its own volume. Record original query and natural copy separately: an excluded query cannot be relabelled page-only merely because some words can be reused. Page-only descriptions are not automatically qualified display phrases or backend terms; the exploration pool is not a simultaneous launch list.

Use `SellerSprite MCP → 已登录 ego 卖家精灵` for final keyword confirmation. Check support/quota first; retry a transient error at most once, then reuse the existing authenticated SellerSprite session when it supports the target. Do not repeat unsupported country calls, request credentials, bypass CAPTCHA or buy quota. SIF may discover candidate phrases/ASINs, but each final primary phrase must be confirmed in SellerSprite; SIF alone does not pass this user's source rule.

Research the complete relevant pool, including useful seed clusters and high-selling same-form source ASIN roots. With at least eight qualified SellerSprite phrases, select the strongest 8–15 by relevance, purchase intent and evidence; no Trends substitution is permitted. When the relevant route is exhausted, blocked after bounded attempts, or explicitly unsupported and fewer than eight qualify, record the available count, reason and completed research/attempts. Then validate only the missing phrases through Google Trends and stop at exactly eight total. Never claim an access failure proves zero search demand.

Apply the Google Trends geography, exact search-term, period and repeated-signal gate in [references/category-keyword-gates.md](references/category-keyword-gates.md). A permitted fallback is a verified alternative source, not SellerSprite-confirmed Amazon demand. Keep actual Trends data and source labels internal, report source counts in the handoff, and leave Amazon volume/purchases blank for these terms. If both routes cannot establish eight qualified phrases, preserve the actual qualified subset in a review draft and report the remaining gap; leave only unsupported fields empty. Never pad or call the full listing final. A bounded field edit does not require unrelated country research or a new template.

Keep `keyword_evidence` for each selected target-language phrase, `keyword_shortfall` (null when unused), raw rows, the full accepted/rejected pool and field mapping separate from template copy. The standalone gate and DOCX input require these source records. `keywords` is the selected 8–15 display phrases; `backend_search_terms` is a separately deduplicated byte-limited selection from qualified evidence. `DATA_MISSING` remains a gap, not zero. Category evidence is checked separately under CATEGORY_SOURCE_AND_SELECTION_GATE_V2; keyword traffic never proves category selectability.

#### 3.2 Collect and validate the evidence pool

Read [references/sellersprite-workflow.md](references/sellersprite-workflow.md), then use the installed `sellersprite-skills`/SellerSprite MCP tools. Follow the fixed route before selecting terms. Start from the closest product-intent seed terms and 3–10 representative competitor ASINs when available; select keyword roots only after confirming high-selling, same-form status from current evidence, not review count, sponsored placement, or superficial similarity.

For EU, research DE, FR, IT, and ES as separate marketplaces and keep their evidence ledgers separate. Use NL SellerSprite data only when the live tool supports it; otherwise record the source shortfall and apply the conditional country-specific Google Trends fallback, keeping unsupported metrics blank. Belgium has its own storefront at `amazon.com.be`. Verify its category independently, write default BE copy in native Belgian Dutch (`nl-BE`), and keep its evidence separate; do not copy NL/FR metrics or category nodes into BE. Category language may differ from the copy language when that is what the live front end shows. If the account requires French-speaking Belgian coverage, prepare a separate `fr-BE` alternative rather than silently mixing it into the Dutch block.

Keep relevance as a hard gate. Compare SellerSprite terms by natural traffic, searches, purchases/purchase rate, cross-competitor occurrence, title density and competition. Never rank Google Trends relative indices alongside Amazon monthly search volume. Record source tool, ASIN/seed, marketplace, date/month, and placement decision for every selected term in the working context. Do not spend time creating a polished evidence table unless the user asks for one.

Do not output made-up metrics when a call fails. A strict Feishu listing cannot be created with an explicitly unverified keyword list.

For a transient SellerSprite failure, follow the tool's retry guidance and make at most one bounded retry; then stop spending the user's time and downgrade the traffic gate. Do not mix marketplaces or data periods when the service returns.

If SellerSprite confirmation and the permitted Google Trends fallback cannot establish eight qualified terms, do not call the result final. When the user requested a document, follow `DRAFT_VS_FINAL_V1`: create a template-faithful review draft retaining actual qualified phrases and leaving only unsupported keyword paragraphs blank; report the remaining evidence/count gap in the handoff. Never create a candidate-filled strict final or a separate blocker file by default.

### Fast default run

- Resolve the provider route through 3.1 before discovery. MCP quota exhaustion is a route change, not a zero-data result.
- Reuse validated research from the current task and prior product work; do not rebuild a full research archive.
- For each supported marketplace that needs fresh evidence, start with one bounded discovery call and one bounded validation/competitor call. These are an initial budget, not a two-call cap or proof of completeness. Inspect pagination, reported totals and unresolved relevant seed/competitor coverage; fetch additional pages or targeted validation only where they close a concrete evidence gap within the user's scope and available quota. Stop when the scoped coverage is resolved, or a quota, access or user-budget limit prevents further collection; record any unresolved coverage as partial and never call it a complete pool. Follow the provider fallback and strict-final gates above; retry a transient failure at most once.
- A whole-document final result must include 8–15 qualified display phrases per keyword line, field placement and a separate compact backend line. For an authorized keyword-only update or review draft, use the scoped keyword-review check in `references/category-keyword-gates.md`; it never certifies the whole document, category, backend, or ad plan. “Fast” means fewer redundant calls and no extra artifacts, not fewer keywords.
- SellerSprite currently may not expose NL/BE data despite those Amazon storefronts existing. Never copy DE/NL metrics into those locales. If a target locale cannot be validated, state that limitation before calling the result a fully traffic-verified final.

### 4. Map terms to buyer messages and fields

Before drafting, study verified same-form competitor titles, visible highlights/bullets, and review-derived buyer questions when available. Extract the conversion structure—primary product root, scene, bundle/size, benefit order, and objection handling—not the competitor's brand, unsupported claim, or exact sentence. Write every final field from the current fact ledger. If a competitor profile has no highlights or incomplete copy evidence, record that gap and do not fill it with invented competitor wording.

- **Item Name (`item_name`):** make the product recognisable immediately with `brand + primary product root + strongest verified differentiator`. Keep it natural and within 75 characters; do not stack comma-separated synonyms, uses, materials or audiences.
- **Item Highlights (`item_highlights`):** use the remaining verified material, use, feature, contents or buyer benefit that did not fit naturally in Item Name. Write one local-language field within 125 characters; it is not a second keyword-stuffed title or a copy of a bullet.
- **Five bullets:** adapt the emphasis to the purchase mode (self-use, tool/functional, gift, or creative/decorative), while keeping five distinct jobs: (1) lead with the desirable outcome or buyer state change, (2) prove the product mechanism or differentiator, (3) show a visual use/choice/creative scene, (4) remove the main friction or objection, and (5) concentrate contents and specification confidence. Use `verified fact -> buyer benefit -> credible scene`.
- **Search Terms:** valid remaining synonyms, spelling variants, long tails, audience/use terms not already covered efficiently. Remove brands, competitor marks, irrelevant broad terms, repeated roots, subjective promotion, and punctuation waste. The UK Word template displays the verified Chinese and English lists with `、`; keep the actual backend copy space-separated.

Create a message map before drafting: `buyer question -> confirmed proof -> benefit -> local phrase -> keyword cluster -> field`. Preserve every relevant term with positive SellerSprite monthly search in the internal evidence pool; select 8–15 for each final display line; reject irrelevant scene, species, function, size, material, brand, or memorial-intent terms with a short reason. Read [references/compliance-and-qa.md](references/compliance-and-qa.md) before finalizing.

### 5. Draft for conversion, then add SEO

Write Chinese as an accurate merchandising draft. For UK, write English independently in the buyer's local language and cultural context. For EU, write German, French, Italian, Spanish, Dutch, and Belgian Dutch independently; do not create one English master and mechanically translate it. Preserve the same product truth across every language, while allowing native sentence structure, search vocabulary, and benefit order. Apply the human-copy gate in [references/copy-framework.md](references/copy-framework.md): concrete buyer language, a visible scene, and a believable reason to buy; no generic AI-sounding filler.

For UK, use natural British wording and units where appropriate. For EU, verify category path, Item Name, Item Highlights, bullets, and keywords per country. Do not treat spelling substitution or literal translation as localization.

Use three passes:

1. **Conversion skeleton:** write a clear Item Name, Item Highlights and five buyer-focused bullets from the fact ledger and buyer brief, without forcing keywords.
2. **Evidence-backed SEO:** place the strongest verified phrase where it naturally describes the same buyer message. One coherent keyword cluster per bullet is enough.
3. **Native edit:** read each target language as a local shopper. Remove translation-shaped syntax, clauses that exist only to carry keywords, empty adjectives, repeated openings, and promises without proof.

### 6. Fill the immutable template

Read [references/template-spec.md](references/template-spec.md) for UK, [references/eu-template-spec.md](references/eu-template-spec.md) for EU, or [references/feishu-template-spec.md](references/feishu-template-spec.md) for US Feishu delivery. The JSON selects the bundled mother document automatically for UK/EU; the US route uses the fetched live Feishu XML and does not call the DOCX filler:

```powershell
python scripts/fill_template.py listing.json output.docx
python scripts/validate_listing_doc.py output.docx --data listing.json
```

For a reviewable draft, retain the selected template sequence and required copy fields, but allow unsupported market keyword paragraphs and unknown internal preparation values to remain blank or `待确认`; EU country-price cells without user-provided prices may also remain blank. The draft is not a validator-passing final. UK/EU/US final-mode requirements remain strict: UK requires verified display keywords and backend terms; EU requires positive confirmed prices in all six country cells and market-specific verified terms where data is available; US follows its supplied template and evidence contract. Normal filling changes only existing template text values; it must not rebuild paragraphs, runs, tables, styles, headers, or footers.

For UK/EU Word templates, keep the bundled variation skeleton and mark unused rows `不适用 / N/A` in every language; this records absence rather than fabricating a variant. For Feishu, use the fetched source table shape exactly: do not add unused rows when the source has one product row, and do not silently expand the source table.

Before a Feishu write, validate the staged payload and scan every `item_name`, `item_highlights`, and bullet in every locale with `CUSTOMER_COPY_GATE_V1`. After writing, fetch the live document with `--detail full`, extract the same buyer-facing fields, and run the scan again. The read-back scan is authoritative because a draft object or XML fragment can differ from the actual cloud text.

For a new Feishu listing, resolve the `{{你的飞书归档分组名}}` parent node token live from my_library, then create the document itself through `docs +create --as user --parent-token <node_token>`, using the already fetched live template block sequence as the release candidate; never create at the root with `--parent-position my_library` or at a generic default location and then move it. Resolve the personal Wiki `my_library` immediately before creation and retain its resolved `space_id` for the final location check. Existing-document edits remain in place.

The following samples intentionally lack verified evidence. Blank observed_path must fail final validation. For an offline positive demonstration use docs/training/demo.py from the toolkit root. Use [references/listing-input.example.json](references/listing-input.example.json) for UK or [references/eu-listing-input.example.json](references/eu-listing-input.example.json) for EU. For US Feishu, use the live-template field order documented in [references/feishu-template-spec.md](references/feishu-template-spec.md) and replace every sample value. Do not invent a DOCX mother template for US.

Read [references/artifact-contract.md](references/artifact-contract.md) for filenames, status values, evidence/QA schemas, policy-source logging, and the draft-to-final upgrade rule.

### 6a. Produce and place the EU product manual

For a review draft with unsettled package contents or instructions, defer the manual PDF and its anchor/attachment. Once EU listing facts and included contents are final, follow [references/eu-product-manual-workflow.md](references/eu-product-manual-workflow.md). The manual is a customer-facing PDF attachment, not a replacement for the listing or an additional research artifact. It is required for a validated final when EU is in scope, including mixed EU + UK releases; it is forbidden for pure non-EU scope. Its local filename, Drive file title, and Feishu attachment display name must all be the exact title-derived `<简短产品名>说明书.pdf`. Upload the verified final PDF to the listing, move its new file-resource block immediately below `产品说明书：` and before `一、尺寸`, then re-fetch the live document and verify the attachment name, language set, and exact placement.

### 7. Final gate

Call a document `可上架终稿` only when all are true. If any gate is incomplete, follow `DRAFT_VS_FINAL_V1` and deliver the requested Feishu document as a review draft with its main blocking status in the handoff; do not ask permission to create a draft when the user already asked for the listing document.

- Each primary phrase has target-market SellerSprite evidence with data period, source query/high-selling same-form source ASIN and positive search metric. Any Google Trends fallback passes the documented below-eight exception, supplies actual country-specific repeated interest evidence, and is identified separately.
- Record confirmation routes as `sellersprite_mcp`, `sellersprite_chrome`, `google_trends_fallback`, or `blocked`. SIF discovery is not final confirmation. Report fallback source counts without printing QA labels into template keyword lines.
- Every claim maps to a confirmed fact.
- The customer-copy scan returns zero internal QA, pending-fact, sample-check, launch-check, or inline-disclaimer hits across every locale's Item Name, Item Highlights, and five bullets.
- Every language agrees on quantities, dimensions, included pieces, and variants.
- Every delivered marketplace category passes CATEGORY_SOURCE_AND_SELECTION_GATE_V2 and the independent CATEGORY_COMPLETENESS_GATE_V1 with fresh accepted source evidence, a verified node ID, suitable product form, explicit reference/selection status and an exact read-back path. Expected and covered country counts match; checking only UK/IT or only populated fields does not pass an EU delivery. This category check also applies to review drafts; backend selection is claimed only if separately checked.
- Each target language passes native-readability and its own marketplace-policy checks.
- Item Name identifies the product quickly, Item Highlights adds a distinct verified reason to choose, and each bullet answers a different buying question with a confirmed proof point.
- The Listing promise and buyer state change are visible in the copy, not only in the internal brief.
- The **Anti-manual gate** passes: the first bullet does not lead with inventory or specifications, no more than one bullet is primarily a contents/specification list, and at least three bullets let the shopper picture an action, choice, scene or result.
- Specification-correct copy does not pass when it merely catalogues the product; the shopper must also see a desirable result and a believable scene.
- Keywords support the message; no sentence becomes less natural merely to include another phrase.
- Display keywords and backend Search Terms are selected and checked separately. Each final keyword line contains 8–15 distinct qualified phrases; backend terms pass UTF-8 byte and repeated-word checks with a non-disableable 249-byte ceiling or a stricter current limit.
- EU Feishu output contains the Chinese keyword line in the Chinese section, and US Feishu output preserves the supplied bilingual template's Chinese keyword line and English keyword line.
- For a validated EU final, exactly one validated EN/DE/IT/FR/ES/NL PDF manual is attached below `产品说明书：` and before `一、尺寸`; an EU review draft may defer it while package contents/instructions are unsettled. Pure non-EU scope has neither anchor nor attachment.
- The EU manual filename, Drive title, and attached `<source name>` are exactly `<简短产品名>说明书.pdf`, derived from the live listing-document title with only its `-上架文档` or `—上架文档` suffix removed.
- The validator exits zero and reports the template shape fingerprint unchanged.
- A competitor-structure review is recorded internally, while no unsupported competitor claim or copied brand wording appears in the final fields.
- A rendered visual check shows no clipping, broken table, or unexpected blank page.
- For a new document, Wiki location readback confirms the resolved `my_library` `space_id`, exact document title, and that `parent_node_token` equals the live-resolved `{{你的飞书归档分组名}}` node_token (or the parent node the user explicitly supplied) - not an empty/root value.

By default, deliver only the Feishu URL and a short handoff note. For EU delivery, include the attached-manual filename and placement readback in that note. Keyword evidence, copy scoring, policy checks, and structural checks remain internal. Create a local DOCX, keyword-evidence file, or QA report only when explicitly requested or when Feishu is unavailable.

When Feishu is available, publish the listing directly in the user’s `my_library` using the exact canonical template structure, then fetch the cloud document back with `--detail full`, compare its top-level block sequence and table dimensions with the selected template, and verify its Wiki placement. Return the Feishu URL as the primary link. The final template keyword paragraphs must each show 8–15 selected qualified phrases; the compact backend Search Terms line is a separate field and must not be confused with the display set.
