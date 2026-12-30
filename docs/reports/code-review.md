# 代码分析与交叉复核 · 批量操作范围偏差

[下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/code-review.html) · [复核指令与记录模板](../../skills/qa-cycle/references/cross-review.md) · [返回首页](../../README.md)

[![列表查询和批量操作在筛选条件处理上的差异，附整轮审查的统计结果](images/code-analysis.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/code-analysis.png)

## 从静态发现到缺陷复现

三个子 Agent 在同一代码范围独立审查，另外三个子 Agent 在新上下文里逐项复核。本轮有 43 条意见达到至少两票确认的门槛。按触发条件与可观测结果归并后，共得到 19 类风险。这里选取一例已复现并完成回归的筛选问题。

**关键判断**　列表显示正确，只能证明查询路径处理了筛选条件。批量操作会重新取数，因此需要沿第二条路径检查所选编号是否仍然生效。

**对照设计**　选取除编号外、其他筛选条件均匹配的两条记录。只选择 A，保留 B 作为对照。提交后分别核对目标记录与对照记录的状态，再按业务编号核对接收端回执。

[![复核依据和验证动作，含修复前、修复后和重复提交三组实测结果](images/code-review.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/code-review.png)

## 保留为回归用例的三个断言

| 检查对象 | 验证方式 | 失败条件 |
| --- | --- | --- |
| 目标记录 | 确认每类预期回执均已送达 | 缺少回执或收到重复回执 |
| 对照记录 | 比较提交前后的状态与回执数 | 未选中的记录被处理 |
| 重复提交 | 固定筛选条件，重新提交并按原业务编号核对 | 相同业务产生额外回执 |

> 这是独立的代码分析案例，与[网页功能首测报告](task-filter.md)来自不同需求。截图取自重新排版的脱敏报告。伪代码仅说明修复前的逻辑差异。修复后的结论来自页面与接收端实测，未独立核实部署提交号。
