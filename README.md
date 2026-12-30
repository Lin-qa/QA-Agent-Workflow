# AI 测试工作流

基于 Codex Skills 和多 Agent 协作的 AI 测试工作流。帮助测试团队分析需求和代码变更，生成测试用例，执行 Web 与接口自动化测试，整理缺陷并生成测试报告。每轮复测后更新项目知识库，供后续版本复用测试用例、脚本和验证方法。

## 功能特性

- **项目接管**　梳理业务流程、系统依赖、接口、环境和账号权限，建立项目测试知识库
- **需求分析**　提取业务规则、前置条件和验收标准，标出规则冲突与待确认事项
- **代码分析**　对比版本差异，追踪接口调用链和字段流转，识别受影响的功能与漏测分支
- **Skills 调用**　按任务调用需求分析、源码审查、用例生成和数据准备等技能，各阶段复用上一步的结果
- **多 Agent 交叉复核**　一组 Agent 独立查找风险，另一组逐项复核，将确认的风险转为测试用例
- **测试用例生成**　结合验收条件、代码分支和历史缺陷编写用例，单独整理主流程手测清单
- **测试数据准备**　优先复用已验证的样本，为手测和自动化分配独立账号与数据
- **Web 与接口自动化**　通过 ego-lite 操作页面，用 Python 调用接口，按业务编号核对最终结果
- **异步任务回查**　保留任务编号、执行进度和证据，中断后从原任务继续核对
- **缺陷管理与回归**　记录复现步骤、业务影响和证据，修复后复测原失败用例及受影响功能
- **测试报告生成**　按用例汇总手测结果、接口回执和截图，生成可离线查看的 HTML 测试报告
- **知识库持续迭代**　增量检查报告和反馈，把核实过的漏测场景与误判原因写回用例、脚本和手册
- **测试管理与交付**　辅助安排 QA 排期，整理版本风险、上线说明、发布后回归清单和 QA 周报

## 测试流程

1. **分析需求与代码**　先查项目知识库里的业务规则和历史缺陷，再分别分析需求文档与代码变更，按验收点核对两者是否一致。
2. **设计用例与复核风险**　对复杂变更开展多 Agent 交叉复核，补充对照样本和回归用例。测试人员确认测试范围、环境与可执行的操作。
3. **执行测试与交付报告**　手测和自动化可并行执行。按同一业务编号核对页面、接口与最终数据，汇总测试结论、缺陷证据和未验证项。
4. **修复回归与知识库更新**　按原触发条件复测，对比修复前后的结果，将确认有效的验证方法留给下一轮迭代。

