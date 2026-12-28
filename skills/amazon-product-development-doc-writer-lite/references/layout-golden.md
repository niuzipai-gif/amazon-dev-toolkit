# 开发文档排版骨架（LAYOUT_GATE_V1，2026-12-25）

排版以飞书《{{示例产品名}}-开发文档》为版式参考：https://{{你的飞书租户域名}}/wiki/{{版式参考文档token}}
（该文整体版式是基准，含图片排法：一表主图格"图+链接"、二段 3 栏 grid、三段 4 栏 grid 横向并排；第四段按本文件 V2 写：五列表 + 表内「附图」格放裁剪图纸。）

新会话、不同工具（豆包 / WorkBuddy / Codex）写同一份 skill 时，最容易走样的不是内容而是排版。**排版按本文件骨架来，只换文字和图片，不凭印象自由发挥。写完必须跑校验脚本，不通过不交付。**

## 1. 唯一写法

- 正文一律用 **XML**（`lark-cli` 默认 `--doc-format xml`）。**不要用 `--doc-format markdown` 写开发文档正文**：markdown 会丢 callout 颜色、表格单元格里的图片、分栏，图片会挤成一排或丢 caption。
- 新建：`lark-cli docs +create --as user --parent-token <父node_token> --content @./doc.xml`
- 追加：`lark-cli docs +update --as user --doc <doc> --command append --content @./partN.xml`
- 改已有段：只做 `block_replace` / `block_insert_after`，**禁止整篇 overwrite**。
- 图片：`<img path="@./文件名.png" caption="短图注"/>`；`path` 相对 lark-cli 执行目录；**不要用 `src=` 写本地文件名**（会静默失败）。复用已有图用 `src="<token>"` 且必须带 caption。
- 设计附件：`<figure view-type="Preview"><source path="@./xxx.pdf" name="xxx.pdf"/></figure>`（只放「二」；PDF / SVG / ZIP 设计交付件）。
- 一次 append 别塞整篇；按节写（首屏一 + 二 / 三 + 四 / 五 + 六），每写完一节 fetch 回读一次。

## 2. 文档骨架（照这个顺序来）

