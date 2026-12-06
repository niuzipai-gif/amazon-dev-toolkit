# Consumer integration contract

Use this contract when another Amazon workflow makes a conclusion from buyer
reviews. It keeps review collection, source limitations, and product-vs-Listing
diagnosis consistent without forcing review collection into workflows that only
record a displayed rating or review count.

## 触发与不触发

Trigger `amazon-review-evidence-analysis` when a workflow uses reviews to
support a pain point, buyer expectation, product change, sample test, return
prevention, Listing information order, or a claim such as “high-frequency” or
“main reason”.

Use `NOT_REQUIRED` when the workflow does not make a conclusion from review
content. A displayed rating, review-count screen, or non-conclusive discovery
signal alone does not require a review-analysis payload.

## 评论证据状态

Review-analysis payloads use one of these four values:

- `COMPLETE_PUBLIC`: the declared public review scope was page-walked and
  deduplicated;
- `PAGE_LIMITED`: a page, access, or source limit stopped the declared scope;
- `SAMPLED`: a requested cap or manual selection defines the reviewed set;
- `BLOCKED`: no usable review source was collected.

Only `COMPLETE_PUBLIC` may be described as complete for the declared public
scope. `PAGE_LIMITED`, `SAMPLED`, and `BLOCKED` support only a bounded signal
or next verification action, never a dominant-cause, all-review, or
variant-wide conclusion.

## 最小交接字段

When triggered, record marketplace, ASIN, parent/child or all-variants scope,
target variant when applicable, star range, source, requested count, captured
count, `collection_status`, and source limitations. Every theme that has a
count must be traceable to review ID, rating, date, displayed variant, source
URL, and a minimal evidence note through the canonical payload validator.

## 业务动作边界

Review evidence can support a hypothesis, sample check, Listing information
order, or a stop condition. It does not prove sales, conversion causality, or
the facts of the user's own SKU. 竞品评论不能成为本品事实；本品声明仍须由已确认的产品事实、测试或品牌确认支持。

For product selection, review evidence cannot bypass direct-form competition,
new-product-cluster, differentiation, supply, profit, logistics, compliance,
IP, or writeback gates.

## SIF/SellerSprite 可选适配器

Public Amazon pages and user-provided exports are the default sources. SIF,
SellerSprite, WorkBuddy, or another paid source is optional and requires the
user's authorization immediately before any billable or quota-consuming call.
If a connector returns records without the canonical minimum fields, preserve
it as an auxiliary observation rather than counting it in a theme. A connector
failure is `BLOCKED`, not evidence that no buyer problem exists.

## 输出短块

Place this block before any review-based conclusion:

```markdown
### 评论证据状态
- 范围：{marketplace} / {asin} / {parent-child-or-all-variants} / {star-range}
- 来源与覆盖：{source}；请求 {requested_count}，实际 {captured_count}
- 状态：{collection_status}
- 限制：{limitation-or-none}
```
