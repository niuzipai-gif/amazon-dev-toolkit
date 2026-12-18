# Amazon 精铺产品开发工具包

一套可以直接交给 AI Agent（WorkBuddy、豆包工作、Codex、Claude Code 等）使用的**亚马逊精铺产品开发**方法与 Skill：选品 → 竞品与评论证据 → 开发文档 → 上架文档 → 货源与打样。

内容来自一年多的实际开品工作（英国/德国/欧盟为主，美国/日本有涉及），已经去掉公司数据、店铺和供应商信息，所有链接都换成了占位符。

## 目录

```text
skills/                       # 可直接安装的 Agent Skill（SKILL.md 格式）
  new-product-cluster-selection/          新品簇优先选品
  sellersprite-skills/                    卖家精灵关键词与流量决策（各文档 Skill 共用的选词规则）
  amazon-review-evidence-analysis/        评论证据采样、聚类、产品与 Listing 问题分层
  amazon-clp-market-research/             关联商品 /clp 竞品快查
  amazon-product-development-doc-writer-lite/  简化版开发文档（六段式含专利排查，默认）
  amazon-product-development-doc-writer/       完整版开发文档（七章）
  amazon-listing-doc-writer/              上架文档（英国/欧盟 Word 模板路由，逐国类目门禁）
  amazon-patent-check/                    美国站专利/商标零成本排查（Google Patents + USPTO + WIPO，风险三级）
  alibaba-1688-sourcing-cost/             1688 找供应商 + 采购车实价核成本（算完清空采购车）+ 供应商沟通话术
  erp-dev-product-fill/                   把定稿的开发/上架文档逐字段填进公司 ERP（示例结构，需按自己公司 ERP 定制）
docs/                         # 方法手册（给人读的）
  SETUP_FOR_TEAM.md           # ★ 新同事配置指引：{{占位符}} 对照表、账号登录、Skill 串联
  CHANGELOG.md                # 入职美国站以来的 Skill 更新明细
  01-选品方法手册.md
  02-关键词到ASIN四层漏斗.md
  03-开发文档与上架文档.md
  04-货源打样与合规.md
  05-做图与定价要点.md
  06-与Agent协作规则.md
playbooks/
  3d-print-modeling/          # Codex 主导的 3D 打印结构件建模方案（cad/build123d + DFM + 运动扫掠验证）
templates/
  AGENTS.example.md           # 放进 Agent 长期记忆的规则模板
  竞品监控表-结构与维护规则.md
```

## 快速开始

### WorkBuddy

1. 把 `skills/` 下需要的文件夹复制到 `~/.workbuddy/skills/`（Windows 路径是 `C:\Users\<你>\.workbuddy\skills\`）。
2. 把 `templates/AGENTS.example.md` 改成你的公司信息，贴进 WorkBuddy 的记忆或项目说明里。
3. 卖家精灵：按官方的 [WorkBuddy MCP 接入教程](https://www.sellersprite.com/cn/help/mcp-installation-tutorial-for-workbuddy) 接入，使用公司提供的 Key。
4. 新建任务试一次：`使用 amazon-review-evidence-analysis 分析 US 站 <ASIN> 的 1–3 星评论`。

### 豆包工作

在“插件·技能”里授权“卖家精灵”（[教程](https://www.sellersprite.com/cn/help/mcp-installation-tutorial-for-doubao)）；`docs/` 里的方法可以作为提示词或知识库使用。

### Codex / Claude Code

把 `skills/*` 复制到 `~/.codex/skills/` 或 `~/.claude/skills/`。

## 更新记录

- **2026-12-18**：Skill 里需要个人填写的值统一改成 `{{占位符}}`，按 `docs/SETUP_FOR_TEAM.md` 替换即可，同事可以直接拿去用。新增 `erp-dev-product-fill`（ERP 表单填写，先探查自己岗位的 ERP 再定制，备注非必写）。1688 Skill 新增供应商沟通话术，以及「每家供应商逐 SKU 配图并嵌进表格」规则。简化版开发文档的利润段要附供应商实报价截图。AGENTS 模板新增供应商沟通偏好。
- **2026-12-16**：入职美国站以来的更新。新增 `amazon-patent-check`、`alibaba-1688-sourcing-cost` 两个 Skill 和 3D 打印建模方案。简化版开发文档改成六段式：新增专利排查门禁，加了篇幅基准（约 2,300 字符），ASIN 一律写成可点击链接，竞品主图只用 Amazon 官方图。三个文档 Skill 的飞书归档统一改为 V3（「产品开发工作记录」父页面、动态解析 token）。`AGENTS.example.md` 新增 ego 浏览器默认规则和多 agent 共用的项目入口。

## 换公司或换站点时要改的地方

- 先读 [`docs/SETUP_FOR_TEAM.md`](docs/SETUP_FOR_TEAM.md)：把 Skill 里所有 `{{...}}` 换成自己的值（ego 资料 ID、脚本目录、飞书归档分组名、监控表链接、公司 ERP 地址等），在飞书建好归档分组页，再用自己的账号登录各站点。
- `amazon-listing-doc-writer`：`<UK_TEMPLATE_URL>`、`<EU_TEMPLATE_URL>`、`<US_TEMPLATE_URL>` 换成你的模板；`UK-ACCOUNT` / `EU-ACCOUNT` 换成店铺账号名；如果用自己的 Word 母版，要替换 `assets/sample-*-listing-template.docx`，并同步更新 `scripts/docx_template.py` 里的 SHA-256 和段落数。
- `amazon-product-development-doc-writer`：`<DEV_DOC_BENCHMARK_URL>` 换成你认可的样板文档。
- 文档写入默认用飞书 `lark-cli`；公司用企业微信或钉钉的，把写入和回读步骤换成对应工具。
- `docs/01` 里的筛选数值以英国站为起点，用在美国站前先校准（美国站销量、评论数门槛一般要上调）。

## 测试

```powershell
cd skills/amazon-listing-doc-writer/scripts; python -m unittest discover -p "test_*.py"
```

每个带 `scripts/` 的 Skill 都可以这样跑。当前全部通过：listing 96 项、开发文档 10 项、简化版 8 项、评论分析 12 项。

## 配合使用的第三方资源（不在本仓库内）

- [卖家精灵 MCP](https://www.sellersprite.com/cn/help/mcp-installation-tutorial)：关键词、竞品和市场数据
- [LinkFox Skills](https://www.linkfox.com/)：Keepa、Jungle Scout、Sorftime 等数据接口（付费）
- [SeaLeap Amazon Skills](https://github.com/xjli360/sealeap-amazon-ad-skills)：Listing 优化审计（挑着用）
- [larksuite/cli](https://github.com/larksuite/cli)：飞书文档和表格读写
- [amazon-linkfox-image-sop](https://github.com/niuzipai-gif/amazon-linkfox-image-sop)：批量出图 SOP

## 声明

这里只是方法和工具，不构成合规或法律意见。上架前，类目、认证和专利请以 Seller Central 和专业机构的结论为准。
