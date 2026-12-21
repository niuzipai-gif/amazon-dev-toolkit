import {loadJob, target} from "./guard.mjs";
const job = await loadJob();
const url = target(job);
const task = await createTaskSpace(job.space, {profileId:job.profileId});
const p = task.page("p1");
await p.goto(url);
if (await p.url() !== url) throw new Error("页面不匹配，检查权限和登录状态");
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
    details_html: details ? details.innerHTML : null,
    details_tag: details ? details.tagName + "|" + details.getAttribute("contenteditable") : null,
    variants_json: vj ? vj.value : null,
    imgs: Array.from({ length: 10 }, (_, i) => g("img_" + (i + 1)))
  };
});
console.log(JSON.stringify(d, null, 2));
