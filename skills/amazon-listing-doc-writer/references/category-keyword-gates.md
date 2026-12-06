# Category and keyword release gates

Read for every new listing and whenever category/keyword fields are changed.
Apply to every delivered marketplace, including NL and BE. Keep evidence and
checks in working context; do not add an evidence appendix to the listing.
The operator document contains only the category path and selected keyword
phrases in their respective fields, without source names/links, query dates,
metrics or verification notes anywhere in the document. Preserve provenance
internally; if a limitation needs explanation, use the chat delivery message.

For a bounded edit to an existing document, validate the changed categories or
keyword fields and read them back without rewriting untouched fields. Use the
individual gate functions for that scope. A pre-existing incomplete line is a
reason to withhold a whole-document final claim, not to block an authorized
category correction or silently launch unrelated keyword research. Full new
builds and whole-document final delivery require every market/line to pass.

## CATEGORY_SOURCE_AND_SELECTION_GATE_V2

类目字段用于运营选类目，必须区分以下两种证据结果，不能笼统说“都核对过”。

- `seller_central_verified`：在目标店铺、目标站点的添加商品/选择类目页面实际观察到完整可选路径和节点，保存账号非敏感标识、页面地址、时间及截图/页面原始记录。仅此状态允许说“该店铺后台已确认可选”。浏览节点 ID 不等于 product type、item_type_keyword、BSR 排名大类或佣金类目，不能互换。
- `competitor_reference`：同站同形态竞品实际归属已经核实，但本店后台未验证。用户没有权限时直接推进此路线，不反复要求登录；用户已授权的参考方式持续有效。该状态只能报告“竞品参考类目已核实”，不能称为后台已确认、已解决后台找不到或保证可选。

可接受的参考证据路线：

1. 卖家精灵 MCP `asin_detail` 取得同站同形态竞品的完整路径及节点，再用 `product_node` 核对同一个节点及完整路径。两次原始响应都要保存引用；仅分类树、猜测的节点、排名分类或单条没有完整路径的产品数据不能通过。字段仅有叶子节点时继续补查，不能自行补齐祖先路径。
2. 亚马逊目标站点同形态竞品的真实面包屑/类目页面，读取全路径和节点链接。搜索摘要、另一国同 ASIN、浏览器自动翻译不是证据。NL=`amazon.nl` 与 BE=`amazon.com.be` 分别核实，服务不支持某国就换该国竞品页面。
3. 有后台访问条件时，可直接用目标店铺真实选择页面作为 `source_kind=seller_central`，保存实际后台路径；不要求它与前台文字完全相同，也不能拿前台路径冒充后台路径。

共同硬门禁：

- 每国必须记录完整原文路径、数字节点 ID、站点、带时区的本次查询时间、原始证据引用、产品形态/用途匹配理由。证据超过 24 小时或路径变更须重查。原始响应缺失时不要制造一条能过校验的记录。
- 不根据文案语言翻译类目，不跨国复制节点，不为降低佣金把产品塞进不匹配类目。来源冲突必须定位到具体节点、站点及展示语言后解决，不拼接各来源祖先。未解决冲突不能写成已核实。
- 用户反馈后台找不到：明确记录 `seller_selection_status=not_found`，重新核查路径与节点。仅更换语言、补 ID 或重复打开竞品页面不会清除此反馈。只有实际看到后台可选才改为 `verified`；用户已允许继续参考竞品时记录 `reference_authorization` 后按参考交付，聊天说明后台问题未验证解决。
- 无证据或无节点时不要填猜测值。字段留空，聊天说明具体缺失国家，不能称全站类目完成；继续完成其他已授权字段。
- 写入前和实际回读后都跑类目门禁。文档只留路径；模板已有节点字段或用户要求节点时填数字 ID。来源、状态、核验过程留在内部记录及必要的聊天说明，不污染运营复制内容。
- 单纯通过参考类目门禁不代表整份文档已可直接上架；没有后台核实的国家，在交付中明确为参考状态。

内部证据字段（所有来源均必需）：`marketplace`, `observed_path`, `source_kind`, `source_url`, `node_id`, `checked_at`, `raw_evidence_ref`, `product_fit=verified`, `product_fit_reason`, `unresolved_conflict=false`, `category_usage`, `seller_selection_status`。

`source_kind` 可取 `category_page`、`product_breadcrumb`、`sellersprite_crosscheck`、`seller_central`。前两者额外要求 `front_end_status=verified`，MCP 来源不能冒称已观察前台。`seller_selection_status` 仅为 `not_checked/unavailable/not_found/verified`；前三者只允许 `category_usage=competitor_reference`。

