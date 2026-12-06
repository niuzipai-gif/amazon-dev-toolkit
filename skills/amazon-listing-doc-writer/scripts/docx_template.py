"""Shared strict-template utilities for UK and EU Amazon listing documents."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import unicodedata
import zipfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from lxml import etree

from customer_copy_gate import assert_customer_copy_clean
from listing_field_gate import backend_terms, category_evidence, display_keywords, keyword_provenance


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
W = f"{{{W_NS}}}"
DOCUMENT_XML = "word/document.xml"
PLACEHOLDER_RE = re.compile(r"待替换|replace\s+me|<[^>]+>|\{\{.+?\}\}", re.I)
PRICE_RE = re.compile(r"(?:[£$€]\s*)?\d+(?:\.\d{1,2})?")
EU_LOCALES = ("de", "fr", "it", "es", "nl", "be")
EU_LANGUAGE_LABELS = {
    "de": "德语",
    "fr": "法语",
    "it": "意大利语",
    "es": "西班牙语",
    "nl": "荷兰语",
    "be": "比利时语（荷兰语）",
}
ITEM_NAME_MAX_CHARS = 75
ITEM_HIGHLIGHTS_MAX_CHARS = 125


@dataclass(frozen=True)
class TemplateProfile:
    template_id: str
    filename: str
    sha256: str
    body_paragraphs: int
    table_rows: int
    table_columns: int
    paragraphs_before_table: int

    @property
    def paragraphs_after_table(self) -> int:
        return self.body_paragraphs - self.paragraphs_before_table


TEMPLATE_PROFILES = {
    "uk": TemplateProfile(
        template_id="uk",
        filename="sample-uk-listing-template.docx",
        sha256="F3CED3CE94879C44FE7920B5F84FCAEE64127B2B01797B280A66BE05680B5506",
        body_paragraphs=32,
        table_rows=4,
        table_columns=4,
        paragraphs_before_table=9,
    ),
    "eu": TemplateProfile(
        template_id="eu",
        filename="sample-eu-listing-template.docx",
        sha256="A4041546030BD2A9E2029A7EE3E8861FE81E6833F452CA1F5FCA1D946F39CDF9",
        body_paragraphs=92,
        table_rows=5,
        table_columns=8,
        paragraphs_before_table=9,
    ),
}

# Backward-compatible alias for callers that previously imported the UK hash.
TEMPLATE_SHA256 = TEMPLATE_PROFILES["uk"].sha256


def get_profile(template_id: str) -> TemplateProfile:
    try:
        return TEMPLATE_PROFILES[template_id]
    except KeyError as exc:
        raise ValueError(f"Unknown template_id {template_id!r}; expected 'uk' or 'eu'") from exc


def bundled_template(template_id: str = "uk") -> Path:
    profile = get_profile(template_id)
    return Path(__file__).resolve().parents[1] / "assets" / profile.filename


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def read_document_xml(path: Path) -> bytes:
    if not zipfile.is_zipfile(path):
        raise ValueError(f"Not a valid DOCX/ZIP package: {path}")
    with zipfile.ZipFile(path) as package:
        try:
            return package.read(DOCUMENT_XML)
        except KeyError as exc:
            raise ValueError(f"DOCX is missing {DOCUMENT_XML}: {path}") from exc


def parse_xml(xml_bytes: bytes) -> etree._Element:
    parser = etree.XMLParser(remove_blank_text=False, resolve_entities=False)
    return etree.fromstring(xml_bytes, parser=parser)


def body_parts(
    root: etree._Element, profile: TemplateProfile | str = "uk"
) -> tuple[list[etree._Element], etree._Element]:
    if isinstance(profile, str):
        profile = get_profile(profile)
    body = root.find("w:body", NS)
    if body is None:
        raise ValueError("document.xml has no w:body")
    paragraphs = [node for node in body if node.tag == W + "p"]
    tables = [node for node in body if node.tag == W + "tbl"]
    if len(paragraphs) != profile.body_paragraphs or len(tables) != 1:
        raise ValueError(
            f"{profile.template_id.upper()} template structure mismatch: expected "
            f"{profile.body_paragraphs} body paragraphs and 1 table, "
            f"got {len(paragraphs)} and {len(tables)}"
        )
    child_kinds = [etree.QName(node).localname for node in body]
    expected = (
        ["p"] * profile.paragraphs_before_table
        + ["tbl"]
        + ["p"] * profile.paragraphs_after_table
        + ["sectPr"]
    )
    if child_kinds != expected:
        raise ValueError(f"{profile.template_id.upper()} body node order mismatch: {child_kinds}")
    return paragraphs, tables[0]


def text_nodes(element: etree._Element) -> list[etree._Element]:
    return element.xpath(".//w:t", namespaces=NS)


def visible_text(element: etree._Element) -> str:
    return "".join(node.text or "" for node in text_nodes(element))


def set_text_nodes(element: etree._Element, values: list[str], label: str) -> None:
    nodes = text_nodes(element)
    if len(nodes) != len(values):
        raise ValueError(f"{label}: expected {len(values)} text nodes, found {len(nodes)}")
    for node, value in zip(nodes, values):
        node.text = value


def table_matrix(
    table: etree._Element, profile: TemplateProfile | str = "uk"
) -> list[list[etree._Element]]:
    if isinstance(profile, str):
        profile = get_profile(profile)
    rows = table.findall("w:tr", NS)
    matrix = [row.findall("w:tc", NS) for row in rows]
    if len(matrix) != profile.table_rows or any(
        len(row) != profile.table_columns for row in matrix
    ):
        raise ValueError(
            f"Strict {profile.template_id.upper()} template requires one "
            f"{profile.table_rows}x{profile.table_columns} variation table"
        )
    return matrix


def shape_fingerprint(xml_bytes: bytes) -> str:
    root = parse_xml(xml_bytes)
    for node in root.xpath(".//w:t", namespaces=NS):
        node.text = ""
    canonical = etree.tostring(root, method="c14n", with_comments=True)
    return hashlib.sha256(canonical).hexdigest().upper()


def load_json(path: Path) -> dict[str, Any]:
    def reject_duplicate_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key!r}")
            result[key] = value
        return result

    with path.open("r", encoding="utf-8-sig") as stream:
        value = json.load(
            stream,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=lambda item: (_ for _ in ()).throw(
                ValueError(f"Non-finite JSON number is not allowed: {item}")
            ),
        )
    if not isinstance(value, dict):
        raise ValueError("Listing input must be a JSON object")
    return value


def _required_text(value: Any, path: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{path} must be text")
    text = value.strip()
    if not text:
        raise ValueError(f"{path} must not be empty")
    if PLACEHOLDER_RE.search(text):
        raise ValueError(f"{path} still contains a placeholder: {text!r}")
    if any(unicodedata.category(character) in {"Cc", "Zl", "Zp"} for character in text):
        raise ValueError(f"{path} must not contain control characters or newlines")
    return text


def _listing_identity(block: dict[str, Any], path: str) -> dict[str, str]:
    if "title" in block:
        raise ValueError(
            f"{path}.title is no longer supported; provide "
            f"{path}.item_name and {path}.item_highlights"
        )
    item_name = _required_text(block.get("item_name"), f"{path}.item_name")
    item_highlights = _required_text(
        block.get("item_highlights"), f"{path}.item_highlights"
    )
    if len(item_name) > ITEM_NAME_MAX_CHARS:
        raise ValueError(
            f"{path}.item_name is {len(item_name)} characters; "
            f"limit is {ITEM_NAME_MAX_CHARS}"
        )
    if len(item_highlights) > ITEM_HIGHLIGHTS_MAX_CHARS:
        raise ValueError(
            f"{path}.item_highlights is {len(item_highlights)} characters; "
            f"limit is {ITEM_HIGHLIGHTS_MAX_CHARS}"
        )
    assert_customer_copy_clean(
        {"item_name": item_name, "item_highlights": item_highlights}, path
    )
    return {
        "item_name": item_name,
        "item_highlights": item_highlights,
    }


def _reject_extra(mapping: dict[str, Any], allowed: set[str], path: str) -> None:
    extra = sorted(set(mapping) - allowed)
    missing = sorted(allowed - set(mapping))
    if extra:
        raise ValueError(f"{path} contains unsupported fields: {extra}")
    if missing:
        raise ValueError(f"{path} is missing required fields: {missing}")


def _optional_exact(mapping: dict[str, Any], allowed: set[str], path: str) -> None:
    extra = sorted(set(mapping) - allowed)
    if extra:
        raise ValueError(f"{path} contains unsupported fields: {extra}")


def _validate_price(value: Any, path: str, allow_currency: bool = True) -> str:
    text = _required_text(value, path)
    if not PRICE_RE.fullmatch(text):
        raise ValueError(f"{path} is not a valid display price: {text!r}")
    if not allow_currency and text[0] in "£$€":
        raise ValueError(f"{path} must be a plain EUR amount without a currency symbol")
    if allow_currency and text[0] in "$€":
        raise ValueError(f"{path} must be a plain amount or use the UK pound symbol")
    numeric = text.lstrip("£$€").strip()
    try:
        if Decimal(numeric) <= 0:
            raise ValueError(f"{path} must be greater than zero")
    except InvalidOperation as exc:
        raise ValueError(f"{path} is not a valid display price: {text!r}") from exc
    return text


def _validate_keywords(value: Any, path: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path} must be a non-empty list")
    clean = [_required_text(item, f"{path}[{index}]") for index, item in enumerate(value, 1)]
    for index, keyword in enumerate(clean, 1):
        if ";" in keyword or "\n" in keyword or "\r" in keyword:
            raise ValueError(f"{path}[{index}] must not contain separators or newlines")
    folded = [keyword.casefold() for keyword in clean]
    if len(folded) != len(set(folded)):
        raise ValueError(f"{path} contains exact duplicates")
    if path.endswith(".keywords"):
        display_keywords(clean, path)
    return clean


def _validate_bullet_strings(value: Any, path: str) -> list[str]:
    if not isinstance(value, list) or len(value) != 5:
        raise ValueError(f"{path} must contain exactly 5 items")
    clean = [_required_text(item, f"{path}[{index}]") for index, item in enumerate(value, 1)]
    for index, bullet in enumerate(clean, 1):
        if not bullet.startswith("【") or "】" not in bullet[1:]:
            raise ValueError(f"{path}[{index}] must start with a non-empty 【lead】")
        closing = bullet.index("】")
        if not bullet[1:closing].strip():
            raise ValueError(f"{path}[{index}] must start with a non-empty 【lead】")
        if not bullet[closing + 1 :].strip():
            raise ValueError(f"{path}[{index}] must contain body text after 【lead】")
    return clean


def _validate_limit_block(value: Any, path: str) -> dict[str, int | None]:
    value = value or {}
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    _optional_exact(value, {"search_terms_max_bytes"}, path)
    result: dict[str, int | None] = {}
    for key in ("search_terms_max_bytes",):
        item = value.get(key)
        if item is not None and (isinstance(item, bool) or not isinstance(item, int) or item <= 0):
            raise ValueError(f"{path}.{key} must be a positive integer or null")
        result[key] = item
    return result


def _infer_template_id(raw: dict[str, Any]) -> str:
    explicit = raw.get("template_id")
    if explicit is not None:
        explicit = str(explicit).strip().lower()
        get_profile(explicit)
        return explicit
    market = str(raw.get("marketplace", "")).strip().casefold()
    if market in {"英国", "uk", "united kingdom", "英国站"}:
        return "uk"
    if market in {"欧盟", "eu", "欧洲站", "欧洲五站", "欧洲六站"}:
        return "eu"
    raise ValueError("template_id is required when marketplace is not an unambiguous UK or EU value")


def _common_data(raw: dict[str, Any], template_id: str) -> dict[str, Any]:
    data = {"template_id": template_id}
    for key in (
        "document_title",
        "account",
        "dimensions_cm",
        "weight_g",
        "cost_cny",
        "lead_time",
    ):
        data[key] = _required_text(raw.get(key), key)
    market = _required_text(raw.get("marketplace"), "marketplace").casefold()
    if template_id == "uk":
        if market not in {"英国", "uk", "united kingdom", "英国站"}:
            raise ValueError(f"template_id 'uk' conflicts with marketplace {raw.get('marketplace')!r}")
        data["marketplace"] = "英国"
    else:
        if market not in {"欧盟", "eu", "欧洲站", "欧洲五站", "欧洲六站"}:
            raise ValueError(f"template_id 'eu' conflicts with marketplace {raw.get('marketplace')!r}")
        data["marketplace"] = "欧盟"
    return data


def _validate_uk_payload(raw: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "template_id", "document_title", "marketplace", "account", "dimensions_cm",
        "weight_g", "cost_cny", "lead_time", "variants", "chinese", "english", "limits",
    }
    data = _common_data(raw, "uk")
    _optional_exact(raw, allowed, "root")

    variants = raw.get("variants")
    if not isinstance(variants, list) or len(variants) != 3:
        raise ValueError("variants must contain exactly 3 rows in strict UK template mode")
    data["variants"] = []
    saw_unused = False
    for index, variant in enumerate(variants, 1):
        if not isinstance(variant, dict):
            raise ValueError(f"variants[{index}] must be an object")
        _reject_extra(variant, {"label", "chinese", "english", "price"}, f"variants[{index}]")
        clean = {key: _required_text(variant.get(key), f"variants[{index}].{key}") for key in variant}
        unused_flags = (
            clean["label"] == "不适用", clean["chinese"] == "不适用",
            clean["english"].upper() == "N/A", clean["price"].upper() == "N/A",
        )
        if any(unused_flags) and not all(unused_flags):
            raise ValueError(f"variants[{index}] unused row must be exactly 不适用 | 不适用 | N/A | N/A")
        is_unused = all(unused_flags)
        if saw_unused and not is_unused:
            raise ValueError("Unused variation rows must come after all real variants")
        saw_unused = saw_unused or is_unused
        if not is_unused:
            _validate_price(clean["price"], f"variants[{index}].price")
        data["variants"].append(clean)

    chinese = raw.get("chinese")
    if not isinstance(chinese, dict):
        raise ValueError("chinese must be an object")
    chinese_identity = _listing_identity(chinese, "chinese")
    _reject_extra(
        chinese,
        {"item_name", "item_highlights", "bullets", "keywords"},
        "chinese",
    )
    bullets = chinese["bullets"]
    if not isinstance(bullets, list) or len(bullets) != 5:
        raise ValueError("chinese.bullets must contain exactly 5 items")
    clean_bullets = []
    for index, bullet in enumerate(bullets, 1):
        if not isinstance(bullet, dict):
            raise ValueError(f"chinese.bullets[{index}] must be an object")
        _reject_extra(bullet, {"lead", "body"}, f"chinese.bullets[{index}]")
        lead = _required_text(bullet["lead"], f"chinese.bullets[{index}].lead")
        body = _required_text(bullet["body"], f"chinese.bullets[{index}].body")
        if not (lead.startswith("【") and lead.endswith("】") and lead[1:-1].strip()):
            raise ValueError(f"chinese.bullets[{index}].lead must use non-empty 【】")
        clean_bullets.append({"lead": lead, "body": body})
    assert_customer_copy_clean(
        {
            "item_name": chinese_identity["item_name"],
            "item_highlights": chinese_identity["item_highlights"],
            "bullets": clean_bullets,
        },
        "chinese",
    )
    data["chinese"] = {
        **chinese_identity,
        "bullets": clean_bullets,
        "keywords": _validate_keywords(chinese["keywords"], "chinese.keywords"),
    }

    english = raw.get("english")
    if not isinstance(english, dict):
        raise ValueError("english must be an object")
    english_identity = _listing_identity(english, "english")
    _reject_extra(
        english,
        {
            "category", "item_name", "item_highlights", "bullets", "keywords",
            "backend_search_terms", "category_evidence", "keyword_evidence", "keyword_shortfall",
        },
        "english",
    )
    data["english"] = {
        "category": _required_text(english["category"], "english.category"),
        "category_evidence": english["category_evidence"],
        "keyword_evidence": english["keyword_evidence"],
        "keyword_shortfall": english["keyword_shortfall"],
        **english_identity,
        "bullets": [_required_text(item, f"english.bullets[{i}]") for i, item in enumerate(english["bullets"], 1)]
        if isinstance(english["bullets"], list) and len(english["bullets"]) == 5
        else (_ for _ in ()).throw(ValueError("english.bullets must contain exactly 5 items")),
        "keywords": _validate_keywords(english["keywords"], "english.keywords"),
        "backend_search_terms": _validate_keywords(
            english["backend_search_terms"], "english.backend_search_terms"
        ),
    }
    assert_customer_copy_clean(data["english"], "english")
    category_evidence(data["english"]["category"], "UK", english["category_evidence"])
    keyword_provenance(data["english"]["keywords"], "UK", english["keyword_evidence"], english["keyword_shortfall"])
    if len(data["chinese"]["keywords"]) != len(data["english"]["keywords"]):
        raise ValueError("Chinese and English keyword mappings must have equal phrase counts")
    data["limits"] = _validate_limit_block(raw.get("limits"), "limits")
    _enforce_limits(data["english"], data["limits"], "english")
    return data


def _enforce_limits(content: dict[str, Any], limits: dict[str, int | None], path: str) -> None:
    backend_terms(content["backend_search_terms"], limits["search_terms_max_bytes"],
                  f"{path}.backend_search_terms")


def _validate_eu_payload(raw: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "template_id", "document_title", "marketplace", "account", "dimensions_cm",
        "weight_g", "cost_cny", "lead_time", "variants", "prices", "chinese", "locales", "limits",
    }
    data = _common_data(raw, "eu")
    _optional_exact(raw, allowed, "root")

    variants = raw.get("variants")
    variant_keys = {"label", "chinese", *EU_LOCALES}
    if not isinstance(variants, list) or len(variants) != 3:
        raise ValueError("variants must contain exactly 3 rows in strict EU template mode")
    data["variants"] = []
    saw_unused = False
    for index, variant in enumerate(variants, 1):
        if not isinstance(variant, dict):
            raise ValueError(f"variants[{index}] must be an object")
        _reject_extra(variant, variant_keys, f"variants[{index}]")
        clean = {key: _required_text(variant[key], f"variants[{index}].{key}") for key in variant_keys}
        unused_flags = [clean["label"] == "不适用", clean["chinese"] == "不适用"] + [
            clean[code].upper() == "N/A" for code in EU_LOCALES
        ]
        if any(unused_flags) and not all(unused_flags):
            raise ValueError(
                f"variants[{index}] unused EU row must be 不适用 | 不适用 | N/A in all six country locales"
            )
        is_unused = all(unused_flags)
        if saw_unused and not is_unused:
            raise ValueError("Unused EU variation rows must come after all real variants")
        saw_unused = saw_unused or is_unused
        data["variants"].append(clean)

    prices = raw.get("prices")
    if not isinstance(prices, dict):
        raise ValueError("prices must be an object")
    _reject_extra(prices, set(EU_LOCALES), "prices")
    data["prices"] = {
        code: _validate_price(prices[code], f"prices.{code}", allow_currency=False)
        for code in EU_LOCALES
    }

    chinese = raw.get("chinese")
    if not isinstance(chinese, dict):
        raise ValueError("chinese must be an object")
    chinese_identity = _listing_identity(chinese, "chinese")
    _reject_extra(chinese, {"item_name", "item_highlights", "bullets"}, "chinese")
    data["chinese"] = {
        **chinese_identity,
        "bullets": _validate_bullet_strings(chinese["bullets"], "chinese.bullets"),
    }
    assert_customer_copy_clean(data["chinese"], "chinese")

    locales = raw.get("locales")
    if not isinstance(locales, dict):
        raise ValueError("locales must be an object")
    _reject_extra(locales, set(EU_LOCALES), "locales")
    data["locales"] = {}
    for code in EU_LOCALES:
        block = locales[code]
        if not isinstance(block, dict):
            raise ValueError(f"locales.{code} must be an object")
        locale_identity = _listing_identity(block, f"locales.{code}")
        _reject_extra(
            block,
            {
                "category", "item_name", "item_highlights", "bullets", "keywords",
                "backend_search_terms", "category_evidence", "keyword_evidence", "keyword_shortfall",
            },
            f"locales.{code}",
        )
        data["locales"][code] = {
            "category": _required_text(block["category"], f"locales.{code}.category"),
            "category_evidence": block["category_evidence"],
            "keyword_evidence": block["keyword_evidence"],
            "keyword_shortfall": block["keyword_shortfall"],
            **locale_identity,
            "bullets": _validate_bullet_strings(block["bullets"], f"locales.{code}.bullets"),
            "keywords": _validate_keywords(block["keywords"], f"locales.{code}.keywords"),
            "backend_search_terms": _validate_keywords(
                block["backend_search_terms"], f"locales.{code}.backend_search_terms"
            ),
        }
        assert_customer_copy_clean(data["locales"][code], f"locales.{code}")
        category_evidence(data["locales"][code]["category"], code.upper(), block["category_evidence"])
        keyword_provenance(data["locales"][code]["keywords"], code.upper(), block["keyword_evidence"], block["keyword_shortfall"])

    limits = raw.get("limits") or {}
    if not isinstance(limits, dict):
        raise ValueError("limits must be an object")
    _optional_exact(limits, set(EU_LOCALES), "limits")
    data["limits"] = {}
    for code in EU_LOCALES:
        data["limits"][code] = _validate_limit_block(limits.get(code), f"limits.{code}")
        _enforce_limits(data["locales"][code], data["limits"][code], f"locales.{code}")
    return data


def validate_payload(raw: dict[str, Any]) -> dict[str, Any]:
    template_id = _infer_template_id(raw)
    return _validate_uk_payload(raw) if template_id == "uk" else _validate_eu_payload(raw)


def profile_for_payload(raw: dict[str, Any]) -> TemplateProfile:
    return get_profile(_infer_template_id(raw))


def write_docx_from_template(template: Path, output: Path, document_xml: bytes) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        prefix=output.name + ".", suffix=".tmp", dir=output.parent, delete=False
    )
    temporary = Path(handle.name)
    handle.close()
    try:
        with zipfile.ZipFile(template, "r") as source, zipfile.ZipFile(temporary, "w") as target:
            for info in source.infolist():
                payload = document_xml if info.filename == DOCUMENT_XML else source.read(info.filename)
                target.writestr(info, payload)
        os.replace(temporary, output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def xml_bytes(root: etree._Element) -> bytes:
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)