```xml
<title>产品名-开发文档</title>
<callout emoji="📍"><p>本次口径：站点：美国站｜<主题>｜<SKU 口径>｜<关键说明></p></callout>

<h1>一、竞品说明与分析</h1>
<h4><b>这个产品就是：</b></h4>
<p><b>真实动作/痛点 → 本品机制 → 买家结果。美国站词 core keyword（中文）在 2026-12 的月搜索量为 12,345（来源：卖家精灵关键词反查，源 ASIN B0XXXXXXXX）；采购价 ¥12/件（供应商报价口径）。</b></p>
<p><b>单 SKU 首发：……，美国站拟售 $14.99。</b></p>
<p><a href="https://www.amazon.com/s?k=core+keyword">Amazon.com : core keyword</a>（核心关键词搜索预览）</p>
<table>
  <colgroup><col/><col/><col/><col/></colgroup>
  <thead><tr>
    <th vertical-align="top"><p>竞品主图</p></th><th vertical-align="top"><p>竞品与页面事实</p></th><th vertical-align="top"><p>看到什么</p></th><th vertical-align="top"><p>我们怎么用 / 边界</p></th>
  </tr></thead>
  <tbody>
    <tr>
      <td vertical-align="top"><img path="@./竞品主图_ASIN.jpg" caption="Amazon 美国站官方主图 · 2026-12-25"/><p><a href="https://www.amazon.com/dp/B0XXXXXXXX">B0XXXXXXXX｜Amazon 美国站</a></p></td>
      <td><p>$14.99 · 4.3 星 (360) · 200+ bought（抓取 2026-12-25）</p></td>
      <td><p>…</p></td>
      <td><p>…</p></td>
    </tr>
  </tbody>
</table>
<p>结论：……</p>

<h1>二、我们怎么做</h1>
<p>一段话约 90–150 字：首站 / SKU / 售价 / 产品构成 / 玩法 / 主题。</p>
<figure view-type="Preview"><source path="@./设计交付件.pdf" name="产品名_设计稿.pdf"/></figure>
<grid>
  <column width-ratio="0.333333"><img path="@./主图1.png" caption="10 岁组合 · 效果示意"/></column>
  <column width-ratio="0.333333"><img path="@./主图2.png" caption="20 岁组合 · 效果示意"/></column>
  <column width-ratio="0.333333"><img path="@./主图3.png" caption="30 岁组合 · 效果示意"/></column>
</grid>
<img path="@./数字包.jpg" caption="A1 单 SKU 数字包：D0–D9 各 1 片"/>

<h1>三、利润分析</h1>
<p>利润率：31.42%（1–9月）/ 30.62%（10–12月）　定价：$14.99　采购成本：¥11.47（含灯 ¥0.50 + 飞机盒 ¥0.97）</p>
<p>包装盒另配：……（可选，最多 1 段，只写成本构成与口径）</p>
<grid>
  <column width-ratio="0.25"><img path="@./profit.png" caption="利润计算器截图：$14.99，净利率 31.42%"/></column>
  <column width-ratio="0.25"><img path="@./旺旺报价1.png" caption="1688旺旺报价：……"/></column>
  <column width-ratio="0.25"><img path="@./旺旺报价2.png" caption="1688旺旺报价：……"/></column>
  <column width-ratio="0.25"><img path="@./包装盒报价.png" caption="包装盒报价：……"/></column>
</grid>

<h1>四、专利与侵权排查</h1>
<p>IP 风险：🟡　美国站外观 1 件局部近似（US D1,0xx,xxx，Active，相似度 0.74，雷达疑似侵权）；文字/图形商标与版权未命中（2026-12-25 初筛，不等于零风险）。</p>
<table>
  <colgroup><col width="96"/><col width="100"/><col width="236"/><col width="240"/><col width="120"/></colgroup>
  <thead><tr><th><p>排查项</p></th><th><p>结论</p></th><th><p>证据</p></th><th><p>附图</p></th><th><p>我们的动作</p></th></tr></thead>
  <tbody>
    <tr><td><p>外观专利（US）</p></td><td><p>🟡 局部近似</p></td><td><p>US D1,0xx,xxx｜Active｜相似度 0.74｜雷达疑似｜TRO 有</p></td><td><grid><column width-ratio="0.5"><img path="@./fig_专利图纸1.png" caption="US D1,0xx,xxx 附图（Active，相似度 0.74，雷达疑似侵权）"/></column><column width-ratio="0.5"><img path="@./fig_专利图纸2.png" caption="USDxxxxxxx 附图（Active，不像）"/></column></grid></td><td><p>改灯座造型做差异化</p></td></tr>
    <tr><td><p>文字商标（完整标题）</p></td><td><p>🟢 低风险</p></td><td><p>最高分 0/5｜无黑名单｜USPTO 无冲突</p></td><td><p>—</p></td><td><p>可做</p></td></tr>
    <tr><td><p>图形商标（主图）</p></td><td><p>🟢 未见匹配</p></td><td><p>最高相似度 0.52｜命中均 ended</p></td><td><p>—</p></td><td><p>可做</p></td></tr>
    <tr><td><p>版权（设计图）</p></td><td><p>🟢 无相似登记</p></td><td><p>0 条匹配</p></td><td><p>—</p></td><td><p>可做</p></td></tr>
  </tbody>
</table>

<h1>五、关键词与类目</h1>
<table>
  <colgroup><col/><col/><col/><col/><col/><col/><col/></colgroup>
  <thead><tr>
    <th vertical-align="top"><p>关键词</p></th><th vertical-align="top"><p>美国站 月搜索量（2026-12 近 30 天，卖家精灵关键词反查）</p></th><th vertical-align="top"><p>高销量源 ASIN</p></th><th vertical-align="top"><p>使用位置</p></th><th vertical-align="top"><p>亚马逊同比</p></th><th vertical-align="top"><p>Google 同比</p></th><th vertical-align="top"><p>Pinterest 同比</p></th>
  </tr></thead>
  <tbody>
    <tr><td><p>core keyword（核心词）</p></td><td><p>12,345</p></td><td><p>B0XXXXXXXX</p></td><td><p>主投：流量占比 23.83%，词义匹配</p></td><td><p>无可比</p></td><td><p>—</p></td><td><p>未取到</p></td></tr>
  </tbody>
</table>
<p>类目：Office Products › …（参考同形态 B0XXXXXXXX，2026-12-25；最终以 Seller Central 可选为准）。</p>

<h1>六、供应商链接</h1>
<p>主供 · 供应商名 50件 ¥10/件</p>
<p><a href="https://detail.1688.com/offer/XXXXXXXX.html">https://detail.1688.com/offer/XXXXXXXX.html</a></p>
<img path="@./供应商主图.png" caption="供应商 1688 商品页主图：……"/>

<h1>七、运营策略</h1>
<p>运营填写：交接时填第一版，之后每月更新一次；数据看卖家精灵，这里只写你的动作、思路和需要开发配合的地方。每个小点单独填，有内容就写。</p>
<table>
  <colgroup><col width="110"/><col width="170"/><col width="440"/></colgroup>
  <thead><tr><th vertical-align="top"><p>模块</p></th><th vertical-align="top"><p>填写项</p></th><th vertical-align="top"><p>运营填写</p></th></tr></thead>
  <tbody>
    <tr><td vertical-align="top"><p>基础信息</p></td><td vertical-align="top"><p>运营负责人</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>基础信息</p></td><td vertical-align="top"><p>更新时间</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>目标人群</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>核心卖点</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>上架节奏</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>定价与促销</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>广告打法</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>阶段目标</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>运营策略</p></td><td vertical-align="top"><p>详细描述（重点，自由写）</p></td><td vertical-align="top"><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>标题</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>主图</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>五点</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>A+</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>视频</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>页面改动</p></td><td vertical-align="top"><p>改动原因与时间</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>竞品应对</p></td><td vertical-align="top"><p>关注竞品</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>竞品应对</p></td><td vertical-align="top"><p>对方动作</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>竞品应对</p></td><td vertical-align="top"><p>我们的应对</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>改款</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>配件</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>包装</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>质量</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>降本</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>开发需求</p></td><td vertical-align="top"><p>具体要求与期望时间</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>下一步计划</p></td><td vertical-align="top"><p>方向（加大/维持/清货/停售）</p></td><td vertical-align="top"><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>下一步计划</p></td><td vertical-align="top"><p>原因与时间点</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
    <tr><td vertical-align="top"><p>下一步计划</p></td><td vertical-align="top"><p>下批想改什么</p></td><td vertical-align="top"><p>　</p><p>　</p></td></tr>
  </tbody>
</table>
```

