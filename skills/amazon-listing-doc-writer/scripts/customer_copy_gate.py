"""Hard gate for internal QA wording in Amazon customer-facing fields."""

from __future__ import annotations

import re
from typing import Any


_BLOCKED_PATTERNS = (
    re.compile(r"待\s*(?:确认|验证|补充|核实|复核|测试|提供|重算)"),
    re.compile(r"(?:未|尚未)\s*(?:确认|验证|核实|测试)"),
    re.compile(r"(?:实物|样品)\s*(?:复核|确认|测试|验证)"),
    re.compile(r"(?:以|按)\s*(?:实物|实测|样品|实际物品)\s*(?:为准|复核|调整|确认|测试)"),
    re.compile(r"(?:尺寸|容量|装载容量|规格|参数).{0,10}(?:以实物|以实测|待确认|待验证)"),
    re.compile(r"(?:装载边界|装载容量).{0,12}(?:实际物品|实物|实测|调整|测试)"),
    re.compile(r"(?:上架|发布|上线)\s*前.{0,8}(?:确认|验证|复核|测试|重算)"),
    re.compile(r"(?:仅供参考|图片不代表|需\s*(?:确认|验证|测试|复核))"),
    re.compile(
        r"\b(?:to be (?:confirmed|verified)|pending (?:confirmation|verification)|"
        r"verify against (?:the )?sample|check against (?:the )?sample|"
        r"subject to (?:sample|verification)|before (?:launch|publishing|publication)|"
        r"based on (?:the )?actual (?:item|product)|for reference only)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:zu bestätigen|zu prüfen|vor dem start prüfen|"
        r"vor der veröffentlichung prüfen|anhand (?:des )?musters prüfen|"
        r"musterprüfung)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:à vérifier|à confirmer|avant la mise en ligne|"
        r"selon l['’]échantillon|échantillon à tester)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:da verificare|da confermare|prima della pubblicazione|"
        r"secondo il campione|campione da testare)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:por verificar|por confirmar|antes de publicar|"
        r"según la muestra|muestra por probar)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:te verifiëren|te bevestigen|vóór publicatie|"
        r"volgens het monster|proefstuk testen)\b",
        re.IGNORECASE,
    ),
)


def blocked_phrases(value: Any) -> list[str]:
    """Return matched internal/QA phrases from a text value."""

    if not isinstance(value, str):
        return []
    matches: list[str] = []
    for pattern in _BLOCKED_PATTERNS:
        matches.extend(match.group(0) for match in pattern.finditer(value))
    return list(dict.fromkeys(matches))


def _walk(value: Any, path: str, hits: list[tuple[str, str]]) -> None:
    if isinstance(value, str):
        hits.extend((path, phrase) for phrase in blocked_phrases(value))
    elif isinstance(value, list):
        for index, item in enumerate(value, 1):
            _walk(item, f"{path}[{index}]", hits)
    elif isinstance(value, dict):
        for key, item in value.items():
            _walk(item, f"{path}.{key}", hits)


def assert_customer_copy_clean(block: dict[str, Any], path: str) -> None:
    """Reject internal wording in the buyer-facing fields of one locale block."""

    hits: list[tuple[str, str]] = []
    for field in ("item_name", "item_highlights", "bullets"):
        if field in block:
            _walk(block[field], f"{path}.{field}", hits)
    if hits:
        details = "; ".join(f"{field}: {phrase!r}" for field, phrase in hits)
        raise ValueError(
            f"{path} contains internal QA/pending wording in customer copy: {details}; "
            "remove it or move it to the internal fact ledger"
        )
