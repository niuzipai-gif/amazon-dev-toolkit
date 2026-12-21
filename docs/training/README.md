# 离线课堂

只给学员发 [练习](学员练习.md)。3 分钟读题，8 分钟核算，5 分钟互审，4 分钟核对 [讲师答案](讲师答案.md)。全程无需登录。优先看学员能否解释数据缺口和停止条件。

## 可选上机环节

在仓库根运行。Python 环境需要 lxml，回归测试还需 Node.js。先用 python --version 确认解释器可用。Windows 命中商店占位程序时改用已安装的 Python 绝对路径。讲师可提前用 python -m pip install lxml 准备独立环境。

```powershell
python skills/new-product-cluster-selection/scripts/score_clusters.py docs/training/cluster.example.json
python docs/training/demo.py
```

第一条应得到 4 个父体、3 个已知销量、已知小计 260、完整合计 null、待验证。第二条在新临时目录生成英国与欧盟的虚构 JSON 和 Word 文件，再回读校验。文件仅作教学，路径打印到终端。本练习不代表美国站飞书模板或欧盟正式交付已通过。

纠错题：直接将上架技能 references 下两份 *.example.json 交给 fill_template.py，观察 observed_path 缺失如何被拦截。它们是待补证据的空白输入。正式任务必须实际核实类目、关键词和价格，不允许从模拟样例复制证据。

## 课前复测

在仓库根运行 `python tests/check.py`。逐一运行每个带脚本的技能的单元测试、入口 YAML 与文档相对链接检查，并检查 Node 脚本语法。需要 PyYAML、lxml 和 Node.js。全部完成后再分发同一个提交的压缩包。