## 3. 排版红线（违反任一条 = 不合格）

| # | 规则 |
|---|---|
| 1 | 标题后**第一个 block** 必须是 `<callout emoji="📍">` 且正文以「本次口径：站点：」开头（可用「｜」并列多项口径）；全文只保留这 1 个 callout，别再加 💡/📌 之类。 |
| 2 | **只有七个 H1**，逐字为：一、竞品说明与分析 / 二、我们怎么做 / 三、利润分析 / 四、专利与侵权排查 / 五、关键词与类目 / 六、供应商链接 / 七、运营策略；顺序固定，不用 H2/H3 当章节标题，不加结论卡、总结章、参考文档章。 |
| 3 | 「一」结构固定：`这个产品就是：` H4 → **加粗长句**（`<p><b>` 或 `<h4><b>`，痛点→机制→结果 + 月搜量 + 来源 + 源 ASIN + 采购价）→ 加粗 SKU 段 → 搜索预览链接 → 四列竞品表 → 1 句结论。竞品表 1–3 行，**每行第一格必须「上官方主图 + 下 `ASIN｜Amazon 站点` 直达链接」**，不能写成“见上行”或空着。 |
| 4 | 「二」= **1 段文字** +（可选）设计交付件 `<figure>`（PDF/ZIP）+ 2 栏或 3 栏 `<grid>` / 单图；每张图都有 caption；不拆点、不加表格。 |
| 5 | 「三」= **第一行三要项**（`利润率：…　定价：…　采购成本/采购价：…`，全角空格）+（可选）**最多 1 段包装成本说明** + **截图**（利润计算器截图在前，配 1688 旺旺报价，可用 3–4 栏 grid 并排）；不放表格、不写长解释。 |
| 6 | 「四」= `IP 风险：🟢/🟡/🔴　…（日期 初筛，不等于零风险）` 一行 → **五列表** `排查项｜结论｜证据｜附图｜我们的动作`（旧三/四列表必须改）→ 命中了在先专利且有图纸的，把**只含图纸的裁剪图**放进该行「附图」格：每件 1 张、1–3 件；同格多件用 `<grid>` 2 列横向并排；像的 caption `US D1,0xx,xxx 附图（Active，相似度 0.74，雷达疑似侵权）`，不像的 `USDxxxxxxx 附图（Active，不像）`。**不要把整页专利首页放进去，也不要在表外另起 `<img>` 竖着堆**；无命中/无图在附图格写 `—` / 「无附图」。 |
| 7 | 「五」= **7 列**关键词表（关键词｜站点月搜索量（数据期、来源）｜高销量源 ASIN｜使用位置｜亚马逊同比｜Google 同比｜Pinterest 同比）+ 类目一行；关键词统一 `English（中文翻译）`；使用位置写「主投/探索/页面辅助/排除：原因」；缺数写 `无可比` / `—` / `未取到`，不补 0。 |
| 8 | 「六」每个供应商严格四行：约 15 字短说明 → 1688 链接独占一段 → 供应商图 → 短图注；只列主供，不写“备选/候选”。 |
| 9 | 「七、运营策略」固定在全文最后：H1 → 一句填写说明 → **3 列表** `模块｜填写项｜运营填写`（110/170/440），固定 27 行，**每个小点单独一行、第三列单独留空**（基础信息 2 / 运营策略 7 / 页面改动 6 / 竞品应对 3 / 开发需求 6 / 下一步计划 3）；短项留 1 个空白段、长项 2 个、`详细描述（重点，自由写）` 留 10 个空白段形成大空格。**不用勾选框 `☐`**；**不放卖家精灵能看到的数据**（月销、转化率、ACOS、自然排名、BSR、销量）；开发只留空表，不代填、不写示例数据、不加图片；空表 ≤480 字符，不占前六段上限。 |
| 10 | **每张图都必须有 caption**（短句）；同一张图不跨段复用（尤其别把竞品主图又放进「二」）；**多张图一律用 `<grid>` 横向并排**（参考文档二段 3 栏、三段 4 栏；表内多图也同理），不要竖着一列堆；分节之间最多留 1 个空 `<p></p>`，不要成串空段。 |
| 11 | 前六段正文纯文本约 2,420 字符 / 860 汉字（±15%，硬上限 2,860 字符）；「七、运营策略」空表模板另计 ≤480 字符。超了删解释留事实，不加章节。 |

