# 给 Agent 的说明（公用版）

你在一个亚马逊精铺产品开发 Skill 仓库里。这里的东西有两种用法：**按 Skill 干活**，或者**维护这个仓库**。先分清是哪一种。

## 一、按 Skill 干活

1. 先读 [`skills/README.md`](skills/README.md)，按任务选 Skill，再完整读该 Skill 的 `SKILL.md`。`SKILL.md` 里引用的 `references/`、`scripts/` 用到时再读。
2. 先按 docs/setup/新同事配置指引.md 读取项目外置配置，默认 training 离线。缺项不用示例代填。仅在正式任务的本地临时副本解析变量。
3. 方法背景看 [`docs/methods/`](docs/methods/)，只在 Skill 没写清楚时参考；两者冲突以 `SKILL.md` 为准。

### Skill 路由

| 任务 | Skill |
|---|---|
| 培训、跨阶段和续接 | `amazon-dev-workflow` |
| 找选品方向、新品簇 | `new-product-cluster-selection` + `sellersprite-skills` |
| 关键词、流量、竞品数据 | `sellersprite-skills` |
| 差评痛点 | `amazon-review-evidence-analysis` |
| 关联商品竞品快查 | `amazon-clp-market-research` |
| 专利、商标排查（立项前必做） | `amazon-patent-check` |
| 1688 找供应商、核报价与每套成本、代写供应商消息 | `alibaba-1688-sourcing-cost` |
| 开发文档 | `amazon-product-development-doc-writer-lite`（默认）；要完整档案时用 `amazon-product-development-doc-writer` |
| 上架文档 | `amazon-listing-doc-writer` |
| 把定稿文档填进公司 ERP | `erp-dev-product-fill`（先打开 ERP 看清岗位和字段再用） |

### 硬规则（所有 Skill 通用）

- 付费查询前，先列出查询数量和预计消耗，等使用者确认。
- 不操作采购车、不下单、不付款、不充值、不改店铺设置、不输入账号密码，只用使用者已登录的会话。
- 缺失的数据不补 0，不同来源和口径的数据不混算，写入后回读核对。
- 公司内部数据（销量、成本、供应商、后台截图）不上传外部服务，也不写进这个公开仓库。

### ASIN 输出格式（找品 / 开品通用，强制）

凡是回复、报告、表格或文档里出现 ASIN，一律按这个格式输出，不得只贴裸 ASIN：

1. **ASIN 必须可直接点开直达**：写成可点击链接 `[B0XXXXXXXX](https://www.amazon.com/dp/B0XXXXXXXX)`（按任务站点换域名，不加追踪参数）。正文里顺带提到 ASIN 也要做成链接。
2. **一款一行、排版工整**：用表格，前两列固定为「主图」「ASIN（直达）」；其他数据列按同一顺序排在后面，方便横向比较。不要把多个 ASIN 挤在一段或一行里。
3. **每个 ASIN 在同一行配自己的主图**：必须是该 ASIN 对应的 Amazon 商品主图，不得用相似款、供应商图或效果图顶替；取不到就写「主图未取到」，不补假图。
4. **对话回复也一样**：聊天里列候选、竞品或参考 ASIN 时，同样按「主图 + 可点击直达 ASIN」同一排展示；客户端表格不渲染图片时，改成每款一张横向小卡（左图右链接），仍保持同一排。
5. **出现即执行**：无论是初步筛选、深挖对比还是最终推荐，只要输出里带 ASIN，就要满足以上格式。

## 二、维护这个仓库

这是**公开仓库**。使用者会不定期发来公司电脑导出的 Skill 更新包，让你合并进来。

1. **合并**：更新包里同名的 Skill 目录以更新包为准覆盖，更新包没有的文件不要删。新 Skill 放进 `skills/`，并在 `skills/README.md`、根目录 `README.md` 的流程图和本文件的路由表里登记。
2. **脱敏（提交前必做）**：全文搜索并替换成 `{{占位符}}`：
   - 公司名、真实人名、账号名、ego 资料编号（如 `Profile 4`）、本机路径
   - 飞书 token、链接、space_id，内部 ERP 地址
   - 真实产品名、文案、成本、售价、货号、供应商名、1688 offer 链接，以及在研产品的竞品 ASIN

   注意：批量替换会误伤普通词，例如把“品一”换成占位符后，“竞品一条”“商品一项”都会坏掉。替换后检查 diff。
3. **别回退已有修正**：两个文档 Skill 的测试检查的是飞书归档 V3（`--parent-token`、`wiki +node-list`），不是旧的 V1。简化版开发文档里要保留“卖家精灵利润计算器不需要登录”这句。
4. **测试**：每个带 `scripts/` 的 Skill 都要跑一遍，全部通过才能提交：
   ```powershell
   cd skills/<skill>/scripts; python -m unittest discover -p "test_*.py"
   ```
   部分测试会读取同级的其他 Skill，所以 Skill 必须放在名为 `skills/` 的目录下。
5. **记录**：在 `CHANGELOG.md` 顶部加一条，详细改动说明放进 `docs/history/<日期>-*.md`。
