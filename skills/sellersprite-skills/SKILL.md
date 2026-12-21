---
name: sellersprite-skills
description: 卖家精灵 Amazon 选品、竞品、关键词和Listing流量研究技能。通过 SellerSprite MCP 验证目标站点的搜索量、购买率、自然/广告流量、竞争与趋势，建立可交给Amazon Listing写作的关键词证据池。适用于选品、市场分析、竞品拆解、关键词研究、Listing优化、SEO布局和广告投放；当用户要求“卖家精灵验证”“反查ASIN流量词”“为标题五点找词”时使用。
license: MIT-0
---

# SellerSprite Skills 体系

## 执行前先看模式

按当前项目规则读取项目根的 toolkit.local.json。默认 training。缺配置、模式无效或用户要求演练时，只用题给资料和本地文件，禁用网页、外部接口、付费、消息和线上写入。缺证据标待核，不能假装已查或交付定稿。下文在线步骤仅供明确选择 business 的正式任务。个人配置只用于解析环境，不代表授权。收费先列数量和预计消耗等确认，不碰采购车、不外传内部资料。浏览器按项目规则使用本人已有登录态，遇验证即停。

> 本文件是 SellerSprite CLI 的技能元数据总览，用于向 AI 智能体说明全部 27 个 Skills 的名称、用途和调用方式。

## 研究来源与按需补查

选品、市场、竞品和关键词研究以卖家精灵为主，复用用户当前可用且已授权的 MCP 或网页会话。首次采集前检查本任务已有证据；同站点、同对象、同数据期、同筛选口径的数据直接复用。以下子流程中的批量/并行步骤只执行缺项，不因更换工作流重跑整组查询。

读取[LinkFox 按需补查与同源去重规则](references/linkfox-supplement-policy.md)后，才决定是否增加 LinkFox 调用：仅填补会影响决策的变体评论、评论级来源、自动文本风险扫描、图片版权或货源线索缺口。`linkfox-sellersprite-*` 与卖家精灵 MCP/网页属于同一上游；禁止无缺口时双查同一指标，或将它们当作独立佐证。结果充分时跳过补查；上游不明时不计独立来源。该规则不要求自动安装 LinkFox 全套技能。

## Listing流量决策模式

当任务最终要写或优化Amazon Listing时，先读[Listing流量决策手册](references/listing-traffic-playbook.md)。此模式的目标不是堆出最长词表，而是找出目标国家买家会用、产品能真实承接、且有购买证据的词。

新品开发、尚未定稿的新品选词或首发广告规划，还必须读[新品关键词决策规则 V2](references/new-product-keyword-strategy.md)。先确定购买任务，再做同形态竞品与目标站搜索结果核验；分别交接主投候选、探索、页面辅助和排除词。新品无自有广告报表时照样完成研究，不能编造已盈利结论；提升后续方法不自动触发历史品回写。

必须遵守：

1. **先锁站点。** 不默认US，不跨国家混用搜索量、购买率、排名或竞价。用户指定UK就只用UK；EU必须按DE/FR/IT/ES分别研究，NL仅在实时工具支持时使用。
2. **先锁产品事实。** 在查词前写清产品形态、核心功能、套装内容、目标买家、收礼人、使用场景及不能宣称的属性。竞品功能不能变成本品事实。
3. **给竞品分级。** 直接竞品用于提取产品词和转化词；同场景不同形态竞品只能证明受众/场景；反向场景竞品只能证明市场需求，不能贡献Listing关键词。
4. **拉完整词池。** 对直接竞品抓取足够页数/条数，不因首屏或前7个词提前停止。正式量化需求表保留正月搜索量；无量但真实相关的形态词单列未量化假设。记录拒绝词及原因，不把未返回当作零需求，痕量也不当稳定规模。
5. **搜索量不是第一门槛。** 排序顺序是：真实相关性和意图匹配 > 自然流量/购买证据 > 多竞品重复出现 > 搜索量 > 竞争机会。高流量但场景、物种、功能或规格不符的词必须拒绝。
6. **区分完整词池与字段词。** 完整词池用于证据、广告和布局；标题/五点/后台只选择各自最合适的词，不能把整张表塞进文案。
7. **输出可交接证据。** 每个入选词必须带站点、数据期、搜索量、购买量/购买率（有则写）、来源工具/ASIN、意图簇、自然/广告信号、建议字段和选择理由。
8. **分开展示词和后台词。** 完整证据池不直接等于模板关键词段落，模板关键词段落也不直接等于后台Search Terms；后台词必须单独去重并按字节限制验收。
9. **只比较同口径数据。** 不把不同月份、近30天、近90天或模糊滚动周期混排成一个月搜索量榜单。

