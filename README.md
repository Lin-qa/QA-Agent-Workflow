# QA Agent Workflow ｜ 从接需求到下一轮回归

换一个项目，先把需求、代码和历史问题放在一起看。**需求决定应该发生什么，代码告诉你去哪里验证，实测证据决定这条用例能不能过。** 每个工作日再把新证据、纠错和下一步写回项目知识库。

[项目级 Skill](skills/qa-cycle/SKILL.md) · [逐步调用示例](skills/qa-cycle/references/handoffs.md) · [知识库日更与接班](skills/qa-cycle/references/daily.md) · [报告、缺陷、发布和周报](skills/qa-cycle/references/delivery.md)

```mermaid
flowchart TD
    A[接手项目或需求] --> K[查业务地图、同环境总结和误判记录]
    K --> R[分析需求，拆验收条件]
    K --> C[分析源码和变更，定位影响范围]
    R --> T[按验收点汇合，编写用例]
    C --> T
    C -->|复杂跨服务变更| V[独立审查与复核]
    V -->|风险待实测| T
    T --> D[复用或准备样本，隔离测试资源]
    D --> M[主流程手测清单]
    D --> W[Web 自动化]
    D --> P[Python 接口自动化]
    M --> E[按用例和业务编号合并证据]
    W --> E
    P --> E
    E -->|可复现的偏差| B[缺陷与根因分析]
    B -->|修复后| G[原样本复测和影响范围回归]
    G --> E
    E --> H[报告、遗留风险、上线验证和周报]
    H --> L[工作日核对增量，更新复盘和需求卡]
    L --> K
```

## 01 ｜ 在另一家公司怎么开始

需要 Python 3.10+。在工具仓库运行下面的命令，选择一个**独立、空的私有目录**。初始化将编排 Skill、使用约定、脚本和笔记模板一起带过去。业务源码、公司资料和执行证据始终留在获准的本地位置。

```bash
python3 run.py doctor
python3 run.py init ../team-qa
cd ../team-qa
python3 qa.py new R1
```

1. 在 `PROJECT.md` 填写源码位置、提测版本、角色权限、可用环境与资源恢复方法。把脱敏需求放到 `requirements/R1/requirement.md`。
2. 在该工作区打开 Codex，使用下面的指令。没有相应 Skill 时先看缺口，仍可按 Markdown 步骤人工接管。
3. 工作区默认忽略所有文件，避免将资料误提交。生成的工作区可以独立使用，不依赖原工具仓库。

> $qa-cycle 接手 R1。先查同模块历史缺陷，再分别分析需求和实现，列出冲突及对应证据。生成完整用例、主流程手测清单和自动化计划。这一轮只做分析与设计。

> $qa-cycle 按 R1 已批准的测试范围执行。先用一个样本跑通 Web 和接口回查，再扩展角色和分支。分开记录失败和未验证项，按用例编号合并证据，生成首测报告和缺陷草稿。

> $qa-cycle 续测 R1。打开上轮需求卡，核对原对象和版本，复跑原失败项与受影响功能。保留首测证据，回写确认过的复盘规则。

## 02 ｜ 哪一步用哪个 Skill

| 什么时候 | 交给谁 | 下一步实际用到什么 |
| --- | --- | --- |
| 不确定该选什么工具 | `$codexqa-skill-router` | 单一目标与选型理由。已经明确就直接调用工作技能 |
| 第一次接手 | `$codexqa-code-wiki` | 模块地图、入口和源码阅读次序 |
| 评审需求 | `$codexqa-requirement-analyzer` | 规则编号、验收条件、歧义和冲突 |
| 读实现、查变更 | `$codexqa-code-analyzer`、`$codexqa-change-analysis` | 入口、字段、调用方、受影响分支与覆盖缺口 |
| 关键逻辑评审或扩大复核 | `$codexqa-code-reviewer`、`$codexqa-defect-analyzer` | 可复现的触发条件。复杂变更可由三人独立审查、另三人复核，两票确认后补测 |
| 编写与增补用例 | `$codexqa-testcase-generator` | 规则与分支关联到用例，每条有预期、样本和结果查询位置 |
| 缺少前置数据 | `$codexqa-testdata-generator` | 可回查的样本、归属和清理方式 |
| 手测与自动化并行 | `$ego-browser`、Python | 独立资源，同一业务编号串起页面、接口和最终结果 |
| 偏差定位与复测 | `$codexqa-rootcause-analyzer` | 最后正确值、异常触发条件、修复后要复跑的用例 |