MCP 路线额外保存 `asin_detail` 和 `product_node` 两个对象，分别包含 `marketplace/observed_path/node_id/checked_at/raw_evidence_ref`；详情对象还包含与 `source_url` 商品链接一致的 `asin`。两个对象的站点、路径、节点必须一致。

后台已验证时额外保存 `seller_selection_evidence`：`marketplace/node_id/observed_path/checked_at/source_url/account_ref/raw_evidence_ref`。必须是该站 Seller Central 地址、当前账号实际可选的路径及节点；选用路径与该后台记录一致，`category_usage=seller_central_verified`。后台记录不能用竞品资料替代。

## CATEGORY_COMPLETENESS_GATE_V1

For every new/rebuilt listing, and every request to complete or review the
document's categories, run this independently of keyword/final-release gates.
It applies to review drafts as well as finals. A missing keyword, price or
manual must not prevent the category work from being performed and checked.

1. Build the expected country set from the user request **and** live document
   scope/template, not from whichever category fields happen to be populated.
   `uk` requires UK; `us` requires US; `eu` requires DE, FR, IT, ES, NL and BE.
   Combined scopes use their union (UK+EU = seven). BE is never covered by NL.
2. Inspect every expected language section, category label and its value.
   Record empty values as empty: never skip their blank paragraph and consume
   the next product title. Missing/duplicate sections or labels are failures.
3. Verify and fill each path under the source/selection gate above. Run:
   `python -X utf8 -B scripts/listing_field_gate.py category-input.json --mode category-coverage`.
   Before writing use `phase=prewrite` with the selected category fields.
4. Write only authorized blocks, then fetch the full live XML and run the same
   mode with `phase=readback` and **unaltered** `data.document.content` as
   `feishu_xml`. Readback cannot be replaced by the proposed patch or a success
   receipt. Independently compare untouched blocks, attachments and ordering.
5. Report category completion only when the expected and covered country sets
   match and this readback passes. A pass explicitly has `release_ready=false`:
   it does not certify keywords, copy or backend terms. Report each country’s category_usage and seller_selection_status; only separately verified seller evidence supports selectability.
   For a genuine unresolved access blocker, name the country in chat and retain
   the failed status; never fabricate a path to obtain a green result.

Input schema (working context only):

```json
{
  "delivery_scopes": ["uk", "eu"],
  "phase": "readback",
  "markets": {
    "UK": {"category": "actual complete path", "category_evidence": {}},
    "DE": {"category": "actual complete path", "category_evidence": {}},
    "FR": {"category": "actual complete path", "category_evidence": {}},
    "IT": {"category": "actual complete path", "category_evidence": {}},
    "ES": {"category": "actual complete path", "category_evidence": {}},
    "NL": {"category": "actual complete path", "category_evidence": {}},
    "BE": {"category": "actual complete path", "category_evidence": {}}
  },
  "feishu_xml": "actual full fetched document content"
}
```

Each evidence object must contain the real observation fields shown below;
the empty objects above only illustrate country coverage and do not pass.
Omit `feishu_xml` only for the prewrite phase. Full-template parser labels are
the current Chinese language headings and `类目：` fields; an unrecognised
template must be explicitly adapted and tested, never silently accepted.
Unrelated, narrowly authorized edits do not require all-country research, but
must not claim that the document's categories were comprehensively checked.

Record shape, inside each market's working input (not the customer document):

```json
{
  "category_evidence": {
    "marketplace": "BE",
    "front_end_status": "verified",
    "category_usage": "competitor_reference",
    "seller_selection_status": "not_checked",
    "product_fit": "verified",
    "product_fit_reason": "replace with actual product-form and use match",
    "raw_evidence_ref": "replace with actual retained source record",
    "unresolved_conflict": false,
    "observed_path": "the complete path actually read on that storefront",
    "source_kind": "product_breadcrumb",
    "source_url": "https://www.amazon.com.be/dp/B0D9W9VYPN",
    "node_id": "27862699031",
    "checked_at": "replace with the current observation timestamp and timezone"
  }
}
```

This illustrates the schema, not reusable live proof. Replace every sample with current observations. A missing node ID fails; a category URL node must match the recorded node. Use the additional source-specific records above for MCP or Seller Central.

## KEYWORD_SELECTION_8_15_V1

- Every final template keyword line has **8–15 unique qualified phrases,
  inclusive**, joined with `、`. One phrase is one list item, regardless of its
  internal spaces. Keep the complete research pool internally; the range is a
  display-selection rule, not a research cap or an Amazon-mandated optimum.
- SellerSprite confirmation is the default requirement. Use the target country's
  positive, non-null search metric, data period and actual source query/ASIN.
  Verify direct product/intent relevance and same-form competitor qualifications.
  Quota errors, missing data, autocomplete, reviews and SIF-only rows do not
  constitute SellerSprite confirmation. SIF may discover leads; confirm them in
  SellerSprite before counting them toward the normal final selection.
