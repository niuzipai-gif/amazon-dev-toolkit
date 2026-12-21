import {loadJob, plan} from "./guard.mjs";
const job = await loadJob();
if (!["listing", "base"].includes(job.section)) throw new Error("请指定 section");
const {url, changes} = plan(job, job.section);
const task = await useTaskSpace(job.space);
const result = await task.newPage();
await result.goto(url);
const wrong = await result.evaluate(({url,changes}) => {
  if (location.href !== url) throw new Error("重读产品页不匹配");
  return changes.filter(row => {
    const found = document.querySelectorAll('[name="' + row.field + '"]');
    return found.length !== 1 || found[0].value !== row.after;
  }).map(row => row.field);
}, {url, changes});
if (wrong.length) throw new Error("回读不一致，停止重试 " + wrong.join(", "));
console.log("指定字段已回读一致。请核对其余字段，下一轮留页", result.label);
