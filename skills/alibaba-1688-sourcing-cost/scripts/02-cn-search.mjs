// 用法：改 KEYWORD（中文直接写，不要 URL 编码）后放到 ego 工作目录执行
const KEYWORD = "<中文关键词>";
const task = await useTaskSpace("<任务名>");
const p = task.page("p1");
await p.goto("https://s.1688.com/selloffer/offer_search.htm", { timeout: 90000 });
await p.fill("input#alisearch-input", KEYWORD);
const readback = await p.evaluate(() => document.querySelector("input#alisearch-input")?.value || "");
console.log("回读确认:", readback, "| 中文正确:", readback === KEYWORD);
if (readback !== KEYWORD) throw new Error("中文搜索词回读不一致");
await p.keyboard.press("Enter");
await p.waitForSelector('a[href*="detail.1688.com/offer/"]', {timeout: 15000});
const cards = await p.evaluate(() => {
  const out = [], seen = new Set();
  for (const a of [...document.querySelectorAll('a[href*="detail.1688.com/offer/"]')]) {
    const m = a.href.match(/offer\/(\d+)/);
    if (!m || seen.has(m[1])) continue;
    let box = a, found = null;
    for (let i = 0; i < 6 && box.parentElement; i++) {
      box = box.parentElement;
      const t = (box.innerText || "").trim();
      if (t.length > 40 && t.length < 400 && /¥/.test(t)) { found = t; break; }
    }
    if (!found) continue;
    seen.add(m[1]);
    const flat = found.replace(/\s+/g, " ");
    // 起批量线索：1688 搜索卡片多数不带起批量，抓不到就如实留空，进详情页看
    const moq = (flat.match(/\d+\s*件起批|一件起批|一件代发|混批|\d+\s*(个|支|包)起批/) || [""])[0];
    // 价格正则要容忍「¥ 1 . 61」被空格拆开的情况（1688 金额拆成多个文本节点）
    const pm = flat.match(/¥\s*(\d+)\s*\.?\s*(\d*)|\b(\d+)\s*\.\s*(\d+)/);
    const price = pm ? "¥" + (pm[1] || pm[3]) + (pm[2] || pm[4] ? "." + (pm[2] || pm[4]) : "") : "";
    out.push({
      id: m[1],
      title: (a.innerText || "").replace(/\s+/g, " ").trim().slice(0, 60),
      price,
      moqHint: moq // 多数卡片为空，起批量以详情页为准
    });
  }
  return out;
});
// 按起价数值升序排，便于先看便宜的；起价仅作粗筛，实价必须进详情页核
cards.sort((a, b) => parseFloat((a.price || "").replace(/[^\d.]/g, "")) - parseFloat((b.price || "").replace(/[^\d.]/g, "")));
console.log("候选数:", cards.length);
console.log("CARDS(按起价升序，取前20):", JSON.stringify(cards.slice(0, 20), null, 2));
console.log("提示：每个配件至少看3-5家候选，优先 moqHint 含「1件起批/一件代发/混批」的；再进详情页核登录态实价，选最便宜且能小批量起批的。");
