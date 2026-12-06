#!/usr/bin/env python3
"""Fill the selected immutable UK or EU Amazon listing DOCX."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from docx_template import (
    EU_LANGUAGE_LABELS,
    EU_LOCALES,
    body_parts,
    bundled_template,
    file_sha256,
    get_profile,
    load_json,
    parse_xml,
    read_document_xml,
    set_text_nodes,
    shape_fingerprint,
    table_matrix,
    validate_payload,
    write_docx_from_template,
    xml_bytes,
)


def _fill_common(paragraphs, data: dict) -> None:
    values = {
        0: [data["document_title"]],
        1: [f"上架国家：{data['marketplace']}"],
        2: ["账号："],
        3: [data["account"]],
        4: ["尺寸："],
        5: [f"长宽高（cm）：{data['dimensions_cm']}"],
        6: [f"重量（g）：{data['weight_g']}"],
        7: [f"成本（元）：{data['cost_cny']}"],
        8: [f"备货周期：{data['lead_time']}"],
        9: ["二、中文"],
        10: [f"商品名称（75字符）：{data['chinese']['item_name']}"],
        11: [f"商品亮点（125字符）：{data['chinese']['item_highlights']}"],
        12: ["五点描述："],
    }
    for index, texts in values.items():
        set_text_nodes(paragraphs[index], texts, f"paragraph[{index}]")


def _fill_uk(paragraphs, table, data: dict) -> dict[str, object]:
    _fill_common(paragraphs, data)
    fixed = {
        18: ["关键词", "："],
        19: ["、".join(data["chinese"]["keywords"])],
        20: ["三、英语"],
        21: ["类目", f"：{data['english']['category']}"],
        22: ["商品名称（75字符）", f"：{data['english']['item_name']}"],
        23: [f"商品亮点（125字符）：{data['english']['item_highlights']}"],
        24: ["五点描述", "："],
        30: ["关键词", "："],
        31: ["、".join(data["english"]["keywords"])],
    }
    for index, texts in fixed.items():
        set_text_nodes(paragraphs[index], texts, f"paragraph[{index}]")
    for offset, bullet in enumerate(data["chinese"]["bullets"]):
        set_text_nodes(
            paragraphs[13 + offset], [bullet["lead"], bullet["body"]],
            f"Chinese bullet {offset + 1}",
        )
    for offset, bullet in enumerate(data["english"]["bullets"]):
        set_text_nodes(paragraphs[25 + offset], [bullet], f"English bullet {offset + 1}")

    matrix = table_matrix(table, "uk")
    for column, value in enumerate(("变体", "中文", "英文", "售价")):
        set_text_nodes(matrix[0][column], [value], f"UK table header {column + 1}")
    for row_index, variant in enumerate(data["variants"], 1):
        for column, key in enumerate(("label", "chinese", "english", "price")):
            set_text_nodes(matrix[row_index][column], [variant[key]], f"UK table {row_index},{column}")

    backend = " ".join(data["english"]["backend_search_terms"])
    return {
        "english_item_name_characters": len(data["english"]["item_name"]),
        "english_item_highlights_characters": len(data["english"]["item_highlights"]),
        "backend_search_terms_utf8_bytes": len(backend.encode("utf-8")),
    }


def _fill_eu(paragraphs, table, data: dict) -> dict[str, object]:
    _fill_common(paragraphs, data)
    set_text_nodes(paragraphs[18], ["三、其他"], "EU multilingual heading")
    for offset, bullet in enumerate(data["chinese"]["bullets"]):
        set_text_nodes(paragraphs[13 + offset], [bullet], f"EU Chinese bullet {offset + 1}")

    # German uniquely keeps its category value on a separate paragraph in the mother template.
    de = data["locales"]["de"]
    de_fixed = {
        19: [EU_LANGUAGE_LABELS["de"]], 20: ["类目", "："], 21: [de["category"]],
        22: ["商品名称（75字符）", f"：{de['item_name']}"],
        23: [f"商品亮点（125字符）：{de['item_highlights']}"],
        24: ["五点描述", "："], 30: ["关键词", "："], 31: [";".join(de["keywords"])],
    }
    for index, texts in de_fixed.items():
        set_text_nodes(paragraphs[index], texts, f"EU German paragraph[{index}]")
    for offset, bullet in enumerate(de["bullets"]):
        set_text_nodes(paragraphs[25 + offset], [bullet], f"German bullet {offset + 1}")

    starts = {"fr": 32, "it": 44, "es": 56, "nl": 68, "be": 80}
    for code, start in starts.items():
        block = data["locales"][code]
        fixed = {
            start: [EU_LANGUAGE_LABELS[code]],
            start + 1: ["类目", f"：{block['category']}"],
            start + 2: ["商品名称（75字符）", f"：{block['item_name']}"],
            start + 3: [f"商品亮点（125字符）：{block['item_highlights']}"],
            start + 4: ["五点描述", "："],
            start + 10: ["关键词", "："],
            start + 11: [";".join(block["keywords"])],
        }
        for index, texts in fixed.items():
            set_text_nodes(paragraphs[index], texts, f"EU {code} paragraph[{index}]")
        for offset, bullet in enumerate(block["bullets"]):
            set_text_nodes(paragraphs[start + 5 + offset], [bullet], f"{code} bullet {offset + 1}")

    matrix = table_matrix(table, "eu")
    for column, value in enumerate(("中文", "德国", "法国", "意大利", "西班牙", "荷兰", "比利时"), 1):
        set_text_nodes(matrix[0][column], [value], f"EU table header {column}")
    keys = ("label", "chinese", "de", "fr", "it", "es", "nl", "be")
    for row_index, variant in enumerate(data["variants"], 1):
        for column, key in enumerate(keys):
            set_text_nodes(matrix[row_index][column], [variant[key]], f"EU table {row_index},{column}")
    set_text_nodes(matrix[4][0], ["售价"], "EU price row label")
    for column, code in enumerate(EU_LOCALES, 2):
        set_text_nodes(matrix[4][column], [data["prices"][code]], f"EU price {code}")

    item_name_chars = {
        code: len(data["locales"][code]["item_name"]) for code in EU_LOCALES
    }
    item_highlights_chars = {
        code: len(data["locales"][code]["item_highlights"]) for code in EU_LOCALES
    }
    backend_bytes = {
        code: len(" ".join(data["locales"][code]["backend_search_terms"]).encode("utf-8"))
        for code in EU_LOCALES
    }
    return {
        "locale_item_name_characters": item_name_chars,
        "locale_item_highlights_characters": item_highlights_chars,
        "locale_search_terms_utf8_bytes": backend_bytes,
    }


def fill(data_path: Path, output: Path, template: Path | None = None) -> dict[str, object]:
    raw = load_json(data_path)
    data = validate_payload(raw)
    profile = get_profile(data["template_id"])
    template = template or bundled_template(profile.template_id)
    if template.resolve() == output.resolve():
        raise ValueError("Output must not overwrite the immutable mother template")
    actual_hash = file_sha256(template)
    if actual_hash != profile.sha256:
        raise ValueError(
            f"{profile.template_id.upper()} mother template SHA-256 mismatch: "
            f"expected {profile.sha256}, got {actual_hash}"
        )

    source_xml = read_document_xml(template)
    source_shape = shape_fingerprint(source_xml)
    root = parse_xml(source_xml)
    paragraphs, table = body_parts(root, profile)
    metrics = _fill_uk(paragraphs, table, data) if profile.template_id == "uk" else _fill_eu(paragraphs, table, data)

    output_xml = xml_bytes(root)
    output_shape = shape_fingerprint(output_xml)
    if output_shape != source_shape:
        raise ValueError(
            f"Template shape changed before save: source {source_shape}, output {output_shape}"
        )
    write_docx_from_template(template, output, output_xml)
    return {
        "output": str(output.resolve()),
        "template_id": profile.template_id,
        "template_sha256": actual_hash,
        "shape_fingerprint": output_shape,
        **metrics,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="UTF-8 listing JSON")
    parser.add_argument("output", type=Path, help="Output .docx")
    parser.add_argument("--template", type=Path, help="Override template for controlled tests only")
    args = parser.parse_args()
    try:
        report = fill(args.data, args.output, args.template)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
