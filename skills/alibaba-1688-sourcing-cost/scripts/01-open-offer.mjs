// 用法：改 OFFER_ID 后放到 {{你的脚本工作目录}}/ego/<任务名>-<日期>/ 执行
// ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/<任务名>/01-open-offer.mjs')"
const OFFER_ID = "<offerId>";
const task = await taskSpace("<任务名>", { profileId: "{{你的ego档案ID}}" });
const p = task.page("p1");
await p.goto(`https://detail.1688.com/offer/${OFFER_ID}.html`, { timeout: 90000 });
await p.waitForLoadState();
const info = await p.evaluate(() => {
  const lines = document.body.innerText.split("\n").map(s => s.trim()).filter(Boolean);
  return { priceLines: lines.filter(l => /¥|元|件|套|格|颗|胶水|镊子|笔|阶梯|起批|色/.test(l)).slice(0, 140) };
});
console.log("URL:", await p.url());
console.log("PRICE_INFO:", JSON.stringify(info, null, 2));
console.log("SNAP:\n", await p.snapshot());