编排入口由本仓库提供。工作技能按需依赖 [CodexQA](https://github.com/openqa-cn/codexqa) 和本机浏览器工具。按团队要求安装依赖，代码图谱相关工具另需 Node.js 和 CodexQA CLI。没有浏览器工具时按手测清单执行并标记证据来源。

`doctor` 检查常用安装位置和命令是否存在。在工具仓库执行 `python3 run.py doctor --route '根据已确认需求写用例'` 会实际调用本机已安装的路由脚本。路由只返回技能建议。分析、生成和执行由 Codex 按项目权限分阶段完成，脚本不会直接将需求发给模型。

## 03 ｜ 每天更新的知识库，第二天怎么用

| 资料 | 新证据到达后 | 下次接手先查什么 |
| --- | --- | --- |
| `knowledge/paths.md`、`api.md`、`resources.md` | 核实新入口、字段、权限、样本和占用状态 | 目标环境下最短验证路径 |
| `requirements/R1/STATUS.md` | 记录环境、轮次、原对象、最后证据与下一步，保留上轮结论 | 用原编号继续回查，避免重复发起任务 |
| `knowledge/history.md` | 记录每轮结果、清理状态和报告 | 同角色、同环境已跑通的步骤 |
| `knowledge/lessons.md`、`manual.md` | 纠正原用例，把确认过的方法写回手册 | 按现象检索误判，补前置条件或自动化断言 |

在私有工作区执行 `python3 qa.py daily`。它按内容比对文件，生成 **BOARD.md 待补交接** 和 **INDEX.md 检索索引**，发现漏卡、缺字段、失效证据和未提交的新材料。可在 Obsidian 中打开 `需求接班.base` 按环境查看。

例如周五接口刚受理，周一出现最终回执。先查是否为原环境、原对象和原轮次，再更新原卡。若回执属于另一批，保留原卡日期和未验证状态。核实后才用 `reviewed` 保存本轮比对基线。休假或证据不足不会丢掉未处理项。详见[工作日调度模板与核对命令](skills/qa-cycle/references/daily.md)。

## 04 ｜ 在本机验证一条完整需求

回到工具仓库。示例使用虚构用户，只监听本机回环地址，无需模型。

```bash
python3 run.py demo
python3 -m unittest discover -s tests -v
```

需求是保存显示名时去掉首尾空格。首版校验时去掉空格，写入时却保存了原值。如果只断言保存成功，漏掉的正是这条缺陷。

| 用例 | 输入 | 首测 PUT → GET | 修复后同样本回查 |
| --- | --- | --- | --- |
| C01 | 普通姓名 | 200，值正确 | 通过 |
| C02 | 前后各两个空格 | 200，空格仍在，失败 | 通过 |
| C03 | 全空格 | 422，原值不变 | 通过 |

打开输出目录里的 `FIRST-BOARD.md` 和 `BOARD.md` 对照首测与复测，再看 `requirements/PROFILE-1/reports/first.html` 和两轮 JSON 回执。需求、分析和[样例用例](examples/profile_cases.json)为人工编写，[服务实现](examples/profile.py)和[接口校验](examples/check_profile.py)实际执行。Web 手测保留为未执行。示例不调用模型、不创建外部缺陷、不启用定时任务。
