---
name: alibaba-1688-sourcing-cost
description: Use this skill when a user asks to find suppliers on 1688 (阿里巴巴), compare supplier prices, or calculate the real per-unit/per-set sourcing cost by adding all BOM items to a 1688 shopping cart (采购车) and dividing the coupon-adjusted subtotal by the number of sets. Triggered by requests like "找1688供应商/便宜货源", "算采购成本/真实成本", "加采购车核算", "比价换供应商". Requires the ego-browser skill and an ego profile already signed in to 1688. Only adds to cart — never places orders or pays. After calculating, MUST clear all added items so the cart is left exactly as it was (不留痕).
agent_created: true
---

# 1688 找供应商与采购车核算成本

## Overview

在 1688 前台用登录态（ego 中已登录 1688 的资料 `<PROFILE_ID>`）实找供应商、抓登录态 SKU 实价、把整套 BOM 按 N 套所需数量加进采购车，再用券后小计之和 ÷ N 得到**每套真实采购成本**。核心信条：**页面价不算数，采购车实算才算数**。

## 铁律（违反即停）

1. **只加购、不下单、不付款、不联系客服**（如需问客服先问用户）。
2. 采购车里若有用户原有商品，**一项都不动**；算价只算本次新增项。
3. **算完立刻清空本次所有加购项、恢复采购车原样、不留痕**（用户 2026-12-09 明确硬规矩）：数字核对完立即删掉本次新增行，刷新确认采购车回到操作前状态（原有商品数不变 / 原本为空则 0 件）。**绝不把加购项留在采购车里**。删除操作只碰本次新增，不动用户原有商品。
4. 不输入账号密码，用已登录的 ego 资料 `<PROFILE_ID>`。
5. 每套成本 = 各配件按 N 套数量加购的**券后小计之和 ÷ N**；整套配件一件不能少。
6. **选供应商三原则（用户 2026-12-09 明确）**：①**必须能小批量起批**（一件起批/低起批量优先，大批量 MOQ 直接排除，试产阶段不压库存）；②**不乱找、每个配件货比多家**（同一配件至少看 3–5 家候选，不能搜到第一家就用）；③**尽量选最便宜的**（在满足小批量起批、同规格同质量前提下选券后实价最低的，比价要进详情页看登录态实价、不是搜索页起价）。
7. 券后价与日常发布价**分开列**，标注活动期；缺失数据不补 0，不混算口径。
8. 交付前**回读核对**文档里的链接和数字（用户硬规矩）。

## 前置条件

- 已安装 `ego-browser` skill；执行前先跑 `ego-browser skill` 读当前版本用法。
- 1688 已登录（已登录 1688 的 ego 资料 `<PROFILE_ID>`）。国内站无 New York 10001 要求（那是 Amazon 前台规则）。
- 脚本放纯 ASCII 绝对路径 `<EGO_WORK_DIR>/<任务名>-<日期>/`，UTF-8 编码，用 `ego-browser nodejs -e "await import('file:///<EGO_WORK_DIR>/.../xx.mjs')"` 执行。不要用 PowerShell 直接跑 node。
- **遇到滑块/人机验证：用 `task.handOff()` 交用户人工过，绝不硬破、不猜、不绕**（ego 官方规则）；handOff 后不要 `finish()`，用 `takeOverTaskSpace(<spaceId>)` 恢复同一个 space。已知 offer id 时直接进详情页、不走搜索页可大幅减少触发。详见 playbook「一·补」。

## Workflow（6 步）

### Step 0 · 建空间
`taskSpace("<任务名>", { profileId: PROFILE_ID })`（首次带 profileId，后续复用同名）。日志记录 spaceId。

### Step 1 · 明确 BOM 与分母
从开发文档/用户要求抄出整套配件清单 + 每套用量，定本次算价套数 N（常见 50）。注意 SKU 是否已含胶水/工具等，避免重复买。

