// 01-open-read.mjs — 打开 ERP 编辑页，回读全部字段现值（填表前必做）
// 用法（Windows 用 ego-browser nodejs 执行，路径全正斜杠）：
//   ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/01-open-read.mjs')"
// 改 PRODUCT_ID 即可复用。诊断脚本，结束 keep:[] 不影响用户 Space。

const PRODUCT_ID = "{{示例产品ID}}"; // TODO 改成目标产品 id
const task = await taskSpace("erp-open-read-" + PRODUCT_ID, { profileId: "{{你的ego档案ID}}" });
const p = await task.newPage();
await p.goto("http://{{你的公司ERP地址}}/dev/product/" + PRODUCT_ID + "/edit", { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(3500);

const d = await p.evaluate(() => {
  const g = (n) => (document.querySelector('[name="' + n + '"]')?.value ?? null);
  const names = [
    "amazon_sku", "title_cn", "title_en", "brand", "model", "material", "usage",
    "size_text", "colors_text", "style", "crowd", "origin_place", "age_range",
    "packaging_method", "spec_text", "item_no", "product_category",
    "sale_price_usd", "purchase_price_rmb", "purchase_requirement", "image_request",
    "comp_url_a", "comp_url_b", "comp_url_c", "comp_url_d", "comp_url_e",
    "supplier_info_json", "shop_info_json", "deepseek_analysis_text", "remark",
    "listing_title", "listing_bullets_text", "listing_description",
    "listing_keywords_text", "listing_aplus_json"
  ];
  const vals = {};
  for (const n of names) vals[n] = g(n);
  const details = document.getElementById("details_editor");
  const vj = document.getElementById("variants_json");
  return {
    vals,
    details_html: details ? details.innerHTML.slice(0, 300) : null,
    details_tag: details ? details.tagName + "|" + details.getAttribute("contenteditable") : null,
    variants_json: vj ? vj.value : null,
    imgs: Array.from({ length: 10 }, (_, i) => g("img_" + (i + 1)))
  };
});
console.log(JSON.stringify(d, null, 2).slice(0, 12000));
await task.finish({ keep: [] });
