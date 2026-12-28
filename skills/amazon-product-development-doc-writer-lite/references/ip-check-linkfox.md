# LinkFox 知产检测接口速查（供 IP_CHECK_GATE_V2 用）

来源：https://ip.linkfox.com/skill-api 及各 skill 包（睿观 6 个 + SIF 外观 1 个），2026-12-24 整理。
用途：开发文档第四段「四、专利与侵权排查」的取数、判定与留痕；本文件只做速查，不替代官方 API 文档。

## 1. 认证与通用约定

- 网关：`https://tool-gateway.linkfox.com`
- Header：`Authorization: <LinkFox Agent API key>`（环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY`）、`Content-Type: application/json`、`REQUEST_MODE: skill`；上下文头 `SESSION_ID`/`MESSAGE_ID`/`MODE_ID`/`APP_NAME` 可传空串。
- HTTP 2xx 且 errcode 缺失/空/2xx 才算正常；`401` 认证失败、`402` 额度不足 → 停手报告，不把错误响应当成"无风险"。
- 算力≈¥0.01/点。同一会话同参数默认只调一次（脚本 24h 缓存）；失败或空结果不自动换词、换图、改参数连续试探；累计调用超 5 次前须二次确认。
- 本地图片：先 `POST /oss/file/presignedPut`（`contentType`、`fileExtension`）拿预签名 URL，再 HTTP PUT（`x-oss-object-acl: public-read`），上传成功后的公开链接有效期 24 小时（SIF 自己的签名图 7 天）。上传 = 图片公网可访问，上传前必须告知用户，敏感图不传。

## 2. 接口清单

| 排查项 | Skill slug | 端点 | 算力/次 | 关键参数 |
|---|---|---|---|---|
| 外观专利（睿观） | `linkfox-ruiguan-detection-patent-design` | `/ruiguan/detectionPatentDesign` | 106（关雷达 71） | `imageUrl`、`queryMode`（physical/line/hybrid）、`topNumber` 1–500、`regions`（默认 US，可多选）、`patentStatus`（1 有效 / 0 失效 / 1,0 全部）、`enableRadar`、`productTitle`、`topLoc` |
| 外观专利（SIF，当前 0 算力） | `linkfox-sif-compliance-detection` | 走其脚本 `ec_dw_design_similar_search.py` | 0（限时） | `imageUrl` 或 `imageBase64`、`topK`、`regions`、`semanticRerank` |
| 文字商标 | `linkfox-ruiguan-text-trademark-detection` | `/ruiguan/textTrademarkDetection` | 36 | `productTitle`（完整标题）、`productText`（五点/描述）、`regions`（默认 US，支持 US/EM/GB/DE/FR/IT/ES/AU/CA/MX/JP/CN/WO/TR/BX）、`limit`（≤500） |
| 图形商标 | `linkfox-ruiguan-trademark-graphic-detection` | `/ruiguan/trademarkGraphicDetection` | 106（关雷达 71） | `imageUrl`、`topNumber` 1–100、`regions`、`productTitle`、`trademarkName`、`enableRadar`、`enableLocalizing` |
| 实用新型/发明 | `linkfox-ruiguan-utility-patent-detection` | `/ruiguan/utilityPatentDetection` | 106 | `productTitle`、`productDescription`（功能/材料/机制/结构）、`region`（当前仅 US）、`topNumber` 1–500 |
| 版权 | `linkfox-ruiguan-copyright-detection` | `/ruiguan/copyrightDetection` | 71（关雷达 36） | `imageUrl`、`topNumber` 1–200、`enableRadar` |
| 图片政策合规（非 IP，可选） | `linkfox-ruiguan-gun-parts-search` | `/ruiguan/gunPartsSearch` | 36 | `imageUrl` |

安装：`npm i -g linkfoxskill` → `linkfoxskill install-groups ruiguan_ip_detection`；SIF 外观单独 `linkfoxskill install linkfox-sif-compliance-detection`。

## 3. 字段与判定口径

### 外观 / 实用新型专利
- `similarity`：0–1（SIF 为 0–100 排序分，保留返回顺序，不重排、不×100、不当侵权概率）。
- `radarResult.same`（true = 疑似侵权）+ `radarResult.exp`（判定说明）；`subRadarResult` 1/0/null（null=未开雷达，不能当"不侵权"）。
- `patentValidity`：Active / Invalid（睿观外观）/ Expired；只认 Google Patents / USPTO 官方页核实。
- `troCase`（专利有 TRO 维权史）、`troHolder`（属 TRO 权利人）；两者分别展示，任一 true 且 Active → 至少 🟡 并在结论行点名。
- 重点条目：`similarity ≥ 0.7` 或 `troCase=true` → 全部展开看；`troHolder`/`troCase` 命中直接警示。
- 实用新型：`similarity > 0.7` 且 `patentValidity=Active` 或带 TRO 标记 → 列入复核。

### 文字商标
- 整体风险 `textTrademarkRadar`：低风险 / 待人工核查 / 高风险 → 🟢 / 🟡 / 🔴（结合命中）。
- `highestModeScore`：0–5，0 最低 5 最高；整体「高风险」或 5 分 → 🔴，3–4 分或「待人工核查」→ 🟡，0–2 分且无黑名单 → 🟢。
- `blacklistTrademarks` 非空 → 必须避用，按 🔴 处理并在结论行点名；`whitelistTrademarks` → 本次可忽略，但不能说"所有地区/用途都安全"。
- 命中表保留：商标名、地区、风险分、状态、权利人、申请号、是否著名商标、是否亚马逊热搜品牌、是否活跃维权人。
- 商标状态枚举：registered 已注册 / act 有效 / pend 待审 / filed 已申请 / ended 已到期 / DEL 已删除。到期或撤销 ≠ 绝对安全。

### 图形商标
- `radarResult` 综合结论（显著展示）；每行 `subRadarResult`。
- `similarity`：> 0.8 必须醒目标"高侵权风险"信号；0.7–0.8 按 🟡；≤0.7 无雷达命中按 🟢/泛匹配。
- `tradeMarkStatus` 同文字商标枚举；注明检索地区（"全部支持地区" ≠ 全球）。

### 版权
- `similarity`：≥ 0.8 高风险（🔴）；0.7–0.8 按 🟡；`subRadarResult=1` 雷达判侵权 → 🔴；`troCase`/`troHolder` 醒目提示。
- 保留 `rightsOwner`、`copyrightCode`、`copyrightUrl`、`link`、`pathThumb` 便于复核；只看 top 相似项。
- 版权库为空结果 ≠ 可安全商用。

### 图片政策合规（非 IP）
- `cosine` 0–1（不是违规概率）；> 0.8 标"强匹配"；只作平台政策预检提示。

## 4. 展示规则（写进开发文档第四段）

1. 一行结论：`IP 风险：🟢/🟡/🔴　<覆盖地区与项 + 判定依据>（<日期> 初筛，不等于零风险）`；TRO 必须点名。
2. 表格：**五列** `排查项｜结论｜证据｜附图｜我们的动作`，一行一项；证据写「编号（官方名称）｜官方状态｜相似度或风险分｜TRO」；附图格放该行命中的在先专利图（只截图纸、裁掉首页小字；多件在格内用 `<grid>` 横向并排；没有写 `—`）；没查的项写「未查」。
3. 命中可比在先专利就配附图（用户 2026-12-24 指定；2026-12-25 补充：**先筛可比性——跨类泛匹配不写；不像的也要放一张证明不像；只截图纸、放表格「附图」格内、不单独放表外、多件横排**）：写进「证据」「附图」的命中必须与本品同场景/同形态、有得比（例：{{示例产品}}只认立式摆件/插钞类钱礼）。关键词带出的服饰口袋缝线、名片座、名片夹、钱包、money clip 等跨类件一律不写进表、不配图；**平面片状钱夹（如 USDxxxxxxx Decorative gift money holder，2001 授权、已过期，薄片金属钱夹）与立式造型摆件无可比性，不算最接近件，不写证据、不放图**，只在完整报告备查。2026-12-28 用户先纠偏「附图里还是放着个毫不相干的东西」（USDxxxxxxx 已删），再纠偏「AiPrice 不是能挑到很多长得像的吗，可以放一些上去」，最终口径：**以图搜排序靠前的同题材/同轮廓近似件（哪怕判定「不像」、哪怕是跨用途如摩托形开瓶器 USDxxxxxxx Active 74%、摩托车 USDxxxxxxx Active 73%）裁 1–2 张图纸放进「附图」格并排，caption 写「USDxxxxxxx 附图（Active，74%，不像）」；只有完全沾不上边的泛匹配才不放**。完全没有沾边件时，结论写「未见同形态在先设计」，证据写「无同形态可比件」，附图格写 `—`。图纸来源优先用 AiPrice 缩略图 (`cn02.aiprice.com/design-patent/v1/thumb/...`) 或官方 PDF，裁白边后上传。外观/实用新型检索命中了可比在先专利（含相似度低/判定「不像」的同类件、已过期件）且返回有图（`patentImageUrl` / `images`，或 Google Patents / USPTO 官方页附图/官方 PDF），就把图放进表格该行「附图」格——每件 1 张，最相关 1–3 件，同格多件用 `<grid>` 两列并排。**只截图纸部分**（FIG 区域，用官方 PDF 图页裁剪渲染或 ego 截图纸元素），不放整页首页（标题/著录项/参考文献），字小又占空间。图必须真实截自官方页/官方 PDF/工具返回的附图，不贴外链、不 AI 重绘、不拿竞品图/供应商图冒充。caption：像的 `US D1,0xx,xxx 附图（Active，相似度 0.74，雷达疑似侵权）`；不像的 `USDxxxxxxx 附图（Active，不像）`；图形商标命中带图时写 `<商标名/注册号> 商标图（<状态>，相似度 <值>）`。附图格无命中写 `—`；命中但无图写「无附图」。状态按官方页当次复核写（不沿用旧结论）。
4. 不写检索过程、长截图、大段说明；不写"不侵权/安全/会被下架"；不把空结果、接口失败、未开雷达写成 🟢。
5. 结尾边界句：`初筛，不等于零风险；正式 FTO / 法律意见需找专利或商标代理人。`

## 5. 完整排查报告（另存 99_ 目录或独立文档）字段

- 基本信息：产品名、目标站点、检索日期、执行人/账号。
- 每项排查：渠道（免费/付费 + skill 名）、输入（图片文件名或完整英文标题 + 五点 + 功能描述）、参数（regions / queryMode / enableRadar / topNumber）、原始结果条数、算力或费用。
- Top 命中表（每项最多 5 条）：编号（专利公开号/申请号、商标注册号）、标题、权利人、相似度或风险分、雷达 same + exp 摘要、官方状态 + 官方页链接、TRO（troCase/troHolder）、到期日/预估到期日、附图链接。
- 判定：各项 🟢/🟡/🔴 + 理由 + 总级；🟡/🔴 的差异化建议（改哪个部位/去掉哪个词/换哪个图形）。
- 附件：每件相似专利的附图截图（文件名带专利号，如 `专利附图-US-D1234567.png`，与文档内引用的图一一对应；完整报告放全部命中截图，文档只放 Top 1–3）、商标图截图、官方页截图、睿观/SIF 返回 JSON 路径。
- 每个检索词（3–5 组）的检索日期与结果数，方便下次复用缓存。

## 6. 免费外观以图搜（2026-12-25 实测）

- **EUIPO DesignView**（https://www.tmdn.org/tmdsview-web/ ，免费、免登录）：首页拖入产品主图 → 自动按外形相似度出结果 → 左侧「国家局」勾「美国 - USPTO」→ 点「申请」→ 右侧切「列表视图」看 申请号/名称/日期/洛迦诺。实测{{示例产品}}主图：全库 862 件，USPTO 38 件（全是摩托车/电动自行车/玩具车/高尔夫球车/耳环/圆锯等，无线礼架同类）；同一主图在 CNIPA 命中里有「摆件（摩托车）」201830379054.2、「开瓶器（摩托车）」202230784342.2 等，可作形态参考但不是美国权利。覆盖 76 个局（US/CN/EU/WIPO/JP/KR…）。
- 粤港澳知识产权大数据综合服务平台 https://www.gpic.gd.cn/ ：免费，2026-07 起新增美国等 10 国外观数据，支持「以图检图」。2026-12-25 实测：主页「外观专利检索」卡在轮播里，真鼠标点中后跳到 `search.gpic.gd.cn/search-gpic/pldb/designSearch/form`，可不登录选「美国」文献库并上传主图（1/1），但点「检索」后卡在「分类号推荐 加载中」不出结果，未登录用不了——要按官方说明先注册/登录账号再测（ego 可直接点右上「登录」）。
- WIPO Global Design Database（wipo.int/designdb）：免费，海牙 + 各国（含美国），以文字 / Locarno / 海牙号检索为主。
- AiPrice（aiprice.com，原 AliPrice）：有免装扩展的网页版 `aiprice.com/zh-cn/design_patent/index.html`「外观专利图片检索」，国家可选 美国/日本/韩国/俄罗斯/中国，支持拖图/粘贴，单张 ≤2MB（主图超 2MB 时先压到长边 900 的 jpg）。需注册登录（邮箱/用户名 + 密码）后才能看结果。2026-12-28 实测（{{示例产品}}主图、美国库）：共 500 件，高度相似 0 件、中度相似 13 件；第 1 名 Bottle opener（Dxxxxxxx，74%），其余为摩托车/电动车/油箱/挡风等，翻完 10 页 500 条无 money holder / 示例品类同类。适合当 DesignView 的第二条免费以图搜交叉验证。
- USPTO DesignVision（2025-07）只对审查员开放；公开的 Patent Public Search 没有以图搜；Google Patents 只支持文字检索——所以关键词查不到的设计，靠 DesignView 以图搜补。
- 图形商标免费以图搜：**WIPO Global Brand Database**（`branddb.wipo.int/en`，2026-12-28 实测完整跑通）：加载慢要轮询等「品牌标志」文字出现 → 点顶部「品牌标志」tab（页内有 `input[type=file]`）→ 上传压缩主图（≤2MB，实测 900×732 jpg 157KB；原图 >2MB 会被拒）→ 右上「搜索」→ 全库概念相似度结果（实测 265,847 件，前几条为各国摩托商标、葡萄酒商标等）→ 结果页左侧点开 `Filters` → 展开「知识产权办公室」→ 点「（美国）美国专利商标局」→ 页面显示 `IP office: US (USPTO)` 与 `Displaying 1-60 of 19,175 results`（过滤后标题变英文，正常）。实测{{示例产品}}：USPTO 19,175 件、前 60 条为摩托车骑手/文字标（31、BAYOU BOUNCIN、THE CHILLI FACTORY、AMERICAN HONEYS），无 money/cash/gift/holder 同类；证据写「WIPO 以图搜（2026-12-28）：USPTO 19,175 件，前 60 为摩托车/文字标，无同类」。TMview（tmdn.org/tmview）2026-12-25 实测被 EUIPO 拦在 error/revise.html，打不开，不再试。
- 版权免费反查：**TinEye**（`tineye.com`，2026-12-28 实测）：打开首页 → 上传压缩主图 → 跳结果页看 `N matches`；实测{{示例产品}}主图 **0 matches**（图库 87.3B 张）。证据写「TinEye（2026-12-28）：0 matches；自研 3D 模型+主图」，动作写「可做；素材留档」。边界：只说明网上查不到同图/未搬运，不是版权 FTO；自研 3D 模型/主图的源文件、设计稿、建模记录要留档自证。
- **以图搜标准动作（四站 + 证据写法）**：① DesignView 记「USPTO 命中 N 件 + 标题都是什么」；② AiPrice 记「US 共 N 件、高度相似、中度相似、最高 X%（那件是什么）」，把中度相似那十几件逐条看完；③ WIPO GBDB 品牌标志以图搜过滤 USPTO 后记「USPTO N 件 + 前 60 条是什么 + 有无同类」；④ TinEye 记「N matches」。四站都无同类 → 外观结论写 `🟢 未见同形态在先设计`，证据格写「工具（主图，日期）+ 命中件数 + 最高相似度 + 均无同类 + 最接近件（编号、名称、状态）」，如「DesignView / AiPrice 以图搜（2026-12-25/28）：USPTO 38 件、US 500 件最高 74%（开瓶器），均无同类（全为摩托车/玩具车等）；关键词同理；最接近 USDxxxxxxx（已过期平面钱夹）」；图形商标证据写「WIPO 以图搜（日期）：USPTO N 件，前 60 为……，无同类」；版权证据写「TinEye（日期）：0 matches；自研 3D 模型+主图」。只跑了其中几站就写明跑了哪几站（如「仅 DesignView 单站」），没跑的项写「未查」，不得默认写 🟢。