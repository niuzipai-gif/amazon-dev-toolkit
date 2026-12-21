---
name: amazon-review-evidence-analysis
description: Analyze Amazon reviews for a specified marketplace, ASIN, variant, and star range when the user needs source-backed pain points rather than a generic sentiment summary.
---

# Amazon Review Evidence Analysis

## 执行前先看模式

按当前项目规则读取项目根的 toolkit.local.json。默认 training。缺配置、模式无效或用户要求演练时，只用题给资料和本地文件，禁用网页、外部接口、付费、消息和线上写入。缺证据标待核，不能假装已查或交付定稿。下文在线步骤仅供明确选择 business 的正式任务。个人配置只用于解析环境，不代表授权。收费先列数量和预计消耗等确认，不碰采购车、不外传内部资料。浏览器按项目规则使用本人已有登录态，遇验证即停。

Use this skill to turn a bounded Amazon review set into review-level evidence,
overlapping themes, and testable product or Listing actions. It is a local
workflow: it does not require WorkBuddy or any other paid service.

## Establish the evidence boundary first

Before collecting reviews, state the marketplace, ASIN or product URL, parent or
child role, target variant (or explicit all-variants scope), star range, filters,
and requested sample limit. Do not silently switch marketplace, mix variants,
or imply a filter was applied when the source cannot provide it.

Read [the input and evidence contract](references/input-and-evidence-contract.md)
before collecting or validating review records. It defines the minimum payload,
source rules, and the distinction between unavailable data and absent problems.

## Build an auditable review inventory

For every review used in a theme, retain a stable source review identifier,
rating, date, variant as displayed, source URL, and a minimal excerpt or
faithful evidence note. Never invent a review, variant, filter result, or review
identifier. If the source cannot expose a stable record, describe that
limitation and do not use the record for unique-count claims.

Use the included checker before presenting counts:

```powershell
python scripts/validate_review_analysis.py <payload.json> --format text
```

The checker verifies scope, star range, unique review IDs, variant alignment,
and whether theme counts trace back to the inventory. It validates structure;
it does not prove the research conclusion.

## Analyze without overclaiming

- Themes may overlap, but calculate each theme's count from unique review IDs.
- Separate `product_reliability` and `usability_setup` observations from
  `listing_expectation` and `service_logistics` observations. A complaint about
  documentation or delivery is not automatically a product defect.
- Label a theme `signal`, `supported`, or `needs_evidence` according to its
  actual review support. Do not infer causality, sales impact, conversion impact,
  or prevalence beyond the captured sample.
- In an all-variants scope, describe the aggregation and avoid attributing a
  finding to one child variation unless that child's evidence is separately
  captured.

## Deliver a decision-ready report

Read [the output contract](references/output-contract.md) when drafting the
report. Include scope and data quality, the review-level inventory, a theme
table with source IDs, product-vs-Listing diagnosis, and testable next actions
with stop conditions.

Keep customer-identifying information out of the deliverable. Use only the
minimum review excerpt needed for auditability; retain source links rather than
republishing full review text.

## Consumer workflow integration (REVIEW_EVIDENCE_GATE_V1)

When a product-selection, development, competitor, or Listing workflow makes a
review-based conclusion, read [the consumer integration contract](references/consumer-integration-contract.md)
and include its compact status block before the conclusion. Do not invoke this
skill merely because a workflow records a displayed rating or review count.

The consumer contract preserves the same scope, source, collection-status, and
product-vs-Listing boundaries across workflows. It does not weaken any
selection, profit, compliance, IP, template, or publication gate.

## Tool and authorization boundaries

- Use public product/review pages, user-provided exports, or tools the user has
  explicitly authorized. WorkBuddy is optional, not a dependency.
- Do not accept login terms, complete verification, start a paid tool, or spend
  credits automatically. Before a paid action, show the exact price and scope
  and obtain a fresh confirmation.
- When a requested source or filter is unavailable, report the gap and provide
  the smallest practical collection or verification action instead of filling it
  with generic sentiment analysis.
