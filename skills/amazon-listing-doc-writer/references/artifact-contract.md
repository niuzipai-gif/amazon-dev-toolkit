# Artifact and status contract

## Status values

Use exactly one status in filenames, QA, and the delivery message:

1. `内部草稿` — structure/copy work in progress; not ready for upload.
2. `待事实确认` — one or more product/account/variation facts are pending or contradictory.
3. `待流量验证` — product facts are sufficient, but the SellerSprite route and permitted Google Trends fallback cannot establish eight qualified phrases.
4. `待合规验证` — current Amazon marketplace/category policy was not verified from an official source.
5. `待类目验证` — at least one delivered country lacks a current accepted category path/node record under CATEGORY_SOURCE_AND_SELECTION_GATE_V2, or backend selectability is required but unverified. A verified competitor reference must be reported as reference-only, never as account selection confirmed.
6. `可上架终稿` — facts, SellerSprite traffic, current policy, DOCX validator, and rendered visual check all passed.

Never use `可上架终稿` when any blocking status applies. If several apply, choose the earliest blocking gate for the filename and list all blockers in QA.

## Default delivery and optional artifacts

The default user-facing delivery is one Feishu listing document. The keyword ledger, fact checks, policy checks, and QA are internal working gates. Do not create a local DOCX backup, separate keyword-evidence file, or separate QA report unless the user explicitly requests those files or Feishu is unavailable.

For a request to write an `上架文档`, create a reviewable Feishu draft by default when product identity, listing scope, and account are clear. Missing evidence is a status, not an automatic reason to ask whether drafting should proceed. Keep the live template shape; place only SellerSprite-confirmed phrases or the permitted Google Trends shortfall phrases in keyword paragraphs, leave unsupported locale keyword paragraphs empty, and leave unprovided country prices empty. Put the primary status and gaps in the short handoff, not in the template body or title. Never label an incomplete draft `可上架终稿`.

When explicitly requested, use:

- `<产品>-<站点>-上架文档-<状态>.docx`
- `<产品>-<站点>-keyword-evidence-<状态>.csv` (or `.xlsx` when requested)
- `<产品>-<站点>-QA-<状态>.md`
- Optional working file: `<产品>-<站点>-fact-ledger.csv`

Do not put the status note, evidence table, or QA appendix inside the strict Word template.

## Fact ledger schema

`field | value | unit | status(confirmed/pending/forbidden inference) | source type | source file/URL | source location | checked_at | note`

For images, source location must identify image/page/frame and whether the value is directly visible. Do not infer hidden material or performance.

## Keyword evidence schema

`keyword | 中文含义 | marketplace | source_tool | seed_or_asin | data_period | searches | purchases | purchase_rate | natural_rank | ad_rank | traffic_share | title_density | competitor_count | competitor_tier | natural_or_ad_signal | intent_cluster | relevance | chosen_field | verification_status | decision_note`

`verification_status` is one of `verified`, `google-trends-fallback-verified`, `candidate-unverified`, or `rejected`. Google Trends fallback keeps Amazon searches/purchases blank and records geo, period, exact query URL, actual relative-interest points and the SellerSprite shortfall. Metrics for `candidate-unverified` stay blank.

For EU, `marketplace` must be the country code `DE`, `FR`, `IT`, `ES`, `NL`, or `BE`, never the aggregate value `EU`. Keep a separate country row even when the translated keyword appears similar. `BE` is Belgium, whose actual storefront is `amazon.com.be`; verify it independently from `amazon.nl` and other countries.

One displayed ranking must use one comparable marketplace and data period. When a source reports `nearly N` or another rolling window, preserve the source wording/period and do not mix it into a calendar-month ranking unless SellerSprite supplies a directly comparable monthly value.

Keep three keyword selections distinct, even when they stay internal:

- **Evidence pool:** every relevant verified term plus rejected terms and reasons; sorted only within comparable periods.
- **Template display list (`keywords`):** 8–15 qualified phrases shown to the user, using SellerSprite-confirmed phrases by default or the permitted Trends shortfall-to-eight exception, with the English order mirrored in Chinese for UK. For EU, each country has its own native display list, and the Chinese section also contains a mandatory Chinese merchandising keyword list. The fixed final range is 8–15; retain the complete pool internally and never pad; the Chinese list is not evidence of local-country search volume.
- **Backend selection (`backend_search_terms`):** deduplicated relevant roots/phrases that are joined with spaces for byte validation; it is not the entire display list.

## QA report minimum

- Delivery status and all blockers
- Product-fact conflicts or pending fields
- SellerSprite calls attempted, success/failure, marketplace and period; each selected phrase's evidence source; any below-eight shortfall and Google Trends query/geo/period/observed repeated signal
- Source counts: SellerSprite-confirmed and Google Trends fallback phrases, with no mixed metric ranking
- Keyword coverage map by Item Name/Item Highlights/Bullet 1–5/Search Terms
- Item Name and Item Highlights character counts for every delivered language, plus 8–15 display counts and backend Search Terms bytes under the verified rule and the conservative 249-byte ceiling
- Direct front-end category source URL, exact path, node ID when exposed, observation timestamp and Seller Central selection state for each marketplace
- Official Amazon policy source URL, marketplace/category, and access date
- DOCX validator result and shape fingerprint
- Rendered page count and visual result (no clipping/overlap/broken table/unexpected blank page)
- Copy rubric score from `copy-framework.md`

Use an official Amazon/Seller Central/help source for platform policy. Record the exact URL and access date; third-party summaries may explain but must not be the sole compliance authority.

## SellerSprite outage and recovery

If a transient call fails, make at most one bounded retry and use the existing authenticated SellerSprite route when available. Record a genuine below-eight shortfall before the conditional target-country Google Trends fallback. Only if the permitted routes still cannot establish eight qualified terms, report `待流量验证` and withhold final status. Never label Trends-only evidence SellerSprite-confirmed. A user-requested Feishu review draft may still be created with unsupported keyword paragraphs left empty; do not create a blocker file or insert candidate-unverified phrases into the template by default. If the user explicitly requests a candidate-filled internal draft, mark each such phrase `候选词（未通过卖家精灵验证）`; never place fake metrics in an evidence file.

## Cross-format parity

When both DOCX and Feishu are delivered, compare normalized values for marketplace, account, dimensions, weight, cost, lead time, variation names/prices, every language Item Name and Item Highlights, every bullet, category and display keyword list. These values must match. Container-only differences such as UK Word's 4×4 table versus Feishu's 2×4 table are allowed only when required by their canonical templates.

When SellerSprite returns:

1. Re-run the evidence path using one marketplace and a clearly recorded current period.
2. Do not merge old and new metrics as if they were one sample; keep period columns or replace stale results.
3. Rebuild the placement map and redraft any field affected by changed keyword decisions.
4. Re-run policy, semantic, structural, and visual gates.
5. Rename to `可上架终稿` only after every gate passes.

## Windows visual smoke test

Open the generated DOCX read-only in Word, export to PDF, render every PDF page to PNG, and inspect at readable resolution. Pass only when there is no clipped text, overlap, broken table, unreadable glyph, unexpected blank page, or missing section. Different copy can change wrapping/page count; that alone is not a template failure.
