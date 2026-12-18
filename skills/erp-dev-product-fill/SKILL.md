---
name: erp-dev-product-fill
description: Use this skill when a user asks to submit/fill a product development form into the {{你的公司名}} ({{你的公司名}}/{{你的公司名}}) internal ERP at http://{{你的公司ERP地址}}/dev/product/ (the edit page for a given product id), or asks to fill ERP fields such as 开发文档提交ERP, 填ERP, ERP每个空填清楚, 上架文案/供应商信息/采购信息填入ERP. Encodes the complete field map, value conventions (pure-text supplier/shop, bilingual listing with keyword monthly search + growth, contenteditable details, hidden variants_json, 10 image slots), the ego-browser + {{你的ego账号名}}({{你的ego档案ID}}) workflow, and hard rules (one Space start-to-finish, finish({keep:["p1"]}) leaves ERP page open, cannot write purchase_price_rmb / purchase_requirement due to permission/sync). Requires the ego-browser skill and a logged-in account. IMPORTANT: before first use in a new company or role, open the ERP and inspect your own role and the live fields/permissions first, then customize this skill. The `remark` field is NOT always mandatory: whether to write a recipient name depends on your role and company workflow - do not assume the original author's role-specific rule applies.
agent_created: true
---

# {{你的公司名}} ERP 开发产品表单填写标准

## Overview

把已定稿的开发文档 + 上架文档，通过 ego 浏览器（{{你的ego账号名}} `{{你的ego档案ID}}`）逐字段提交到公司内部 ERP 编辑页 `http://{{你的公司ERP地址}}/dev/product/<产品id>/edit`。本 skill 沉淀了产品 {{示例产品ID}}（{{示例产品名}}）从零到全字段落库的完整字段映射、填写口径、踩坑与收尾规矩。**核心信条：每个空填清楚、写完回读核对、同一 Space 一口气填完、填完把 ERP 页面留给用户。**

## 先探查 ERP 再定制（换公司 / 换岗位必做）

本 skill 沉淀自某个特定岗位，字段、权限、备注规则都带岗位色彩，**不是所有公司 / 岗位都通用**。
第一次在一家新公司、或换岗位使用时，先用你自己的账号**打开 ERP 编辑页**，亲眼看清：

1. **你的岗位 / 角色**：能看到哪些模块、能编辑哪些字段（有的账号无「采购信息」权限）。
2. **实际字段**：有哪些 `[name]` 字段、哪些可写哪些写不进、图片槽位 / 变体的真实结构。
3. **备注栏现状**：`remark` 是否必填、现有习惯写法、是否已被系统 AI 摘要占用。
4. 看清后**据此调整**本 skill 的字段映射、权限判断与备注口径，再开始填。**不要照搬原作者的岗位专属规矩。**

## 铁律（违反即停）

1. **同一 Space 连续做完，禁止反复新建/关闭**（用户原话「老是打开关掉打开关掉」）。整个填写流程在一个 taskSpace 里完成；中途核对用同一 Space 的新页面或 `taskSpace(25)` 复用，不要 finish 后又开同名 Space（`taskSpace` 名字 finish 后重建会报 "task has ended"）。
2. **填完不关窗口**：用 `task.finish({ keep: ["p1"] })` 把 ERP 结果页留给用户看/继续操作，**禁止 `finish({ keep: [] })` 全关**。只有纯中间诊断步骤才 keep 空。
3. **每个空都要填、全部填清楚**（用户明确要求）；找不到的数据去翻 1688 供应商聊天记录/开发文档核实，**不要猜、不要补 0**；缺失如实标注。
4. **不输入账号密码**：用已登录的{{你的ego账号名}} `{{你的ego档案ID}}`；不碰购物车下单/付款/改店铺设置。
5. **回读核对**：每次保存后重新加载页面，逐字段读回 value 确认持久化（尤其中文/引号/图片/变体）。
6. **文本字段写给人看**：供应商信息、店铺情况、分析框一律**纯文本**（名称+链接、站点/账号/售价、分析简要+竞品链接），不要 JSON 转义乱码，不要系统那段「数据严重不足」AI 废话。
7. **填表/找配件前先回读页面现有字段真实值**：用户改过的字段一律以页面现值为准，绝不凭记忆里的旧值（踩过尺寸 {{旧错误尺寸}} 与真实 {{正确尺寸}} 的坑）。
8. **不同来源/口径不混算**：父体月销 ≠ 前台 bought；缺失不补 0；前台「100+ bought」只是区间。
9. **站点 Amazon US、配送 New York 10001** 规则不变（采价/查数据部分），本 ERP 表单本身无地区选择。
10. **备注 `remark` 不是必写项**：是否写、写什么取决于你的岗位和公司流程（见上节「先探查 ERP 再定制」的探查结果）。原作者岗位需要写「负责人姓名（给谁）」只是他们的特例，**不要默认照做**；只有你们确实要求标注接收人时，才按你们的方式写（原做法示例：写归属负责人姓名、归属按 `references/store-owner-map.md` 判定，多人重叠先问用户不猜）。无论写什么，保存后都回读确认未被系统 AI 摘要覆盖（详见「已知写不进的字段」）。

