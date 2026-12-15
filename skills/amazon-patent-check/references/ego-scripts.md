# ego 执行脚本模板（实测跑通，可直接复制）

## 前置约定

Windows PowerShell 5.1 下**不要直接传多行脚本**——写 UTF-8 的 `.mjs` 文件，再执行：

```bash
ego-browser nodejs -e "await import('file:///<EGO_WORK_DIR>/patent/task.mjs')"
```

- 路径全用正斜杠，脚本放纯 ASCII 路径（如 `<EGO_WORK_DIR>/patent/`）。
- 登录态统一用已登录的 ego 资料 `<PROFILE_ID>`（先 `await profiles()` 按名字查 id）：`taskSpace(name, { profileId: PROFILE_ID })`。
- 接入已存在的 Space 用 `taskSpace(<spaceId>)`。
- **结束必须 `task.finish({ keep: [] })`**，否则占资源。

---

## 模板 A · Google Patents 批量关键词检索

用途：Step 2，按多组关键词拿到 D 开头专利号和命中数。

```js
const task = await taskSpace("专利排查-<产品名>", { profileId: PROFILE_ID });
const page = task.page("p1");
const queries = ['<主体词>', '<用途词>', '<组合词>', '<同义词>'];

for (const q of queries) {
  const url = 'https://patents.google.com/?q=' + encodeURIComponent(q) + '&country=US&type=DESIGN';
  await page.goto(url, { timeout: 60000, waitUntil: 'domcontentloaded' })
    .catch(e => console.log('nav', q, e.message.slice(0, 50)));
  await page.waitForTimeout(3000);
  const s = await page.snapshot({ scope: 'full_page' });
  const count = (s.match(/About\s+([\d,]+)\s+results/) || [])[1] || '?';
  const nums = [...s.matchAll(/name="(D\d{5,6}S?\d?)"/g)].map(m => m[1]);
  console.log('=== ' + q + ' | 命中 ' + count + ' | ' + nums.slice(0, 12).join(','));
}
```

**读结果**：命中数几十到几百 = 词太宽泛，加限定词；命中 0 = 换同义词；页面变空 = 被限流，放慢或稍后重试。

---

## 模板 B · 专利状态核实（必做）

用途：Step 3，逐个打开专利页，只认官方状态标签。

```js
const task = await taskSpace(5);
const page = task.page("p1");
const nums = ['USD587314S1', 'USD709337S1'];  // 换成模板 A 查到的号

for (const num of nums) {
  await page.goto('https://patents.google.com/patent/' + num + '/en',
    { timeout: 60000, waitUntil: 'domcontentloaded' }).catch(() => {});
  await page.waitForTimeout(1500);
  const r = await page.evaluate(() => {
    const txt = document.body.innerText || '';
    const title = document.querySelector('meta[name="DC.title"]')?.content
      || txt.slice(0, 120).split('\n')[0];
    const status = /Expired - Lifetime/.test(txt) ? 'EXPIRED'
      : (/Active/.test(txt) ? 'ACTIVE' : '?');
    const assignee = document.querySelector('meta[name="DC.contributor"]')?.content || '';
    return { title: title.slice(0, 90), status, assignee };
  }).catch(e => ({ err: e.message.slice(0, 50) }));
  console.log(num, JSON.stringify(r));
}
```

**判定**：`EXPIRED` → 在先设计提示，不是现行风险；`ACTIVE` → 列为风险项，重点看是否同款。**第三方工具标记的"有效"一律不采信**。

---

## 模板 C · 商标排查 + WIPO 交叉验证

用途：Step 4。商标站点可渲染，但输入框 selector 每次可能变，先看快照再操作。

```js
const task = await taskSpace("商标与WIPO", { profileId: PROFILE_ID });

// --- 商标：USPTO tmsearch ---
const p1 = task.page("p1");
await p1.goto('https://tmsearch.uspto.gov/search/search-information',
  { timeout: 60000, waitUntil: 'domcontentloaded' }).catch(() => {});
await p1.waitForTimeout(3000);
console.log('TM URL', await p1.url());
console.log((await p1.snapshot({ scope: 'full_page' })).slice(0, 5000));
// 从语义树里找商标检索输入框 ref，再 page.fill + 点击 Search

// --- WIPO 外观库交叉验证 ---
const p2 = await task.newPage();
await p2.goto('https://designdb.wipo.int/designdb/en/',
  { timeout: 60000, waitUntil: 'domcontentloaded' }).catch(() => {});
await p2.waitForTimeout(3000);
await p2.fill('#PROD_input', '<产品词>').catch(e => console.log('fill', e.message.slice(0, 50)));
const s = await p2.snapshot({ scope: 'full_page' });
const btn = s.match(/button \[ref=(\d+), loc=role:button\[name="search"\]\]/);
if (btn) {
  await p2.click('ref=' + btn[1]).catch(() => {});
  await p2.waitForTimeout(6000);
}
console.log((await p2.snapshot({ scope: 'full_page' })).slice(0, 5000));
```

---

## 模板 D · 以图搜图组合（百度识图 → Google Lens）

用途：辅助拿产品名和视觉近似商品。**拿到的是商品图，不是专利登记**，必须回模板 A/B 查登记。

```js
const task = await taskSpace("以图搜图", { profileId: PROFILE_ID });
const page = task.page("p1");

// 第一步：百度识图上传本地图，拿公网 URL
await page.goto('https://graph.baidu.com/pcpage/index?tpl_from=pc',
  { timeout: 60000, waitUntil: 'domcontentloaded' }).catch(() => {});
await page.waitForTimeout(3500);
await page.setInputFiles('input.general-upload-file',
  ['<产品白底图绝对路径>']).catch(e => console.log('setInput', e.message.slice(0, 70)));
await page.waitForTimeout(7000);
const urls = await page.evaluate(() => [...document.querySelectorAll('img')]
  .map(x => x.src).filter(x => /mms\d?\.baidu/.test(x)).slice(0, 8));
console.log('HOSTED', JSON.stringify(urls));

// 第二步：把公网 URL 喂给 Google Lens
const imgUrl = '<上一步输出的 URL>';
const lens = 'https://lens.google.com/uploadbyurl?url=' + encodeURIComponent(imgUrl) + '&hl=en';
const page2 = await task.newPage();
await page2.goto(lens, { timeout: 60000, waitUntil: 'domcontentloaded' }).catch(() => {});
await page2.waitForTimeout(8000);
console.log((await page2.snapshot({ scope: 'full_page' })).slice(0, 6000));
```

**坑**：必须用**纯白底主图**，别带场景或关联商品——实测 V 形手势图因关联了成人商品被 Lens 误判。即使跑通也只返回视觉近似商品，不是专利登记。

---

## 收尾

```js
const task = await taskSpace(<spaceId>);
await task.finish({ keep: [] });
console.log('finished');
```