---

## 技能体系总览

SellerSprite 提供 **27 个 AI Skills**，分为两层：

| 层级 | 数量 | 调用方式 | 定位 |
|------|------|----------|------|
| **综合分析** | 10 个 | `/命令` | 多步骤工作流，生成完整报告 |
| **战术选品** | 17 个 | 对话引用名称 | 单一策略，聚焦具体打法 |

---

## 一、综合分析 Skills（10 个）

通过 `/命令` 调用，由 Claude Code 直接执行多步骤分析流程。

| 命令 | 技能名称 | 用途 | 核心工具 |
|------|----------|------|----------|
| `/product-research` | 智能选品助手 | 按多维条件筛选潜力商品 | `product_research` + `product_node` |
| `/market-analysis` | 市场全景分析 | 对目标类目进行 11 维度全方位评估 | `market_research` + 统计工具集 |
| `/competitor-analysis` | 竞品深度拆解 | 对竞品 ASIN 进行 8 大维度全面拆解 | `asin_detail` + `traffic_keyword` |
| `/keyword-research` | 关键词选品研究 | 基于关键词的市场需求分析 | `keyword_research` + `keyword_miner` |
| `/listing-optimizer` | Listing 优化诊断 | 诊断 Listing 质量，发现关键词覆盖缺口 | `traffic_listing` + `keyword_order` |
| `/traffic-analysis` | 流量结构分析 | 拆解 ASIN 流量来源，分析自然/广告/推荐结构 | `traffic_source` + `traffic_keyword_stat` |
| `/opportunity-finder` | 蓝海机会挖掘 | 通过 ABA 趋势发现飙升/增长/潜力关键词 | `aba_research_trend` + `google_trend` |
| `/review-insights` | 买家评论洞察 | 深度分析买家评论，提炼痛点和改进方向 | `review` + NLP 分析 |
| `/pricing-strategy` | 定价策略分析 | 分析市场价格带分布，制定最优定价策略 | `market_price_distribution` |
| `/ad-optimizer` | 广告投放优化 | 基于关键词数据优化 PPC 广告策略 | `keyword_order` + `traffic_keyword` |

### 综合分析使用方式

```
用户: /market-analysis earbuds US
AI: [执行 4-5 步工作流，生成完整市场分析报告]
```

---

## 二、战术选品 Skills（17 个）

在对话中引用技能名称触发，由 AI 按卡片参数执行单一策略。

### 2.1 新品爆发型（2）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **新品快速爆发** | ⭐ | `product_research` | 上架 ≤2月、销量 ≥300、Review ≤100 | `tactical/new-product-burst.md` |
| **隐形爆款** | ⭐ | `product_research` | 上架 ≤3月、销量 ≥500、Review ≤50 | `tactical/hidden-bestseller.md` |

### 2.2 关键词趋势型（3）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **ABA 高增长趋势词** | ⭐⭐ | `keyword_research` | 近3月持续增长 + 点击不集中 | `tactical/aba-high-growth-trend.md` |
| **流量分散关键词** | ⭐⭐ | `keyword_miner` | 搜索 ≥5000 + 集中度 <50% | `tactical/low-monopoly-keyword.md` |
| **标题密度漏洞** | ⭐⭐⭐ | `keyword_miner` | 标题密度 ≤5 的长尾词 | `tactical/title-density-gap.md` |

### 2.3 产品缺陷型（2）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **热销低评分产品** | ⭐⭐ | `product_research` | 月销 ≥1000 + 评分 ≤4.2 | `tactical/hot-low-rating.md` |
| **评论语义分析** | ⭐⭐⭐ | `review` | 差评 NLP 聚类 → 改良指南 | `tactical/review-sentiment.md` |

