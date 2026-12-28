# Amazon 精铺产品开发工具包（公用版）

一套交给 AI Agent（Codex、Claude Code、WorkBuddy、豆包等）直接使用的**亚马逊精铺产品开发** Skill 和方法手册，覆盖从选品到 ERP 落库的整条流程。公司数据、店铺、供应商和账号都已去掉，需要个人填写的地方都留成了 `{{占位符}}`。

> **你是 Agent？** 先读 [`AGENTS.md`](AGENTS.md)。
> **你是新同事？** 先读 [`docs/setup/新同事配置指引.md`](docs/setup/新同事配置指引.md)。

## 一条流程，11 个 Skill

```
总入口      amazon-dev-workflow              识别阶段、分发任务、复核证据
选方向      new-product-cluster-selection   找同时出单的新品簇
   │        sellersprite-skills             关键词、流量证据（各文档 Skill 共用）
   │        amazon-review-evidence-analysis 差评痛点证据
   │        amazon-clp-market-research      关联商品竞品快查
   ▼
立项前门禁  amazon-patent-check             专利、商标排查，高风险不立项
   ▼
找货算成本  alibaba-1688-sourcing-cost      1688 找供应商、报价与 BOM 核算、供应商沟通话术
   ▼
开发文档    amazon-product-development-doc-writer-lite   简化版七段式·含运营策略（默认）
            amazon-product-development-doc-writer        完整版七章
   ▼
上架文档    amazon-listing-doc-writer       按站点模板写中英或多语上架文案
   ▼
落库        erp-dev-product-fill            先看差异，再按授权更新指定字段
```

每个 Skill 的用途和依赖见 [`skills/README.md`](skills/README.md)。

## 培训和正式使用的区别

默认离线培训。模型按项目规则执行，模式设置本身不隔离网络或账号。课堂请使用独立练习项目，不提供真实业务凭据。正式任务仍须核对权限，收费和发消息须获授权，禁止操作采购车。ERP 提交限于已确认的基础字段或文案，图片、变体、富文本详情由操作员核对处理。

## 三步开始

1. 把 skills 下的 11 个技能目录复制到客户端的技能目录。项目规则用 [AGENTS 模板](templates/AGENTS.example.md)，合并到现有项目，不覆盖原文件。
2. 复制 [个人配置模板](templates/toolkit.example.json) 到仓库外的项目根，改名为 toolkit.local.json。默认 training，不需要账号。保留仓库中的占位符。
3. 打开 [离线课堂](docs/training/README.md)，从 amazon-dev-workflow 开始。正式使用前按 [配置指引](docs/setup/新同事配置指引.md) 核对账号和权限。升级请完整替换技能目录，旧采购车和 ERP 脚本不要混用。

## 目录

```text
AGENTS.md                 给 Agent 的入口：读取顺序、Skill 路由、硬规则、更新仓库时的脱敏要求
CHANGELOG.md              更新记录
skills/                   11 个 Skill（SKILL.md 格式，带 references / scripts）
docs/
  training/               学员题、讲师评分、离线样例
  setup/                  新同事配置指引（占位符对照、账号登录、Skill 串联）
  methods/                方法手册 01–06：选品、关键词漏斗、开发和上架文档、货源合规、做图定价、agent 协作
  playbooks/              专项方案：3D 打印结构件建模
  history/                每次更新包的详细改动说明
templates/                AGENTS 规则模板、竞品监控表结构
```

## 配合使用的第三方资源（不在本仓库内）

- `ego-browser`（ego lite 浏览器的官方 Skill）：浏览器操作的底座，多个 Skill 依赖它
- [卖家精灵 MCP](https://www.sellersprite.com/cn/help/mcp-installation-tutorial)：关键词、竞品和市场数据（[WorkBuddy 接入教程](https://www.sellersprite.com/cn/help/mcp-installation-tutorial-for-workbuddy)）
- [larksuite/cli](https://github.com/larksuite/cli)：飞书文档和表格读写
- [LinkFox Skills](https://www.linkfox.com/)：Keepa、Jungle Scout、Sorftime 等数据接口（付费）
- [amazon-linkfox-image-sop](https://github.com/niuzipai-gif/amazon-linkfox-image-sop)：批量出图 SOP

## 声明

这里只是方法和工具，不构成合规或法律意见。上架前，类目、认证和专利请以 Seller Central 和专业机构的结论为准。
