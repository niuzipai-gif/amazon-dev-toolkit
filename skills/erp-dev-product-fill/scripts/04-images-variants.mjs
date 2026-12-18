// 04-images-variants.mjs — 图片槽位设置/清理 + 变体设置
// 用法：ego-browser nodejs -e "await import('file:///{{你的脚本工作目录}}/ego/04-images-variants.mjs')"
// 主图放槽位1，设计图放槽位2，其余清空。设 file 前先 clearImageSlot 清旧 URL。

const PRODUCT_ID = "{{示例产品ID}}";
const MAIN_IMG = "{{你的用户目录}}/Desktop/<素材目录>/高清放大.png";       // TODO 改成主图绝对路径
const DESIGN_IMG = "{{你的用户目录}}/Desktop/<素材目录>/设计图.png"; // TODO 改成设计图绝对路径

const task = await taskSpace("erp-images-" + PRODUCT_ID, { profileId: "{{你的ego档案ID}}" });
const p = await task.newPage();
await p.goto("http://{{你的公司ERP地址}}/dev/product/" + PRODUCT_ID + "/edit", { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(3500);

// 清所有槽位（含 1/2 旧 URL，避免覆盖新上传）
const cleared = await p.evaluate(() => {
  const r = [];
  for (let i = 1; i <= 10; i++) { try { clearImageSlot(i); r.push(i); } catch (e) {} }
  return r;
});
console.log("CLEARED", JSON.stringify(cleared));

// 上传：槽位1 主图、槽位2 设计图
await p.setInputFiles("#imgfile_1", [MAIN_IMG]);
await p.setInputFiles("#imgfile_2", [DESIGN_IMG]);
await p.waitForTimeout(1200);

// 变体（hidden input，替换不是追加）
const vjInfo = await p.evaluate(() => {
  const vj = document.getElementById("variants_json");
  if (!vj) return "MISS";
  vj.value = JSON.stringify([
    { sub_name: "{{示例产品名}}", sub_model: "{{示例产品名}}", sub_sku: "{{示例SKU英文名}}", sub_color: "{{示例配色}}" }
  ]);
  return vj.value;
});
console.log("VARIANTS", vjInfo);

const before = await p.evaluate(() => {
  const g = (n) => document.querySelector('[name="' + n + '"]')?.value || "";
  return {
    urls: Array.from({ length: 10 }, (_, i) => g("img_" + (i + 1))),
    files: Array.from({ length: 10 }, (_, i) => document.getElementById("imgfile_" + (i + 1))?.files?.length || 0)
  };
});
console.log("BEFORE_SAVE", JSON.stringify(before, null, 2));

await p.evaluate(() => { const b = [...document.querySelectorAll("button")].find(x => x.type === "submit" && /保存/.test(x.innerText || "")); if (b) b.click(); });
await p.waitForTimeout(3500);
await task.finish({ keep: [] });
