# Amazon 精铺产品开发工具包

一套交给 AI Agent（Codex、Claude Code、WorkBuddy、豆包等）直接使用的**亚马逊精铺产品开发** Skill 和方法手册，覆盖从选品到 ERP 落库的整条流程。公司数据、店铺、供应商和账号都已去掉，需要个人填写的地方都留成了 `{{占位符}}`。

> **你是 Agent？** 先读 [`AGENTS.md`](AGENTS.md)。
> **你是新同事？** 先读 [`docs/setup/新同事配置指引.md`](docs/setup/新同事配置指引.md)。

## 一条流程，10 个 Skill

```
选方向      new-product-cluster-selection   找同时出单的新品簇
   │        sellersprite-skills             关键词、流量证据（各文档 Skill 共用）
   │        amazon-review-evidence-analysis 差评痛点证据
   │        amazon-clp-market-research      关联商品竞品快查
   ▼
立项前门禁  amazon-patent-check             专利、商标排查，高风险不立项
   ▼
找货算成本  alibaba-1688-sourcing-cost      1688 找供应商、采购车核真实成本、供应商沟通话术
   ▼
开发文档    amazon-product-development-doc-writer-lite   简化版六段式（默认）
            amazon-product-development-doc-writer        完整版七章
   ▼
上架文档    amazon-listing-doc-writer       按站点模板写中英或多语上架文案
   ▼
落库        erp-dev-product-fill            把定稿文档逐字段填进公司 ERP
```

每个 Skill 的用途和依赖见 [`skills/README.md`](skills/README.md)。

## 三步开始

1. **安装**：把 `skills/` 下的文件夹复制到你的 agent 的 skills 目录：
   - Codex：`~/.codex/skills/`
   - Claude Code：`~/.claude/skills/`
   - WorkBuddy：`~/.workbuddy/skills/`
2. **填占位符**：按[配置指引](docs/setup/新同事配置指引.md)把 `{{你的...}}` 换成自己的值，再用自己的账号登录 1688、卖家精灵、飞书、ERP 等站点。
3. **写规则**：把 [`templates/AGENTS.example.md`](templates/AGENTS.example.md) 改成自己公司的信息，放进 agent 的长期记忆或项目说明。

## 目录

```text
AGENTS.md                 给 Agent 的入口：读取顺序、Skill 路由、硬规则、更新仓库时的脱敏要求
CHANGELOG.md              更新记录
skills/                   10 个 Skill（SKILL.md 格式，带 references / scripts）
docs/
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
