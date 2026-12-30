# QA Agent Workflow

[![Tests](https://github.com/Lin-qa/QA-Agent-Workflow/actions/workflows/tests.yml/badge.svg)](https://github.com/Lin-qa/QA-Agent-Workflow/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#可运行示例)

**基于 Codex Skills 与多 Agent 协作的 AI 测试工作流。** 从需求和源码中找出需要验证的分支，用 Web 与接口测试核对业务结果，再把复测证据和回归规则写回项目知识库。

[批量操作的代码复核](docs/reports/code-review.md) · [网页筛选首测](docs/reports/task-filter.md) · [运行示例](#可运行示例) · [接入项目](docs/usage.md) · [知识库迭代](#测试知识库迭代)

**只选了 A，为什么 B 也被处理了？** 列表查询和批量操作各自取数。沿两条调用链检查，发现批量入口遗漏了所选编号。修复后换用同条件的新样本，确认仅选中项收到预期回执，未选项保持原状，重复提交没有新增回执。[查看对照样本与复测记录 →](docs/reports/code-review.md#从静态发现到缺陷复现)

| 公开内容 | 可以验证什么 | 运行条件 |
| --- | --- | --- |
| [脱敏报告](#测试报告与代码分析) | 两个独立需求的用例、缺陷与复核依据 | 在线阅读或下载 HTML |
| [本地示例](#可运行示例) | HTTP 回查、复核意见回放、异步对账、语音评分 | Python 3.10+ 标准库，虚构数据，无需模型 |
| [完整工作流](skills/qa-cycle/SKILL.md) | 需求与代码分析、用例生成、多 Agent 独立复核、自动化与交付 | Codex，按任务配置 CodexQA Skills、浏览器及测试环境 |

## 测试报告与代码分析

### 网页筛选首测

对比精确匹配、同名前缀、重置和跨页跳转的结果。11 项用例中 8 项通过、3 项失败。[查看用例明细](docs/reports/task-filter.md#用例与结果) · [下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/task-filter.html)

[![网页筛选首测的验收范围与执行结果](docs/reports/images/task-filter-overview.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-overview.png)

### 缺陷复现与复测建议

从数据集跳转至任务列表，预期只显示 1 条关联任务，实际多出 5 条。复测时要同时核对请求中的来源条件和返回的任务编号。

[![缺陷 B03 的复现步骤、预期、实际结果及复测建议](docs/reports/images/task-filter-defect.png)](https://raw.githubusercontent.com/Lin-qa/QA-Agent-Workflow/main/docs/reports/images/task-filter-defect.png)

### 批量操作的代码分析与交叉复核

这是另一项需求。通过目标记录和未选记录做对照，检查列表查询与批量执行的范围是否一致。[修复前后对照](docs/reports/code-review.md) · [下载离线 HTML](https://github.com/Lin-qa/QA-Agent-Workflow/raw/refs/heads/main/docs/reports/code-review.html)

[![沿两条调用链查找批量操作遗漏的筛选条件](docs/reports/images/code-analysis.png)](docs/reports/code-review.md)

## 可运行示例

在仓库根目录执行。第一条命令向本机回环地址发送 HTTP 请求，第二条命令离线回放预置的审查和复核意见。两者都使用虚构样本，不访问业务系统，也不会启动模型或子 Agent。

```bash
python3 run.py demo
python3 examples/optional/run.py
```

| 示例 | 观察结果 | 代码与证据 |
| --- | --- | --- |
| HTTP 接口回归 | C02 保存返回 200，重新读取时发现首尾空格仍在。修复后同一组用例全部通过 | [接口断言](examples/check_profile.py) · [首测与复测](docs/usage.md#本地接口测试示例) |
| 多 Agent 复核回放 | 按风险编号归并预置意见。R4 达到两票，但缺少下载结果，仍为未验证 | [复核逻辑](examples/optional/qa_workflow/review.py) · [意见与用例](examples/optional/examples/reviews.json) |
| 异步导出对账 | 重开 SQLite 后按原任务号续查，拿到 CSV 后逐笔核对订单号、金额与出现次数 | [对账实现](examples/optional/qa_workflow/exports.py) · [回放结果](examples/optional/docs/results.md) |
| 语音识别评分 | 根据参考文本和转写结果计算字符错误率（CER），区分空字符串和缺失结果 | [评分实现](examples/optional/qa_workflow/speech.py) · [评分样本](examples/optional/examples/speech.json) |
| 知识库增量检查 | 比较首测与复测看板，检查需求状态、证据链接及待补交接项 | [维护脚本](skills/qa-cycle/scripts/qa.py) · [维护规则](skills/qa-cycle/references/daily.md) |

在第一条命令打印的目录下，对照 `FIRST-BOARD.md` 和 `BOARD.md`，首测报告保存在 `requirements/PROFILE-1/reports/first.html`。第二条命令在 `examples/optional/out/all/` 生成 `report.html` 和 `evidence.json`。[单独运行导出或评分示例](examples/optional/README.md)

## 从需求到回归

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

### Skills 编排与用例设计

[项目接入指南](docs/usage.md) · [分阶段调用示例](skills/qa-cycle/references/handoffs.md) · [测试交付与团队协作](skills/qa-cycle/references/delivery.md)

| 阶段 | 如何执行 | 交给下一步的内容 |
| --- | --- | --- |
| 接管项目 | 读取项目资料、历史缺陷和已有脚本，核实版本、环境、角色与可恢复资源 | 业务地图、接口索引、可用样本 |
| 需求与代码分析 | 分别用需求分析和代码分析 Skill 提取验收规则、追踪调用链，再按规则编号对照 | 需求冲突、受影响分支、覆盖缺口 |
| 用例与数据 | 用例生成 Skill 保留原用例编号，补充失败路径和对照条件。缺少样本时调用数据准备 Skill | 用例、主流程手测清单、测试数据 |
| 自动化与手测 | 手测和自动化分配独立资源。用 ego-lite 操作页面、Python 校验接口，按业务编号回查最终结果 | 截图、请求回执、实测值与未验证原因 |
| 缺陷复测与交付 | 按原触发条件复跑失败用例和受影响分支，对照修复前后的结果 | HTML 测试报告、缺陷草稿、发布风险与回归范围 |

### 多 Agent 独立审查与交叉复核

对于跨服务的数据、权限或统计变更，主 Agent 统一验收规则和代码范围。定点修复可直接复跑原失败项与受影响分支。

1. **独立发现**　3 个子 Agent 分别在独立上下文中审查同一份完整变更。每人给出触发条件、代码依据和可观察的业务偏差。
2. **归并候选**　主 Agent 将静态工具告警和审查意见按触发条件与预期结果归并，保留原始意见编号。
3. **交叉复核**　另 3 个子 Agent 分别检查全部候选，独立给出确认、否决或不确定及理由。提交前看不到其他人的结论。
4. **实测判定**　至少两票确认的风险进入补测清单，反例转为对照条件。只有实测复现的偏差才登记为缺陷，缺少证据的用例保留为未验证。

[复核指令与记录模板](skills/qa-cycle/references/cross-review.md) · [离线回放与真实 Agent 的输入约定](examples/optional/prompts/review.md)

### 测试知识库迭代

每轮结束后，`python3 qa.py daily` 在私有工作区比对报告、回执和反馈，生成待补交接清单与检索索引。核对环境、版本和业务编号后，更新需求卡、实测手册和回归断言。脚本只标记变更，结论由核验者确认。定时执行需另行配置。

例如，显示名保存接口返回成功，重新读取却保留了首尾空格。复测后将“按原编号读取并精确比较保存值”写入复盘。下一轮测试类似的编辑功能时，可直接复用这条断言。

[知识库维护与调度模板](skills/qa-cycle/references/daily.md) · [排期、上线说明与 QA 周报](skills/qa-cycle/references/delivery.md#发布与周报)

## 自动化测试

[GitHub Actions](.github/workflows/tests.yml) 在推送和拉取请求时运行主工作流及离线示例两套测试。本地可在仓库根目录分别执行。

```bash
python3 -m unittest discover -s tests -v
(cd examples/optional && python3 -m unittest discover -s tests -v)
```
