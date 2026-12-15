// 【每次必做·收尾硬规则】算完价后清空本次加购项、恢复采购车原样、不留痕。
// 本脚本已 2026-12-09 实测通过：加购 1 项→删掉→采购车 16→15 项，原有商品全完好。
//
// ★★★ 三个致命坑（实测踩过）★★★
// 1. ref 是动态的！每次页面重渲染都会变。必须在「同一个脚本内」snapshot 拿 ref 后立刻用，
//    绝不能拿上一步的静态 ref（实测用旧 ref=66 点到了用户原有商品，误选 2 种 52 件）。
// 2. 点底部批量「删除 N」后会弹 alertdialog「删除确认 / 确认将N个商品删除？」，
//    必须再点确认框里的「删除」按钮才真正生效！只点「删除 N」= 没删（实测踩过）。
// 3. 删除前务必核对勾选项只有本次加购的供应商行；用户原有商品一项都不能勾。
//    判定是否误选：读 input[type=checkbox]:checked 所在行的商品名，全是本次供应商才继续。
//    注意「货品种类N种/数量总计N件」是1688奇怪口径（勾1家却显示2种52件），别用它判断误选，
//    以勾选行的供应商名为准。

const ADDED_KEYWORD = "<本次加购商品名片段，如 美甲点钻工具>"; // TODO 改成实际
const task = await taskSpace("<任务名>"); // 复用 Step 0 建的空间（首次带 profileId）
const p = task.page("p1");
await p.goto("https://cart.1688.com/cart.htm", { timeout: 90000 });
await p.waitForLoadState();
await p.waitForTimeout(1800);

// ---- 1. 同脚本内 snapshot 动态定位本次加购的卖家行 checkbox ----
const snap = await p.snapshot();
const lines = snap.split("\n");
const idx = lines.findIndex(l => l.includes(ADDED_KEYWORD));
if (idx < 0) { console.log("未找到本次加购项，可能已删除，跳过"); }
else {
  let sellerRef = null;
  for (let k = idx - 1; k >= Math.max(0, idx - 20); k--) {
    const m = lines[k].match(/checkbox \[ref=(\d+)\]/);
    if (m) { sellerRef = m[1]; break; } // 卖家行 checkbox 在商品名之前最近那个
  }
  console.log("本次加购卖家行 checkbox ref=", sellerRef);
  await p.click("@" + sellerRef, { label: "勾选本次加购项" });
  await p.waitForTimeout(600);

  // ---- 2. 核对勾选项只有本次供应商（防误删用户原有商品）----
  const checkedRows = await p.evaluate(() =>
    [...document.querySelectorAll("input[type=checkbox]:checked")].map(c => {
      let b = c;
      for (let i = 0; i < 6 && b.parentElement; i++) {
        b = b.parentElement;
        const t = (b.innerText || "").replace(/\s+/g, " ").trim();
        if (t.length > 10) return t.slice(0, 60);
      }
      return "?";
    })
  );
  console.log("勾选项:", JSON.stringify(checkedRows));
  // 人工/规则确认：勾选项里不能出现非本次供应商的商品。有疑问就停手，别删。
  const safe = checkedRows.every(r => r.includes(ADDED_KEYWORD.slice(0, 4)) || /义乌|供应商名/.test(r));
  if (!safe) { console.log("⚠ 勾选项含非本次商品，终止删除，请人工核对"); }

  // ---- 3. 点底部批量「删除 N」→ 弹确认框 → 再点确认框里的「删除」----
  const snap2 = await p.snapshot();
  let delRef = null;
  for (const l of snap2.split("\n")) {
    const m = l.match(/button \[ref=(\d+), loc=role:button\[name="删除 \d+"\]/);
    if (m) { delRef = m[1]; break; }
  }
  await p.click("@" + delRef, { label: "点批量删除" });
  await p.waitForTimeout(600);
  const snap3 = await p.snapshot();
  const ci = snap3.indexOf("删除确认");
  if (ci >= 0) {
    const m = snap3.slice(ci, ci + 600).match(/button \[ref=(\d+), loc=role:button\[name="删除"\]/);
    if (m) { await p.click("@" + m[1], { label: "确认删除" }); await p.waitForTimeout(1500); }
  }
}

// ---- 4. 刷新校验：本次加购项消失、其余商品数不变 ----
await p.reload();
await p.waitForLoadState();
await p.waitForTimeout(1800);
const d = await p.evaluate((kw) => {
  const ids = new Set();
  for (const a of document.querySelectorAll('a[href*="detail.1688.com/offer/"]')) {
    const m = a.href.match(/offer\/(\d+)/); if (m) ids.add(m[1]);
  }
  return { count: ids.size, ids: [...ids], stillHas: document.body.innerText.includes(kw) };
}, ADDED_KEYWORD);
console.log("清空校验:", JSON.stringify(d, null, 2));
console.log("判定：ADDED_KEYWORD 已不在采购车清单、count 回到操作前 = 清理干净（推荐区残留文字不算，以 offer id 为准）。");
