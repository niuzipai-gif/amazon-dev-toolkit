import argparse
import html
import re
import sys
from pathlib import Path


EXPECTED_NUMBERED_SECTIONS = [
    "一、发现过程",
    "二、销量好的原因",
    "三、核心关键词",
    "四、所在的类目",
    "五、我们怎么做",
    "六、利润分析",
    "七、供应商选择",
]
INLINE_COMPETITOR_HEADING = "竞品分析"
BENCHMARK_VISIBLE_CHARS = 4006
MIN_VISIBLE_CHARS = 3205
MAX_VISIBLE_CHARS = 4807


def _read_document(path: Path) -> str:
    if path.suffix.lower() != ".docx":
        return path.read_text(encoding="utf-8")

    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("python-docx is required to validate DOCX files") from exc

    document = Document(path)
    lines = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            lines.append(" | ".join(cell.text for cell in row.cells))
    if document.inline_shapes:
        lines.append(f"[embedded-images:{len(document.inline_shapes)}]")
    return "\n".join(lines)


def _plain_text(raw: str) -> str:
    without_tags = re.sub(r"<[^>]+>", "\n", raw)
    return html.unescape(without_tags)


def _visible_char_count(raw: str) -> int:
    plain = _plain_text(raw)
    plain = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", plain)
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
    plain = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", plain)
    plain = re.sub(r"(?m)^\s*\|?\s*:?-{3,}:?(?:\s*\|\s*:?-{3,}:?)+\s*\|?\s*$", "", plain)
    plain = re.sub(r"[*_`|]", "", plain)
    return len(re.sub(r"\s+", "", plain))


def _top_level_headings(raw: str) -> list[str]:
    headings = []
    for match in re.finditer(r"(?im)^\s{0,3}#{1,6}\s*([^\r\n]+)$", raw):
        headings.append(match.group(1).strip().strip("*"))
    for match in re.finditer(r"(?is)<h[1-6][^>]*>(.*?)</h[1-6]>", raw):
        heading = _plain_text(match.group(1)).strip()
        if heading:
            headings.append(heading)
    if headings:
        return headings
    plain = _plain_text(raw)
    return [
        line.strip()
        for line in plain.splitlines()
        if re.match(r"^[一二三四五六七八九十]+、", line.strip())
    ]


def _section_text(raw: str, start: str, end: str | None) -> str:
    plain = _plain_text(raw)
    start_pos = plain.find(start)
    if start_pos < 0:
        return ""
    end_pos = plain.find(end, start_pos + len(start)) if end else -1
    return plain[start_pos : end_pos if end_pos >= 0 else None]


def _section_raw(raw: str, start: str, end: str | None) -> str:
    start_pos = raw.find(start)
    if start_pos < 0:
        return ""
    end_pos = raw.find(end, start_pos + len(start)) if end else -1
    return raw[start_pos : end_pos if end_pos >= 0 else None]


def _sentence_count(text: str) -> int:
    return len(re.findall(r"[。！？]", text))


