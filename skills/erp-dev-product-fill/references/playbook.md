# ERP 操作说明

## 离线训练

使用练习给出的原值，手工列差异即可。不运行浏览器脚本。旧版脚本请整目录换新，切勿混用。

## 正式业务

使用已获授权的个人登录态，运行 ego-browser skill 核对本机 API。复制整个 scripts 到仓库外的独立任务目录，旁置 UTF-8 无 BOM 的 job.local.json。以下为无效示意值，不能直接提交。地址填写带协议的完整站点根地址，产品编号以实际页面为准。一个任务只处理一个产品、一组字段。

```json
{
  "mode": "training",
  "baseUrl": "https://erp.example.invalid",
  "productId": "{{示例产品ID}}",
  "space": "{{独立任务名}}",
  "profileId": "{{你的ego档案ID}}",
  "section": "base",
  "action": "preview",
  "changes": [
    {"field":"material","before":"{{现场原值}}","after":"{{已核实材质}}","source":"{{定稿出处}}"}
  ]
}
```

1. 确认正式业务后，使用本机配置中的 business 模式和实际地址、档案、产品。不得自行升级模式。在 ego 环境中逐轮 import 任务副本中的脚本，例如 `ego-browser nodejs -e "await import('file:///C:/work/task/01-open-read.mjs')"`。01 建独立空间并读取 p1。先检查实际页面的账号、表单、产品和权限。不得使用他人的空间。
2. 按原值填写 before。基础字段用 section=base 和 02，文案用 section=listing 和 03。只列此次变动项，写明来源。默认 preview 不触发表单事件。错误或旧值变化即停，重新读取，不修改校验来强行提交。
3. 展示差异清单。仅在用户明确授权保存这份差异后，将本次返回的 approvedPreview 原样写进本地 JSON，再把 action 改为 save，执行同一个入口一次。该字符串只绑定内容，无法替代人工授权。项目禁止写入时不执行。本机文件和日志含内部资料，禁止提交。保存请求不代表成功。
4. 等服务器返回明确结果，运行 05 在同一空间独立重读。比对目标及原有备注、图片和变体。有冲突或结果不明停止，报告具体字段。**若本次要改 `remark`**：编辑页点「保存」会被「备注（全流程同步）」回退旧值；应改用阶段列表页内联备注（`textarea.noteInput[data-id=<id>][data-field=remark]`）或页面内 `POST /dev/api/note/<产品id>`（FormData：`field=remark`、`value=<完整备注>`），返回 `{"ok":true}` 后重新打开编辑页回读。备注只写 `运营先看开发文档：<开发文档链接>` 并置顶，不写接收人姓名，其他内容能简化就简化；产品详情第一行也放同一句。新一轮执行 `const task = await useTaskSpace("本任务名"); await task.finish({keep:["实际结果页标签"]})`。将 action 复位到 preview 并移除 approvedPreview，避免复用。
5. 若系统存在自动保存、后台改写、同时编辑或字段联动，先在测试环境验证。无法保证只更新目标字段时只交差异清单。