### Step 2 · 找供应商 + 抓登录态实价
- **中文搜索必须 `page.fill("input#alisearch-input", 中文词)` + 回读 value 确认**，再回车。URL 编码传中文会乱码成「缁腔肟煽蟊魑」，返回冰箱贴/铰链噪声。搜索框在搜索页是 `input#alisearch-input`（不是 textarea）；详情页选择器不同，先 snapshot 确认。
- **回车后必须等 4 秒以上**（实测 2.5 秒抓到 0 个卡片，4 秒后有 32 个）。搜不到先别急着换词，等够了再看。
- **回读 value 用 `page.evaluate(() => document.querySelector("input#alisearch-input")?.value || "")`——ego 没有 `inputValue()` API**（测试踩过坑）。回车后 URL 里出现 GBK 编码（如 `%E9%AA%D6%F1`）是 1688 自身行为，只要回读中文正确、结果相关即可，不用管 URL。
- 关键词用卖家实际挂的品名（跨境钻盒类挂英文 `bedazzling kit`）；多词空格会被拆成噪声，优先单词精准搜。
- 抓搜索卡片：从 `a[href*="detail.1688.com/offer/"]` 往上找 6 层，取长度 40–400 且含 ¥ 的容器，否则整页文本重复抓、价格全是第一个卡片。
- **★每个配件至少看 3–5 家候选，不要搜到第一家就用**。搜索卡片批量抓取（id + 标题 + 起价 + 起批量线索），先按「起价低 + 起批量小」粗筛出 3–5 家。
- **★必须能小批量起批**：详情页看「X 件起批」，1 件起批/2 件起批优先；几十上百件起批的试产阶段直接排除（压库存）。卡片文本里常带「1件起批/支持一件代发/混批」，可作为线索，但最终以详情页为准。
- **搜索页价是起价，不能比**；进每个候选详情页 `detail.1688.com/offer/<id>.html` 抓登录态目标 SKU 实价。SKU 表每行价格是该规格「1 件起的单件价」。
- **★比完选最便宜的**：3–5 家按同一个目标 SKU、同一规格、券后登录态实价横比，选最低价那家加购（价格接近时优先起批量更小的）。把"看了哪几家、各自实价、为什么选这家"记进交付文档，便于用户核对。

### Step 3 · 逐个加采购车
- 数量框在**SKU 行右侧**（`.ant-input-number-input`，x≈1310），不在底部购买栏。点该框 → `Control+A` → 填数量 → `Tab` → 回读 qtyVal 和价格。
- 点 `button[data-click='ADD_CART']`；失败（活动文案/iframe 遮挡）则坐标点击、关弹窗、每次重新定位 SKU label。
- 打包卖的 SKU 按包算数量（例：50mm 方板「5片/包」，50 片=加 10 包）。
- 每个配件重复，数量 = N × 每套用量。

### Step 4 · 进采购车核算
- `goto("https://cart.1688.com/cart.htm")`，数量框用 `page.snapshot()` 里的 textbox ref（如 `@191`）填，`page.fill("@191", String(N))` + Enter。
- 按 SKU 名片段抓每行的券后单价 + 小计，**逐项和 Step 1 的 BOM 对照，缺一项回去补**，齐全后才算价。
- 汇总小计 ÷ N = 每套成本。

### Step 5 · 清空采购车 + 收尾（硬规则）
- **先删后走**：数字核对完、写文档前，先清空本次加购项（同脚本内 snapshot 动态定位 checkbox → 勾本次供应商行 → 底部批量「删除 N」→ **弹确认框后再点框内「删除」** → `reload()` 用 offer id 核对本次项消失、其余不变）。详细操作见 playbook「二·补」，脚本用 `scripts/04-clear-cart.mjs`。**未清空不算收尾完成**。
- 两个实测致命坑：①ref 动态，必须用同一次 snapshot 的 ref，拿旧 ref 会误删用户原有商品；②点「删除 N」后必须再点确认框里的「删除」才生效，否则没删。
- 交付文档含：供应商链接表、采购车明细表 + 每套成本、口径 A/B、对比旧方案、诚实标注（未下单/券后活动期/未计入件/客服待确认/本次加购项已清空）、下一步。
- 回读核对 → `task.finish({ keep: [] })` → 更新进度锚点和工作日志。

## Reusable Resources

- `references/playbook.md` — 10 条踩坑血泪表、搜索/加购/核算的完整代码骨骼、交付模板。遇到具体报错或写脚本前先读。
- `scripts/` — 参数化脚本模板（01-open-offer.mjs / 02-cn-search.mjs / 03-cart-read.mjs / 04-clear-cart.mjs 收尾清空必用），复制到 ego 工作目录改参数即可。
- 真实范例：一份 40 色拼钻套装按 50 套实算的 SOP（成本数字不公开）。

## Notes on Context

用户偏好结论先行、用人话、带证据；一次授权一口气做完，只在需要决策时问。公司内部成本/供应商数据只留本机和公司文档，不上传外部服务。