[查看各阶段的 Skills 调用方式](skills/qa-cycle/references/handoffs.md) · [多 Agent 复核规则](#多-agent-独立审查与交叉复核) · [测试知识库迭代](#测试知识库迭代) · [报告样式预览](#报告样式预览)

<details>
<summary>展开测试流程图</summary>

```mermaid
flowchart TD
    A[项目资料与历史复盘] --> B[需求分析]
    A --> C[代码分析]
    B --> D[用例设计与样本准备]
    C --> D
    C -->|跨服务数据、权限或统计变更| R[独立审查与交叉复核]
    R --> D
    D --> E[Web、接口与手测]
    E --> F[结果核验与缺陷复测]
    F --> G[验收与知识库迭代]
    G -->|下一轮| A
```

</details>

## 环境依赖

- **本地工具与演示**　Python 3.10 及以上，仅使用标准库。支持项目初始化、知识库增量检查、接班看板生成和本地演示。
- **AI 协同测试**　在 Codex 中使用本仓库的 [qa-cycle](skills/qa-cycle/SKILL.md)，按任务安装 [CodexQA](https://github.com/openqa-cn/codexqa) 提供的需求分析、代码分析、用例生成等 Skills。独立审查与交叉复核需要启用多 Agent。
- **Web 自动化**　需要 ego-lite 和已授权的测试环境。未配置浏览器时可按手测清单执行，单独记录手测证据。

## 使用方法

### 接入自己的项目

在仓库根目录执行以下命令，创建独立的测试工作区。目标目录应为空，项目资料和测试证据保存在本地。

```bash
python3 run.py doctor
python3 run.py init ../team-qa
cd ../team-qa
python3 qa.py new R1
```

1. 在 `PROJECT.md` 中填写源码位置、提测版本、环境、角色权限和资源恢复方法。
2. 将需求文档放入 `requirements/R1/requirement.md`，在 Codex 中打开 `team-qa`。
3. 调用 `$qa-cycle` 分析需求和代码，生成测试用例与执行计划。确认范围后再执行测试。

[项目接入与分阶段操作指南](docs/usage.md) · [测试交付与团队协作](skills/qa-cycle/references/delivery.md)

### 运行本地演示

在仓库根目录分别运行以下命令。演示使用虚构数据，复核意见来自预置文件，无需模型，不会启动子 Agent 或访问业务系统。

```bash
# 本地 HTTP 接口测试、缺陷复测和知识库更新
python3 run.py demo

# 多 Agent 复核意见回放、异步导出对账和语音识别评分
python3 examples/optional/run.py
```

第一条命令会打印输出目录，可在其中对照 `FIRST-BOARD.md` 和 `BOARD.md`。第二条命令在 `examples/optional/out/all/` 生成 `report.html` 和 `evidence.json`。

[接口测试与回归](docs/usage.md#本地接口测试示例) · [复核意见回放](examples/optional/qa_workflow/review.py) · [异步任务对账](examples/optional/qa_workflow/exports.py) · [语音评分](examples/optional/qa_workflow/speech.py) · [演示说明](examples/optional/README.md)

## 多 Agent 独立审查与交叉复核

涉及跨服务数据、权限或统计逻辑的变更时，主 Agent 统一验收规则和代码范围，分两轮组织独立评审。

1. **独立审查**　3 个子 Agent 各自检查完整变更，提交触发条件、代码依据和可观察的业务偏差。
2. **候选归并**　主 Agent 按触发条件与预期结果归并静态工具告警和审查意见，保留原始意见编号。
3. **交叉复核**　另 3 个子 Agent 在全新上下文中分别检查全部候选，给出确认、否决或不确定及理由。提交前看不到其他人的结论。
4. **实测判定**　至少两票确认的风险进入补测清单，反例转为对照条件。只有实际复现的偏差才登记为缺陷，缺少证据的用例保留为未验证。

[复核指令与记录模板](skills/qa-cycle/references/cross-review.md) · [独立评审的输入与输出](examples/optional/prompts/review.md)

## 测试知识库迭代

在私有工作区执行 `python3 qa.py daily`，检查上次确认后新增或变更的报告、回执和反馈。脚本标出缺失的需求卡、失效的证据链接和待处理资料，测试结论由核验者确认。定时执行需单独配置。

- **需求接续**　`STATUS.md` 保留环境、版本、业务编号、最新证据和下一步操作
- **增量维护**　`BOARD.md` 列出待补交接项，`INDEX.md` 按文件与标题生成检索索引
- **复盘复用**　按业务场景维护已验证的操作路径、历史缺陷、回归断言和排查方法

[维护脚本](skills/qa-cycle/scripts/qa.py) · [知识库维护与调度模板](skills/qa-cycle/references/daily.md) · [排期、上线说明与 QA 周报](skills/qa-cycle/references/delivery.md#发布与周报)

## 报告样式预览

以下截图来自两份独立的脱敏报告。前两张展示网页功能首测和缺陷记录，第三张展示代码分析与交叉复核。

### HTML 测试报告

[查看测试范围和用例明细](docs/reports/task-filter.md) · [下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/task-filter.html)

[![网页筛选首测的验收范围与执行结果](docs/reports/images/task-filter-overview.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-overview.png)

### 缺陷记录与复测建议

[![缺陷 B03 的复现步骤、预期、实际结果及复测建议](docs/reports/images/task-filter-defect.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-defect.png)

### 代码分析与交叉复核报告

[查看复核依据与回归结果](docs/reports/code-review.md) · [下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/code-review.html)

[![沿两条调用链查找批量操作遗漏的筛选条件](docs/reports/images/code-analysis.png)](docs/reports/code-review.md)

## 自动化测试

[![Tests](https://github.com/Lin-qa/QA-Agent-Workflow/actions/workflows/tests.yml/badge.svg)](https://github.com/Lin-qa/QA-Agent-Workflow/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#运行本地演示)

[GitHub Actions](.github/workflows/tests.yml) 在推送和拉取请求时运行两套测试。本地可在仓库根目录分别执行。

```bash
python3 -m unittest discover -s tests -v
(cd examples/optional && python3 -m unittest discover -s tests -v)
```
