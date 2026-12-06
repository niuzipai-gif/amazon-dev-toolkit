#!/usr/bin/env python3
"""Validate semantic content and full-package fidelity for UK or EU listing DOCX."""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

from lxml import etree

from docx_template import (
    EU_LANGUAGE_LABELS,
    EU_LOCALES,
    PLACEHOLDER_RE,
    body_parts,
    bundled_template,
    file_sha256,
    get_profile,
    load_json,
    parse_xml,
    read_document_xml,
    shape_fingerprint,
    table_matrix,
    validate_payload,
    visible_text,
)


def _check_package(template: Path, docx: Path, errors: list[str]) -> None:
    if not zipfile.is_zipfile(docx):
        raise ValueError(f"Not a valid DOCX/ZIP package: {docx}")
    with zipfile.ZipFile(template) as mother, zipfile.ZipFile(docx) as package:
        bad = package.testzip()
        if bad:
            errors.append(f"ZIP CRC failed for {bad}")
        required = {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
        missing = sorted(required - set(package.namelist()))
        if missing:
            errors.append(f"Missing package members: {missing}")
        package_counts = Counter(package.namelist())
        mother_counts = Counter(mother.namelist())
        duplicates = sorted(name for name, count in package_counts.items() if count > 1)
        if duplicates:
            errors.append(f"DOCX contains duplicate ZIP members: {duplicates}")
        if package_counts != mother_counts:
            errors.append("DOCX package member list differs from the selected mother template")
        else:
            for name in mother.namelist():
                if name != "word/document.xml" and package.read(name) != mother.read(name):
                    errors.append(f"Immutable package member changed: {name}")
        for name in package.namelist():
            if name.endswith((".xml", ".rels")):
                try:
                    etree.fromstring(package.read(name))
                except etree.XMLSyntaxError as exc:
                    errors.append(f"Malformed XML part {name}: {exc}")


def _expect(paragraphs, expected: dict[int, str], errors: list[str]) -> None:
    for index, value in expected.items():
        actual = visible_text(paragraphs[index])
        if actual != value:
            errors.append(f"paragraph[{index}] expected {value!r}, got {actual!r}")


def _validate_common(paragraphs, data: dict, errors: list[str]) -> None:
    _expect(
        paragraphs,
        {
            0: data["document_title"], 1: f"上架国家：{data['marketplace']}", 2: "账号：",
            3: data["account"], 4: "尺寸：", 5: f"长宽高（cm）：{data['dimensions_cm']}",
            6: f"重量（g）：{data['weight_g']}", 7: f"成本（元）：{data['cost_cny']}",
            8: f"备货周期：{data['lead_time']}", 9: "二、中文",
            10: f"商品名称（75字符）：{data['chinese']['item_name']}",
            11: f"商品亮点（125字符）：{data['chinese']['item_highlights']}",
            12: "五点描述：",
        },
        errors,
    )


def _validate_uk(paragraphs, table, data: dict, errors: list[str]) -> dict[str, object]:
    _validate_common(paragraphs, data, errors)
    _expect(
        paragraphs,
        {
            18: "关键词：", 19: "、".join(data["chinese"]["keywords"]),
            20: "三、英语", 21: f"类目：{data['english']['category']}",
            22: f"商品名称（75字符）：{data['english']['item_name']}",
            23: f"商品亮点（125字符）：{data['english']['item_highlights']}",
            24: "五点描述：", 30: "关键词：",
            31: "、".join(data["english"]["keywords"]),
        },
        errors,
    )
    for offset, bullet in enumerate(data["chinese"]["bullets"]):
        if visible_text(paragraphs[13 + offset]) != bullet["lead"] + bullet["body"]:
            errors.append(f"Chinese bullet {offset + 1} content mismatch")
    for offset, bullet in enumerate(data["english"]["bullets"]):
        if visible_text(paragraphs[25 + offset]) != bullet:
            errors.append(f"English bullet {offset + 1} content mismatch")

    matrix = table_matrix(table, "uk")
    expected_rows = [["变体", "中文", "英文", "售价"]] + [
        [v["label"], v["chinese"], v["english"], v["price"]] for v in data["variants"]
    ]
    actual_rows = [[visible_text(cell) for cell in row] for row in matrix]
    if actual_rows != expected_rows:
        errors.append("UK variation table content mismatch")
    backend = " ".join(data["english"]["backend_search_terms"])
    return {
        "chinese_bullets": sum(bool(visible_text(paragraphs[i]).strip()) for i in range(13, 18)),
        "english_bullets": sum(bool(visible_text(paragraphs[i]).strip()) for i in range(25, 30)),
        "chinese_keywords": len(data["chinese"]["keywords"]),
        "english_keywords": len(data["english"]["keywords"]),
        "english_item_name_characters": len(data["english"]["item_name"]),
        "english_item_highlights_characters": len(data["english"]["item_highlights"]),
        "backend_search_terms_utf8_bytes": len(backend.encode("utf-8")),
    }


def _validate_eu(paragraphs, table, data: dict, errors: list[str]) -> dict[str, object]:
    _validate_common(paragraphs, data, errors)
    _expect(paragraphs, {18: "三、其他"}, errors)
    for offset, bullet in enumerate(data["chinese"]["bullets"]):
        if visible_text(paragraphs[13 + offset]) != bullet:
            errors.append(f"EU Chinese bullet {offset + 1} content mismatch")

    de = data["locales"]["de"]
    _expect(
        paragraphs,
        {
            19: EU_LANGUAGE_LABELS["de"], 20: "类目：", 21: de["category"],
            22: f"商品名称（75字符）：{de['item_name']}",
            23: f"商品亮点（125字符）：{de['item_highlights']}",
            24: "五点描述：", 30: "关键词：", 31: ";".join(de["keywords"]),
        },
        errors,
    )
    for offset, bullet in enumerate(de["bullets"]):
        if visible_text(paragraphs[25 + offset]) != bullet:
            errors.append(f"German bullet {offset + 1} content mismatch")

    starts = {"fr": 32, "it": 44, "es": 56, "nl": 68, "be": 80}
    for code, start in starts.items():
        block = data["locales"][code]
        _expect(
            paragraphs,
            {
                start: EU_LANGUAGE_LABELS[code], start + 1: f"类目：{block['category']}",
                start + 2: f"商品名称（75字符）：{block['item_name']}",
                start + 3: f"商品亮点（125字符）：{block['item_highlights']}",
                start + 4: "五点描述：",
                start + 10: "关键词：", start + 11: ";".join(block["keywords"]),
            },
            errors,
        )
        for offset, bullet in enumerate(block["bullets"]):
            if visible_text(paragraphs[start + 5 + offset]) != bullet:
                errors.append(f"{code} bullet {offset + 1} content mismatch")

    matrix = table_matrix(table, "eu")
    expected_rows = [["", "中文", "德国", "法国", "意大利", "西班牙", "荷兰", "比利时"]]
    expected_rows.extend(
        [[v["label"], v["chinese"], v["de"], v["fr"], v["it"], v["es"], v["nl"], v["be"]] for v in data["variants"]]
    )
    expected_rows.append(["售价", "", *[data["prices"][code] for code in EU_LOCALES]])
    actual_rows = [[visible_text(cell) for cell in row] for row in matrix]
    if actual_rows != expected_rows:
        errors.append("EU variation/price table content mismatch")

    locale_bullets = {"de": sum(bool(visible_text(paragraphs[i]).strip()) for i in range(25, 30))}
    for code, start in starts.items():
        locale_bullets[code] = sum(bool(visible_text(paragraphs[i]).strip()) for i in range(start + 5, start + 10))
    return {
        "chinese_bullets": sum(bool(visible_text(paragraphs[i]).strip()) for i in range(13, 18)),
        "locale_bullets": locale_bullets,
        "locale_display_keyword_counts": {
            code: len(data["locales"][code]["keywords"]) for code in EU_LOCALES
        },
        "locale_item_name_characters": {
            code: len(data["locales"][code]["item_name"]) for code in EU_LOCALES
        },
        "locale_item_highlights_characters": {
            code: len(data["locales"][code]["item_highlights"]) for code in EU_LOCALES
        },
        "locale_search_terms_utf8_bytes": {
            code: len(" ".join(data["locales"][code]["backend_search_terms"]).encode("utf-8"))
            for code in EU_LOCALES
        },
    }


def validate(docx: Path, data_path: Path, template: Path | None = None) -> dict[str, object]:
    errors: list[str] = []
    raw = load_json(data_path)
    data = validate_payload(raw)
    profile = get_profile(data["template_id"])
    template = template or bundled_template(profile.template_id)
    if file_sha256(template) != profile.sha256:
        raise ValueError(f"Selected {profile.template_id.upper()} mother template SHA-256 is not trusted")
    _check_package(template, docx, errors)

    template_xml = read_document_xml(template)
    output_xml = read_document_xml(docx)
    template_shape = shape_fingerprint(template_xml)
    output_shape = shape_fingerprint(output_xml)
    if output_shape != template_shape:
        errors.append(f"Template shape fingerprint changed: expected {template_shape}, got {output_shape}")

    root = parse_xml(output_xml)
    paragraphs, table = body_parts(root, profile)
    metrics = _validate_uk(paragraphs, table, data, errors) if profile.template_id == "uk" else _validate_eu(paragraphs, table, data, errors)
    matrix = table_matrix(table, profile)
    all_text = "\n".join(visible_text(p) for p in paragraphs)
    all_text += "\n" + "\n".join(visible_text(cell) for row in matrix for cell in row)
    if PLACEHOLDER_RE.search(all_text):
        errors.append("Document still contains a placeholder")

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": [],
        "template_id": profile.template_id,
        "body_paragraphs": len(paragraphs),
        "table_rows": len(matrix),
        "table_columns": len(matrix[0]),
        "shape_fingerprint": output_shape,
        **metrics,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("docx", type=Path)
    parser.add_argument("--data", type=Path, required=True, help="The exact UTF-8 JSON used to fill the DOCX")
    parser.add_argument("--template", type=Path, help="Override template for controlled tests only")
    args = parser.parse_args()
    try:
        report = validate(args.docx, args.data, args.template)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
