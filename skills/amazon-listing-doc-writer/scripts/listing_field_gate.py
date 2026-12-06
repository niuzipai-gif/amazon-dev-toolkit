"""Listing category coverage, evidence, display-count and backend-byte gates.

Checks recorded evidence and actual read-back values. This does not fetch Amazon
or turn a supplied evidence record into an independent live verification.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import html
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import parse_qs, urlparse
import xml.etree.ElementTree as ET

DISPLAY_KEYWORD_MIN = 8
DISPLAY_KEYWORD_MAX = 15
BACKEND_MAX_BYTES = 249
STOREFRONTS = {
    "UK": "amazon.co.uk", "US": "amazon.com", "DE": "amazon.de",
    "FR": "amazon.fr", "IT": "amazon.it", "ES": "amazon.es",
    "NL": "amazon.nl", "BE": "amazon.com.be",
}


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be non-empty text")
    value = value.strip()
    if any(unicodedata.category(c) in {"Cc", "Zl", "Zp"} for c in value):
        raise ValueError(f"{name} contains control characters")
    return value


def _selected_phrases(value, name, minimum):
    if not isinstance(value, list) or not minimum <= len(value) <= DISPLAY_KEYWORD_MAX:
        raise ValueError(f"{name} must contain {minimum}–15 phrases (inclusive)")
    clean = [_text(v, name) for v in value]
    if any(re.search(r"[、;,，；]", v) for v in clean):
        raise ValueError(f"{name}: one array item must be one phrase, without list separators")
    keys = [" ".join(unicodedata.normalize("NFKC", v).casefold().split()) for v in clean]
    if len(set(keys)) != len(clean):
        raise ValueError(f"{name} contains duplicate phrases")
    return clean


def display_keywords(value, name="keywords"):
    """Whole-document final selection; scoped reviews do not relax this gate."""
    return _selected_phrases(value, name, DISPLAY_KEYWORD_MIN)


def _keyword_key(value):
    return " ".join(unicodedata.normalize("NFKC", _text(value, "keyword")).casefold().split())


def _keyword_observation_time(evidence, now):
    try:
        checked = datetime.fromisoformat(evidence["checked_at"].replace("Z", "+00:00"))
        if checked.tzinfo is None:
            raise ValueError("missing timezone")
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ValueError("keyword checked_at needs an ISO timestamp with timezone") from exc
    if checked > now + timedelta(minutes=5) or now - checked > timedelta(days=30):
        raise ValueError("keyword evidence is stale or future-dated; refresh the observation")


def _google_trends_evidence(record, market, now):
    geo = "GB" if market == "UK" else market
    if (record.get("geo") != geo or record.get("query_type") != "search_term"
            or record.get("search_type") != "web" or record.get("time_range") != "today 12-m"):
        raise ValueError("Google Trends needs the exact country, search term, web search and past 12 months")
    url = urlparse(_text(record.get("source_url"), "Google Trends source_url"))
    query = parse_qs(url.query)
    term = record["keyword"]
    if (url.scheme != "https" or url.hostname != "trends.google.com"
            or url.username or url.password or url.port not in {None, 443}
            or url.path.rstrip("/") != "/trends/explore"
            or query.get("geo") != [geo] or query.get("date") != ["today 12-m"]
            or query.get("q") not in ([term], ['"' + term + '"'])):
        raise ValueError("Google Trends URL must reproduce this term, country and period")
    points = record.get("interest_points")
    if not isinstance(points, list) or not points:
        raise ValueError("Google Trends needs observed interest-over-time points")
    positive_dates = set()
    for point in points:
        if not isinstance(point, dict):
            raise ValueError("invalid Google Trends data point")
        try:
            day = datetime.fromisoformat(point["date"]).date()
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Google Trends dates must be ISO dates") from exc
        value = point.get("value")
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or not 0 <= value <= 100):
            raise ValueError("Google Trends values must be observed relative indices from 0 to 100")
        if not isinstance(point.get("is_partial"), bool):
            raise ValueError("Google Trends points need an explicit is_partial flag")
        if day > now.date():
            raise ValueError("Google Trends point is future-dated")
        if value > 0 and not point["is_partial"] and 0 <= (now.date() - day).days <= 90:
            positive_dates.add(day)
    if len(positive_dates) < 2 or (max(positive_dates) - min(positive_dates)).days < 7:
        raise ValueError("Google Trends needs repeated nonzero complete observations, at least 7 days apart within 90 days")


def keyword_provenance(words, market, records, shortfall=None, now=None):
    """SellerSprite first; Google Trends may only fill a genuine shortfall to 8."""
    words = display_keywords(words, f"{market}.keywords")
    return _keyword_provenance(words, market, records, shortfall, now)


def _keyword_provenance(words, market, records, shortfall=None, now=None):
    if market not in STOREFRONTS:
        raise ValueError(f"Unsupported marketplace: {market}")
    if not isinstance(records, list) or len(records) != len(words):
        raise ValueError(f"{market}.keyword_evidence must cover every selected phrase")
    now = now or datetime.now(timezone.utc)
    by_term = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("keyword_evidence entries must be objects")
        key = _keyword_key(record.get("keyword"))
        if key in by_term:
            raise ValueError("duplicate keyword evidence")
        by_term[key] = record
    if set(by_term) != {_keyword_key(word) for word in words}:
        raise ValueError("keyword evidence does not match the selected phrases")
    counts = {"sellersprite": 0, "google_trends": 0}
    for record in records:
        if record.get("marketplace") != market or record.get("relevance") != "direct":
            raise ValueError("keyword evidence must match the target market and direct product intent")
        _keyword_observation_time(record, now)
        source = record.get("source")
        if source == "sellersprite":
            searches = record.get("searches")
            if (isinstance(searches, bool) or not isinstance(searches, (int, float))
                    or not math.isfinite(searches) or searches <= 1):
                raise ValueError("SellerSprite needs a positive, non-trace search metric above 1; trace observations stay outside formal display selection")
            _text(record.get("data_period"), "SellerSprite data_period")
            _text(record.get("source_ref"), "SellerSprite source_ref")
        elif source == "google_trends":
            _google_trends_evidence(record, market, now)
        else:
            raise ValueError("Only SellerSprite-confirmed terms or the conditional Google Trends fallback qualify")
        counts[source] += 1
    if counts["google_trends"]:
        if not isinstance(shortfall, dict):
            raise ValueError("Google Trends requires a documented SellerSprite shortfall")
        available = shortfall.get("sellersprite_qualified_count")
        if (isinstance(available, bool) or not isinstance(available, int)
                or not 0 <= available < DISPLAY_KEYWORD_MIN
                or available != counts["sellersprite"] or len(words) != DISPLAY_KEYWORD_MIN):
            raise ValueError("Google Trends may only fill all available SellerSprite terms up to exactly 8")
        if shortfall.get("reason") not in {"exhausted_relevant_pool", "access_blocked", "marketplace_unsupported"}:
            raise ValueError("SellerSprite shortfall needs an explicit reason")
        _text(shortfall.get("research_summary"), "SellerSprite shortfall research_summary")
    return counts


def validate_keyword_review(payload, now=None):
    """Check a selected field without certifying final copy, ads or other fields."""
    if payload.get("stage") not in {"draft", "scoped_update"}:
        raise ValueError("keyword review stage must be draft or scoped_update, never final")
    _text(payload.get("scope_reason"), "scope_reason")
    market = payload.get("marketplace")
    words = _selected_phrases(payload.get("keywords"), "keywords", 1)
    records = payload.get("keyword_evidence")
    sources = _keyword_provenance(words, market, records, payload.get("keyword_shortfall"), now)
    for record in records:
        if record.get("role") not in {"primary", "explore", "page_only"}:
            raise ValueError("selected terms need primary, explore or page_only role; excluded terms do not qualify")
        _text(record.get("decision_reason"), "decision_reason")
    observed = _selected_phrases(payload.get("readback_keywords"), "readback_keywords", 1)
    if observed != words:
        raise ValueError("read-back keywords differ from the selected phrases or order")
    return {"valid": True, "scope": "selected_keyword_field_only", "release_ready": False,
            "stage": payload["stage"], "marketplace": market, "display_keyword_count": len(words),
            "keyword_sources": sources, "readback_matches": True,
            "not_checked": ["category", "backend", "customer_copy", "other_languages", "ad_performance", "protected_blocks"],
            "evidence_check": "record consistency only; actual observation and protected-block readback remain required"}


def backend_terms(value, limit=None, name="backend_search_terms"):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{name} must be a non-empty list")
    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
        raise ValueError("search_terms_max_bytes must be a positive integer or null")
    effective_limit = min(limit or BACKEND_MAX_BYTES, BACKEND_MAX_BYTES)
    text = " ".join(_text(v, name) for v in value)
    if any(not (c.isalnum() or c.isspace()) for c in text):
        raise ValueError(f"{name}: use words separated by spaces, without punctuation")
    tokens = [unicodedata.normalize("NFKC", t).casefold() for t in text.split()]
    if len(tokens) != len(set(tokens)):
        raise ValueError(f"{name} contains repeated words")
    size = len(text.encode("utf-8"))
    if size > effective_limit:
        raise ValueError(f"{name} is {size} UTF-8 bytes; limit is {effective_limit}")
    return size


def category_path(value):
    return " > ".join(" ".join(part.split()) for part in re.split(r"[>›»]", html.unescape(value)))


def _category_fresh(value, now):
    try:
        checked = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if checked.tzinfo is None:
            raise ValueError("missing timezone")
    except (TypeError, AttributeError, ValueError) as exc:
        raise ValueError("checked_at must be an ISO timestamp with timezone") from exc
    if checked > now + timedelta(minutes=5) or now - checked > timedelta(hours=24):
        raise ValueError("category evidence is stale or future-dated; recheck this run")


def category_evidence(category, market, evidence, now=None):
    """Validate recorded category reference separately from account selectability."""
    if market not in STOREFRONTS:
        raise ValueError(f"Unsupported marketplace: {market}")
    category = _text(category, f"{market}.category")
    if not isinstance(evidence, dict):
        raise ValueError(f"{market}.category_evidence is required")
    if evidence.get("marketplace") != market:
        raise ValueError(f"{market}: category needs verified evidence from this marketplace")
    observed = _text(evidence.get("observed_path"), "observed_path")
    if category_path(category) != category_path(observed):
        raise ValueError(f"{market}: category differs from observed path")
    kind = evidence.get("source_kind")
    if kind not in {"category_page", "product_breadcrumb", "sellersprite_crosscheck", "seller_central"}:
        raise ValueError(f"{market}: use a category page, product breadcrumb or SellerSprite crosscheck")
    if kind in {"category_page", "product_breadcrumb"} and evidence.get("front_end_status") != "verified":
        raise ValueError(f"{market}: front-end observation is required for this source kind")
    url = urlparse(_text(evidence.get("source_url"), "source_url"))
    host = STOREFRONTS[market]
    allowed_hosts = {"sellercentral." + host} if kind == "seller_central" else {host, "www." + host}
    if (url.scheme != "https" or url.hostname not in allowed_hosts
            or url.username or url.password or url.port not in {None, 443}):
        raise ValueError(f"{market}: source_url must be on the exact Amazon storefront")
    query = parse_qs(url.query)
    product_url = bool(re.search(r"/dp/[A-Z0-9]{10}(?:/|$)", url.path))
    category_url = bool(re.search(r"/b(?:/|$)|/gp/browse\.html(?:/|$)|/gp/bestsellers/", url.path))
    if kind != "seller_central" and not (product_url if kind in {"product_breadcrumb", "sellersprite_crosscheck"} else category_url):
        raise ValueError(f"{market}: a search-result or home URL does not prove a category")
    node = evidence.get("node_id")
    if not isinstance(node, str) or not node.isdecimal():
        raise ValueError("node_id must be a verified numeric string; missing nodes do not pass")
    url_nodes = query.get("node", [])
    if url_nodes and (node is None or url_nodes != [node]):
        raise ValueError(f"{market}: node_id does not match source_url")
    now = now or datetime.now(timezone.utc)
    _category_fresh(evidence.get("checked_at"), now)
    if evidence.get("product_fit") != "verified":
        raise ValueError(f"{market}: verified product_fit is required")
    _text(evidence.get("product_fit_reason"), "product_fit_reason")
    _text(evidence.get("raw_evidence_ref"), "raw_evidence_ref")
    if evidence.get("unresolved_conflict") is not False:
        raise ValueError(f"{market}: unresolved_conflict must explicitly be false")
    if kind == "sellersprite_crosscheck":
        asin = re.search(r"/dp/([A-Z0-9]{10})", url.path).group(1)
        for key in ("asin_detail", "product_node"):
            row = evidence.get(key)
            if (not isinstance(row, dict) or row.get("marketplace") != market
                    or row.get("node_id") != node
                    or category_path(str(row.get("observed_path", ""))) != category_path(observed)):
                raise ValueError(f"{market}: {key} must match marketplace, path and node_id")
            _text(row.get("raw_evidence_ref"), key + ".raw_evidence_ref")
            _category_fresh(row.get("checked_at"), now)
        if evidence["asin_detail"].get("asin") != asin:
            raise ValueError(f"{market}: asin_detail must match the competitor ASIN")
    status = evidence.get("seller_selection_status")
    usage = evidence.get("category_usage")
    if kind == "seller_central" and status != "verified":
        raise ValueError(f"{market}: seller_central source requires verified selection evidence")
    if status not in {"not_checked", "unavailable", "not_found", "verified"}:
        raise ValueError(f"{market}: explicit seller_selection_status is required")
    if status == "verified":
        seller = evidence.get("seller_selection_evidence")
        if usage != "seller_central_verified" or not isinstance(seller, dict):
            raise ValueError(f"{market}: verified selection requires seller_selection_evidence")
        if seller.get("marketplace") != market or seller.get("node_id") != node:
            raise ValueError(f"{market}: seller selection must match market and node")
        seller_url = urlparse(_text(seller.get("source_url"), "seller source_url"))
        if (seller_url.scheme != "https" or seller_url.hostname != "sellercentral." + host
                or seller_url.username or seller_url.password or seller_url.port not in {None, 443}):
            raise ValueError(f"{market}: seller evidence must use the exact Seller Central host")
        for field in ("account_ref", "observed_path", "raw_evidence_ref"):
            _text(seller.get(field), "seller_selection_evidence." + field)
        if category_path(seller["observed_path"]) != category_path(category):
            raise ValueError(f"{market}: selectable category must match the observed seller path")
        _category_fresh(seller.get("checked_at"), now)
    elif usage != "competitor_reference":
        raise ValueError(f"{market}: unverified seller selection permits competitor_reference only")
    if status == "not_found":
        _text(evidence.get("reference_authorization"), "reference_authorization after seller not_found")
    return {"marketplace": market, "source_url": evidence["source_url"], "node_id": node,
            "source_kind": kind, "category_usage": usage,
            "seller_selection_status": status, "seller_central_selectable": status == "verified"}


def extract_feishu_fields(xml, markets):
    """Read category and keyword values from fetched Feishu XML, not a draft."""
    root = ET.fromstring("<root>" + xml + "</root>")
    current = None
    pending = None
    result = {}
    labels = (("比利时", "BE"), ("荷兰语", "NL"), ("意大利语", "IT"),
              ("西班牙语", "ES"), ("德语", "DE"), ("法语", "FR"), ("中文", "ZH"))
    english = set(markets) & {"UK", "US"}
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag != "p" and not re.fullmatch(r"h[1-9]", tag):
            continue
        text = "".join(node.itertext()).strip()
        if not text:
            continue
        if tag.startswith("h"):
            found = next((code for label, code in labels if label in text), None)
            if "英语" in text:
                if len(english) != 1:
                    raise ValueError("English section requires exactly one UK/US marketplace")
                found = next(iter(english))
            if found:
                if found in result:
                    raise ValueError(f"Duplicate language section: {found}")
                current, pending = found, None
                result[current] = {}
                continue
        if current is None:
            continue
        match = re.match(r"^(类目|关键词)[：:]\s*(.*)$", text)
        if match:
            field = "category" if match[1] == "类目" else "keywords"
            if field in result[current] or pending:
                raise ValueError(f"Duplicate or incomplete {current} field: {field}")
            pending = field
            text = match[2].strip()
            if not text:
                continue
        if pending:
            result[current][pending] = text.split("、") if pending == "keywords" else text
            pending = None
    return result


def validate_release(payload, now=None):
    markets = payload.get("markets")
    if not isinstance(markets, dict) or not markets:
        raise ValueError("markets must enumerate every delivered marketplace")
    observed = None
    if "feishu_xml" in payload:
        observed = extract_feishu_fields(payload["feishu_xml"], markets)
        if set(observed) != set(markets) | {"ZH"}:
            raise ValueError("Feishu language sections and requested markets differ")
        zh = observed["ZH"].get("keywords")
    else:
        zh = payload.get("chinese_keywords")
    display_keywords(zh, "chinese.keywords")
    report = {}
    for market, block in markets.items():
        values = observed[market] if observed is not None else block
        words = display_keywords(values.get("keywords"), f"{market}.keywords")
        if observed is not None and words != block.get("keywords"):
            raise ValueError(f"{market}: read-back keywords differ from the selected phrases")
        if observed is not None and category_path(values.get("category", "")) != category_path(block.get("category", "")):
            raise ValueError(f"{market}: read-back category differs from selected category")
        proof = category_evidence(values.get("category"), market, block.get("category_evidence"), now)
        sources = keyword_provenance(words, market, block.get("keyword_evidence"), block.get("keyword_shortfall"), now)
        size = backend_terms(block.get("backend_search_terms"), block.get("search_terms_max_bytes"))
        if market in {"UK", "US"} and len(words) != len(zh):
            raise ValueError("English/Chinese keyword mappings must have equal phrase counts")
        report[market] = {**proof, "display_keyword_count": len(words), "keyword_sources": sources, "backend_utf8_bytes": size}
    if observed is not None and zh != payload.get("chinese_keywords"):
        raise ValueError("Chinese read-back keywords differ from the selected phrases")
    return {"valid": True, "markets": report, "chinese_keyword_count": len(zh),
            "evidence_check": "record consistency only; live front-end observation is required separately"}



DELIVERY_SCOPES = {"uk": {"UK"}, "us": {"US"}, "eu": {"DE", "FR", "IT", "ES", "NL", "BE"}}


def extract_feishu_categories(xml, markets, delivery_scopes):
    """Read only category fields, retaining empty values and mixed UK/EU sections."""
    root = ET.fromstring("<root>" + xml + "</root>")
    nodes = [n for n in root.iter() if n.tag.rsplit("}", 1)[-1] == "p"
             or re.fullmatch(r"h[1-9]", n.tag.rsplit("}", 1)[-1])]
    labels = (("比利时", "BE"), ("荷兰语", "NL"), ("意大利语", "IT"),
              ("西班牙语", "ES"), ("德语", "DE"), ("法语", "FR"), ("中文", "ZH"))
    current = active_scope = None
    observed_scopes, result = set(), {}
    for index, node in enumerate(nodes):
        tag = node.tag.rsplit("}", 1)[-1]
        text = "".join(node.itertext()).strip()
        scope_match = re.match(r"^上架国家[：:]\s*(英国|美国|欧盟)\s*$", text)
        if scope_match:
            active_scope = {"英国": "uk", "美国": "us", "欧盟": "eu"}[scope_match[1]]
            observed_scopes.add(active_scope)
            current = None
            continue
        if tag.startswith("h"):
            found = next((code for label, code in labels if label in text), None)
            if "英语" in text:
                english = set(markets) & {"UK", "US"}
                if active_scope in {"uk", "us"}:
                    found = active_scope.upper()
                elif len(english) == 1:
                    found = next(iter(english))
                else:
                    raise ValueError("English category section requires an explicit UK/US scope")
            if found:
                current = None if found == "ZH" else found
                if current:
                    if current in result:
                        raise ValueError(f"Duplicate category language section: {current}")
                    result[current] = {}
                continue
        match = re.match(r"^类目[：:]\s*(.*)$", text)
        if match:
            if current is None:
                raise ValueError("Category field has no marketplace language section")
            if "category" in result[current]:
                raise ValueError(f"Duplicate category field: {current}")
            value = match[1].strip()
            if not value and index + 1 < len(nodes):
                following = nodes[index + 1]
                if following.tag.rsplit("}", 1)[-1] == "p":
                    value = "".join(following.itertext()).strip()
            # An empty paragraph stays empty. Never consume a later title as its value.
            result[current]["category"] = value
    if observed_scopes and observed_scopes != set(delivery_scopes):
        raise ValueError(f"Document delivery scopes differ: {sorted(observed_scopes)}")
    return result


def validate_category_coverage(payload, now=None):
    """Independent category gate for drafts and scoped repairs; never certifies copy/keywords."""
    scopes = payload.get("delivery_scopes")
    if (not isinstance(scopes, list) or not scopes
            or any(not isinstance(s, str) or s not in DELIVERY_SCOPES for s in scopes)
            or len(scopes) != len(set(scopes))):
        raise ValueError("delivery_scopes must list unique uk/us/eu scopes from the user request and document")
    expected = set().union(*(DELIVERY_SCOPES[s] for s in scopes))
    markets = payload.get("markets")
    if not isinstance(markets, dict) or set(markets) != expected:
        actual = set(markets) if isinstance(markets, dict) else set()
        raise ValueError(f"Category market coverage differs; missing={sorted(expected - actual)}, extra={sorted(actual - expected)}")
    phase = payload.get("phase")
    if phase not in {"prewrite", "readback"}:
        raise ValueError("category coverage phase must be prewrite or readback")
    observed = None
    if phase == "readback" and not payload.get("feishu_xml"):
        raise ValueError("readback requires actual fetched feishu_xml")
    if "feishu_xml" in payload:
        observed = extract_feishu_categories(payload["feishu_xml"], markets, scopes)
        if set(observed) != expected:
            raise ValueError(f"Category language coverage differs; missing={sorted(expected - set(observed))}, extra={sorted(set(observed) - expected)}")
    report, errors = {}, []
    for market in sorted(expected):
        try:
            block = markets[market]
            values = observed[market] if observed is not None else block
            value = _text(values.get("category"), f"{market}.category")
            parts = category_path(value).split(" > ")
            if len(parts) < 2 or any(not part for part in parts) or re.search(r"待(核验|确认|验证|类目验证|补充)|商品名称|五点描述|关键词[：:]", value):
                raise ValueError(f"{market}: category must be a complete path, not a placeholder or another field")
            if category_path(value) != category_path(block.get("category", "")):
                raise ValueError(f"{market}: read-back category differs from selected category")
            report[market] = category_evidence(value, market, block.get("category_evidence"), now)
        except (ValueError, TypeError, AttributeError) as exc:
            errors.append(f"{market}: {exc}")
    if errors:
        raise ValueError("Category coverage failed: " + "; ".join(errors))
    return {"valid": True, "scope": "all_delivered_categories_only", "release_ready": False,
            "phase": phase, "expected_count": len(expected), "covered_count": len(report),
            "markets": report, "readback_matches": observed is not None,
            "seller_selection_unverified_markets": [m for m, r in report.items() if not r["seller_central_selectable"]],
            "not_checked": ["keywords", "backend", "customer_copy", "protected_blocks"],
            "evidence_check": "record consistency only; live observation and protected-block readback remain required"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="UTF-8 JSON release ledger, or - for stdin")
    parser.add_argument("--mode", choices=("final", "keyword-review", "category-coverage"), default="final",
                        help="final validates the release; keyword-review checks selected terms; category-coverage checks all scoped countries")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        validator = {"final": validate_release, "keyword-review": validate_keyword_review,
                     "category-coverage": validate_category_coverage}[args.mode]
        report = validator(json.loads(raw))
    except (ValueError, TypeError, KeyError, ET.ParseError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
