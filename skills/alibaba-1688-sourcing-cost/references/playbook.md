# 1688 找供应商 & 采购车核算 · 实操 Playbook

> 来源：2026-12-09「{{示例产品}}」会话{{你的ego账号名}}实操（41 步，脚本在 `{{你的脚本工作目录}}/ego/cart-cost-20261209-1545/`）。

## 一、踩坑血泪表（逐条刻牢）

| # | 坑 | 现象 | 正解 |
|---|---|---|---|
| ① | 中文词 URL 编码 | 搜索框乱码「缁腔肟煽蟊魑」，返回冰箱贴/铰链 | `page.fill("input#alisearch-input", 中文词)` + 回读 value 确认，再回车；结果页异步加载等 4.5s（实测 2.5s 抓到 0 个） |
| ② | 卡片抓取层级错 | 整页文本重复抓 30 次，价格全是第一个卡片 | 从 `a[href*="detail.1688.com/offer/"]` 往上找 6 层，取长度 40–400 且含 ¥ 的容器 |
| ③ | 搜索页价当实价 | 页面 ¥11 实际 40 色档 ¥19.95 | 搜索页价是起价；进详情页抓登录态目标 SKU 价 |
| ④ | 词太生僻/多词空格 | 「40色拼钻套装」出噪声；多词被拆成铰链扳手 | 用卖家实际挂的品名，单词精准搜（英文 `bedazzling kit` 也试） |
| ⑤ | 数量框定位错 | 填了 SKU 列表里的框、价格不变 | 数量框在 SKU 行右侧（`.ant-input-number-input`，x≈1310）；采购车里用 snapshot 的 textbox ref（如 `@191`） |
| ⑥ | 加购按钮点不中 | 文案带活动后缀 / 多个 `ADD_CART` / iframe 遮挡 | 用 `button[data-click='ADD_CART']`；失败则坐标点击、关弹窗、每次重新定位 SKU label |
| ⑦ | SKU label 匹配不严 | 50mm 方板漏加，整盘作废 | label 精确抄页面文本；加购后必须回读采购车逐项核对 |
| ⑧ | 打包单位没看清 | 以为 50mm 板 ¥0.76/片，实际 ¥3.33/5 片 | 看 label 里的「5片」「10只」等打包量，按包算数量 |
| ⑨ | 券后价当日常价 | 活动期「每200减20」，日常价更高 | 券后价和日常发布价分别列，标注活动期 |
| ⑩ | 认为一定有阶梯价 | 找不到阶梯就卡住 | 有的供应商就是单一价，如实记录「不随量降」即可 |
| ⑪ | 搜到第一家就用 | 漏掉更便宜的、或撞上大 MOQ | 每个配件至少看 3–5 家候选，横比登录态实价，选最便宜 |
| ⑫ | 不看起批量 | 选了 100 件起批的，试产压库存 | 详情页看「X 件起批」，1–2 件起批优先；大 MOQ 直接排除 |

补充：搜索框在搜索页是 `input#alisearch-input`（不是 textarea）；详情页搜索框选择器不同，先 snapshot 确认再 fill。**回读 value 用 `page.evaluate(() => document.querySelector("input#alisearch-input")?.value || "")`——ego 没有 `inputValue()` API**（2026-12-09 实测踩坑）。回车后 URL 里的 GBK 编码是 1688 自身行为，只要回读正确、结果相关即可，不要误判为失败。

## 一·补、滑块验证码 / 人机验证（遇到就走这里）

**核心原则：不硬破、不绕路、不猜。** 按 ego 官方指南，遇到 CAPTCHA / 人机验证必须用 `task.handOff()` 把浏览器交给用户人工过，agent 不要自己试着拖滑块或找漏洞绕过。硬破既违反工具规则也容易把账号搞进风控。

**怎么判断是验证码/限流**（先诊断再动作）：
```js
const d = await p.evaluate(() => ({
  bodyLen: document.body.innerText.length,
  hasVerify: /验证|滑块|拖动|安全验证|captcha|拖动滑块|请完成验证/.test(document.body.innerText.slice(0, 800)),
  head: document.body.innerText.replace(/\s+/g," ").slice(0,200),
  frameUrls: [...document.querySelectorAll('iframe')].map(f=>f.src).filter(s=>/verify|captcha|risk/i.test(s))
}));
console.log(JSON.stringify(d));
```
- `hasVerify=true` 或有 verify iframe = 验证码弹了 → 走下面 handOff。
- 只有导航栏、`bodyLen` 很小（如 25 字）、没有验证字样 = 1688 临时限流/主体没加载出来 → **别反复 reload/高频重试**（会加重风控），停几分钟再试；或用下面「绕开搜索」的办法。

