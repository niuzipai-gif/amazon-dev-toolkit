// Use a job file outside the repository. No live action is the default.
const baseFields = new Set([
  "amazon_sku",
  "title_cn",
  "title_en",
  "brand",
  "model",
  "material",
  "usage",
  "size_text",
  "colors_text",
  "style",
  "crowd",
  "origin_place",
  "age_range",
  "packaging_method",
  "spec_text",
  "item_no",
  "product_category",
  "sale_price_usd",
  "image_request",
  "comp_url_a",
  "comp_url_b",
  "comp_url_c",
  "comp_url_d",
  "comp_url_e",
  "supplier_info_json",
  "shop_info_json",
  "deepseek_analysis_text",
  "remark"
]);
const listingFields = new Set(["listing_title", "listing_bullets_text",
  "listing_description", "listing_keywords_text"]);

function requireValue(value, label) {
  if (typeof value !== "string" || !value.trim() ||
      /[{][{]|[}][}]|<[^>]+>|待确认|待补充|TODO|示例/.test(value)) {
    throw new Error("缺少有效值 " + label);
  }
}

export function target(job) {
  if (job.mode !== "business") throw new Error("培训模式不连接 ERP");
  for (const k of ["baseUrl", "space", "productId", "profileId"]) requireValue(job[k], k);
  const base = new URL(job.baseUrl);
  if (!/^https?:$/.test(base.protocol) || base.username || base.password ||
      ![base.origin, base.origin + "/"].includes(job.baseUrl) ||
      !/^[a-zA-Z0-9_-]+$/.test(job.productId)) throw new Error("检查 ERP 地址或产品 ID");
  return base.origin + "/dev/product/" + job.productId + "/edit";
}

export function plan(job, section) {
  const url = target(job);
  if (job.section !== section) throw new Error("字段组不匹配");
  const allowed = section === "listing" ? listingFields : baseFields;
  if (!Array.isArray(job.changes) || !job.changes.length) throw new Error("无变更");
  const seen = new Set();
  for (const row of job.changes) {
    if (!allowed.has(row.field) || seen.has(row.field) || typeof row.before !== "string")
      throw new Error("未允许、重复或未回读的字段");
    seen.add(row.field);
    requireValue(row.after, row.field);
    requireValue(row.source, "证据");
    if (row.before === row.after || /&amp;|&quot;/.test(row.after)) throw new Error("重复或转义异常");
    if (row.field === "sale_price_usd" && !/^\d+(\.\d{1,2})?$/.test(row.after))
      throw new Error("价格格式错误");
    if (row.field === "sale_price_usd" && !(Number(row.after) > 0)) throw new Error("售价须为正");
    if (row.field === "remark" &&
        !/^运营先看开发文档：https?:\/\/\S+/.test(row.after.trim()))
      throw new Error("备注须以「运营先看开发文档：<开发文档链接>」开头，且不写接收人姓名");
    if (section === "listing") {
      const lines = row.after.trim().split(/\r?\n/).filter(x => x.trim());
      const pairs = row.after.match(/（[^）]*[\u3400-\u9fff][^）]*）/g) || [];
      if (!pairs.length || !/[A-Za-z]/.test(row.after) ||
          (row.field === "listing_bullets_text" && pairs.length !== 5) ||
          (row.field === "listing_keywords_text" && (lines.length < 8 || lines.length > 15 ||
           lines.some(x => !/[A-Za-z].*（.*[\u3400-\u9fff].*）.*月搜\s*[1-9]/.test(x)))))
        throw new Error("中英对照、五点或关键词证据不完整");
    }
  }
  const commit = job.action === "save";
  const proof = JSON.stringify([url, job.space, job.profileId, section, job.changes]);
  if (commit && job.approvedPreview !== proof) throw new Error("缺少本次差异清单确认");
  return {url, changes:job.changes, commit, proof};
}

// Serialized by ego. Keep every DOM dependency inside this function.
export function onPage({url, changes, commit}) {
  if (location.href !== url) throw new Error("产品页不匹配");
  const entries = changes.map(row => {
    const list = document.querySelectorAll('[name="' + row.field + '"]');
    const e = list[0];
    if (list.length !== 1 || !e.form || e.disabled || e.readOnly ||
        !["text", "textarea", "number", "url", "search"].includes(e.type) ||
        e.value !== row.before) throw new Error("字段缺失、冲突、不可写或原值已变 " + row.field);
    return {e,row};
  });
  const form = entries[0].e.form;
  if (!entries.every(({e}) => e.form === form)) throw new Error("跨表单");
  if (!commit) return "preview";
  const buttons = [...form.querySelectorAll('button[type=submit]')]
    .filter(b => b.innerText.trim() === "保存" && !b.disabled);
  if (buttons.length !== 1 || buttons[0].form !== form) throw new Error("保存按钮不唯一");
  const untouched = () => JSON.stringify([...new FormData(form)].filter(([k]) =>
    !changes.some(row => row.field === k)).map(([k,v]) =>
    [k, typeof v === "string" ? v : [v.name, v.size, v.lastModified]]));
  const before = untouched();
  for (const {e,row} of entries) {
    e.value = row.after;
    for (const event of ["input", "change"]) e.dispatchEvent(new Event(event, {bubbles:true}));
  }
  if (!form.checkValidity() || location.href !== url || before !== untouched() ||
      entries.some(({e,row}) => !e.isConnected || e.value !== row.after || e.form !== form ||
      e.disabled || e.readOnly || new FormData(form).get(row.field) !== row.after))
    throw new Error("回读异常，未提交。放弃页内改动并重新读取");
  buttons[0].click();
  return "requested";
}

export async function run(job, section) {
  const request = plan(job, section);
  const task = await useTaskSpace(job.space);
  const page = task.page("p1");
  const state = await page.evaluate(onPage, request);
  console.log(state === "preview" ? JSON.stringify({changes:request.changes, approvedPreview:request.proof}, null, 2)
    : "仅已请求保存。检查服务器结果，独立重读后才能报告成功，禁止重复点击");
}

export async function loadJob() {
  const fs = await import("node:fs/promises");
  return JSON.parse(await fs.readFile(new URL("./job.local.json", import.meta.url), "utf8"));
}