## 前置条件

- 已安装 `ego-browser` skill；执行前先跑 `ego-browser skill` 读当前版本用法。
- {{你的ego账号名}} `{{你的ego档案ID}}` 已登录 ERP（`http://{{你的公司ERP地址}}`）；账号 {{你的ERP登录账号}}（按你的实际岗位，不要假设和原作者相同）。
- **账号权限边界因岗位而异**：先用你的账号打开 ERP 看哪些字段可写；例如某岗位**无「采购信息」编辑权限**，`purchase_price_rmb`（采购价）写进去会回 0。这是权限限制不是脚本问题，需管理员改；替代做法见下文「已知写不进的字段」。
- 脚本放纯 ASCII 绝对路径 `{{你的脚本工作目录}}/ego/`，UTF-8 编码，用 `ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/xx.mjs')"` 执行。不要在 PowerShell 直接跑 node。
- ego 坑速记：`taskSpace` 名字 finish 后不能重建；`p.url()` 是 Promise 要 `await`；ego 的 page 无 `.on()`（不能监听网络请求）；fetch 到同域返回 status 0。

## 输入来源（填什么）

| 数据源 | 取什么字段 |
|---|---|
| 开发文档（飞书） | 品名/材质/尺寸/颜色/规格/货号/产品类别/用途/适用人群/采购价口径/利润/竞品 ASIN/关键词表/供应商链接 |
| 上架文档（飞书） | 英文标题/五点/关键词/描述、账号（对应类目店铺）、品牌 |
| 1688 供应商详情页 | 供应商名称、链接、材质、产地、货号、单件重量、起批量、实价 |
| 卖家精灵（开发文档关键词表） | 关键词月搜量、涨幅（英文下括号中文+月搜+涨幅） |
| 用户拍板 | 品牌、SKU 英文名、变体、售价、账号口径、备注给谁（有冲突一律以用户为准） |
| （岗位相关，如适用）| 若你的岗位 / 公司流程要求在备注标注接收人，按你们的方式建立映射（模板见 `references/store-owner-map.md`）；不要求则忽略本行 |

## 表单结构认知（先懂再填）

- 编辑页是**单个原生 `<form>`**，点「保存」按钮（`button[type=submit]` 且 innerText 含「保存」）整表提交。
- **68 个字段**，绝大多数用 `[name="xxx"]` 定位；`details_editor` 是 `contenteditable` 的 div（用 `innerHTML`）；`variants_json` 是隐藏 input（用 `getElementById('variants_json')`）。
- 图片 10 个槽位：`img_N`（URL 文本框）+ `imgfile_N`（file input），页面自带 `clearImageSlot(i)` 清空、`setPreview(i)` 预览；表单是 `multipart/form-data`。
- 变体：隐藏 `variants_json`，结构 `{sub_name, sub_model, sub_sku, sub_color}`。后端是**替换不是追加**，保存后 id 会变属正常；靠 addVariantRow + onchange 同步，直接设 hidden input 也可。
- 保存按钮点击：`[...document.querySelectorAll('button')].find(x=>x.type==='submit'&&/保存/.test(x.innerText||''))?.click()`。

## 字段映射表（完整）

见 `references/field-map.md` — 全部字段的 name / 标签 / 值口径 / 来源 / 示例。**写脚本前先读它**。

## 标准写入手法（代码骨架）

### 普通字段（input/textarea）

