# 更新记录

详细改动见 [`docs/history/`](docs/history/)。

## 2026-12-18

- 仓库结构整理：新增根目录 `AGENTS.md`（给 Agent 的入口）和 `skills/README.md`（Skill 一览）；方法手册移到 `docs/methods/`，配置指引移到 `docs/setup/`，3D 打印方案移到 `docs/playbooks/`。
- Skill 里需要个人填写的值统一改成 `{{占位符}}`，新增[新同事配置指引](docs/setup/新同事配置指引.md)。
- 新增 `erp-dev-product-fill`：把定稿文档逐字段填进公司 ERP。先用自己的账号看清岗位和字段再定制，备注不是必填。
- `alibaba-1688-sourcing-cost`：新增供应商沟通话术，以及“每家供应商逐 SKU 配图并嵌进表格”。
- 简化版开发文档：利润段附供应商实报价截图。
- AGENTS 模板新增供应商沟通偏好。
- 详细说明：[docs/history/2026-12-18-Skill更新明细.md](docs/history/2026-12-18-Skill更新明细.md)

## 2026-12-16

- 新增 `amazon-patent-check`（专利、商标零成本排查）和 `alibaba-1688-sourcing-cost`（1688 找供应商、采购车核成本）。
- 新增 3D 打印结构件建模方案（`docs/playbooks/3d-print-modeling/`）。
- 简化版开发文档改为六段式：新增专利排查门禁、篇幅基准（约 2,300 字符），ASIN 一律写成可点击链接，竞品主图只用 Amazon 官方图。
- 三个文档 Skill 的飞书归档改为 V3：放进统一的父页面，token 动态解析，创建后回读位置。
- AGENTS 模板新增 ego 浏览器默认规则、文档归档规则和多 agent 共用的项目入口。

## 2026-12-08

- 简化版开发文档：利润段改为一行加计算器截图，供应商段改为四行格式；卖家精灵利润计算器不需要登录。
- 首次发布：7 个 Skill、方法手册 01–06、AGENTS 模板和竞品监控表结构。
