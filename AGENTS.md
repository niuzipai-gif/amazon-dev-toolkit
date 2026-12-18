# 给 Agent 的说明

你在一个亚马逊精铺产品开发 Skill 仓库里。这里的东西有两种用法：**按 Skill 干活**，或者**维护这个仓库**。先分清是哪一种。

## 一、按 Skill 干活

1. 先读 [`skills/README.md`](skills/README.md)，按任务选 Skill，再完整读该 Skill 的 `SKILL.md`。`SKILL.md` 里引用的 `references/`、`scripts/` 用到时再读。
2. Skill 里的 `{{你的...}}` 是使用者自己的配置（ego 资料 ID、脚本目录、飞书分组名、ERP 地址等）。还没替换的，先问使用者要值，或者让他按 [`docs/setup/新同事配置指引.md`](docs/setup/新同事配置指引.md) 配好，不要自己编。`{{示例...}}` 只是写法示例，按实际产品替换。
3. 方法背景看 [`docs/methods/`](docs/methods/)，只在 Skill 没写清楚时参考；两者冲突以 `SKILL.md` 为准。

### Skill 路由

| 任务 | Skill |
|---|---|
| 找选品方向、新品簇 | `new-product-cluster-selection` + `sellersprite-skills` |
| 关键词、流量、竞品数据 | `sellersprite-skills` |
| 差评痛点 | `amazon-review-evidence-analysis` |
| 关联商品竞品快查 | `amazon-clp-market-research` |
| 专利、商标排查（立项前必做） | `amazon-patent-check` |
| 1688 找供应商、算真实成本、代写供应商消息 | `alibaba-1688-sourcing-cost` |
| 开发文档 | `amazon-product-development-doc-writer-lite`（默认）；要完整档案时用 `amazon-product-development-doc-writer` |
| 上架文档 | `amazon-listing-doc-writer` |
| 把定稿文档填进公司 ERP | `erp-dev-product-fill`（先打开 ERP 看清岗位和字段再用） |

### 硬规则（所有 Skill 通用）

- 付费查询前，先列出查询数量和预计消耗，等使用者确认。
- 不下单、不付款、不充值、不改店铺设置、不输入账号密码，只用使用者已登录的会话。
- 缺失的数据不补 0，不同来源和口径的数据不混算，写入后回读核对。
- 公司内部数据（销量、成本、供应商、后台截图）不上传外部服务，也不写进这个公开仓库。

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
