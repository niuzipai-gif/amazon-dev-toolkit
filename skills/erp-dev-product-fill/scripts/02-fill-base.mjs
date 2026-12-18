// 02-fill-base.mjs — 基础字段 + 供应商/店铺/分析 + 产品详情 + 变体 批量填入并保存
// 用法：ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/02-fill-base.mjs')"
// 只改 PRODUCT_ID 和 V 对象的值。供应商/店铺/分析一律纯文本，不要 JSON。
// ⚠️ 填入前先跑 01-open-read.mjs 回读现值，尺寸/SKU/售价以页面现值为准。

const PRODUCT_ID = "{{示例产品ID}}";
const task = await taskSpace("erp-fill-base-" + PRODUCT_ID, { profileId: "{{你的ego档案ID}}" });
const p = await task.newPage();
await p.goto("http://{{你的公司ERP地址}}/dev/product/" + PRODUCT_ID + "/edit", { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(3500);

// ========== 按实际产品改这里 ==========
const V = {
  amazon_sku: "{{示例SKU英文名}}",
  title_cn: "{{示例产品名}}",
  title_en: "{{示例英文品名}}",
  brand: "{{店铺C}}",
  model: "{{示例产品名}}",
  material: "塑料",
  usage: "{{示例用途}}",
  size_text: "{{正确尺寸}}cm",          // 回读确认，别用记忆旧值
  colors_text: "黑色",
  style: "{{示例风格}}",
  crowd: "青年(15-35岁)",
  origin_place: "{{示例产地}}",
  age_range: "14岁以上",
  packaging_method: "纸箱",            // 盒类产品用纸箱不是 OPP 袋
  spec_text: "{{示例规格}}",
  item_no: "{{示例货号}}",
  product_category: "其他益智玩具",
  sale_price_usd: "{{示例售价}}",
  comp_url_a: "https://www.amazon.com/dp/{{示例竞品ASIN_1}}",
  comp_url_b: "https://www.amazon.com/dp/{{示例竞品ASIN_2}}",
  comp_url_c: "https://www.amazon.com/dp/{{示例竞品ASIN_3}}",
  comp_url_d: "https://www.amazon.com/dp/{{示例竞品ASIN_4}}",
  comp_url_e: "https://www.amazon.com/dp/{{示例竞品ASIN_5}}",
  // 纯文本，写给人看
  supplier_info_json: "供应商：{{示例供应商名}}\n1688链接：https://detail.1688.com/offer/{{示例offerID}}.html",
  shop_info_json: "站点：Amazon US\n账号：{{店铺C}}（玩具店）\n售价：{{示例售价}}",
  deepseek_analysis_text: "{{示例分析逻辑}}。\n核心词 {{示例核心词}} 2026-11 月搜 {{示例月搜}}（卖家精灵）。差异点={{示例产品质感}}，走质感溢价。\n\n参考竞品：\n1) {{示例竞品ASIN_1}}  https://www.amazon.com/dp/{{示例竞品ASIN_1}}\n   {{示例价格}}｜{{示例评分}}｜{{示例销量区间}}，本品主对标。\n2) {{示例竞品ASIN_2}}  https://www.amazon.com/dp/{{示例竞品ASIN_2}}\n   {{示例价格}}｜{{示例销量区间}}，低价锚点。",
  //    remark 非必写：按你的岗位/公司流程决定。需要标注接收人时按你们的方式写；不需要就留空或写开发结论。
  //    示例值仅为占位格式演示，使用前打开 ERP 看现状并替换。
  remark: "",  // TODO 按你的岗位/公司流程填写；不需要留空即可
  image_request: "按我提供的图片制作。"
};
// purchase_price_rmb / purchase_requirement 写不进（权限/同步），不在这里填。
const DETAILS_HTML = "<p>{{示例产品名}}｜{{一句话卖点}}</p><p>玩法：{{怎么用}}</p><p>规格：约 {{正确尺寸}} cm。</p><p>打样要求：{{打样与大货要求}}</p>";
const VARIANTS = [
  { sub_name: "{{示例产品名}}", sub_model: "{{示例产品名}}", sub_sku: "{{示例SKU英文名}}", sub_color: "{{示例配色}}" }
];
// =====================================

const res = await p.evaluate((vals, detailsHtml, variants) => {
  const set = (n, v) => {
    const e = document.querySelector('[name="' + n + '"]');
    if (!e) return "MISS:" + n;
    const proto = e.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(e, String(v));
    e.dispatchEvent(new Event("input", { bubbles: true }));
    e.dispatchEvent(new Event("change", { bubbles: true }));
    return "ok";
  };
  const out = {};
  for (const k in vals) out[k] = set(k, vals[k]);
  const d = document.getElementById("details_editor");
  if (d) { d.innerHTML = detailsHtml; d.dispatchEvent(new Event("input", { bubbles: true })); out.details = "ok"; }
  else out.details = "MISS";
  const vj = document.getElementById("variants_json");
  if (vj) { vj.value = JSON.stringify(variants); out.variants = variants.length; }
  else out.variants = "MISS";
  return out;
}, V, DETAILS_HTML, VARIANTS);
console.log("FILL:", JSON.stringify(res).slice(0, 900));

await p.evaluate(() => { const b = [...document.querySelectorAll("button")].find(x => x.type === "submit" && /保存/.test(x.innerText || "")); if (b) b.click(); });
await p.waitForTimeout(3500);
console.log("SAVED URL:", await p.url());
await task.finish({ keep: [] }); // 诊断步骤 keep 空；最终收尾用 05 脚本 keep p1