def validate_document(path: Path, marketplace: str) -> list[str]:
    raw = _read_document(path)
    plain = _plain_text(raw)
    errors: list[str] = []

    visible_chars = _visible_char_count(raw)
    if visible_chars < MIN_VISIBLE_CHARS or visible_chars > MAX_VISIBLE_CHARS:
        errors.append(
            "正文长度应为 "
            f"{MIN_VISIBLE_CHARS}–{MAX_VISIBLE_CHARS} 个可见字符"
            f"（基准 {BENCHMARK_VISIBLE_CHARS}，允许 ±20%），实际 {visible_chars}"
        )

    positions = []
    for section in EXPECTED_NUMBERED_SECTIONS:
        count = plain.count(section)
        if count != 1:
            errors.append(f"章节 `{section}` 应出现一次，实际出现 {count} 次")
        positions.append(plain.find(section))
    present_positions = [position for position in positions if position >= 0]
    if present_positions != sorted(present_positions):
        errors.append("七个编号章节的顺序不符合固定模板")

    allowed = set(EXPECTED_NUMBERED_SECTIONS)
    extras = []
    for heading in _top_level_headings(raw):
        normalized = re.sub(r"\s+", "", heading)
        if re.match(r"^[一二三四五六七八九十]+、", normalized) and normalized not in allowed:
            extras.append(heading)
    if extras:
        errors.append("未允许的顶级章节: " + "、".join(extras))

    headings = _top_level_headings(raw)
    if headings.count(INLINE_COMPETITOR_HEADING) != 1:
        errors.append("销量好的原因内应有且仅有一个未编号标题 `竞品分析`")

    second_pos = plain.find(EXPECTED_NUMBERED_SECTIONS[1])
    competitor_pos = plain.find(INLINE_COMPETITOR_HEADING)
    third_pos = plain.find(EXPECTED_NUMBERED_SECTIONS[2])
    if not (second_pos < competitor_pos < third_pos):
        errors.append("竞品分析必须放在二、销量好的原因之后、三、核心关键词之前")

    for index, section in enumerate(EXPECTED_NUMBERED_SECTIONS):
        end = EXPECTED_NUMBERED_SECTIONS[index + 1] if index + 1 < len(EXPECTED_NUMBERED_SECTIONS) else None
        if _sentence_count(_section_text(raw, section, end)) < 2:
            errors.append(f"章节 `{section}` 少于两句与标题直接相关的说明")

    marketplace_upper = marketplace.upper()
    marketplace_markers = {
        "UK": ("英国站", "英国UK", "Amazon.co.uk"),
        "DE": ("德国站", "德国DE", "Amazon.de"),
        "FR": ("法国站", "法国FR", "Amazon.fr"),
        "IT": ("意大利站", "意大利IT", "Amazon.it"),
        "ES": ("西班牙站", "西班牙ES", "Amazon.es"),
        "EU": ("欧盟站", "德国站", "法国站", "意大利站", "西班牙站"),
        "US": ("美国站", "美国US", "Amazon.com"),
    }
    markers = marketplace_markers.get(marketplace_upper, (marketplace,))
    if not any(marker.lower() in plain.lower() for marker in markers):
        errors.append(f"文档未明确标出目标站点 {marketplace}")

    keyword_text = _section_text(raw, EXPECTED_NUMBERED_SECTIONS[2], EXPECTED_NUMBERED_SECTIONS[3])
    has_volume = bool(re.search(r"\b\d[\d,]{2,}\b", keyword_text))
    if not has_volume or "搜索" not in keyword_text or "用法" not in keyword_text:
        errors.append("核心关键词表缺少正数搜索量或明确用法")

    competitor_text = _section_text(raw, INLINE_COMPETITOR_HEADING, EXPECTED_NUMBERED_SECTIONS[2])
    if not re.search(r"\bB0[A-Z0-9]{8}\b", competitor_text):
        errors.append("竞品分析中没有有效的 Amazon ASIN")

    product_text = _section_text(raw, EXPECTED_NUMBERED_SECTIONS[4], EXPECTED_NUMBERED_SECTIONS[5])
    product_raw = _section_raw(raw, EXPECTED_NUMBERED_SECTIONS[4], EXPECTED_NUMBERED_SECTIONS[5])
    if not any(marker in product_text for marker in ("产品主图预览", "主图预览", "embedded-images")) and "<img" not in product_raw.lower():
        errors.append("我们怎么做中缺少产品主图预览或明确占位")

    profit_text = _section_text(raw, EXPECTED_NUMBERED_SECTIONS[5], EXPECTED_NUMBERED_SECTIONS[6])
    profit_raw = _section_raw(raw, EXPECTED_NUMBERED_SECTIONS[5], EXPECTED_NUMBERED_SECTIONS[6])
    if not any(marker in profit_text for marker in ("利润截图", "利润图", "embedded-images")) and "<img" not in profit_raw.lower():
        errors.append("利润分析中缺少原始利润截图或明确占位")

    supplier_text = _section_text(raw, EXPECTED_NUMBERED_SECTIONS[6], None)
    if "1688" not in supplier_text:
        errors.append("供应商选择中缺少 1688 链接或待补充占位")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the fixed Amazon development-document contract")
    parser.add_argument("document", type=Path)
    parser.add_argument("--marketplace", required=True)
    args = parser.parse_args()

    errors = validate_document(args.document, args.marketplace)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("OK: development document matches the current seven-section contract and length band")
    return 0


if __name__ == "__main__":
    sys.exit(main())
