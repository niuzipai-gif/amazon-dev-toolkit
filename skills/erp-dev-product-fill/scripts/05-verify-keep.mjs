// 05-verify-keep.mjs — 保存后 reload 逐字段回读核对 + 留页给用户（最终收尾必用）
// 用法：ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/05-verify-keep.mjs')"
// ⚠️ 收尾规矩：finish({ keep: ["p1"] }) 把 ERP 页留给用户，禁止 keep: []

const PRODUCT_ID = "{{示例产品ID}}";
const SPACE_ID = 25; // 留页给用户后，页面所在 Space id（按实际改）

// 复用已交还用户的 Space（三种身份判断，见 playbook 一）
const entry = (await listTaskSpaces()).find(s => s.id === SPACE_ID);
let task;
if (!entry) task = await taskSpace("erp-verify-" + PRODUCT_ID, { profileId: "{{你的ego档案ID}}" });
else if (entry.ownership === "user") task = await claimTaskSpace(SPACE_ID);
else if (entry.ownership === "agentDelegatedToUser") task = await takeOverTaskSpace(SPACE_ID);
else task = await taskSpace(SPACE_ID);

let p = (await task.pages())[0] || await task.adopt((await task.tabs())[0].page);
await p.goto("http://{{你的公司ERP地址}}/dev/product/" + PRODUCT_ID + "/edit", { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(3500);

const v = await p.evaluate(() => {
  const g = (n) => document.querySelector('[name="' + n + '"]')?.value || "";
  const t = g("listing_title"), b = g("listing_bullets_text"), de = g("listing_description"), k = g("listing_keywords_text");
  return {
    url: location.href,
    size: g("size_text"),
    sku: g("amazon_sku"),
    brand: g("brand"),
    salePrice: g("sale_price_usd"),
    // Listing 校验
    cnTitle: /（/.test(t),
    cnBulletCount: (b.match(/（/g) || []).length,
    cnDescCount: (de.match(/（/g) || []).length,
    kwLines: k.split("\n").length,
    kwHasData: /月搜/.test(k),
    badEntity: /&amp;|&quot;/.test(t + b + de + k),
    oldSizeResidue: /15\s*\*\s*8\s*\*\s*5|15\s*x\s*8\s*x\s*5/.test(b + de),
    // 纯文本字段校验（不该有 JSON 转义乱码）
    supplierIsText: !/&quot;|"供应商"/.test(g("supplier_info_json")),
    analysisHasLinks: (g("deepseek_analysis_text").match(/amazon\.com\/dp\//g) || []).length,
    // 备注 remark 按岗位/公司流程决定（非必写）；若写了内容，回读确认仍在、没被 AI 摘要冲掉
    remark: g("remark"),
    remarkHasOwner: !!g("remark").trim(),
    // 图片
    img1: g("img_1").slice(-40), img2: g("img_2").slice(-40),
    img3to10Empty: Array.from({ length: 8 }, (_, i) => g("img_" + (i + 3))).every(x => !x),
    makeReq: g("image_request")
  };
});
console.log("VERIFY", JSON.stringify(v, null, 2));

// ⚠️ 硬规矩：留页给用户，禁止 keep:[]
await task.finish({ keep: ["p1"] });
console.log("KEPT p1 for user");
