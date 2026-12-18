// 03-listing-bilingual.mjs — Listing 中英对照填入（标题/五点/描述/关键词）+ 校验
// 用法：ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/03-listing-bilingual.mjs')"
// 格式：标题/五点/描述每项英文底下回车加括号中文；关键词每行 英文（中文）（月搜 X｜涨 Y%）
// 硬约束：中文里禁用英文双引号 " 和 &（保存后变 &quot; / &amp;）

const PRODUCT_ID = "{{示例产品ID}}";
const task = await taskSpace("erp-listing-" + PRODUCT_ID, { profileId: "{{你的ego档案ID}}" });
const p = await task.newPage();
await p.goto("http://{{你的公司ERP地址}}/dev/product/" + PRODUCT_ID + "/edit", { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(3500);

// ========== 按上架文档/开发文档改这里 ==========
const title = [
  "{{英文标题，按上架文档}}",
  "（{{中文翻译}}）"
].join("\n");

const bullets = [
  "{{卖点1 大写}}: {{英文说明}}\n（{{中文翻译}}）",
  "{{卖点2 大写}}: {{英文说明}}\n（{{中文翻译}}）",
  "{{卖点3 大写}}: {{英文说明}}\n（{{中文翻译}}）",
  "{{卖点4 大写}}: {{英文说明}}\n（{{中文翻译}}）",
  "{{卖点5 大写}}: {{英文说明}}\n（{{中文翻译}}）"
].join("\n\n");

const desc = [
  "{{描述第1段英文}}\n（{{中文翻译}}）",
  "{{描述第2段英文}}\n（{{中文翻译}}）"
].join("\n\n");

const kw = [
  "{{关键词1}}（{{中文}}）（月搜 {{X}}｜涨 {{Y}}%）",
  "{{关键词2}}（{{中文}}）（月搜 {{X}}｜涨 {{Y}}%）"
  // …按开发文档里卖家精灵实测的词逐行补齐，通常 8 行
].join("\n");
// =====================================

const r = await p.evaluate((v) => {
  const set = (n, val) => {
    const e = document.querySelector('[name="' + n + '"]');
    if (!e) return "MISS:" + n;
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set.call(e, String(val));
    e.dispatchEvent(new Event("input", { bubbles: true }));
    e.dispatchEvent(new Event("change", { bubbles: true }));
    return "ok";
  };
  return {
    title: set("listing_title", v.title),
    bullets: set("listing_bullets_text", v.bullets),
    desc: set("listing_description", v.desc),
    kw: set("listing_keywords_text", v.kw)
  };
}, { title, bullets, desc, kw });
console.log("SET", JSON.stringify(r));

// 保存前自检：中文存在、关键词行数、无 HTML 实体乱码
console.log("PRECHECK", JSON.stringify(await p.evaluate(() => {
  const g = (n) => document.querySelector('[name="' + n + '"]')?.value || "";
  const t = g("listing_title"), b = g("listing_bullets_text"), de = g("listing_description"), k = g("listing_keywords_text");
  return {
    cnTitle: /（/.test(t), cnBullets: (b.match(/（/g) || []).length, cnDesc: (de.match(/（/g) || []).length,
    kwLines: k.split("\n").length,
    hasData: /月搜/.test(k),
    badQuote: /&amp;|&quot;/.test(t + b + de + k)
  };
})));

await p.evaluate(() => { const b = [...document.querySelectorAll("button")].find(x => x.type === "submit" && /保存/.test(x.innerText || "")); if (b) b.click(); });
await p.waitForTimeout(3500);
await task.finish({ keep: [] });
