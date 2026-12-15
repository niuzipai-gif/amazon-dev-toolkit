// 用法：改 OFFER_ID 后放到 <EGO_WORK_DIR>/<任务名>-<日期>/ 执行
// ego-browser nodejs -e "await import('file:///<EGO_WORK_DIR>/<任务名>/01-open-offer.mjs')"
const OFFER_ID = "<offerId>";
const PROFILE_ID = "<PROFILE_ID>"; // 先 await profiles() 按名字找到已登录 1688 的资料 id
const task = await taskSpace("<任务名>", { profileId: PROFILE_ID });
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
