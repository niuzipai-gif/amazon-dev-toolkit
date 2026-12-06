# Input and evidence contract

## Confirmed scope

Declare this scope before fetching or reading a review sample:

| Field | Requirement |
| --- | --- |
| `marketplace` | Amazon marketplace, such as `US`, `UK`, or `DE`. Do not infer it from a seller or brand. |
| `asin` | Exact inspected ASIN or the reviewed product page ASIN. |
| `asin_role` | `parent`, `child`, or `unknown`; record `unknown` rather than guessing. |
| `all_variants` | Boolean. `false` means all counted reviews must match `target_variant` exactly as displayed. |
| `target_variant` | Required when `all_variants` is `false`; retain source wording, do not normalize it into an inferred variant. |
| `star_range` | Inclusive numerical minimum and maximum from 1 through 5. |
| `sample_limit` | Positive integer requested or actually capped for the collection. |
| `collection_status` | Required collection result: `COMPLETE_PUBLIC`, `PAGE_LIMITED`, `SAMPLED`, or `BLOCKED`. `NOT_REQUIRED` is only for a consumer workflow that did not invoke review analysis, so it is not valid in this payload. |
| filters | State time, keyword, sampling, and source-page filters; mark each unavailable filter as `not available`, never as applied. |

If Amazon presents an all-variants review page, set `all_variants` to `true` even
when the product selector currently shows a child. Do not convert an aggregated
finding into a child-variation conclusion.

## Review-level evidence record

Every review that supports a counted theme must contain:

```json
{
  "review_id": "stable platform ID or review permalink identifier",
  "rating": 1,
  "date": "as displayed by the source",
  "variant": "as displayed, or not displayed",
  "source_url": "https://...",
  "excerpt": "minimal source-backed excerpt or evidence note"
}
```

Use an actual stable platform review identifier or a permalink-derived review
identifier. If the page exposes neither, preserve the visible source link as a
collection limitation but do not fabricate IDs or use the record in a unique
review count. A source export may supply the identifier if its provenance is
recorded.

Only retain the smallest excerpt that lets a reviewer check the theme. Remove
customer names, profile details, order details, addresses, and other personal
information from the working payload and final report.

## Evidence-quality statement

Report all of the following alongside the inventory:

- source type and URL(s), retrieval date, page/result count if visible, and the
  actual number of unique review records captured;
- requested filters, filters actually applied, filters unavailable, and whether
  the sample is complete, page-limited, or manually sampled;
- whether the source is parent, child, or all-variants, and whether the review
  page exposes a displayed variant for each record;
- gaps that prevent a conclusion, including inaccessible pages, missing dates,
  absent stable review IDs, or ambiguous product scope.

An unavailable filter, empty page, or incomplete sample is a data-quality
finding. It is not evidence that no relevant complaint exists.

Use `COMPLETE_PUBLIC` only after page-walking and deduplicating the declared
public scope. Use `PAGE_LIMITED` when access or result pages stopped the
collection, `SAMPLED` when a requested cap or manual sample defines the set,
and `BLOCKED` when no usable source could be collected. The structural
validator checks that the status is declared; it cannot prove page coverage.

## Payload shape for the validator

The validator expects a JSON object with `scope`, `reviews`, and `themes`.
Themes are allowed to overlap, but each theme's `evidence_count` must equal the
number of unique `review_ids` named by that theme.

```json
{
  "scope": {
    "marketplace": "US",
    "asin": "B0EXAMPLE",
    "asin_role": "child",
    "target_variant": "Purple / 64GB",
    "all_variants": false,
    "star_range": {"min": 1, "max": 3},
    "sample_limit": 20
  },
  "reviews": [],
  "themes": []
}
```

Empty `reviews` or `themes` lists are structurally allowed only when the report
explicitly explains why the source yielded no usable evidence; they do not
justify a no-problem conclusion.
