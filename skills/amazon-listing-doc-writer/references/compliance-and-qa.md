# Compliance and QA gates

## Truth and consistency

- Compare every number and claim against the fact ledger.
- Cross-check header, variation table, Chinese copy, and English copy for dimensions, quantities, components, colours/themes, price, and promises.
- Flag conflicts; never silently choose the more marketable value.
- The bundled EU mother's sample text contains a 3.7 cm vs 3.5 cm dimension conflict. Treat it only as layout; never inherit its sample facts or truncated translations.
- Competitor reviews provide language and unmet needs, not proof that this product has a feature.

## Customer-copy isolation (CUSTOMER_COPY_GATE_V1)

- Keep the internal fact/QA ledger, operator handoff, and buyer-facing fields separate.
- Scan every locale's Item Name, Item Highlights, and five bullets before writing and after Feishu read-back.
- Reject internal statuses and operator instructions in buyer copy: pending/verification wording, sample or physical-item checks, “subject to actual measurement”, launch or publishing reminders, calculation reminders, and inline disclaimers. Examples include `待确认`、`待验证`、`实物复核`、`样品测试`、`以实物为准`、`以实测为准`、`按实际物品调整` and localized equivalents.
- A pending fact is either omitted from buyer copy or replaced by another confirmed benefit. Never keep the claim and soften it with a disclaimer.
- A single hit blocks final status. Keep the unresolved note in the internal ledger or top preparation fields only.

## Search and copy

- No competitor brands or trademarks.
- No irrelevant high-volume terms.
- No unsupported superlatives, urgency, scarcity, medical/safety/environmental claims, certifications, guarantees, or warranties.
- No repetitive comma-separated Item Name synonyms.
- Five bullets have distinct jobs and exactly five entries in each language.
- Each final display keyword paragraph has 8–15 distinct qualified phrases; require per-phrase SellerSprite confirmation or the documented Google Trends shortfall-to-eight exception; keep the full pool internal. Backend Search Terms are selected separately, remove efficient front-end duplicates, and obey the current marketplace/category byte policy. The script always enforces at most 249 UTF-8 bytes, including spaces; a stricter verified `limits.search_terms_max_bytes` wins. Missing/null limits do not disable checking. Reject repeated backend words.
- EU Feishu documents contain a Chinese keyword line in the Chinese section. Keep it product-relevant and free of competitor brands or unsupported claims; do not use it as a substitute for country-specific SellerSprite verification.

## Conversion quality

- Item Name identifies the product before audience/occasion modifiers, remains readable without comma-stuffed keywords, and is at most 75 characters.
- Item Highlights adds a distinct verified material, use, feature, contents or benefit in at most 125 characters; it is not a second title or a bullet duplicate.
- Every bullet answers a different buyer question and contains a confirmed proof point.
- The strongest differentiator is concrete: component, design, packaging, function or specification, not `perfect`, `unique`, `premium` or `ideal`.
- At least one bullet reduces the buyer's main uncertainty using confirmed size, contents, use, fit or handling information.
- Gift copy names a believable buyer-recipient relationship and occasion; it does not promise an emotional reaction.
- Remove translation-shaped syntax, repeated sentence openings and clauses that exist only to carry SEO phrases.
- Use competitor copy for structure and buyer vocabulary only; do not copy brands, exact sentences, or unsupported claims.
- Run the 20-point rubric in `copy-framework.md`; require at least 16/20 and no zero in Truth, Intent match, Native voice, Result appeal or Scene visualisation.

## Anti-manual copy check

- The first bullet leads with the desirable result or buyer state change, not inventory or specification.
- No more than one bullet is primarily a contents, inventory or specification list.
- At least three bullets make an action, choice, scene or finished result easy to picture.
- Every featured proof point answers `so what?` with a buyer benefit grounded in confirmed facts.
- Generic labels such as `COMPLETE KIT`, `PORTABLE DESIGN` and `PREMIUM MATERIAL` fail unless replaced by product-specific decision logic.
- Read only Item Name, Item Highlights and the first three bullets: the Listing promise, product mechanism and reason to choose should still be clear.

## Marketplace

- Verify current Item Name, Item Highlights, bullet, Search Terms, capitalization, prohibited-claim, and category rules when they can change.
- Use target-market spelling, units, cultural scenes, and buying vocabulary.
- Amazon rules override Etsy advice. Etsy tags and fixed word-count heuristics are never Amazon backend rules.
- For EU output, record official policy/category evidence separately for DE, FR, IT, ES, NL, and BE. A pass in one country does not prove another country's category path, field limits, prohibited wording, or Search Terms policy; BE has its own storefront at `amazon.com.be`; NL uses `amazon.nl`. Apply CATEGORY_SOURCE_AND_SELECTION_GATE_V2 to every country: actual storefront evidence, a same-market SellerSprite competitor/detail-node crosscheck, or actual Seller Central selection evidence. Translated, guessed or single-provider-tree paths fail. Record reference versus verified account selection explicitly.

## Files

- Listing DOCX contains only the immutable template sections.
- Keyword evidence and QA stay internal by default; do not create separate files unless the user asks for them. If a local DOCX is explicitly requested, it still contains only the immutable template sections.
- Run the structural validator and then render the DOCX for visual inspection.
- “Template-faithful” means format and skeleton are unchanged; text length may naturally change wrapping.
- For Feishu, fetch the canonical template and final document with `--detail full`; compare block order, heading levels, highlight style, blank paragraphs and table dimensions. Content quality may change, structure may not.
- If DOCX and Feishu are both delivered, normalized facts and copy must match field by field even though their canonical table skeletons differ.
