import assert from "node:assert/strict";
import {plan, onPage} from "./guard.mjs";
const job = {mode:"business", section:"base", space:"test", productId:"A1",
  profileId:"mock", baseUrl:"https://erp.example.invalid",
  changes:[{field:"material",before:"A",after:"B",source:"fixture"}]};
const preview = plan(job,"base");
assert.throws(() => plan({...job,mode:"training"},"base"));
assert.throws(() => plan({...job,action:"save"},"base"));
for (const patch of [{after:""}, {after:"{{示例}}"}, {field:"img_1"}, {field:"variants_json"}])
  assert.throws(() => plan({...job,changes:[{...job.changes[0],...patch}]},"base"));
assert.throws(() => plan({...job,section:"listing",changes:[{...job.changes[0],
  field:"listing_bullets_text",after:"Wrong"}]},"listing"));
const remarkJob = {...job, changes:[{field:"remark",before:"old",after:"给某负责人",source:"fixture"}]};
assert.throws(() => plan(remarkJob,"base"));
assert.equal(plan({...remarkJob,changes:[{...remarkJob.changes[0],
  after:"运营先看开发文档：https://example.feishu.cn/docx/abc"}]},"base").commit,false);
const save = plan({...job,action:"save",approvedPreview:preview.proof},"base");
globalThis.location = {href:preview.url};
let clicks = 0;
const form = {checkValidity:()=>true, querySelectorAll:()=>[{
  form,innerText:"保存",click:()=>clicks++
}]};
const field = {type:"text", value:"A", form, isConnected:true,dispatchEvent:()=>{}};
let note = "preserve";
globalThis.FormData = class extends Map {
  constructor(){ super([["material",field.value],["remark",note]]); }
};
globalThis.document = {querySelectorAll:()=>[]};
assert.throws(() => onPage(save));
document.querySelectorAll = () => [field];
assert.equal(onPage(preview),"preview");
assert.equal(field.value,"A");
field.value = "changed";
assert.throws(() => onPage(save));
field.value = "A";
field.dispatchEvent = () => {note="overwritten";};
assert.throws(() => onPage(save));
assert.equal(clicks,0);
field.value = "A";
note = "preserve";
field.dispatchEvent = () => {};
assert.equal(onPage(save),"requested");
assert.equal(clicks,1);
assert.equal(note,"preserve");
