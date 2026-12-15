# 视觉特征 → 检索关键词映射

外观专利检索的核心不是"看图找图"，而是**把产品长什么样翻译成英文词**，再用关键词 + 类型限定检索登记数据。查出近似专利后，回 Step 3 核实法律状态。

## 映射方法

看图提取三段：**主体造型** + **用途/场景** + **结构特征**，各选 1–3 个英文词，交叉组合。

例：V 字比耶拳头立在方形底座上的锅盖架
- 主体造型：`hand sign` / `peace sign` / `V sign` / `fist`
- 用途：`lid holder` / `lid rest` / `slow cooker lid`
- 结构：`base` / `stand` / `support`
- 组合：`"hand sign" lid holder`、`"peace sign" lid rest`、`fist lid holder`

## 常见造型 → 英文词

| 产品视觉特征 | 建议英文关键词 |
|---|---|
| V 字 / 比耶 / 胜利手势 | `hand sign`, `peace sign`, `V sign`, `victory sign` |
| 拳头、握拳 | `fist`, `clenched hand` |
| 手形、手指 | `hand shaped`, `hand figure`, `finger` |
| 挂钩、吊钩 | `hook`, `hanger` |
| 支架、托架、座 | `holder`, `stand`, `rest`, `rack`, `support`, `base`, `pedestal` |
| 锅盖 / 慢炖锅 | `pot lid`, `slow cooker lid`, `lid holder`, `lid rest` |
| 勺子 / 勺托 | `spoon`, `spoon rest` |
| 动物 / 犬种造型 | `animal figure`, `dog`, `cat`, `<具体犬种>` |
| 水钻、闪钻 | `rhinestone`, `crystal`, `gem` |
| 摆件、装饰件 | `figurine`, `ornament`, `decorative` |
| 天线球、车顶装饰 | `antenna ball`, `antenna topper` |
| 车贴、贴纸 | `car decal`, `sticker` |
| 钥匙套、挂件 | `keychain`, `key cover`, `charm` |
| 节庆元素 | `Halloween`, `Christmas`, `Thanksgiving`, `Valentine` |
| 车载内饰 | `car accessory`, `vehicle`, `automotive`, `dashboard` |

同一概念务必查**同义词**：`lid holder` 查不到就换 `lid rest` / `lid stand` / `lid rack`。

## 检索语法（Google Patents）

```
?q=<词>&country=US&type=DESIGN
```

- `type:DESIGN` — 只要外观专利（美国号以 D 开头，如 D954,123）
- `country:US` — 只要美国
- `"精确短语"` — 加引号锁定词组，减少泛匹配
- `before:priority:YYYYMMDD` / `after:priority:YYYYMMDD` — 按优先权日限定
- `assignee:<公司>` — 查特定权利人（如查到 SharkNinja 布局过某造型）

## 分类号（进阶，用来缩小范围）

**不要硬记分类号**，正确做法：在 Google Patents 打开一件命中的近似专利，从详情页抄下它的 **LOC（洛迦诺）/ CPC** 分类号，再用该号反查同类。

参考起点（以官方分类表为准）：
- 首饰、挂件 → LOC 11 类（美国 D11）
- 厨房用具、餐具 → LOC 07 类
- 家具、家居陈设 → LOC 06 类
- 照明 → LOC 26 类
- 玩具 → LOC 28 类

## 命中结果怎么读

- 命中数为几十到几百 → 词太宽泛，加限定词或换更具体的造型词。
- 命中为 0 → 换同义词 / 去掉精确引号 / 放宽组合。
- 标题里出现锅盖、支架、手势等目标词 → 重点核实，逐个打开看状态。
- 全是瓶盖、罐盖、卡片夹之类 → 泛匹配，换词重查。

**记住**：这里查到的是"候选"，最后以 Step 3 官方状态页为准。
