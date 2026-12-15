// 用法：在采购车页面执行；把 KEYS 改成这套产品的 SKU 名片段，逐项核对是否齐全
const KEYS = ["<SKU名片段1>", "<SKU名片段2>"];
const N = 50; // 本次测算套数
const task = await taskSpace("<任务名>");
const p = task.page("p1");
await p.goto("https://cart.1688.com/cart.htm", { timeout: 90000 });
await p.waitForLoadState();
await p.waitForTimeout(1500);
const snap = await p.snapshot();
console.log("购物车语义树（找数量框 ref）：\n", snap.slice(0, 3000));
const d = await p.evaluate((keys) => {
  const body = document.body.innerText, out = [];
  for (const k of keys) {
    const i = body.indexOf(k);
    out.push({ key: k, found: i >= 0, seg: i < 0 ? "" : body.slice(i, i + 220).replace(/\s+/g, " ") });
  }
  return out;
}, KEYS);
console.log("ROWS:", JSON.stringify(d, null, 2));
console.log("提示：数量框用 page.fill('@<ref>', String(N)) + Enter 改；改完重新 evaluate 读小计。");