```js
const set = (n, v) => {
  const e = document.querySelector('[name="'+n+'"]');
  if (!e) return 'MISS:' + n;
  // 稳写：用原型 setter 绕过某些框架的 value 拦截
  const proto = e.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  Object.getOwnPropertyDescriptor(proto, 'value').set.call(e, String(v));
  e.dispatchEvent(new Event('input',  { bubbles: true }));
  e.dispatchEvent(new Event('change', { bubbles: true }));
  return 'ok';
};
```

### 产品详情（contenteditable）

```js
const d = document.getElementById('details_editor');
if (d) {
  d.innerHTML = '<p>...</p>';           // 直接写 HTML
  d.dispatchEvent(new Event('input', { bubbles: true }));
}
```

### 变体（hidden input）

```js
const vj = document.getElementById('variants_json');
if (vj) vj.value = JSON.stringify([
  { sub_name: '{{示例产品名}}', sub_model: '{{示例产品名}}',
    sub_sku: '{{示例SKU英文名}}', sub_color: '{{示例配色}}' }
]);
```

### 图片槽位

```js
// 调用页面自带函数清空
for (let i = 3; i <= 10; i++) clearImageSlot(i);
clearImageSlot(1); clearImageSlot(2);              // 先清旧 URL，避免覆盖新上传
await p.setInputFiles('#imgfile_1', ['C:/.../高清放大.png']);   // 槽位1=主图
await p.setInputFiles('#imgfile_2', ['C:/.../烫金设计图.png']); // 槽位2=设计图
```

### 保存 + 回读

```js
await p.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => x.type === 'submit' && /保存/.test(x.innerText || '')); if (b) b.click(); });
await p.waitForTimeout(3500);
await p.reload({ waitUntil: 'domcontentloaded', timeout: 60000 });
await p.waitForTimeout(3000);
// 逐字段读回 value 核对，见 scripts/05-verify-keep.mjs
```

## Workflow（标准流程）

### Step 0 · 建/复用 Space
`taskSpace("erp-<任务名>", { profileId: "{{你的ego档案ID}}" })` 首次带 profileId；需要复用已交还用户的 Space 用 `claimTaskSpace(id)`（ownership=user）或 `takeOverTaskSpace(id)`（ownership=agentDelegatedToUser）。整个填写在同 Space 完成。

### Step 1 · 先回读现状
打开编辑页，先读回所有 `[name]` 字段现值 + `details_editor` + `variants_json` + 图片槽位，尤其尺寸/SKU/售价等用户可能已改的字段。**以页面现值为准**，只覆盖需要填/改的字段。

### Step 2 · 备齐数据源
按「输入来源」表从开发文档/上架文档/1688/卖家精灵抄齐所有值。有口径冲突（定价/成本/尺寸/账号）先问用户或以用户拍板为准，不擅自决定。

### Step 3 · 填基础字段 + 供应商/店铺/分析/详情/变体
用 `references/field-map.md` 的映射批量 `set()`。供应商/店铺写**纯文本**；分析框写开发文档分析简要 + 2 个竞品 ASIN 链接；产品详情写真实说明（替换采集来的垃圾文案）；变体按需设置。**备注 `remark` 按你的岗位 / 公司流程处理，非必填**：需要标注接收人时才写、按你们的方式写；不需要就留空或写开发结论。该字段可能被系统 AI 摘要覆盖，若要写关键内容则前置写并回读确认（详见「已知写不进的字段」）。具体口径先打开 ERP 看现状再定。

### Step 4 · 填 Listing 文案（中英对照）
标题/五点/描述：每项英文底下回车加括号中文；关键词每行 `英文（中文翻译）（月搜 X｜涨 Y%）`。中文里**禁用英文双引号 `"` 和 `&`**（保存后会变 `&quot;` / `&amp;`）。数据取自开发文档关键词表（卖家精灵实测）。详见 `references/field-map.md` 的 Listing 段。

### Step 5 · 图片槽位
按用户认可的图设置：主图放槽位 1、设计图放槽位 2，其余槽位清空。图片源路径以用户提供的为准，不臆测。

### Step 6 · 保存 + 回读核对
点保存 → reload → 逐字段读回核对（中文存在、关键词行数、无 `&amp;`/`&quot;`、尺寸正确、图片槽位 1/2 有真实文件、3-10 空、变体数对）。发现没存进去的字段，查「已知写不进的字段」判断是否权限/同步限制。

