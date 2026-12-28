#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""亚马逊开发文档排版校验（LAYOUT_GATE_V1，amazon-product-development-doc-writer-lite）

用法（三种输入任选其一）：
  1) python check_dev_doc_layout.py --doc <doc_token_or_url>
  2) python check_dev_doc_layout.py path/to/fetch.json     # lark-cli docs +fetch 的原始输出
  3) python check_dev_doc_layout.py path/to/content.xml    # 仅 <title>... 这串 XML

退出码：0 = 全过（可能有 WARN）；1 = 有 FAIL（禁止交付，先修）。
"""
import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict

H1_EXPECT = [
    "一、竞品说明与分析",
    "二、我们怎么做",
    "三、利润分析",
    "四、专利与侵权排查",
    "五、关键词与类目",
    "六、供应商链接",
    "七、运营策略",
]
S7_REQUIRED = ["基础信息", "广告投放", "运营策略", "竞品应对", "开发需求", "下一步计划"]
S7_REQUIRED_ITEMS = ["运营负责人", "更新时间", "商品 ASIN 链接", "广告花费", "广告销售额", "ACOS", "运营策略描述", "竞品动作与我们的应对", "需要开发配合什么", "下一步方向"]
S7_FORBIDDEN = ["月销", "转化率", "自然排名", "BSR", "销量"]
S7_FORBIDDEN_DESIGN = ["标题", "主图", "五点", "A+", "视频"]
BODY_CHAR_LIMIT = 2860   # 前六段正文（不含「七、运营策略」空表模板）
S7_CHAR_LIMIT = 480      # 「七、运营策略」空表模板上限（只允许固定提示词+空格，不写长文）
COMP_HEADER = ["竞品主图", "竞品与页面事实", "看到什么", "我们怎么用/边界"]
IP_HEADER = ["排查项", "结论", "证据", "附图", "我们的动作"]
KW_HEADER_FIXED = ["关键词", "", "高销量源ASIN", "使用位置", "亚马逊同比", "Google同比", "Pinterest同比"]


def norm(s):
    return re.sub(r"\s+", "", s or "")


def text_of(el):
    return "".join(el.itertext()).strip()


class Report:
    def __init__(self):
        self.fails = []
        self.warns = []
        self.passed = 0

    def ok(self):
        self.passed += 1

    def fail(self, code, msg):
        self.fails.append((code, msg))

    def warn(self, code, msg):
        self.warns.append((code, msg))

    def check(self, cond, code, msg):
        if cond:
            self.ok()
        else:
            self.fail(code, msg)
        return cond


def load_content(args):
    if args.doc:
        cmd = ["lark-cli", "docs", "+fetch", "--as", "user", "--doc", args.doc, "--detail", "full", "--doc-format", "xml"]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if p.returncode != 0:
            raise SystemExit("lark-cli fetch 失败：\n" + p.stderr[:2000])
        data = json.loads(p.stdout)
        return data["data"]["document"]["content"]
    p = args.path
    raw = open(p, "r", encoding="utf-8", errors="replace").read().strip()
    if raw.startswith("{"):
        data = json.loads(raw)
        try:
            return data["data"]["document"]["content"]
        except Exception:
            raise SystemExit("JSON 里找不到 data.document.content，请确认是 lark-cli docs +fetch 的输出")
    return raw


def table_header(table):
    ths = table.find("./thead/tr")
    if ths is None:
        return []
    return [text_of(th) for th in ths.findall("./th")]


def table_rows(table):
    tbody = table.find("./tbody")
    if tbody is None:
        return []
    return tbody.findall("./tr")


def check_all(content, rep):
    try:
        root = ET.fromstring("<root>" + content + "</root>")
    except ET.ParseError as e:
        rep.fail("XML", f"文档 XML 解析失败：{e}")
        return
    blocks = [b for b in list(root) if isinstance(b.tag, str)]
    if not blocks:
        rep.fail("XML", "文档为空")
        return

    # ---------- 全局 ----------
    title_el = blocks[0] if blocks[0].tag == "title" else None
    if title_el is None:
        rep.fail("T1", "第一个 block 不是 <title>")
    else:
        rep.check(text_of(title_el).endswith("-开发文档"), "T1",
                  f"标题应形如 <产品名>-开发文档，当前：{text_of(title_el)}")

    body = blocks[1:] if title_el is not None else blocks
    if body:
        b0 = body[0]
        rep.check(b0.tag == "callout" and "📍" in (b0.attrib.get("emoji") or "") and "本次口径" in text_of(b0),
                  "L1", "标题后第一个 block 必须是 <callout emoji=\"📍\"> 且含「本次口径：站点：…」")
    else:
        rep.fail("L1", "标题后没有正文")

    h1s = [(i, text_of(b)) for i, b in enumerate(body) if b.tag == "h1"]
    h1_texts = [t for _, t in h1s]
    rep.check(h1_texts == H1_EXPECT, "S0", f"七个 H1 标题须逐字一致且按序，当前：{h1_texts}")

    # 切分七段（按 H1 位置；找不到就按标题名兜底）
    sections = OrderedDict()
    if [t for t in h1_texts if t in H1_EXPECT]:
        for k, (idx, t) in enumerate(h1s):
            end = h1s[k + 1][0] if k + 1 < len(h1s) else len(body)
            if t in H1_EXPECT and t not in sections:
                sections[t] = body[idx + 1:end]

    def sec(name):
        return sections.get(name, [])

    # 每段里允许的顶层块（白名单）
    allowed = {
        H1_EXPECT[0]: {"h4", "p", "table"},
        H1_EXPECT[1]: {"p", "grid", "img", "figure"},
        H1_EXPECT[2]: {"p", "img", "grid"},
        H1_EXPECT[3]: {"p", "table", "img", "grid"},
        H1_EXPECT[4]: {"table", "p"},
        H1_EXPECT[5]: {"p", "img", "grid"},
        H1_EXPECT[6]: {"p", "sheet"},
    }
    for name, blocks_ in sections.items():
        bad = sorted({b.tag for b in blocks_ if b.tag not in allowed.get(name, set())})
        if bad:
            rep.fail("B1", f"「{name}」出现不该有的 block：{bad}（按骨架写，别加/换组件）")
        else:
            rep.ok()

    # 空段落 / 占位
    empty_ps = 0
    for b in body:
        if b.tag == "p" and text_of(b) == "" and len(list(b)) == 0:
            empty_ps += 1
    if empty_ps > 2:
        rep.fail("P1", f"空 <p> 段落有 {empty_ps} 个（>2），是排版走样；删掉多余空段")
    else:
        rep.ok()

    # 图片 caption / 重复
    no_caption = []
    src_sections = {}
    for name, blocks_ in sections.items():
        for b in blocks_:
            # 第五段趋势柱状图放在表格单元格里，自带图例和月份，不另加 caption
            if name == H1_EXPECT[4] and b.tag == "table":
                continue
            for im in ([b] if b.tag == "img" else list(b.iter("img"))):
                cap = (im.attrib.get("caption") or "").strip()
                if not cap:
                    no_caption.append(im.attrib.get("name") or im.attrib.get("src") or "未命名图")
                src = im.attrib.get("src") or im.attrib.get("token") or im.attrib.get("name") or ""
                src_sections.setdefault(src, set()).add(name)
    if no_caption:
        rep.fail("I1", f"有 {len(no_caption)} 张图片缺 caption：{no_caption[:5]}")
    else:
        rep.ok()
    dup = {s: sorted(v) for s, v in src_sections.items() if s and len(v) > 1}
    if dup:
        rep.warn("D1", f"同一张图被复用到多个段落（能避则避，尤其别把竞品主图再放进「二、我们怎么做」）：{list(dup.items())[:3]}")
    else:
        rep.ok()

    # 正文字数：前六段 ≤2860（原硬上限不变）；「七、运营策略」空表模板单独 ≤460
    plain = re.sub(r"\s+", "", text_of(root))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", plain))
    s7_plain_len = len(norm("七、运营策略") + "".join(norm(text_of(b)) for b in sec(H1_EXPECT[6])))
    # 第五段第二张趋势表是运营要看的固定数据表（每词一行图+去年同月数值），不占正文说明字数
    kw_trend_len = 0
    kw_trend_note_len = 0
    if H1_EXPECT[4] in sections:
        s5_all = sec(H1_EXPECT[4])
        kw_t5 = [b for b in s5_all if b.tag == "table"]
        if len(kw_t5) >= 2:
            kw_trend_len = len(norm(text_of(kw_t5[1])))
            kw_trend_note_len = sum(
                len(norm(text_of(b))) for b in s5_all[s5_all.index(kw_t5[0]) + 1:s5_all.index(kw_t5[1])]
                if b.tag == "p"
            )
    body_len = len(plain)
    if H1_EXPECT[6] in sections:
        body_len = len(plain) - s7_plain_len
    if kw_trend_len:
        body_len -= kw_trend_len + kw_trend_note_len
    if body_len > BODY_CHAR_LIMIT:
        rep.fail("V1", f"前六段正文纯文本 {body_len} 字符，超过硬上限 {BODY_CHAR_LIMIT}（约 860 汉字，±15%）；删解释留事实")
    elif len(plain) < 1800:
        rep.warn("V1", f"全文纯文本仅 {len(plain)} 字符，偏短（目标约 2420 字符 / {cjk} 汉字）")
    else:
        rep.ok()
    if H1_EXPECT[6] in sections:
        rep.check(s7_plain_len <= S7_CHAR_LIMIT, "V2",
                  f"「七、运营策略」空表模板 {s7_plain_len} 字符，超过上限 {S7_CHAR_LIMIT}；它是给运营填的空表，只留固定提示词和空格")

    # ---------- 一、竞品说明与分析 ----------
    s1 = sec(H1_EXPECT[0])
    h4s = [b for b in s1 if b.tag == "h4"]
    rep.check(any(text_of(h).replace("：", "").replace(":", "") == "这个产品就是" for h in h4s), "S1a",
              "第一段缺少 H4「这个产品就是：」")
    long_blocks = [b for b in s1 if b.tag in ("h4", "p") and "这个产品就是" not in text_of(b)
                   and b.find(".//b") is not None and len(text_of(b)) >= 40]
    rep.check(bool(long_blocks), "S1b",
              "第一段缺少加粗长句（痛点 → 机制 → 结果 + 月搜量 + 来源 + 源 ASIN + 采购价），可写在 <p><b> 或 <h4><b> 里")
    t1s = [b for b in s1 if b.tag == "table"]
    if rep.check(len(t1s) >= 1, "S1c", "第一段缺少竞品四列表"):
        header = [norm(x) for x in table_header(t1s[0])]
        rep.check(header == [norm(x) for x in COMP_HEADER], "S1d",
                  f"竞品表表头须逐字为 竞品主图｜竞品与页面事实｜看到什么｜我们怎么用 / 边界；当前：{table_header(t1s[0])}")
        rows = table_rows(t1s[0])
        rep.check(1 <= len(rows) <= 3, "S1e", f"竞品表应 1–3 行，当前 {len(rows)} 行")
        for i, tr in enumerate(rows, 1):
            tds = tr.findall("./td")
            if len(tds) != 4:
                rep.fail("S1f", f"竞品表第 {i} 行不是 4 格（{len(tds)} 格）")
                continue
            td0 = tds[0]
            has_img = td0.find(".//img") is not None
            links = [a.attrib.get("href", "") for a in td0.iter("a")]
            has_link = any("amazon." in h for h in links)
            rep.check(has_img, "S1g", f"竞品表第 {i} 行第一格（竞品主图）没有图；不能用文字占位（如“见上行”）")
            rep.check(has_link, "S1h", f"竞品表第 {i} 行第一格图下缺少可点击的 ASIN｜Amazon 直达链接")

    # ---------- 二、我们怎么做 ----------
    s2 = sec(H1_EXPECT[1])
    text_ps = [b for b in s2 if b.tag == "p" and text_of(b)]
    rep.check(len(text_ps) == 1, "S2a", f"「二、我们怎么做」只能 1 段文字，当前 {len(text_ps)} 段；不拆点")
    grids2 = [b for b in s2 if b.tag == "grid"]
    has_img2 = any(b.tag == "img" for b in s2) or bool(grids2)
    rep.check(has_img2, "S2b", "「二、我们怎么做」段后应有 <grid>（或单图）放参考主图 / 设计稿，每张图带 caption")
    for g in grids2:
        cols = g.findall("./column")
        rep.check(len(cols) in (2, 3), "S2c", f"「二」的 grid 应是 2 栏或 3 栏，当前 {len(cols)} 栏")
        for im in g.iter("img"):
            rep.check(bool((im.attrib.get("caption") or "").strip()), "S2d", "「二」grid 里的图缺 caption")

    # ---------- 三、利润分析 ----------
    s3 = sec(H1_EXPECT[2])
    p3 = [b for b in s3 if b.tag == "p" and text_of(b)]
    if rep.check(1 <= len(p3) <= 2, "S3a", f"「三、利润分析」只允许 1 行三要项 + 最多 1 段包装成本说明，当前 {len(p3)} 段；不要利润表/长解释"):
        t = text_of(p3[0])
        rep.check("利润率" in t and "定价" in t and ("采购价" in t or "采购成本" in t), "S3b",
                  f"利润第一行须含 利润率／定价／采购价，当前：{t[:60]}")
    imgs3 = [b for b in s3 if b.tag in ("img", "grid") and (b.tag == "img" or b.find(".//img") is not None)]
    rep.check(len(imgs3) >= 1, "S3c", "「三、利润分析」缺利润计算器截图（可用 grid 把计算器 + 旺旺报价并排）")
    rep.check(not any(b.tag == "table" for b in s3), "S3d", "「三、利润分析」不允许出现表格")

    # ---------- 四、专利与侵权排查 ----------
    s4 = sec(H1_EXPECT[3])
    p4 = [b for b in s4 if b.tag == "p" and text_of(b)]
    rep.check(bool(p4) and text_of(p4[0]).startswith("IP 风险"), "S4a",
              "「四、专利与侵权排查」第一行须以「IP 风险：🟢/🟡/🔴」开头")
    t4s = [b for b in s4 if b.tag == "table"]
    if rep.check(len(t4s) == 1, "S4b", f"「四、专利与侵权排查」应有且仅有 1 张证据表，当前 {len(t4s)} 张"):
        hdr = [norm(x) for x in table_header(t4s[0])]
        if hdr == [norm(x) for x in ["排查项", "结论", "证据"]]:
            rep.fail("S4c", "侵权段仍是 V1 三列表；必须升级为五列 排查项｜结论｜证据｜附图｜我们的动作（附图放表内）")
        elif hdr == [norm(x) for x in ["排查项", "结论", "证据", "我们的动作"]]:
            rep.fail("S4c", "侵权段是旧四列表；2026-12-25 起须为五列 排查项｜结论｜证据｜附图｜我们的动作（附图裁成只含图纸放该行「附图」格）")
        else:
            rep.check(hdr == [norm(x) for x in IP_HEADER], "S4c",
                      f"侵权表表头须逐字为 排查项｜结论｜证据｜附图｜我们的动作；当前：{table_header(t4s[0])}")
        for i, tr in enumerate(table_rows(t4s[0]), 1):
            tds = tr.findall("./td")
            rep.check(len(tds) == 5, "S4d", f"侵权表第 {i} 行不是 5 格（{len(tds)} 格）")
            rep.check(all(text_of(td) or td.find(".//img") is not None for td in tds), "S4e", f"侵权表第 {i} 行有空格子")
    # 附图必须在表内「附图」格，不能表外单独堆
    loose4 = [b.tag for b in s4 if b.tag in ("img", "grid")]
    rep.check(not loose4, "S4h", f"「四、专利与侵权排查」表格外出现单独附图 {loose4}；附图要裁成只含图纸、放进表格该行「附图」格内（多件用 grid 横排）")
    s4_text = "".join(text_of(b) for b in s4)
    similar_hit = ("相似" in s4_text) or ("近似" in s4_text) or (
        "命中" in s4_text and "未命中" not in s4_text and "无命中" not in s4_text)
    pat_nums = sorted({re.sub(r"\s+", "", m).upper() for m in re.findall(r"US\s?D\d[\d,\s]{4,}\s?S\d?", s4_text)})
    imgs4 = list(s4)
    img4_n = sum(1 for b in imgs4 for _ in ([b] if b.tag == "img" else list(b.iter("img"))))
    if similar_hit or pat_nums:
        rep.check(img4_n >= 1, "S4f", "侵权段写了在先专利/相似命中，但表格里没有对应的专利附图（命中在先专利就要配图，哪怕不像也要在该行「附图」格放 1 张证明不像）")
        if pat_nums and img4_n < len(pat_nums):
            rep.warn("S4g", f"侵权段提到 {len(pat_nums)} 件专利（{', '.join(pat_nums)}），但只有 {img4_n} 张附图；命中的每件配 1 张")
    else:
        rep.ok()

    # ---------- 五、关键词与类目 ----------
    s5 = sec(H1_EXPECT[4])
    t5s = [b for b in s5 if b.tag == "table"]
    main_rows = []
    if rep.check(len(t5s) >= 1, "S5a", "「五、关键词与类目」缺少 7 列关键词主表"):
        raw_h = table_header(t5s[0])
        h = [norm(x) for x in raw_h]
        ok = (len(h) == 7 and h[0] == "关键词" and "月搜索量" in h[1] and
              h[2] == norm("高销量源 ASIN") and h[3] == "使用位置" and h[4:] == ["亚马逊同比", "Google同比", "Pinterest同比"])
        rep.check(ok, "S5b", f"关键词表须为 7 列：关键词｜<站点> 月搜索量（数据期、来源）｜高销量源 ASIN｜使用位置｜亚马逊同比｜Google 同比｜Pinterest 同比；当前：{raw_h}")
        bad_kw = []
        main_rows = table_rows(t5s[0])
        for i, tr in enumerate(main_rows, 1):
            tds = tr.findall("./td")
            if len(tds) != 7:
                rep.fail("S5c", f"关键词表第 {i} 行不是 7 格（{len(tds)} 格）")
                continue
            kw = text_of(tds[0])
            if not ("（" in kw and "）" in kw):
                bad_kw.append(kw)
        rep.check(not bad_kw, "S5d", f"关键词须写成 English（中文翻译），缺少中文括注：{bad_kw[:5]}")
    rep.check(any(b.tag == "p" and text_of(b).startswith("类目") for b in s5), "S5e",
              "关键词表后缺少一行「类目：…（最终以 Seller Central 可选项为准）」")

    # 第五段第二张表：近 12 个月趋势柱状图（每词一格截图）+ 到货月去年同月搜索量
    rep.check(len(t5s) == 2, "S5f", f"「五、关键词与类目」须有 2 张表：7 列关键词主表 + 3 列近一年趋势表；当前 {len(t5s)} 张")
    loose5 = [b.tag for b in s5 if b.tag in ("img", "grid")]
    rep.check(not loose5, "S5g", f"关键词柱状图只放在趋势表单元格内，不要表外单独放图；当前表外有 {loose5}")
    if len(t5s) >= 2:
        trend_t = t5s[1]
        hdr_t = [norm(x) for x in table_header(trend_t)]
        hdr_ok = (len(hdr_t) == 3 and hdr_t[0].startswith("关键词") and
                  "近12个月" in hdr_t[1] and "搜索量趋势" in hdr_t[1] and
                  "预计到货月" in hdr_t[2] and "去年同月" in hdr_t[2] and "搜索量" in hdr_t[2])
        rep.check(hdr_ok, "S5h", f"趋势表须为 3 列：关键词（含定位）｜近 12 个月月搜索量趋势（柱状图）｜预计到货月 去年同月搜索量；当前：{table_header(trend_t)}")
        trend_rows = table_rows(trend_t)
        if main_rows:
            rep.check(len(trend_rows) == len(main_rows), "S5i",
                      f"趋势表应覆盖主表每个关键词（{len(main_rows)} 行），当前 {len(trend_rows)} 行")
        else:
            rep.check(len(trend_rows) >= 1, "S5i", "趋势表没有数据行")
        bad_shape, bad_kw_t, bad_img, bad_val = [], [], [], []
        tokens_t = []
        for i, tr in enumerate(trend_rows, 1):
            tds = tr.findall("./td")
            if len(tds) != 3:
                bad_shape.append(f"第{i}行{len(tds)}格")
                continue
            kt = text_of(tds[0])
            if not ("（" in kt and "）" in kt):
                bad_kw_t.append(kt)
            imgs_t = tds[1].findall(".//img")
            if len(imgs_t) != 1:
                bad_img.append(f"第{i}行{len(imgs_t)}张")
            else:
                tok = imgs_t[0].attrib.get("src") or imgs_t[0].attrib.get("token") or imgs_t[0].attrib.get("url") or ""
                tokens_t.append(tok or f"__missing__{i}")
            val = norm(text_of(tds[2]))
            if not re.fullmatch(r"[\d,]+|—|-|无数据", val):
                bad_val.append(f"第{i}行「{val}」")
        rep.check(not bad_shape, "S5j", f"趋势表每行须 3 格；异常：{bad_shape[:5]}")
        rep.check(not bad_kw_t, "S5k", f"趋势表关键词也须写 English（中文翻译），缺中文括注：{bad_kw_t[:5]}")
        rep.check(not bad_img, "S5l", f"趋势表每词须在趋势格放且只放 1 张柱状图截图；异常：{bad_img[:5]}")
        rep.check(len(tokens_t) == len(set(tokens_t)), "S5m", "趋势表有重复使用同一张柱状图，每个关键词须用各自的一张截图")
        rep.check(not bad_val, "S5n", f"趋势表到货月去年同月搜索量须为具体数字（无数据写—），异常：{bad_val[:5]}")
        # 关键词顺序须与主表一致（用英文词头比对，忽略括号里的翻译/定位）
        if main_rows and len(main_rows) == len(trend_rows):
            main_bases = []
            for tr in main_rows:
                tds = tr.findall("./td")
                if tds:
                    main_bases.append(norm(text_of(tds[0])).split("（")[0].lower())
            trend_bases = []
            for tr in trend_rows:
                tds = tr.findall("./td")
                if tds:
                    trend_bases.append(norm(text_of(tds[0])).split("（")[0].lower())
            rep.check(main_bases == trend_bases, "S5o",
                      f"趋势表关键词顺序须与主表一致；主表 {main_bases[:3]}…，趋势表 {trend_bases[:3]}…")
        # 表前说明须写到货月、去年同月、数据口径不同
        idx_main = s5.index(t5s[0])
        idx_trend = s5.index(t5s[1])
        intro_txt = "".join(text_of(b) for b in s5[idx_main + 1:idx_trend] if b.tag == "p")
        rep.check(bool(re.search(r"预计到货月\s*\d{4}-\d{2}", intro_txt)) and
                  bool(re.search(r"去年同月[^。]{0,12}\d{4}-\d{2}", intro_txt)),
                  "S5p", "趋势表前须用一句话写明预计到货月、去年同月（带具体年月）")
        rep.check("口径不同" in intro_txt or "不是同一个口径" in intro_txt, "S5q", "趋势表前须提醒：近一年柱状图与主表月搜索量口径不同，看趋势用")
        intro_els = [b for b in s5[idx_main + 1:idx_trend] if b.tag == "p"]
        hl_n = sum(1 for b in intro_els for sp in b.iter("span")
                   if "light-yellow" in (sp.attrib.get("background-color") or "")
                   or "255,246,122" in (sp.attrib.get("background-color") or ""))
        rep.check(1 <= hl_n <= 3, "S5s",
                  f"趋势表前说明须用 1–3 处浅黄重点标注（短结论/关键数字，如不是同一个口径、预计到货月、去年同月）；当前 {hl_n} 处")
        idx_cat = next((i for i, b in enumerate(s5) if b.tag == "p" and text_of(b).startswith("类目")), -1)
        rep.check(idx_cat > idx_trend, "S5r", "顺序须为：关键词主表 → 趋势表 → 类目一行")


    # ---------- 六、供应商链接 ----------
    s6 = sec(H1_EXPECT[5])
    s6_text = "".join(text_of(b) for b in s6)
    rep.check(len(s6) > 0, "S6a", "缺少「六、供应商链接」内容")
    links6 = [a.attrib.get("href", "") for b in s6 for a in b.iter("a")]
    rep.check(any("detail.1688.com" in h for h in links6), "S6b", "供应商段缺少 1688 商品链接（完整 URL 独占一行）")
    rep.check(any(b.tag == "img" or b.find(".//img") is not None for b in s6), "S6c", "供应商段缺少供应商图片")
    if any(w in s6_text for w in ("备选", "候选", "同图备选")):
        rep.warn("S6d", "供应商段出现「备选/候选」字样；只保留真实确认的主供")
    else:
        rep.ok()
    pairs_ok = 0
    for i, b in enumerate(s6):
        if b.tag == "p" and any("detail.1688.com" in (a.attrib.get("href") or "") for a in b.iter("a")):
            if not (i > 0 and s6[i - 1].tag == "p"):
                rep.warn("S6e", "1688 链接前缺少短说明（约 15 字）")
            nxt = s6[i + 1] if i + 1 < len(s6) else None
            if nxt is not None and (nxt.tag == "img" or nxt.find(".//img") is not None):
                pairs_ok += 1
            else:
                rep.warn("S6f", "某条 1688 链接后没紧跟供应商图片（说明 → 链接 → 图 → 图注 四行式）")
    rep.check(pairs_ok >= 1, "S6f", "没有任何一条供应商按「说明 → 链接 → 图 → 图注」排成完整四行块")

    # ---------- 七、运营策略 ----------
    s7 = sec(H1_EXPECT[6])
    if rep.check(len(s7) > 0, "S7a", "缺少「七、运营策略」段（交接后由运营填写的反馈区）"):
        t7s = [b for b in s7 if b.tag == "table"]
        sh7s = [b for b in s7 if b.tag == "sheet"]
        rep.check(not t7s, "S7b", "「七、运营策略」不要再用文档静态表格；改用嵌入飞书电子表格（真实下拉 + 表头筛选）")
        if rep.check(len(sh7s) == 1, "S7c", f"「七、运营策略」应有且仅有 1 张嵌入飞书电子表格，当前 {len(sh7s)} 张"):
            sh = sh7s[0]
            token = (sh.attrib.get("token") or "").strip()
            sid = (sh.attrib.get("sheet-id") or sh.attrib.get("sheet_id") or "").strip()
            rep.check(bool(token and sid), "S7d", "嵌入电子表格块缺少 token 或 sheet-id，无法定位表格")
        desc7 = "".join(text_of(b) for b in s7 if b.tag == "p")
        rep.check("运营填写" in desc7, "S7e", "第七段缺少一句运营填写说明")
        rep.check("下拉" in desc7 and "ACOS" in desc7, "S7f",
                  "第七段说明句要写清：负责人/开发需求/下一步点单元格下拉选，ACOS 自动算")
        found_forbid7 = [k for k in S7_FORBIDDEN if k in desc7]
        rep.check(not found_forbid7, "S7g", f"第七段不要放卖家精灵能看的数据项：{found_forbid7}")
        found_design7 = [k for k in S7_FORBIDDEN_DESIGN if k in desc7]
        rep.check(not found_design7, "S7h", f"第七段不要放美工执行的项（标题/主图/五点/A+/视频）：{found_design7}")
        rep.check("☐" not in desc7, "S7i", "第七段不要用勾选框")


def check_sheet_live(token, sheet_id, rep):
    """读取嵌入电子表格，校验真实下拉、ACOS 公式与筛选器（仅 --doc 在线校验时调用）。"""
    def run_cli(args):
        p = subprocess.run(["lark-cli", "sheets"] + args, capture_output=True, text=True, encoding="utf-8")
        if p.returncode != 0:
            return None
        try:
            return json.loads(p.stdout)
        except Exception:
            return None

    res = run_cli(["+cells-get", "--spreadsheet-token", token, "--sheet-id", sheet_id,
                   "--range", "A1:C12", "--include", "formula"])
    if not res or not res.get("ok"):
        rep.warn("S7L", "无法读取嵌入电子表格内容（跳过在线校验）")
        return
    try:
        cells = res["data"]["ranges"][0]["cells"]
    except Exception:
        rep.warn("S7L", "嵌入电子表格返回结构异常（跳过在线校验）")
        return
    if len(cells) < 12 or any(len(r) < 3 for r in cells[:12]):
        rep.fail("S7L", "嵌入电子表格应有 3 列、表头 + 11 行（A1:C12）")
        return
    header = [str(c.get("value", "")).strip() for c in cells[0][:3]]
    rep.check(header == ["模块", "填写项", "运营填写"], "S7L",
              f"嵌入表表头须为 模块｜填写项｜运营填写，当前：{header}")
    rows = cells[1:12]
    col_a = [str(r[0].get("value", "")).strip() for r in rows]
    col_b = [str(r[1].get("value", "")).strip() for r in rows]
    all_text = col_a + col_b
    for need in ["运营负责人", "更新时间", "商品 ASIN 链接", "广告花费", "广告销售额", "ACOS",
                 "运营策略描述", "竞品动作与我们的应对", "开发需求", "下一步方向", "原因、时间点"]:
        rep.check(any(need in b for b in all_text), "S7L", f"嵌入表缺少单独填写项：{need}")

    def dv(r, c=2):
        return (cells[r - 1][c].get("data_validation") or {})

    dv2, dv10, dv11 = dv(2), dv(10), dv(11)
    rep.check(dv2.get("type") == "list" and all(n in dv2.get("items", []) for n in ["{{运营1}}", "{{运营2}}", "{{运营3}}", "{{运营4}}", "{{运营5}}"]),
              "S7M", "C2 运营负责人须为真实单选下拉，含 5 名固定运营")
    rep.check(dv10.get("type") == "list" and dv10.get("support_multiple_values") is True
              and all(o in dv10.get("items", []) for o in ["改款", "配件", "包装", "质量", "降本", "无"]),
              "S7M", "C10 开发需求须为真实多选下拉，含 改款/配件/包装/质量/降本/无")
    rep.check(dv11.get("type") == "list" and all(o in dv11.get("items", []) for o in ["加大", "维持", "补货", "清货", "停售"]),
              "S7M", "C11 下一步方向须为真实单选下拉，含 加大/维持/补货/清货/停售")
    f7 = str(cells[6][2].get("formula") or "")
    rep.check("C5" in f7 and "C6" in f7 and "/" in f7, "S7N", f"C7 ACOS 须用公式自动算，当前：{f7 or '无公式'}")

    flt = run_cli(["+filter-list", "--spreadsheet-token", token, "--sheet-id", sheet_id])
    if not flt or not flt.get("ok"):
        rep.warn("S7F", "无法读取嵌入表筛选器（跳过在线校验）")
        return
    ranges = []
    for sh in flt.get("data", {}).get("sheets", []):
        for f in sh.get("filters", []):
            ranges.append((f.get("details") or {}).get("range", ""))
    rep.check("A1:C12" in ranges, "S7F", f"嵌入表须对 A1:C12 建真实筛选器，当前筛选范围：{ranges}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", help="fetch.json 或 content.xml 路径")
    ap.add_argument("--doc", help="飞书 doc token 或 URL（自动调 lark-cli 拉 XML）")
    args = ap.parse_args()
    if not args.path and not args.doc:
        ap.error("给一个 path（fetch.json / content.xml）或 --doc <token>")
    content = load_content(args)
    rep = Report()
    check_all(content, rep)
    if args.doc:
        try:
            root = ET.fromstring("<root>" + content + "</root>")
            sh = next(root.iter("sheet"), None)
            if sh is not None:
                token = (sh.attrib.get("token") or "").strip()
                sid = (sh.attrib.get("sheet-id") or sh.attrib.get("sheet_id") or "").strip()
                if token and sid:
                    check_sheet_live(token, sid, rep)
        except Exception:
            pass
    print(f"通过 {rep.passed} 项；FAIL {len(rep.fails)} 项；WARN {len(rep.warns)} 项")
    for code, msg in rep.fails:
        print(f"[FAIL {code}] {msg}")
    for code, msg in rep.warns:
        print(f"[WARN {code}] {msg}")
    if not rep.fails:
        print("排版校验通过（LAYOUT_GATE_V1）。")
    sys.exit(0 if not rep.fails else 1)


if __name__ == "__main__":
    main()