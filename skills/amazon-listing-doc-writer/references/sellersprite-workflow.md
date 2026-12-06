# SellerSprite MCP workflow for listing creation

Use the installed `sellersprite-skills` instructions as the live API authority; this listing skill's newer KEYWORD_SELECTION_8_15_V1 source rule takes precedence over older SIF-as-final guidance. Tool schemas can change; inspect the callable tool description before invoking.

Read `sellersprite-skills/references/listing-traffic-playbook.md` when available. Its output is the traffic-to-copy handoff contract for this skill.

## Marketplace isolation

- UK template: use marketplace `UK` only.
- EU template: run separate evidence paths for `DE`, `FR`, `IT`, and `ES`; never send `EU` as though it were one SellerSprite marketplace.
- Current SellerSprite support may omit `NL` and does not expose a separate `BE` Amazon marketplace in the standard country enum. Use Dutch SellerSprite data only if the live schema explicitly supports NL. For BE, use native Belgian Dutch (`nl-BE`) copy, but leave unavailable SellerSprite metrics blank. Only a documented below-eight shortfall may use country-specific Google Trends terms under [category-keyword-gates.md](category-keyword-gates.md). Never substitute German or NL metrics for BE.
- Keep source tool, marketplace, and period on every row so country data cannot be blended accidentally.
- A user-supplied “direct competitor” label does not override evidence. Reassign the tier after checking product form, function, buyer and occasion, and record any downgrade.
- One monthly-search ranking must use one comparable month or rolling period. If SellerSprite returns unlike periods, keep separate tables; never sort them into one list.

Many current SellerSprite MCP tools wrap arguments as `{"request": {...}}`, while some (notably `review`) expose top-level parameters. Never copy the prose signatures below blindly; follow the live schema. For example, a current traffic call may resemble `{"request":{"marketplace":"UK","asin":"B0...","order":{"field":"trafficPercentage","desc":true},"size":100}}`.

## Fast traffic gate

The default run is bounded, but it must not shrink the keyword pool:

1. Build seed clusters for product identity, form/function, audience/scene, and the strongest confirmed differentiator.
2. For each supported marketplace, use one `keyword_miner`/keyword discovery call and one `traffic_extend` or representative-ASIN call when needed. Use the same data month for the displayed ranking and retry a transient failure only once.
3. Keep every relevant positive-volume, non-duplicate, policy-safe term from the returned pool in the working ledger. The final displayed `keywords` field selects 8–15 distinct qualified phrases from that complete pool. Prioritize relevance and added purchase intent before comparable search volume. The 8–15 range applies to display selections, not the research pool.
4. Use a separate compact `backend_search_terms` selection for byte-limited backend placement. Do not use the backend line as a shortcut for the display keyword list.
5. Do not write a CSV/Markdown evidence file or full traffic archive unless the user asks for it. The evidence remains an internal decision record.

If a target country is unsupported, record that shortfall and apply the conditional Google Trends fallback only to reach eight qualified terms. Leave unavailable Amazon metrics blank. Do not borrow another country's metrics or call Trends fallback SellerSprite verification. Unknown phrases remain candidate-unverified.

## Minimum evidence path

### Existing product or supplied ASINs

Run independent calls in parallel where available:

- `asin_detail(marketplace, asin)` for verified listing/category/variation context.
- `traffic_keyword_stat(marketplace, asin[, month])` for natural/advertising/recommendation structure.
- `traffic_keyword(marketplace, asin, order=trafficPercentage desc, size up to 100)` for terms that actually drive traffic.
- `traffic_source(marketplace, q=asin)` when source structure is needed.
- `keyword_order(marketplace, asins, reverseType=M, date=yyyyMM)` for exposure/conversion status.
- `review(marketplace, asin, size=10)` for buyer language, desired outcomes, and objections. Do not transfer a competitor feature into the product fact ledger.

For 3–10 representative competitors, compare overlap and unique natural terms. Exclude products with a different form, function, audience, or brand-led intent.

### New product without ASINs

- Use `keyword_research` and `keyword_miner` from the closest confirmed seed product terms.
- Use the live `product_research`/`product_node` discovery schema to form a candidate ASIN pool from the seed, then filter with `asin_detail` for matching form, function, audience, and price context. `competitor_lookup` is useful after ASIN candidates exist; it does not replace seed discovery.
- Use `traffic_extend(marketplace, asinList, queryType=2, minSearches=<contextual>, size=<needed>)` after a relevant competitor pool exists.
- Use ABA/trend calls only when seasonality or growth materially affects placement.
- If no competitor pool can be verified, keep terms as unverified seeds rather than fabricating a “SellerSprite result”.

## Evidence ledger fields

For each candidate term record:

`keyword | Chinese meaning | marketplace | source tool | source seed/ASIN | competitor tier | data period | searches | purchases/purchase rate | natural/ad signal | traffic share | title density | competitor count | intent cluster | relevance | chosen field | decision note`

Unknown metrics stay blank, never estimated.

## Decision order

1. **Hard relevance gate:** product identity, form, actual function, and truthful audience/scene must match.
2. **Intent:** prefer terms whose buyer expectation this product can satisfy.
3. **Real traffic/conversion evidence:** natural traffic, purchases/purchase rate, and repeated occurrence across close competitors outrank raw search volume alone.
4. **Opportunity:** when relevance and intent are equal, prefer useful demand with lower title density or less concentrated competition.
5. **Readability/field fit:** choose the natural primary phrase for Item Name; use a distinct verified phrase in Item Highlights; send valid leftovers to bullets or backend.

Do not let one broad seed's fuzzy results dominate the pool. Expand from separate confirmed product, audience and scene roots, then use exact `keywordList` checks to verify finalists.

Do not blend metrics from different marketplaces or periods without labeling. Do not use competitor brand terms, misleading attributes, or unrelated traffic bait.

## Placement audit

- Primary exact root: Item Name near the front, normally once.
- High-intent differentiator/scene: Item Name only if essential and natural; otherwise place one verified decision point in Item Highlights.
- Secondary clusters: one coherent theme per bullet.
- Valid remaining synonyms/long tails: Search Terms.
- Duplicate roots, brands, unsupported claims, and irrelevant broad terms: reject.

Maintain three distinct selections in working memory: the full evidence pool, the verified display list written to `keywords`, and the deduplicated backend list written to `backend_search_terms`. The strict final listing template displays 8–15 selected qualified `keywords`; byte validation uses only `backend_search_terms` (maximum 249 UTF-8 bytes or a stricter current field limit). The first two do not require separate files unless requested.

Before handing off to copywriting, produce clusters for product identity, form/function, audience, occasion/scene, result/emotion and confirmed specification. For each field, nominate a primary phrase and valid alternates; do not pass an undifferentiated list.

Final primary keywords require SellerSprite confirmation; SIF-only discovery does not qualify. The only exception is the documented Google Trends shortfall-to-eight procedure. Supply `keyword_evidence` and `keyword_shortfall` and run the source gate before writing and after readback.