**正规解法 A · 人工接管过滑块**（ego 官方流程）：
```js
// 检测到验证码后，结束当前轮：
await task.handOff();
// 然后停下来，告诉用户："1688 弹了滑块验证，请在 ego 窗口手动拖一下，完事告诉我"
// 用户确认后，用同一个 space 恢复（spaceId 保持，不要 finish）：
// const task = await takeOverTaskSpace(<spaceId>);
// const userPage = task.userPage();
```
- **注意**：遇到 handOff 停手时**不要调用 `task.finish()`**（官方明确：user control 停止时不要 finish）。等用户过完滑块回来再接管同一个 space 继续。
- 用户过完滑块后，登录态和验证态都在同一个 space 里，接着跑搜索/加购/核算即可。

**规避办法 B · 少触发**（预防胜于治疗）：
- 用已登录的 `{{你的ego档案ID}}`，不要用新/无登录态的 profile。
- 别高频连续搜索：一次搜索把 3–5 家候选一次性抓全，不要搜一家进一家再搜下一家来回切。
- 操作之间留正常间隔（`waitForTimeout` 别设太短），不要秒级连点。
- 限流时优先用下面 C 绕过搜索页。

**规避办法 C · 绕开搜索页**（已知供应商时最稳）：
- 如果开发文档/历史表里已有供应商 offer id，直接用 `detail.1688.com/offer/<id>.html` 进详情页，**不经过搜索页基本不触发滑块**。
- 搜索页只在「找新供应商」时才用；能复用的老链接优先复用。

## 二、代码骨骼

### 打开详情页抓登录态 SKU 价（Step 2）
```js
const task = await taskSpace("<任务名>", { profileId: "{{你的ego档案ID}}" });
const p = task.page("p1");
await p.goto("https://detail.1688.com/offer/<offerId>.html", { timeout: 90000 });
await p.waitForLoadState();
const info = await p.evaluate(() => {
  const lines = document.body.innerText.split("\n").map(s=>s.trim()).filter(Boolean);
  return { priceLines: lines.filter(l=>/¥|元|件|套|格|颗|胶水|镊子|笔|阶梯|起批|色/.test(l)).slice(0,140) };
});
console.log(JSON.stringify(info, null, 2));
console.log("SNAP:\n", await p.snapshot());
```

### 中文搜索 + 抓卡片（Step 2）
```js
await p.goto("https://s.1688.com/selloffer/offer_search.htm", { timeout: 90000 });
await p.fill("input#alisearch-input", "<中文词>");          // 直接填，不要 URL 编码
console.log("回读:", await p.evaluate(() => document.querySelector("input#alisearch-input")?.value || ""));
await p.keyboard.press("Enter");
await p.waitForTimeout(4500); // 实测 2.5s 抓到 0 个卡片，4s 后才有 32 个
const cards = await p.evaluate(() => {
  const out=[], seen=new Set();
  for (const a of [...document.querySelectorAll('a[href*="detail.1688.com/offer/"]')]) {
    const m=a.href.match(/offer\/(\d+)/); if(!m||seen.has(m[1]))continue;
    let box=a,found=null;
    for(let i=0;i<6&&box.parentElement;i++){ box=box.parentElement;
      const t=(box.innerText||'').trim();
      if(t.length>40&&t.length<400&&/¥/.test(t)){found=t;break;} }
    if(!found)continue;
    seen.add(m[1]);
    const flat=found.replace(/\s+/g,' ');
    // 价格被拆成「¥ 1 . 61」时正则要容忍空格
    const pm=flat.match(/¥\s*(\d+)\s*\.?\s*(\d*)|\b(\d+)\s*\.\s*(\d+)/);
    const price=pm?'¥'+(pm[1]||pm[3])+((pm[2]||pm[4])?'.'+(pm[2]||pm[4]):''):'';
    out.push({ id:m[1], title:(a.innerText||'').replace(/\s+/g,' ').trim().slice(0,60), price });
  }
  return out;
});
console.log(JSON.stringify(cards.slice(0,20), null, 2));
// 注意：搜索卡片多数不带「X件起批」线索，起批量必须进详情页看；搜索页价仅作粗筛。
```

### ★多候选比价 · 选最便宜且能小批量起批（Step 2 核心）
```js
// 1. 上面 cards 已按起价升序。每个配件取前 3-5 家候选，进详情页核登录态实价 + 起批量。
// 2. 对每家记录：offerId / 供应商 / 目标SKU的券后实价 / 起批量(X件起批)。
// 3. 筛选：起批量小的优先（1-2件起批 > 几十件 > 上百件直接排除）。
// 4. 在有小批量起批的候选中，选券后实价最低的那家。
// 起批量的页面线索：详情页文本里找 /\d+\s*件起批|一件起批|一件代发/。
const line = await p.evaluate(() => {
  const t = document.body.innerText.replace(/\s+/g," ");
  return { moq: (t.match(/\d+\s*件起批|一件起批|支持一件代发/)||[""])[0] };
});
console.log("本家起批量:", line.moq);
// 比价表模板（记进交付文档）：
// 配件 | 候选供应商 | offerId | 起批量 | 目标SKU券后实价 | 选中? | 理由
//  同一个 SKU/规格横比，不同规格的价不能放一起比。
```