## 4. 写完必须自检（自动）

```powershell
# 直接校验文档 token（自动 lark-cli 拉 XML）
python "<skill目录>\scripts\check_dev_doc_layout.py" --doc <doc_token>

# 或对已保存的 fetch 输出
lark-cli docs +fetch --as user --doc <doc_token> --doc-format xml > fetched.json
python "<skill目录>\scripts\check_dev_doc_layout.py" fetched.json
```

输出里出现 `FAIL` = 排版不合格，**改完再交付**，不要把 FAIL 留到用户看到。`WARN` 是提醒（字数偏短、图片复用等），尽量一起改掉。

常见 FAIL 的修法：

- `S1g/S1h 竞品表第 N 行第一格没有图/链接`：把文字占位换成 `<img>` + `<p><a>ASIN｜Amazon 站点</a></p>`，找不到官方主图就补图或删掉该行（不能留文字占位）。
- `S4c 仍是 V1 三列表`：按上面骨架改成 5 列（排查项｜结论｜证据｜附图｜我们的动作）；`S4e` 附图不在表内：表格证据里写到的在先专利，把只有图纸的裁剪图放进该行「附图」格（多件 grid 横排）；`S4f` 表外出现单独 `<img>`：把图挪进表格「附图」格。
- `S5b 关键词表不是 7 列`：补齐三列同比列；旧 4 列表不合格。
- `I1 图片缺 caption`：给每个 `<img>` 补 `caption="…"`。
- `B1 出现不该有的 block`：删掉多出来的 table / callout / 小标题（figure 只允许出现在「二」）。
- `S3a 利润段`：只留第一行三要项 + 最多 1 段包装说明 + 截图，其它解释挪去内部记录。