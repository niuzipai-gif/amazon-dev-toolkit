# Output contract

Deliver a concise evidence report whose conclusions stay within the collected
review set. Do not turn comment frequency into market share, sales, conversion,
or causal product-performance claims.

## 1. Scope and evidence quality

State marketplace, ASIN, parent/child/all-variants role, exact target variant
or aggregation, star range, requested versus captured review count, source
URLs, collection date, and applied/unavailable filters. State exactly one
`collection_status`: `COMPLETE_PUBLIC`, `PAGE_LIMITED`, `SAMPLED`, or
`BLOCKED`.

Use this compact block before conclusions:

```markdown
### 评论证据状态
- 范围：{marketplace} / {asin} / {parent-child-or-all-variants} / {star-range}
- 来源与覆盖：{source}；请求 {requested_count}，实际 {captured_count}
- 状态：{collection_status}
- 限制：{limitation-or-none}
```

Only `COMPLETE_PUBLIC` may be described as complete for its declared public
scope. `PAGE_LIMITED`, `SAMPLED`, and `BLOCKED` cannot support all-review,
dominant-cause, or variant-wide claims; they support only a bounded signal or a
next verification action.

## 2. Review inventory

Provide a compact table or appendix with one row per evidence record:

| Review ID | Rating | Date | Displayed variant | Source | Minimal evidence note |
| --- | --- | --- | --- | --- | --- |

Use source links and short notes instead of full review text. Exclude customer
names and all other personal details.

## 3. Theme table

Themes can overlap. Count only unique review IDs within each theme and show the
IDs used, rather than claiming the themes sum to the full sample.

| Theme | Diagnosis layer | Unique review IDs | Count | Confidence | What the evidence supports |
| --- | --- | --- | ---: | --- | --- |

Diagnosis layers are:

- `product_reliability`: durability, failures, instability, or functional defects;
- `usability_setup`: onboarding, controls, assembly, instructions, or workflow friction;
- `listing_expectation`: image, copy, specification, compatibility, or promise mismatch;
- `service_logistics`: delivery, packaging, replacement, support, or fulfillment;
- `other`: a bounded observation that does not fit the layers above.

Use `signal` for a limited or ambiguous pattern, `supported` only when the
captured records directly substantiate the described theme, and `needs_evidence`
when a plausible explanation still needs another source or test.

## 4. Product versus Listing diagnosis

Explicitly separate what is directly evidenced as a product issue from what is
more plausibly a Listing, documentation, service, or logistics issue. Record
mixed or ambiguous cases as such; do not solve a product defect with a Listing
rewrite, or label an expectation mismatch a defect without evidence.

## 5. Actions and stop conditions

For each priority action, write:

| Priority | Evidence-backed hypothesis | Proposed action | Verification method | Stop condition |
| --- | --- | --- | --- | --- |

Examples of valid verification methods include a sample inspection, supplier
test, revised instruction usability test, compatibility check, or a separately
scoped review sample. Stop when the evidence does not distinguish competing
explanations, the sample cannot support a variant-specific claim, or the action
would require an unverified product or compliance promise.
