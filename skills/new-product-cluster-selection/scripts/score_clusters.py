"""Score normalized Amazon recent-product clusters.

The script intentionally does not fetch Amazon/SellerSprite data. It turns a
normalized recent ASIN pool into auditable cluster metrics so the selection
skill does not hand-calculate ratios or accidentally count child variations.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


def number(value: Any) -> float | None:
    if value in (None, "") or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parent_key(item: dict[str, Any]) -> str:
    return str(item.get("parent_asin") or item.get("asin") or "").strip()


def score_group(
    cluster_id: str,
    items: list[dict[str, Any]],
    early_floor: float,
    strong_floor: float,
    min_sample: int,
) -> dict[str, Any]:
    # Keep the first row for a parent. The caller may still inspect duplicate
    # rows in the raw input; they must not inflate cluster sales.
    unique: dict[str, dict[str, Any]] = {}
    for item in items:
        key = parent_key(item)
        if not key or item.get("is_variant") is True:
            continue
        unique.setdefault(key, item)

    units = [number(item.get("units")) for item in unique.values()]
    valid_units = [value for value in units if value is not None and value >= 0]
    ages = [number(item.get("available_days")) for item in unique.values()]
    valid_ages = [value for value in ages if value is not None and value >= 0]
    sample_count = len(unique)
    qualified_count = sum(value >= early_floor for value in valid_units)
    strong_count = sum(value >= strong_floor for value in valid_units)
    total_units = sum(valid_units)
    top_units = max(valid_units, default=0)
    pass_rate = qualified_count / sample_count if sample_count else None
    concentration = top_units / total_units if total_units else None
    median_units = statistics.median(valid_units) if valid_units else None
    avg_age = statistics.mean(valid_ages) if valid_ages else None
    complete_dates = len(valid_ages) == sample_count and sample_count > 0

    if sample_count < min_sample:
        judgement = "待验证"
    elif strong_count >= 1 and qualified_count <= 1:
        judgement = "单点爆款"
    elif (
        qualified_count >= 3
        and strong_count >= 1
        and pass_rate is not None
        and pass_rate >= 0.30
        and concentration is not None
        and concentration <= 0.60
        and complete_dates
    ):
        judgement = "强新品簇"
    elif qualified_count >= 2 or strong_count >= 1:
        judgement = "观察簇"
    else:
        judgement = "待验证"

    return {
        "新品簇ID": cluster_id,
        "新品簇名称": next(
            (str(item.get("cluster_name")).strip() for item in unique.values() if item.get("cluster_name")),
            cluster_id,
        ),
        "新品簇样本数": sample_count,
        "新品簇销量达标数": qualified_count,
        "新品簇强达标数": strong_count,
        "新品簇达标率": round(pass_rate, 4) if pass_rate is not None else None,
        "新品簇中位月销量": round(median_units, 2) if median_units is not None else None,
        "新品簇头部集中度": round(concentration, 4) if concentration is not None else None,
        "新品簇平均上架天数": round(avg_age, 2) if avg_age is not None else None,
        "日期证据完整": complete_dates,
        "簇内月销量合计": round(total_units, 2),
        "新品簇判定": judgement,
        "去重ASIN": list(unique),
    }


def score_payload(payload: dict[str, Any]) -> dict[str, Any]:
    early_floor = float(payload.get("early_units_floor", 50))
    strong_floor = float(payload.get("strong_units_floor", 100))
    min_sample = int(payload.get("min_sample", 3))
    groups: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in payload.get("items", []):
        cluster_id = str(item.get("cluster_id") or "").strip()
        if cluster_id:
            groups[cluster_id].append(item)

    clusters = [
        score_group(cluster_id, items, early_floor, strong_floor, min_sample)
        for cluster_id, items in sorted(groups.items())
    ]
    return {
        "marketplace": payload.get("marketplace"),
        "data_month": payload.get("data_month"),
        "recent_window_days": payload.get("recent_window_days", 90),
        "early_units_floor": early_floor,
        "strong_units_floor": strong_floor,
        "clusters": clusters,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
    result = score_payload(payload)
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
