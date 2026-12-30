# QA Agent Workflow

**基于 Codex Skills 与多 Agent 协作的 AI 测试工作流**

[网页测试报告](docs/reports/task-filter.md) · [代码分析与修复回归](docs/reports/code-review.md) · [多 Agent 复核模板](skills/qa-cycle/references/cross-review.md) · [项目接入指南](docs/usage.md)

## 网页功能测试报告

[查看用例与缺陷截图](docs/reports/task-filter.md) · [阅读完整报告](docs/reports/task-filter.md#验收范围) · [下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/task-filter.html)

[![报告首页与验收范围，11 项已判定，8 项通过，3 项失败](docs/reports/images/task-filter-overview.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-overview.png)

## 缺陷复现与复测建议

[![缺陷 B03，跨页跳转丢失筛选条件的复现步骤、预期与实际结果、复测建议](docs/reports/images/task-filter-defect.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-defect.png)

## 代码分析与交叉复核案例

[查看复核证据与修复前后对照](docs/reports/code-review.md#从静态发现到缺陷复现) · [下载代码分析报告](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/code-review.html)

[![代码分析与交叉复核案例，列表只选中一条记录，批量操作为什么处理了两条](docs/reports/images/code-analysis.png)](docs/reports/code-review.md)

## 核心能力

从需求评审到版本验收，围绕同一条需求组织测试工作。先将验收条件与代码变更逐项对照，找出遗漏的测试场景。再用业务编号关联手测结果、自动化回执和缺陷记录，让下一轮回归可以沿用原样本、原条件和原断言。

[工作流 Skill](skills/qa-cycle/SKILL.md) · [Skills 调用示例](skills/qa-cycle/references/handoffs.md) · [测试知识库迭代](skills/qa-cycle/references/daily.md) · [质量交付](skills/qa-cycle/references/delivery.md)

| 测试阶段 | 工作内容 |
| --- | --- |
| 项目接管 | 建立业务地图，梳理系统依赖、测试环境、账号角色和可复用资源 |
| 需求分析 | 拆解业务规则，识别需求冲突，明确验收条件和结果查询方式 |
| 代码分析 | 追踪接口与调用链，对比版本差异，评估影响范围和已有用例的覆盖缺口 |
| 用例设计 | 按验收点生成用例，结合历史缺陷增补回归场景，单独整理主流程手测清单 |
| 自动化测试 | 准备测试数据，执行 Web 与 Python 接口测试，核对业务最终状态 |
| 多 Agent 协作 | 复杂变更由 3 个 Agent 独立审查，另 3 个交叉复核，确认风险后补充实测 |
| 缺陷管理 | 复现问题，定位首次偏差，整理缺陷证据，修复后按原条件复测 |
| 测试知识库迭代 | 增量检查报告、回执和反馈，更新需求卡、历史复盘与回归规则 |
| 测试管理 | 汇总测试报告、上线说明与 QA 周报，跟踪排期、发布风险和上线后回归 |

## 测试流程

```mermaid
flowchart LR
    A[项目基线与历史复盘] --> B[需求分析]
    A --> C[代码分析]
    B --> D[用例设计与数据准备]
    C --> D
    C -->|复杂变更| R[独立审查与复核]
    R --> D
    D --> E[手测与自动化]
    E --> F[缺陷复测与版本验收]
    F --> G[知识库更新]
    G --> A
```

### Skills 编排与用例设计

需求分析明确用户应获得的结果，代码分析定位本次修改影响的入口。用例生成 Skill 按验收点合并两份分析。已有用例保留原编号，新增分支补充样本、预期与断言。

### 多 Agent 独立审查与交叉复核

跨服务的数据、权限或统计规则发生变化时，主 Agent 组织两轮独立评审。第一组负责发现风险，第二组重新查证每条判断。

| 阶段 | 执行方式 | 输出 |
| --- | --- | --- |
| 独立审查 | 3 个子 Agent 各自阅读同一份需求和完整变更，追踪业务规则、调用链与数据流 | 触发条件、源码依据与可观察的偏差 |
| 候选归并 | 主 Agent 将静态工具告警与审查意见按触发条件和预期结果归并，保留原始依据 | 去重后的风险清单 |
| 交叉复核 | 另 3 个子 Agent 在全新上下文中逐项复查，独立给出确认、否决或不确定及理由 | 每项风险的三份判断与反例 |
| 实测验证 | 收齐意见后，至少两票确认的风险进入实测清单，分歧转为对照条件 | 复现证据、未验证原因与修复回归范围 |

**确认票用于选择补测场景。** 只有目标环境实际复现的偏差才登记为缺陷。修复后用原样本回归，把确认过的判定方法写回测试知识库。

[查阅审查与复核指令、意见记录表及分歧处理示例](skills/qa-cycle/references/cross-review.md)

### 测试知识库迭代

用 Python 比对新增和变更的报告、执行回执及反馈。需求卡记录环境、版本、样本、最后一次验证结果和下一步。经核实的误判原因用于修订原用例、自动化断言和实测手册。

例如，接口返回成功后页面暂未显示数据。复盘确认存在异步刷新延迟后，回归脚本增加两项检查，先按原任务号确认处理完成，再读取页面最终值。下一次遇到相同现象，可以直接查到判定依据。

### 公开版运行范围

- **项目级 Skill** 负责组织测试流程。需求分析、代码分析、用例生成和 Web 测试按需调用本地安装的 CodexQA Skills 与浏览器工具。
- **Python 脚本** 支持项目初始化、依赖检查、知识库增量比对和接班看板生成。工作日调度需单独配置，脚本不会自动改写测试结论。
- **本地示例** 使用虚构数据执行真实的 HTTP 请求，演示如何发现保存成功但回查错误的缺陷，并用原样本验证修复。运行命令与结果见[接口测试示例](docs/usage.md#本地接口测试示例)。