### 选 SKU 填数量 + 加购（Step 3）
```js
// 数量框在 SKU 行右侧，用坐标点目标行那个
await p.mouse.click(1330, 365, { label:"点目标SKU数量框" });
await p.keyboard.press("Control+A");
await p.keyboard.type(String(N));
await p.keyboard.press("Tab");
await p.waitForTimeout(1200);
const d = await p.evaluate(() => ({
  qtyVal: [...document.querySelectorAll('.ant-input-number-input')]
            .filter(i=>{const r=i.getBoundingClientRect();return r.width>0&&r.height>0;})[3]?.value,
  price: document.querySelector('.module-od-main-price')?.innerText.replace(/\s+/g,' ').trim()
}));
console.log(JSON.stringify(d, null, 2));
await p.click("button[data-click='ADD_CART']", { label:"加采购车" });
await p.waitForTimeout(2000);
```

### 进采购车改数量 + 读小计（Step 4）
```js
await p.goto("https://cart.1688.com/cart.htm", { timeout: 90000 });
await p.waitForLoadState(); await p.waitForTimeout(1500);
const snap = await p.snapshot();          // 找目标行数量框的 textbox ref（如 @191）
// await p.fill("@191", String(N)); await p.keyboard.press("Enter"); await p.waitForTimeout(1800);
const d = await p.evaluate(() => {
  const keys=[ "<SKU名片段1>", "<SKU名片段2>" ];
  const body=document.body.innerText, out=[];
  for(const k of keys){ const i=body.indexOf(k);
    out.push({ key:k, found:i>=0, seg:i<0?'':body.slice(i,i+220).replace(/\s+/g,' ') }); }
  return out;
});
console.log(JSON.stringify(d,null,2));
```

## 二·补、清空采购车 · 每次必做（Step 5 硬规则）

**用户 2026-12-09 明确要求：采购车算完就必须删掉、不留痕。不是可选清理，是每次收尾的必做步骤——不删干净不算完成任务。**

只删本次加购的项，**不动用户原有商品**：
1. 进 `https://cart.1688.com/cart.htm`，`page.snapshot()` 找本次加购行的 `checkbox [ref=N]`（逐行勾选，原来的商品别勾）。
2. `await p.click("@N", { label:"勾选本次加购项" })` 勾选目标行。
3. 页面底部出现批量按钮 **`button[name="删除 N"]`**（数字跟着勾选数量变）——点这个批量删除，**不要**去点行内的图标按钮（`button [ref]` 文字是乱码图标，容易点错行）。
4. **★必做★ 点完「删除 N」会弹 `alertdialog "删除确认 / 确认将N个商品删除？"`，必须再点确认框里的「删除」按钮才真正生效**（实测：只点「删除 N」不确认 = 没删，reload 后商品还在）。用 `snapshot` 在「删除确认」段内找 `button[name="删除"]` 的 ref 点它。
5. `await p.reload()` 刷新确认：用 `a[href*="detail.1688.com/offer/"]` 数 offer id，本次加购的 offer 消失、其余 offer 数和操作前一致 = 清理干净。**不要用「货品种类N种/数量总计N件」判断误选**——实测勾 1 家会显示「2种52件」这种奇怪口径；以勾选行的供应商名和 offer id 为准。
6. 页面「画芈/某供应商」字样可能残留在「精选货源」推荐区，**以采购车 offer id 清单为准**，不要以文字是否出现判断。
7. **ref 是动态的**：每次重渲染都会变，必须在同一个脚本内 snapshot 拿 ref 后立刻用；拿上一步的静态 ref 会点到用户原有商品（实测踩坑，误选 2 种 52 件）。
8. 交付文档「诚实标注」里写一句「本次加购项已清空，采购车恢复原样」。

## 三、交付模板

1. 供应商链接表：配件 | 供应商 | 1688 链接（可点开核对）| 起批量 | 为什么选它（多家比价结论）
2. 采购车实价明细表：# | 配件 | SKU | 数量 | 发布价 | 券后单价 | 小计 | 合计 | **每套成本 = 合计 ÷ N**
3. 口径分支：A（配件单买保险）/ B（SKU 自带，需客服确认）
4. 对比旧方案：文档原价 vs 本次实算，降幅来源
5. 诚实标注：未下单/未付款/客服实际沟通状态；券后价活动期；非 1688 件未计入；客服待确认项；仅实际加购并核验清理后才写“采购车已恢复”，未操作则写“未动采购车”
6. 下一步：按缺项和授权决定是否追问，沿用 SKILL.md 的短句示例；报价齐后重算 FBA 利润
