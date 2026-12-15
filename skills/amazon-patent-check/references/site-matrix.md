# 站点实测矩阵（2026-12，本机 + ego 登录态实测）

## 主力站点（进主流程）

| 用途 | 站点 | 网址 | ego 状态 | 备注 |
|---|---|---|---|---|
| 外观专利检索 + 状态核实 | Google Patents | `https://patents.google.com/?q=<词>&country=US&type=DESIGN` | ✅ 可用 | 连续查询会限流（页面变空），词间间隔 ≥2 秒；详情页状态标签可信 |
| 商标排查 | USPTO 商标库 | `https://tmsearch.uspto.gov/search/search-information` | ✅ 免登录、可渲染 | 商标比外观更容易触发下架，优先查 |
| 外观交叉验证 | WIPO 全球外观设计库 | `https://designdb.wipo.int/designdb/en/` | ✅ 免登录、可用 | 关键词检索（Indication of product 输入框），以图搜图不是强项 |
| 真正以图搜图（返回专利登记） | DesignView | `https://www.tmdn.org/tmdsview-web/` | ❌ JS 渲染不出，只剩骨架 | 普通浏览器可用；含 USPTO 官方美国数据 |

## 辅助站点（按需）

| 站点 | 网址 | 状态 | 用途 |
|---|---|---|---|
| 百度识图 | `https://graph.baidu.com/pcpage/index?tpl_from=pc` | ✅ `setInputFiles` 上传完美工作（0.3 秒） | 本地图转公网 URL + 识别产品名 |
| Google Lens（URL 传图） | `https://lens.google.com/uploadbyurl?url=<公网图URL>&hl=en` | ✅ `goto` 直接走通 | 以图搜近似**商品**，不是专利登记 |
| CNIPA 外观设计检索 | `https://d.cnipa.gov.cn/micro-portal/` | ⚠️ 页面可开但检索要登录 | 不进主流程 |
| USPTO Patent Public Search | `https://ppubs.uspto.gov/pubwebapp/` | ⚠️ 纯域名是 404；curl 能通但 ego 白屏 | 查法律状态最权威，但需人工浏览器；有资料称 2026-11-07 起需账户登录，用前留意 |

## 不要浪费时间的路

- `https://tineye.com` → 403，被网络拦。
- 抖音搜索页 → 两次打开都卡死空白，读不到内容。
- `designview.euipo.europa.eu` → 本机 SSL 握手失败；用 `tmdn.org/tmdsview-web/` 代替。
- Google Lens 本地上传（点按钮传文件）→ 文件找不到 / 页面卡死；只能走 `uploadbyurl`。

## DesignView 的美国数据（已查证）

- EUIPO 官方公告：2015-09-14 USPTO 正式接入 DesignView，导入约 **72.5 万件**美国工业设计数据；同批加入中国 SIPO（330 万件）、加拿大 CIPO。
- 2026-02-09 升级：覆盖 76 个知识产权局（7 月乌克兰加入后 78 个）、**1.11 亿张图**、2400 万件外观设计，图像检索对所有接入局开放，美国数据在内。
- 结论：**数据真包括美国、免费、官方、权威**；但本机 ego 渲染不出，只能人工浏览器用。

## 通用踩坑清单

- Windows 下必须写 UTF-8 `.mjs` 文件再 `await import('file://...')`，不要直接传多行脚本。路径用正斜杠。
- 结束必须 `task.finish({ keep: [] })` 关闭 Space，否则占资源。
- 登录态统一用已登录的 ego 资料 `<PROFILE_ID>`（先 `await profiles()` 按名字查 id）；用 `taskSpace(name, { profileId: PROFILE_ID })` 建独立 Space。
- 专利图 base64 直接塞工具参数会被截断；需要传图时先压到极小或走公网 URL。
- 截图核对排版时用 Chrome 无头，PDF 用 `--print-to-pdf`。