- A monthly value of 1 or less is trace evidence, not a qualified quantitative display term. It may remain a separately labelled research hypothesis or truthful product wording; do not pad the formal selection with it. Values above this threshold still require intent evidence and do not establish scale or ad priority.
- Use `SellerSprite MCP → 已登录 Chrome 卖家精灵` for confirmation. Reuse the
  authenticated session; check support and retry a transient error at most once.
  If at least eight relevant SellerSprite-confirmed phrases exist, select the
  strongest 8–15 and do not replace them with Google Trends terms.
- Only after genuine relevant-pool exhaustion, bounded access failure, or
  explicitly unsupported target coverage leaves fewer than eight SellerSprite
  phrases may Google Trends supplement the missing count. Record all available
  SellerSprite phrases and the shortfall reason/checks, then fill **only to eight
  total**, never to fifteen with weaker fallback terms. An access error is not
  evidence of zero search demand. Do not skip a usable SellerSprite route.
- Rank by intent/product match, distinct added intent, purchases/natural traffic,
  close-competitor overlap and comparable search volume. Never pad with near
  duplicates, broad unrelated traffic, competitor brands or unsupported claims.
- UK/US Chinese keyword lines map the same English phrases in the same order
  and have equal counts. EU Feishu Chinese mapping lines also have 8–15 Chinese
  phrases but are not evidence of Chinese/local search volume. The locked EU
  Word mother has no Chinese keyword slot; preserve that template.
- If the permitted routes still cannot validate eight phrases, deliver only a
  review draft with its actual verified terms/blank unsupported lines and report
  `待流量验证`. Do not claim the final count/evidence gate passed.

### Google Trends fallback verification

Use the exact target country (UK=`GB`), native search phrase, **Search term**
(not a broad multilingual Topic), Web Search, and past 12 months. Record an
Explore URL that reproduces that term, country and period, the observation time
and the actual interest-over-time points. Confirm a repeated signal: at least
**two complete nonzero observations at least seven days apart within the latest
90 days**. A zero-only result, insufficient-data page, isolated spike, partial
point, worldwide proxy or a related topic's popularity does not qualify. This
repeat-signal threshold is our conservative operational check, not a Google
claim that two observations prove buying demand.

Trends uses normalized relative interest, not Amazon searches, purchases or
conversion. Keep those Amazon metrics blank for fallback terms. Retain distinct
source labels internally and, when useful, report `N SellerSprite + M Google Trends`
in the chat delivery message, never in the listing document; do not paste
evidence labels into the copyable keyword paragraph.

### Machine-readable keyword evidence

Each target-language block has `keyword_evidence`, one record per selected
phrase, plus `keyword_shortfall` (null when no fallback was used). The examples
below describe fields, not reusable live research:

- SellerSprite record: `keyword`, `source="sellersprite"`, `marketplace`,
  `relevance="direct"`, positive `searches`, `data_period`, actual `source_ref`
  (tool/query/ASIN), timezone-aware `checked_at`.
- Google Trends record: `keyword`, `source="google_trends"`, `marketplace`,
  `relevance="direct"`, `geo`, `query_type="search_term"`, `search_type="web"`,
  `time_range="today 12-m"`, `source_url`, `checked_at`, and `interest_points`.
  Each point has its actual ISO `date`, numeric relative `value` (0–100), and
  explicit boolean `is_partial`. Do not fabricate a series to pass the gate.
- Shortfall record: `sellersprite_qualified_count` (0–7), `reason` from
  `exhausted_relevant_pool`, `access_blocked`, `marketplace_unsupported`, and
  `research_summary` naming completed queries/routes and results. The recorded
  available count must equal the selected SellerSprite count, and the combined
  final count must be exactly eight when any Trends phrase is used.

Refresh source observations for the current product/period; the program rejects
keyword observation records older than 30 days or future-dated. This is a record
freshness check, not a substitute for checking the underlying data period.

## Scoped keyword review: draft or authorized field update

Use `python -X utf8 -B scripts/listing_field_gate.py ledger.json --mode keyword-review`
for a **selected keyword field**, not a whole-document release. Keep the final
8–15 default, category checks and backend limits unchanged. This mode may retain
1–15 actually qualified phrases; an empty/no-evidence field remains a gap, and
the tool must not turn it into a successful keyword selection.

Input: `marketplace`, `stage` (`draft` or `scoped_update`), `scope_reason`,
`keywords`, matching `keyword_evidence`, optional `keyword_shortfall`, and
`readback_keywords` copied from the actual fetched target field. Evidence uses
the schema above and additionally assigns each term one `role` (`primary`,
`explore`, `page_only`) and a concrete `decision_reason`. Excluded or unquantified
terms belong outside this selected-field input. Same-market provenance, record
freshness, non-trace demand, direct intent, normalized uniqueness and exact
readback are still required. Conditional Trends fallback retains its existing
requirements; this is not a bypass for weak sources.