### 2.4 类目结构型（3）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **低品牌垄断类目** | ⭐⭐ | `market_research` | 品牌集中度 <45% | `tactical/low-brand-monopoly.md` |
| **高新品占比市场** | ⭐⭐ | `market_research` | 新品占比 >5% + 新品仍出单 | `tactical/high-new-product-ratio.md` |
| **高毛利轻小品** | ⭐⭐ | `product_research` | FBA ≤$4 + 毛利 ≥50% | `tactical/high-margin-lightweight.md` |

### 2.5 流量防伪型（2）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **自然流量反查** | ⭐⭐⭐ | `traffic_source` | 自然流量占比 >60% | `tactical/natural-traffic-audit.md` |
| **变体拆解模型** | ⭐⭐⭐ | `asin_detail` | 找未被覆盖的变体缺口 | `tactical/variant-gap-analysis.md` |

### 2.6 机会捕捉型（5）

| 技能名称 | 难度 | 核心工具 | 一句话逻辑 | 文件 |
|----------|------|----------|-----------|------|
| **本土溢价降维** | ⭐⭐ | `product_research` | 美国卖家 + 高价 + 高销 | `tactical/local-premium-disruption.md` |
| **FBM 拦截** | ⭐ | `product_research` | FBM 发货 + 月销 ≥300 | `tactical/fbm-intercept.md` |
| **低质量 Listing 高销量** | ⭐⭐ | `product_research` | LQS ≤60 + 月销 ≥400 | `tactical/poor-listing-winner.md` |
| **高客单长尾** | ⭐⭐⭐ | `keyword_miner` | 均价 ≥$80 + 搜索量适中 | `tactical/high-ticket-long-tail.md` |
| **季节前置爆破** | ⭐⭐⭐⭐ | `keyword_miner` | 历史同期环比增长 >100% | `tactical/seasonal-prepositioning.md` |

### 战术选品使用方式

```
用户: 帮我找一下最近上架的爆款新品
AI: [识别到"新品快速爆发"技能，按卡片参数执行筛选]
```

---

## 三、全局参数

以下参数适用于所有工具调用：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `marketplace` | 必须显式指定 | 目标站点：US/JP/UK/DE/FR/IT/ES/CA/IN；不得把US当作无提示默认值 |
| `matchType` | `2` | 关键词匹配：1=词组 2=模糊 3=精准（默认 2） |
| `size` | `50` | 每页返回条数（默认 50，最大 100） |

---

## 四、推荐组合链路

```
品类扫描 -> 低品牌垄断 / 高新品占比
    |
关键词挖掘 -> ABA增长词 / 流量分散词 / 标题密度漏洞
    |
竞品锁定 -> 新品爆发 / 隐形爆款 / 热销低评分
    |
竞品验真 -> 自然流量反查
    |
痛点提炼 -> 评论语义分析
    |
产品开发 -> 变体拆解 + 高毛利轻小
    |
Listing交接 -> 意图聚类 + 字段布局 + 本土化转化文案
```

---

## 五、文件结构

```
skills/
  SKILL.md                          # 本文件：技能总览元数据
  README.md                         # Skill 索引（27 个 Skill 的详细列表）
  agent-instructions.md             # 项目概述 + 43 个 MCP 工具清单，作为 AI 客户端的 CLAUDE.md/AGENTS.md 写入
  comprehensive/                    # 综合分析 Skills（10 个）
    product-research.md
    market-analysis.md
    competitor-analysis.md
    keyword-research.md
    listing-optimizer.md
    traffic-analysis.md
    opportunity-finder.md
    review-insights.md
    pricing-strategy.md
    ad-optimizer.md
  tactical/                         # 战术选品 Skills（17 个）
    new-product-burst.md / hidden-bestseller.md
    aba-high-growth-trend.md / low-monopoly-keyword.md / title-density-gap.md
    hot-low-rating.md / review-sentiment.md
    low-brand-monopoly.md / high-new-product-ratio.md / high-margin-lightweight.md
    natural-traffic-audit.md / variant-gap-analysis.md
    local-premium-disruption.md / fbm-intercept.md / poor-listing-winner.md
    high-ticket-long-tail.md / seasonal-prepositioning.md
```

---

## 六、工具前缀说明

当通过 MCP 客户端（如 Claude Code、Cursor）调用工具时，使用完整工具名：

```
mcp__sellersprite__<tool_name>
```

例如：`mcp__sellersprite__asin_detail`、`mcp__sellersprite__product_research`

完整工具清单见 `agent-instructions.md`。
