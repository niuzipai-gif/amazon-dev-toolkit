# 🎯 从「优质关键词」到「最佳 ASIN」的完整链路

拿到一个 ABA 飙升词后，我不会直接跳到单个 ASIN，而是**逐层收敛**。

---

## 四层漏斗模型

```
ABA 飙升词（1个）
        ↓
🥇 市场全景扫描（看整个市场长什么样）
        ↓
🥈 市场结构拆解（看钱和机会在哪）
        ↓
🥉 竞品筛选（选出值得盯的 ASIN）
        ↓
🏆 单品深度解剖（最终判定）
```

---

## 🥇 第一层：市场全景扫描

**工具**：competitor_lookup / product_research

用关键词搜出这个市场的商品列表，建立第一印象：

```
调用 competitor_lookup
  keyword = "tonsil stone mouthwash"
  marketplace = US
  order = total_units desc  // 按销量排序
  size = 20
```

### 这步看什么？

| 维度 | 关注点 |
|:---|:---|
| 头部商品销量 | Top 10 月销多少？是否有月销过万的超级爆品？ |
| 价格带 | 价格分散还是集中？$5~$50 跨度大吗？ |
| 评分分布 | 全是 4.5★ 以上还是参差不齐？ |
| 评论数梯度 | 头部几千评 vs 尾部几十评，差距多大？ |
| 品牌格局 | 一个品牌霸屏还是多家混战？ |
| 新品比例 | 上架 < 3 个月的 Listing 多吗？活得怎么样？ |

---

## 🥈 第二层：市场结构拆解

这是**最关键的一层**。不是看单个 ASIN，而是看整个市场的结构性机会。

### 需要用到的工具组合

| 工具 | 解决的问题 |
|:---|:---|
| market_price_distribution | 哪个价格带销量最好？是否存在「低价无好货」的切入窗口？ |
| market_rating_distribution | 低分商品是否还有销量？说明消费者「忍」着买 → 机会 |
| market_ratings_count_distribution | 低评论数区间能否出量？→ 新品能否跑出来 |
| market_listing_date_distribution | 新品销量占比高吗？→ 市场是否欢迎新品 |
| market_brand_concentration | 头部品牌垄断程度？品牌集中度 > 60% 要小心 |
| market_seller_concentration | 头部卖家垄断程度？ |
| market_seller_type_concentration | Amazon 自营占比高吗？FBA vs FBM 结构 |
| market_seller_country_distribution | 中国卖家占比？→ 价格战风险 |
| market_product_concentration | 头部商品集中度 → 是否被少数 ASIN 垄断 |
| market_ebc_distribution | A+/视频配置率高吗？→ 内容门槛 |

---

### 🔑 这套分析的核心逻辑：找「差评高销」的区间

> 某价格带中：
> - **平均评分 < 4.0** ← 消费者不满意
> - **但销量占比 > 15%** ← 但又不得不买
>
> → 说明现有产品没满足需求
> → **这就是你的切入窗口**

---

## 🥉 第三层：竞品筛选

从市场扫描中锁定 **3-5 个**值得深入研究的竞品 ASIN，筛选标准：

### ✅ 优先选

- 销量 Top 10 但评分 < 4.2 的（可超越）
- 评论数少但销量好的新品（学习对象）
- 价格高但销量稳的（利润空间大）
- 流量结构健康的（不依赖广告）

### ❌ 跳过

- Amazon 自营
- 品牌旗舰店 + 数千评论（短期内不可撼动）
- 价格极低（<$5）的纯价格竞争品

---

## 🏆 第四层：单品深度解剖

对锁定的 3-5 个 ASIN，逐个「开刀」：

### 工具链

```
asin_detail        → 基础画像：价格、变体、BSR、LQS 页面质量分
keepa_info         → 历史趋势：价格波动、BSR变化、评论增长曲线
asin_prediction    → 销量预测：近14个月趋势，判断增长/稳定/衰退
traffic_keyword_stat → 流量结构：自然 vs 广告词数量
traffic_listing_stat → 免费 vs 付费流量占比
keyword_order      → 转化关键词反查：哪些词真正带来转化
review             → 差评挖掘：消费者到底抱怨什么
```

---

### ① asin_detail — 基础画像

**看什么**：

| 字段 | 分析角度 |
|:---|:---|
| price | 定价策略 |
| rating + reviews | 口碑积累 |
| bsrRank | 大类/小类排名 |
| lqs | Listing 页面质量分（满分100） |
| variations | 变体数量（是否靠变体矩阵霸屏） |
| fulfillment | FBA/FBM/Amazon自营 |
| badges | BS标/AC标/NR标 |

---

### ② keepa_info — 历史趋势（最关键的竞争情报）

**看什么**：

| 维度 | 判断依据 |
|:---|:---|
| 价格历史 | 是否频繁降价/提价？促销节奏？ |
| BSR 趋势 | 稳定上升还是波动大？ |
| 评论增长 | 评论增速是否健康？有无异常飙升？ |
| Buy Box 变化 | 是否被跟卖？ |
| 卖家数量变化 | 竞争是否加剧？ |