The result explicitly says `release_ready=false` and
`scope=selected_keyword_field_only`, even if eight or more phrases pass.
Category, copy, backend, other languages, commercial viability and ad priority
are **not** certified. For bilingual field changes compare the Chinese mapping
and order too. Before/after block and resource preservation remains a separate
mandatory Feishu check. The validator checks supplied evidence consistency,
not whether the recorded observation actually happened.

Do not automatically expand a local edit to reach a count or erase previously
verified words just because fewer than eight are available. Broader research
and a whole-document final claim require their own scope and full gates.

## Backend Search Terms: a separate limit

`keywords` is the 8–15-phrase qualified display selection. `backend_search_terms` is a
separate nonempty list of remaining useful words/phrases for upload. It does not
inherit the display phrase-count rule or an arbitrary minimum-byte requirement. All backend roots must still derive from the qualified source pool. Count its joined text,
including spaces, using `len(text.encode('utf-8'))`.

- For this skill's UK/US/DE/FR/IT/ES/NL/BE scope, the conservative ceiling is
  **249 UTF-8 bytes**. A stricter live marketplace/category limit wins. Null,
  missing or an inflated configured limit must never disable that ceiling.
- Recheck the current target field and official policy during the run. Public
  Amazon material has used both character and byte wording; bytes are the
  conservative check for accented European text. Do not generalize this cap to
  an unsupported marketplace, nor claim a configured cap proves policy access.
- Use spaces only, without `、`, commas or semicolons. Remove repeated words,
  front-end redundancies, brands, ASINs, subjective claims and unrelated terms.
  Rewrite rather than truncate. Fill useful remaining coverage; do not pad a
  byte target or reduce a useful field merely to reach a word count.

## Program checks and Feishu readback

`fill_template.py` and `validate_listing_doc.py` require `category_evidence` in
every UK/EU external-language block, 8–15 display phrases, phrase-level source records, the conditional Trends shortfall and backend byte checks.
The validators check evidence records, not the live website: the preceding
observation and product-fit review remain mandatory.

Run the independent `category-coverage` mode above for category completeness
even when delivering a draft. For a whole-document final in Feishu (UK, EU or US), call `scripts/listing_field_gate.py` before writing
using the selected fields and after writing using the **actual full fetched
XML**. Input is JSON from a temporary path or stdin (`python -X utf8 -B
scripts/listing_field_gate.py -`), containing:

- `markets`: every delivered country code mapped to its `category`,
  `category_evidence`, `keywords`, `keyword_evidence`, `keyword_shortfall`,
  `backend_search_terms` and optional stricter
  `search_terms_max_bytes`;
- `chinese_keywords`: the selected 8–15 Chinese mapping phrases;
- `feishu_xml`: after writing, the unmodified `data.document.content` from
  `lark-cli docs +fetch --detail full --as user`.

The readback gate detects missing/extra language sections, incorrect categories,
changed keyword selections/counts and duplicate field blocks. Category evidence
and backend terms stay in working context, never in the strict template. A
program pass alone does not prove traffic quality or front-end existence; the
workflow must actually read the category and SellerSprite/Trends sources, not merely create
records that pass a schema.

## Research basis (checked 2026-10-16)

- [Amazon SEO guidance](https://sell.amazon.com/blog/amazon-seo): mix short- and
  long-tail phrases, use data to select terms, write naturally; backend terms
  supplement other fields and use spaces without redundant/irrelevant terms.
- [Amazon staff: Search Terms](https://sellercentral.amazon.com.au/seller-forums/discussions/t/c8d990af-c17d-4f49-8249-e863f7748e7e): 250-byte wording,
  multibyte accents, spaces and no repeated words. This is general public staff
  guidance, not proof of every target category's current schema.
- [Amazon Search Terms help](https://sellercentral.amazon.com/help/hub/reference/external/G23501): official help linked by the SEO guide; its body may require
  authenticated/JavaScript access. Do not claim it was read if only the shell
  loads; verify current target policy through an available official surface.
- [BE same-form example](https://www.amazon.com.be/dp/B0D9W9VYPN): live breadcrumb
  verified during the originating task; it does not replace a new observation
  or prove another country's category or Seller Central selection.

- [Google Trends data FAQ](https://support.google.com/trends/answer/4365533?hl=en):
  normalized relative indices, low-volume zeros and possible noise in isolated
  spikes; these are not absolute Amazon demand metrics.
- [Google Trends term/location comparison](https://support.google.com/trends/answer/4359550?hl=en):
  geography and time filters, Search terms versus Topics, and quoted phrases.
