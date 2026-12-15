---
name: amazon-patent-check
description: 排查 Amazon 美国站产品的专利与商标侵权风险（外观专利为主），用免费工具 Google Patents、USPTO 商标库、WIPO 外观库配合 ego 浏览器执行，不依赖 LinkFox 等付费工具。当用户说查专利、查外观专利、侵权排查、上架前排雷、这个品有没有专利、专利风险、能不能碰这个品时使用。用户要正式 FTO 或法律意见时不适用，应建议找专利代理人。
---

# Amazon 美国站专利快速排查

**目标**：在找品 / 开品 / 上架前，用零成本工具快速回答"这个品能不能碰、会不会因专利或商标被下架"。默认站点 = Amazon US，用户未指定时按美国站处理并说明。

**产出**：结论先行的排查结果 —— 风险三级判定 + 证据表（专利号 / 状态 / 命中依据）+ 局限说明 + 建议动作。完整报告可选。

## 何时不用本 skill

- 用户要法律意见、FTO（自由实施）正式报告、无效宣告 → 直接说明需找专利代理人，本 skill 只做初筛。
- 用户只问某个专利号的法律状态 → 直接查官方页即可，不必跑全流程。

## 六条硬规则（不可违反）

1. **付费前先确认**：任何付费查询（LinkFox / 付费数据库）先列出查询数量和预计积分或费用，等用户确认才执行。
2. **相似度不是侵权判定**：`60 分`、`risk_level=low` 都只是检索信号，`low` 不等于安全。
3. **"没查到"不等于"没风险"**：外观申请授权前不公开，任何库都查不到审查中的申请。
4. **法律状态只认官方**：以 Google Patents / USPTO 页面为准，第三方工具的"有效"标记不可信（实测 LinkFox 标记有效的 5 件里 3 件实际已 Expired）。
5. **内部数据不外传**：销量、成本、供应商、后台截图不上传任何外部站点。
6. **缺失不补 0**：查不到就写"未查到 / 不可用"，不同来源口径不混算。

## 执行流程

### Step 0 · 准备输入
需要：产品**白底主图**（优先）+ 产品英文名 / 关键词；有 ASIN 也可。
无图就按用户描述检索，并在结论里注明"无图，仅关键词检索，可能漏召回"。

### Step 1 · 把产品视觉特征翻译成关键词
核心方法：**看图 → 提取"主体造型 + 用途 + 结构" → 映射成英文词 + 分类号**。
读 [keyword-mapping.md](references/keyword-mapping.md) 取映射表和检索语法。
例：V 字比耶手势锅盖支架 → `hand sign` / `peace sign` / `V sign` + `lid holder` / `lid rest`，加 `type:DESIGN`。
至少备 3–5 组词：主体词、用途词、组合词、同义词。

### Step 2 · 外观专利检索（Google Patents + ego）
读 [ego-scripts.md](references/ego-scripts.md) 模板 A。
- URL：`https://patents.google.com/?q=<词>&country=US&type=DESIGN`
- 每组词之间间隔 ≥2 秒；页面变空 = 被限流，放慢或稍后重试。
- 提取：D 开头的专利号 + 标题 + 日期。
- 每组词都要查，不要只查一组就下结论。

### Step 3 · 状态核实（必做，不能跳）
读 [ego-scripts.md](references/ego-scripts.md) 模板 B。
逐个打开专利页，看页面状态标签：`Active` / `Expired - Lifetime`。
只把 **Active** 列为风险项；Expired 的列为"在先设计"提示，说明其状态。

### Step 4 · 商标排查 + 交叉验证
- **商标**：USPTO 商标库 `tmsearch.uspto.gov`（免登录、ego 可渲染），查产品名 / 款名是否已注册 —— 模板 C。
  商标比外观更容易触发下架，优先查。
- **交叉验证**：WIPO 外观库 `designdb.wipo.int`（免登录，关键词检索）—— 模板 C。
- **DesignView**：`tmdn.org/tmdsview-web/`，含 USPTO 官方美国数据，但 **ego 里 JS 渲染不出，只能人工浏览器传白底图**；让同事手动操作并截图回传，再按 Step 3 核状态。

### Step 5 · 输出结论
风险三级：
- 🔴 **高风险**：Active 的美国外观专利同款，或商标近似 → 放弃或改设计。
- 🟡 **中风险**：Active 局部近似，或已过期的在先设计 → 差异化后做，写明依据。
- 🟢 **低风险**：全是泛匹配 / Expired，无同款 → 可做，但必须写明"不等于零风险"。

输出结构：结论先行 → 证据表 → 局限说明 → 建议动作。
若用户要留档，原始检索结果和专利页截图存 `99_` 目录，结论写进开发文档并回读核对。

## 以图搜图的现实边界

- **ego 内**：DesignView 渲染不出；Google Lens 本地上传卡死。以图搜图不是主力路径。
- **可用组合（拿到的是商品图，不是专利登记）**：百度识图 `setInputFiles` 上传 → 拿公网 URL + 识别产品名 → Google Lens `uploadbyurl` 搜近似商品，读 [ego-scripts.md](references/ego-scripts.md) 模板 D。用**纯白底主图**，别带场景或关联商品，否则 Lens 会误判。
- 拿到近似产品名后，**仍要回 Step 2/3 查专利登记**，商品近似 ≠ 专利命中。

## 站点速查

详见 [site-matrix.md](references/site-matrix.md)。要点：

| 用途 | 站点 | ego 可用性 |
|---|---|---|
| 外观检索 + 状态核实 | Google Patents | ✅ 可用（慢查，会限流） |
| 商标 | USPTO tmsearch | ✅ 免登录、可渲染 |
| 外观交叉验证 | WIPO 外观库 | ✅ 免登录、可用 |
| 真正以图搜图（返回专利登记） | DesignView | ❌ 渲染不出，人工浏览器可用 |

## 相关文件

- [site-matrix.md](references/site-matrix.md) — 全部站点、实测网址与踩坑
- [keyword-mapping.md](references/keyword-mapping.md) — 视觉特征到关键词 / 分类号映射
- [ego-scripts.md](references/ego-scripts.md) — 4 个可直接复制执行的 ego 脚本模板