---

### ③ asin_prediction — 销量走势

**看什么**：

- 近 14 个月月销量曲线
- 是持续增长、稳定持平、还是下滑？
- 有无季节性波动？

---

### ④ traffic_keyword_stat — 流量来源

**看什么**：

- 自然搜索词数量 vs 广告词数量
- 如果**广告词占比 > 70%** → 高度依赖广告，利润可能被吃光
- Amazon 推荐词（AC/ER/4星）数量 → 平台是否友好

---

### ⑤ traffic_listing_stat — 免费 vs 付费

**看什么**：

- freeTraffic vs paidTraffic 占比
- 如果**付费占比 > 60%** → 自然流量没做起来，投放压力大

---

### ⑥ keyword_order — 转化词反查

**看什么**：

| 类型 | 含义 |
|:---|:---|
| 转化优质词（E） | 真正的赚钱词 |
| 转化流失词（L） | 浪费曝光没转化的词 |
| 无效曝光词（I） | 纯烧钱词 |

→ **知道竞品的流量命门在哪里**

---

### ⑦ review — 差评挖掘（金矿）

**重点看 1★ ~ 3★ 评论**，归纳：

- **高频痛点是什么？**
  - 气味太难闻？
  - 包装漏液？
  - 效果不明显？
  - 尺寸不符？

> → **你能解决这些痛点 = 你的差异化卖点**

---

## 📊 实战案例框架

假设 ABA 选出了关键词 **「tonsil stone mouthwash」**：

### Step 1: product_research

```
product_research("tonsil stone mouthwash", US)
→ 看市场有哪些商品
```

### Step 2: market_price_distribution

```
market_price_distribution(nodeIdPath)
→ 发现 $12~$18 价格带销量占比最高 45%
```

### Step 3: market_rating_distribution

```
market_rating_distribution(nodeIdPath)
→ $12~$18 带平均评分只有 3.8★，但销量占比大
→ ⚡ 机会信号！
```

### Step 4: market_listing_date_distribution

```
market_listing_date_distribution(nodeIdPath)
→ 新品（<3个月）销量占比 18% → 新品能跑出来
```

### Step 5: 从头部选 3 个竞品 ASIN

| ASIN | 特征 | 分析价值 |
|:---|:---|:---|
| ASIN_A | 销量最高但评分 3.7 | 差评：味道难闻 |
| ASIN_B | 评分 4.5 但价格 $22 | 贵，有利润空间 |
| ASIN_C | 新品上架 2 个月，月销 2000+ | 学习对象 |

### Step 6: keepa_info + asin_prediction 逐个深挖

```
→ 确认 ASIN_A 靠广告堆量（广告词占比 85%）
→ 确认 ASIN_B 自然流量稳但价格高
→ 确认 ASIN_C 增长快但有供应链问题
```

### Step 7: review 挖掘 ASIN_A 差评

```
→ Top 3 痛点：味道刺激、瓶盖漏、效果慢
```

### Step 8: 综合判断

| 判断维度 | 结论 |
|:---|:---|
| 市场有需求 | 口臭问题刚需 |
| 现有产品有明显短板 | 味道差 |
| 价格带有利润空间 | $12~$18，竞品能做到 $22 还有人买 |
| 新品有生存空间 | 新品销量占比 18% |

> ✅ **结论：值得进入，差异化方向明确**

---

## 🔗 完整工具链总结

```
ABA 飙升词
  │
  ├─ competitor_lookup / product_research     ← 市场扫描
  │
  ├─ market_price_distribution                ← 价格结构
  ├─ market_rating_distribution               ← 评分结构
  ├─ market_ratings_count_distribution       ← 评论门槛
  ├─ market_listing_date_distribution        ← 新品接受度
  ├─ market_brand_concentration              ← 品牌垄断度
  ├─ market_seller_concentration             ← 卖家集中度
  ├─ market_seller_type_concentration        ← 发货类型
  ├─ market_seller_country_distribution      ← 卖家来源
  ├─ market_product_concentration            ← 商品集中度
  └─ market_ebc_distribution                 ← 内容门槛
  │
  ├─ asin_detail                             ← 锁定竞品
  ├─ keepa_info                              ← 历史趋势
  ├─ asin_prediction                         ← 销量预测
  ├─ traffic_keyword_stat                    ← 流量结构
  ├─ traffic_listing_stat                    ← 免费/付费
  ├─ keyword_order                           ← 转化反查
  └─ review                                  ← 差评挖掘
```

---

## 💡 一句话总结

> **ABA 词是「雷达信号」，市场结构分析是「地形侦察」，竞品 ASIN 深挖是「精准狙击」** — 三层递进，才能从关键词落地到可执行的选品决策。

---

> 工具名对应卖家精灵 MCP；没有 MCP 时用卖家精灵网页、Keepa、前台页面按同样四层手动走。
