# 更新记录

详细改动见 [`docs/history/`](docs/history/)。

## 2026-12-28 简化版开发文档：七段式 + 侵权排查 V2 + 排版总闸

- `amazon-product-development-doc-writer-lite` 同步工作版：新增第七段「七、运营策略」留空给运营填（OPERATIONS_FEEDBACK_V1）；侵权排查升级 IP_CHECK_GATE_V2（五列表 + 表内「附图」格只放裁剪图纸、多图横排）；新增 LAYOUT_GATE_V1、`references/layout-golden.md`、`references/ip-check-linkfox.md`、`scripts/check_dev_doc_layout.py` 自动校验（FAIL 0 才交付）。
- 免费查侵权补四站：EUIPO DesignView、AiPrice 外观以图搜、WIPO Global Brand Database 品牌标志以图搜、TinEye 版权反查。
- 第七段「运营策略」改版：去掉勾选框和卖家精灵可看的数据项，改成提示句 + 空白行；「运营策略（重点）」行留大块空白专门写策略；校验脚本同步加规则。
- 第七段再改版：3 列表「模块｜填写项｜运营填写」，27 行每个小点单独留空；「运营策略-详细描述」保留 10 个空白段的大空格。
- 第七段精简：删去美工项（标题/主图/五点/A+/视频）和与开发文档重复的小点，缩为 6 行（基础信息 2 行 + 运营策略大空格 + 竞品应对 + 开发需求 + 下一步计划）。
- 第七段终版（OPERATIONS_FEEDBACK_V2）：改为 H1 + 说明 + 嵌入飞书电子表格；3 列「模块｜填写项｜运营填写」表头 + 11 行；负责人/下一步为真实单选下拉、开发需求为真实多选下拉、ACOS 用公式自动算、A1:C12 建真实筛选器；校验脚本新增在线核对嵌入表内容与筛选器。
- [升级说明](docs/history/2026-12-28-简化版开发文档七段式与IP_V2.md)

## 2026-12-21 公用版

- 增加跨阶段入口、项目配置、离线练习、模板演示及回归检查。
- 停用采购车操作及 ERP 批量清图，普通字段改为先预览再按已确认差异更新。
- 修复新品簇筛选、缺失销量、利润情景、立项证据不足和简版六段测试。
- [升级说明](docs/history/2026-12-21-公用版.md)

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
