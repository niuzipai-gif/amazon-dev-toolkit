# 竞品深度拆解

<!-- REVIEW_EVIDENCE_GATE_V1 -->
当竞品评论用于机会、痛点、改良或样品结论时，调用 `amazon-review-evidence-analysis` 并记录范围、变体、星级、来源、请求/实际条数和评论级来源。`SAMPLED`、`PAGE_LIMITED`、`BLOCKED` 只能产生有边界的机会假设或下一步验证；竞品评论不能成为本品事实，也不能绕过竞争、利润、物流、合规/IP 或差异化门禁。

对指定的 Amazon 竞品 ASIN 进行全面深度拆解，分析其销售表现、流量结构、关键词策略、定价策略和竞争优劣势。

## 使用方式

用户输入: `/competitor-analysis [ASIN]`

参数说明:
- 第1个参数: 竞品的 ASIN（必填）
- 可附加参数: 站点（必须显式指定）

## 执行步骤

> **调用优化说明**: 先按[来源复用与 LinkFox 补查规则](../references/linkfox-supplement-policy.md)检查已有证据。下列批次只对尚缺、已过期或口径冲突且会影响结论的字段取证；只有缺项之间独立时并行，不固定重跑 9 个调用，也不通过 LinkFox 的卖家精灵接口重复查询已有指标。

### 第1步: 并行获取基础画像与历史数据

从以下工具中调用必要的独立缺项：

**1. `asin_detail`** - 商品完整基础信息:
- marketplace: 用户指定站点
- asin: 目标ASIN

**2. `asin_prediction`** - 销量预测数据:
- marketplace: 用户指定站点
- asin: 目标ASIN

**3. `keepa_info`** - 商品历史趋势:
- marketplace: 用户指定站点
- asin: 目标ASIN

**4. `asin_coupon_trend`** - 促销策略:
- marketplace: 用户指定站点
- asin: 目标ASIN

### 第2步: 并行获取流量与竞品数据

从以下工具中调用必要的独立缺项：

**1. `traffic_keyword_stat`** - 流量概览:
- marketplace: 用户指定站点
- asin: 目标ASIN
- month: 历史月份 yyyyMM（可选，不传默认近30天）

**2. `traffic_keyword`** - 流量关键词明细:
- marketplace: 用户指定站点
- asin: 目标ASIN
- order: 按 trafficPercentage 降序
- size: 100

**3. `traffic_source`** - 流量来源结构:
- marketplace: 用户指定站点
- q: 目标ASIN

**4. `traffic_listing`** - 关联竞品:
- marketplace: 用户指定站点
- asinList: [目标ASIN]
- relations: ["similar"]（array 必填，可选关联类型，如 "similar"）
- size: 10

**5. `review`** - 买家评论:
- marketplace: 用户指定站点
- asin: 目标ASIN
- 星级、时间、页码与 size: 按当前证据缺口和工具 schema；不发送 schema 未声明的 categoryId
- 如需子体/评论级来源补查，执行统一评论技能与 LinkFox 补查规则，不再额外采一套相同评论

### 第3步: 生成竞品分析报告

综合所有数据，输出完整的竞品拆解报告:

#### 一、商品概览

| 指标 | 数据 |
|------|------|
| ASIN | xxx |
| 标题 | xxx |
| 品牌 | xxx |
| 价格 | $xx.xx (优惠后 $xx.xx) |
| 评分/评分数 | x.x / xxx |
| BSR排名 | 大类 #xxx / 小类 #x |
| 卖家类型 | FBA/FBM/自营 |
| 变体数 | x个 |
| 上架时间 | xxxx-xx-xx |
| Listing质量分 | xx/100 |
| 标识 | BS/AC/NR |

#### 二、销售表现分析
- 近14个月月销量趋势图（文字描述）
- 月销售额趋势
- 价格调整历史与策略分析
- BSR波动与排名稳定性
- 当前所处生命周期阶段（新品期/成长期/成熟期/衰退期）

#### 三、流量结构分析

| 流量来源 | 词数 | 占比 |
|----------|------|------|
| 自然搜索词 | xx | xx% |
| SP广告词 | xx | xx% |
| 品牌广告词 | xx | xx% |
| 视频广告词 | xx | xx% |
| Amazon推荐(AC/ER/4星) | xx | xx% |
| HR推荐 | xx | xx% |

流量健康度评估:
- 自然流量占比是否健康
- 是否过度依赖广告
- 推荐流量获取能力

#### 四、核心关键词分析
- TOP 10 流量关键词列表（关键词、搜索量、排名、流量占比、PPC竞价）
- 关键词布局策略分析
- 主要流量词的竞争难度

#### 五、促销策略分析
- 优惠类型与力度
- 促销频率与周期
- 价格策略（高价常促 vs 低价稳定）

#### 六、竞争格局
- 直接竞品 TOP 10（ASIN、品牌、价格、销量、评分）
- 市场份额与定位分析
- 竞品差异化对比

#### 七、买家评价洞察
- 评分分布（5星/4星/3星/2星/1星占比）
- 买家好评关键词/卖点
- 买家差评痛点/抱怨
- 产品改进机会

#### 八、SWOT 分析

| 优势 (S) | 劣势 (W) |
|----------|----------|
| xxx | xxx |

| 机会 (O) | 威胁 (T) |
|----------|----------|
| xxx | xxx |

#### 九、竞品应对策略建议
- 产品差异化方向
- 定价策略建议
- 关键词切入建议
- Listing优化方向
- 广告投放建议

## 输出格式

使用 Markdown 表格、评分卡、SWOT矩阵呈现。关键发现用加粗标注。
---

## 参考文档

本流程涉及的工具名称如下。离线包不包含 API 参数文档；仅在当前任务允许该工具路由时，先读取实际连接工具的 schema 再调用。用户指定网页会话时遵守该路由，不因本列表切换接口。

- `asin_coupon_trend`
- `asin_detail`
- `asin_prediction`
- `keepa_info`
- `review`
- `traffic_keyword`
- `traffic_keyword_stat`
- `traffic_listing`
- `traffic_source`
