# 公用版 Skill 一览

所有 Skill 输出 ASIN 时统一遵守项目的 **ASIN 输出格式**：ASIN 必须是可点击直达链接，一款一行，且同一行带该 ASIN 自己的 Amazon 主图（主图 + 直达链接同一排）；对话框里也一样，不能只贴裸 ASIN 或把图堆在别处。

每个文件夹是一个独立 Skill，入口是里面的 `SKILL.md`。按流程顺序排列：

| 阶段 | Skill | 做什么 | 依赖 |
|---|---|---|---|
| 总入口 | [amazon-dev-workflow](amazon-dev-workflow/SKILL.md) | 跨阶段续接、培训和检查 | 离线练习无需账号 |
| 选方向 | [`new-product-cluster-selection`](new-product-cluster-selection/SKILL.md) | 以同一细分形态里多个新 ASIN 同时出单为入口，批量筛出可测方向 | 卖家精灵 |
| 选方向 | [`sellersprite-skills`](sellersprite-skills/SKILL.md) | 验证关键词搜索量、购买率、流量结构，建关键词证据池；各文档 Skill 共用它的选词规则 | 卖家精灵 MCP 或网页 |
| 选方向 | [`amazon-review-evidence-analysis`](amazon-review-evidence-analysis/SKILL.md) | 按站点、ASIN、星级采样评论，聚类出有出处的痛点 | Amazon 前台 |
| 选方向 | [`amazon-clp-market-research`](amazon-clp-market-research/SKILL.md) | 用 `/clp/ASIN` 页面找关联竞品和属性分组线索 | Amazon 前台 |
| 立项前 | [`amazon-patent-check`](amazon-patent-check/SKILL.md) | Google Patents、USPTO、WIPO 零成本排查外观专利和商标，风险分三级，缺关键证据暂停判断 | ego-browser |
| 找货 | [`alibaba-1688-sourcing-cost`](alibaba-1688-sourcing-cost/SKILL.md) | 1688 找供应商、逐 SKU 配图、按书面报价核每套成本；代写供应商消息 | ego-browser、1688 登录 |
| 开发文档 | [`amazon-product-development-doc-writer-lite`](amazon-product-development-doc-writer-lite/SKILL.md) | **默认。** 七段式简化版：竞品、我们怎么做、利润、专利与侵权排查（V2 五列表+表内附图）、关键词、供应商、运营策略（留空给运营填），前六段约 2,300 字符 + 第七段空表 ≤460 字符；附排版校验脚本 | 卖家精灵、飞书 `lark-cli` |
| 开发文档 | [`amazon-product-development-doc-writer`](amazon-product-development-doc-writer/SKILL.md) | 七章完整版开发档案 | 卖家精灵、飞书 `lark-cli` |
| 上架文档 | [`amazon-listing-doc-writer`](amazon-listing-doc-writer/SKILL.md) | 按英国、欧盟、美国模板写上架文档，逐国核类目和关键词 | 卖家精灵、飞书 `lark-cli` |
| 落库 | [`erp-dev-product-fill`](erp-dev-product-fill/SKILL.md) | 把定稿的开发和上架文档先预览差异，经授权后更新指定字段。字段表是某家公司 ERP 的示例，先看自己的 ERP 再改 | ego-browser、ERP 登录 |

## 文件夹里的东西

- `SKILL.md`：规则和流程，必读。
- `references/`：规则细节、模板、字段表，`SKILL.md` 提到时再读。
- `scripts/`：按模式和权限使用的脚本，以及自测 `test_*.py`。
- `agents/openai.yaml`：Codex 显示名和默认提示词，其他 agent 可以忽略。
- `assets/`：Word 母版等固定文件，不要随便改（有哈希校验）。

## 安装

把需要的文件夹整个复制到 agent 的 skills 目录（Codex `~/.codex/skills/`，Claude Code `~/.claude/skills/`，WorkBuddy `~/.workbuddy/skills/`），然后按 [配置指引](../docs/setup/新同事配置指引.md) 配置仓库外的 toolkit.local.json。几个文档 Skill 会互相引用，建议 11 个一起装。