### Step 7 · 收尾（硬规矩）
`task.finish({ keep: ["p1"] })` 把 ERP 页留给用户；更新工作日志。禁止 `keep: []`。

## 已知写不进的字段（权限/同步限制，别死磕）

| 字段 | 现象 | 根因 | 替代方案 |
|---|---|---|---|
| `purchase_price_rmb`（采购价） | 保存后回 0 | 在「采购信息」区，所在岗位账号可能无权限 | 采购价写进飞书利润文档；ERP 这格需管理员/采购权限改 |
| `purchase_requirement`（采购需求） | 保存后被清空 | 标「从采集中心同步」，后端覆盖 | 把打样/大货要求写进 `details_text`（产品详情）末尾 |
| `remark`（备注） | 部分被 AI 摘要覆盖 | 系统自动写 AI 摘要 | 写什么由你的岗位 / 公司流程决定（非必写）。若写接收人姓名，把它前置、开发结论拼在后面；保存后回读，若被冲掉则重试前置，仍不行向用户说明手动补 |
| `listing_aplus_json`（A+） | 被前端 `aplusBlocks` 空数组覆盖 | 前端同步逻辑 | 如需 A+，同时改 `aplusBlocks`（若可访问），否则放弃 |

判定方法：程序赋值 + 真实键盘输入都试过、字段非 readonly/disabled，但保存后回退 → 判定后端权限/同步限制，停止重试，走替代方案并向用户说明需管理员介入。

## 踩坑血泪表

完整版见 `references/playbook.md`。高频几条：

- **HTML 实体双重转义**：`supplier_info_json` 等存进去的 `"` 变 `&quot;`（decode 一次是合法 JSON，属正常）。坑在保存后读回是 `&quot;`，若原样再提交变 `&amp;quot;`。**修法：保存后不要反复点保存；要改先设回含真实 `"` 的纯文本再保存一次**。后来供应商/店铺/分析全改纯文本，从根上避开。
- **文案传参名写错**：一次把 `description` 写成 `desc`，字段存成字符串 `undefined`。传参时逐个核对 key。
- **五点和描述写重**：分工——五点=大写卖点+冒号+说明；描述=讲体验/情感，不与五点重复。
- **尺寸口径**：填表前回读页面现值；用户改过的以页面为准（{{旧错误尺寸}} 是旧的错值，真值 {{正确尺寸}}cm {{示例产品形态}}）。
- **图片旧 URL 覆盖新上传**：设 file 前先 `clearImageSlot(i)` 清旧 URL。
- **`taskSpace` 名字唯一**：finish 后同名重建报错；脚本用新名字或复用数字 id。

## Reusable Resources

- `references/field-map.md` — 全部字段映射表、值口径、Listing 中英对照与关键词格式规范、长度校验。**写任何填表脚本前先读**。
- `references/playbook.md` — 完整踩坑表、权限诊断过程、ego Space 收尾三种身份说明、数据口径坑、真实范例（{{示例品牌}} {{示例产品ID}}）。
- `scripts/01-open-read.mjs` — 打开编辑页 + 回读全部字段现值。
- `references/store-owner-map.md` — 店铺/类目 → 负责人映射**空模板**，仅当你的岗位需要在备注标注接收人时填写；否则忽略。
- `scripts/02-fill-base.mjs` — 基础字段 + 供应商/店铺/分析/详情/变体批量填入 + 保存（骨架，按实际值改 V 对象）。
- `scripts/03-listing-bilingual.mjs` — Listing 中英对照填入（标题/五点/描述/关键词）+ 校验。
- `scripts/04-images-variants.mjs` — 图片槽位设置/清理 + 变体设置。
- `scripts/05-verify-keep.mjs` — 保存后 reload 逐字段回读核对 + `finish({ keep: ["p1"] })` 留页收尾。

## Notes on Context

用户偏好结论先行、用人话、带证据；一次授权一口气做完，只在需要决策时问。公司内部数据（销量/成本/供应商/后台截图）只留本机和公司文档，不上传外部服务。写代码/脚本用 ASCII 直引号。收尾一定把 ERP 页面留给用户。
