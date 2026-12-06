"""Validate structural evidence constraints for Amazon review analysis payloads.

This checker does not decide whether a theme is true.  It checks whether the
analysis can be traced back to a declared scope and a unique review inventory.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from numbers import Real
from pathlib import Path
from typing import Any


ALLOWED_ASIN_ROLES = {"parent", "child", "unknown"}
ALLOWED_COLLECTION_STATUSES = {
    "COMPLETE_PUBLIC",
    "PAGE_LIMITED",
    "SAMPLED",
    "BLOCKED",
}
ALLOWED_CLASSIFICATIONS = {
    "product_reliability",
    "usability_setup",
    "listing_expectation",
    "service_logistics",
    "other",
}
ALLOWED_CONFIDENCE = {"signal", "supported", "needs_evidence"}


def _issue(severity: str, code: str, message: str) -> dict[str, str]:
    return {"severity": severity, "code": code, "message": message}


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_number(value: Any) -> bool:
    return isinstance(value, Real) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _append_missing_top_level_issues(payload: Mapping[str, Any], issues: list[dict[str, str]]) -> None:
    if not isinstance(payload.get("scope"), Mapping):
        issues.append(_issue("error", "MISSING_SCOPE", "payload.scope must be an object."))
    if not isinstance(payload.get("reviews"), list):
        issues.append(_issue("error", "MISSING_REVIEWS", "payload.reviews must be a list."))
    if not isinstance(payload.get("themes"), list):
        issues.append(_issue("error", "MISSING_THEMES", "payload.themes must be a list."))


def _validate_scope(scope: Mapping[str, Any], issues: list[dict[str, str]]) -> tuple[bool, str | None, tuple[float, float] | None]:
    if not _is_nonempty_string(scope.get("marketplace")):
        issues.append(_issue("error", "MISSING_MARKETPLACE", "scope.marketplace is required."))
    if not _is_nonempty_string(scope.get("asin")):
        issues.append(_issue("error", "MISSING_ASIN", "scope.asin is required."))

    asin_role = scope.get("asin_role")
    if asin_role not in ALLOWED_ASIN_ROLES:
        issues.append(
            _issue(
                "error",
                "INVALID_ASIN_ROLE",
                "scope.asin_role must be parent, child, or unknown.",
            )
        )

    all_variants = scope.get("all_variants")
    if not isinstance(all_variants, bool):
        issues.append(
            _issue("error", "INVALID_ALL_VARIANTS_FLAG", "scope.all_variants must be true or false.")
        )
        all_variants = False
    elif all_variants:
        issues.append(
            _issue(
                "warning",
                "ALL_VARIANTS_SCOPE",
                "All-variants analysis can mix product variants; do not attribute a theme to one variant without separate evidence.",
            )
        )

    target_variant = scope.get("target_variant")
    if not all_variants and not _is_nonempty_string(target_variant):
        issues.append(
            _issue(
                "error",
                "MISSING_TARGET_VARIANT",
                "scope.target_variant is required when scope.all_variants is false.",
            )
        )
        target_variant = None
    elif not _is_nonempty_string(target_variant):
        target_variant = None
    else:
        target_variant = target_variant.strip()

    star_range = scope.get("star_range")
    validated_star_range: tuple[float, float] | None = None
    if not isinstance(star_range, Mapping):
        issues.append(_issue("error", "MISSING_STAR_RANGE", "scope.star_range must contain min and max ratings."))
    else:
        minimum = star_range.get("min")
        maximum = star_range.get("max")
        if (
            not _is_number(minimum)
            or not _is_number(maximum)
            or minimum < 1
            or maximum > 5
            or minimum > maximum
        ):
            issues.append(
                _issue(
                    "error",
                    "INVALID_STAR_RANGE",
                    "scope.star_range.min and max must be numbers from 1 through 5, with min no greater than max.",
                )
            )
        else:
            validated_star_range = (float(minimum), float(maximum))

    sample_limit = scope.get("sample_limit")
    if not _is_int(sample_limit) or sample_limit <= 0:
        issues.append(_issue("error", "INVALID_SAMPLE_LIMIT", "scope.sample_limit must be a positive integer."))

    collection_status = scope.get("collection_status")
    if collection_status is None:
        issues.append(
            _issue(
                "error",
                "MISSING_COLLECTION_STATUS",
                "scope.collection_status is required for a review-analysis payload.",
            )
        )
    elif collection_status not in ALLOWED_COLLECTION_STATUSES:
        issues.append(
            _issue(
                "error",
                "INVALID_COLLECTION_STATUS",
                "scope.collection_status must be COMPLETE_PUBLIC, PAGE_LIMITED, SAMPLED, or BLOCKED.",
            )
        )

    return bool(all_variants), target_variant, validated_star_range


def _validate_reviews(
    reviews: list[Any],
    all_variants: bool,
    target_variant: str | None,
    star_range: tuple[float, float] | None,
    issues: list[dict[str, str]],
) -> set[str]:
    review_ids: set[str] = set()
    for index, review in enumerate(reviews):
        location = f"reviews[{index}]"
        if not isinstance(review, Mapping):
            issues.append(_issue("error", "INVALID_REVIEW", f"{location} must be an object."))
            continue

        review_id = review.get("review_id")
        if not _is_nonempty_string(review_id):
            issues.append(_issue("error", "MISSING_REVIEW_ID", f"{location}.review_id is required."))
        elif review_id in review_ids:
            issues.append(
                _issue("error", "DUPLICATE_REVIEW_ID", f"{location}.review_id duplicates {review_id!r}.")
            )
        else:
            review_ids.add(review_id)

        rating = review.get("rating")
        if not _is_number(rating) or rating < 1 or rating > 5:
            issues.append(_issue("error", "INVALID_RATING", f"{location}.rating must be a number from 1 through 5."))
        elif star_range is not None and not (star_range[0] <= float(rating) <= star_range[1]):
            issues.append(
                _issue(
                    "error",
                    "RATING_OUT_OF_SCOPE",
                    f"{location}.rating {rating} is outside the declared {star_range[0]:g}-{star_range[1]:g} star range.",
                )
            )

        if not _is_nonempty_string(review.get("date")):
            issues.append(_issue("error", "MISSING_REVIEW_DATE", f"{location}.date is required."))

        variant = review.get("variant")
        if not _is_nonempty_string(variant):
            issues.append(_issue("error", "MISSING_REVIEW_VARIANT", f"{location}.variant is required; use 'not displayed' when the source omits it."))
        elif not all_variants and target_variant is not None and variant.strip() != target_variant:
            issues.append(
                _issue(
                    "error",
                    "REVIEW_VARIANT_MISMATCH",
                    f"{location}.variant does not match scope.target_variant.",
                )
            )

        source_url = review.get("source_url")
        if not _is_nonempty_string(source_url):
            issues.append(_issue("error", "MISSING_SOURCE_URL", f"{location}.source_url is required."))
        elif not source_url.strip().lower().startswith(("https://", "http://")):
            issues.append(_issue("error", "INVALID_SOURCE_URL", f"{location}.source_url must be an HTTP(S) URL."))

        if not _is_nonempty_string(review.get("excerpt")):
            issues.append(_issue("error", "MISSING_EXCERPT", f"{location}.excerpt is required."))

    return review_ids


def _validate_themes(themes: list[Any], review_ids: set[str], issues: list[dict[str, str]]) -> None:
    for index, theme in enumerate(themes):
        location = f"themes[{index}]"
        if not isinstance(theme, Mapping):
            issues.append(_issue("error", "INVALID_THEME", f"{location} must be an object."))
            continue

        if not _is_nonempty_string(theme.get("theme_id")):
            issues.append(_issue("error", "MISSING_THEME_ID", f"{location}.theme_id is required."))
        if not _is_nonempty_string(theme.get("label")):
            issues.append(_issue("error", "MISSING_THEME_LABEL", f"{location}.label is required."))
        if theme.get("classification") not in ALLOWED_CLASSIFICATIONS:
            issues.append(
                _issue(
                    "error",
                    "INVALID_THEME_CLASSIFICATION",
                    f"{location}.classification is not an allowed diagnosis layer.",
                )
            )
        if theme.get("confidence") not in ALLOWED_CONFIDENCE:
            issues.append(
                _issue(
                    "error",
                    "INVALID_THEME_CONFIDENCE",
                    f"{location}.confidence must be signal, supported, or needs_evidence.",
                )
            )

        theme_review_ids = theme.get("review_ids")
        if not isinstance(theme_review_ids, list) or not theme_review_ids:
            issues.append(_issue("error", "MISSING_THEME_REVIEW_IDS", f"{location}.review_ids must be a non-empty list."))
            continue

        unique_theme_review_ids: set[str] = set()
        for review_id in theme_review_ids:
            if not _is_nonempty_string(review_id) or review_id not in review_ids:
                issues.append(
                    _issue(
                        "error",
                        "THEME_UNKNOWN_REVIEW_ID",
                        f"{location}.review_ids includes a review not present in payload.reviews.",
                    )
                )
                continue
            if review_id in unique_theme_review_ids:
                issues.append(
                    _issue(
                        "error",
                        "DUPLICATE_THEME_REVIEW_ID",
                        f"{location}.review_ids repeats {review_id!r}; count unique review IDs only.",
                    )
                )
            unique_theme_review_ids.add(review_id)

        evidence_count = theme.get("evidence_count")
        if not _is_int(evidence_count):
            issues.append(_issue("error", "INVALID_THEME_COUNT", f"{location}.evidence_count must be an integer."))
        elif evidence_count != len(unique_theme_review_ids):
            issues.append(
                _issue(
                    "error",
                    "THEME_COUNT_MISMATCH",
                    f"{location}.evidence_count must equal its unique review_ids count.",
                )
            )


def validate_payload(payload: Any) -> list[dict[str, str]]:
    """Return structural errors and warnings for a review-analysis payload."""
    if not isinstance(payload, Mapping):
        return [_issue("error", "INVALID_PAYLOAD", "Payload must be a JSON object.")]

    issues: list[dict[str, str]] = []
    _append_missing_top_level_issues(payload, issues)

    scope = payload.get("scope")
    if isinstance(scope, Mapping):
        all_variants, target_variant, star_range = _validate_scope(scope, issues)
    else:
        all_variants, target_variant, star_range = False, None, None

    reviews = payload.get("reviews")
    if isinstance(reviews, list):
        review_ids = _validate_reviews(reviews, all_variants, target_variant, star_range, issues)
    else:
        review_ids = set()

    themes = payload.get("themes")
    if isinstance(themes, list):
        _validate_themes(themes, review_ids, issues)

    return issues


def _load_payload(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="Path to a JSON review-analysis payload.")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Issue output format.")
    args = parser.parse_args(argv)

    try:
        payload = _load_payload(args.payload)
    except (OSError, json.JSONDecodeError) as exc:
        issues = [_issue("error", "INVALID_JSON", f"Unable to read JSON payload: {exc}")]
    else:
        issues = validate_payload(payload)

    if args.format == "json":
        print(json.dumps(issues, ensure_ascii=False, indent=2))
    elif not issues:
        print("VALID: no structural issues found.")
    else:
        for issue in issues:
            print(f"{issue['severity'].upper()} [{issue['code']}] {issue['message']}")

    return 1 if any(issue["severity"] == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
