# 项目接入与执行指南

[返回项目首页](../README.md)

只想试跑示例时，可直接执行[本地接口测试](#本地接口测试示例)或[多 Agent 复核回放](../examples/optional/README.md)。两者均使用虚构数据，无需配置模型或业务环境。接入真实项目时，再按下文初始化独立工作区。

## 环境准备与项目初始化

使用 Python 3.10 及以上版本。在仓库根目录运行以下命令，将项目级 Skill、脚本和知识库模板安装到独立的私有目录。目标目录须为空。

```bash
python3 run.py doctor
python3 run.py init ../team-qa
cd ../team-qa
python3 qa.py new R1
```

1. 在 `PROJECT.md` 填写源码位置、提测版本、角色权限、可用环境与资源恢复方法。把脱敏需求放到 `requirements/R1/requirement.md`。
2. 在新工作区打开 Codex。按下方示例分阶段调用 `$qa-cycle`。如缺少依赖，记录受影响的步骤和实际采用的验证方法。
3. 初始化后的目录可独立运行。默认的 .gitignore 忽略所有文件，业务资料和测试证据保存在本地。

> $qa-cycle 接手 R1。先查同模块历史缺陷，再分别分析需求和实现，列出冲突及对应证据。生成完整用例、主流程手测清单和自动化计划。这一轮只做分析与设计。

> $qa-cycle 按 R1 已批准的测试范围执行。先用一个样本跑通 Web 和接口回查，再扩展角色和分支。分开记录失败和未验证项，按用例编号合并证据，生成首测报告和缺陷草稿。

> $qa-cycle 续测 R1。打开上轮需求卡，核对原对象和版本，复跑原失败项与受影响功能。保留首测证据，回写确认过的复盘规则。

## Skills 编排与依赖

| 适用场景 | Skill 或执行工具 | 输出与决策 |
| --- | --- | --- |
| 不确定该选什么工具 | `$codexqa-skill-router` | 按任务目标推荐技能。已明确的任务直接调用对应技能 |
| 第一次接手 | `$codexqa-code-wiki` | 模块地图、入口和源码阅读次序 |
| 评审需求 | `$codexqa-requirement-analyzer` | 规则编号、验收条件、歧义和冲突 |
| 读实现、查变更 | `$codexqa-code-analyzer`、`$codexqa-change-analysis` | 入口、字段、调用方、受影响分支与覆盖缺口 |
| 关键逻辑评审或扩大复核 | `$codexqa-code-reviewer`、`$codexqa-defect-analyzer` | 可复现的触发条件。复杂变更可由两组 Agent 独立审查与复核，两票确认后补测 |
| 编写与增补用例 | `$codexqa-testcase-generator` | 规则与分支关联到用例，每条有预期、样本和结果查询位置 |
| 缺少前置数据 | `$codexqa-testdata-generator` | 可回查的样本、归属和清理方式 |
| 手测与自动化并行 | `$ego-browser`、Python | 独立资源，同一业务编号串起页面、接口和最终结果 |
| 偏差定位与复测 | `$codexqa-rootcause-analyzer` | 最后正确值、异常触发条件、修复后要复跑的用例 |

编排入口由本仓库提供。工作技能按需依赖 [CodexQA](https://github.com/openqa-cn/codexqa) 和本机浏览器工具。按团队要求安装依赖，代码图谱相关工具另需 Node.js 和 CodexQA CLI。没有浏览器工具时按手测清单执行并标记证据来源。

`doctor` 检查常用安装位置和命令是否存在。在工具仓库执行 `python3 run.py doctor --route '根据已确认需求写用例'` 会实际调用本机已安装的路由脚本。路由只返回技能建议。分析、生成和执行由 Codex 按项目权限分阶段完成，脚本不会直接将需求发给模型。

## 知识库增量维护

| 资料 | 更新内容 | 复测依据 |
| --- | --- | --- |
| `knowledge/paths.md`、`api.md`、`resources.md` | 核实新入口、字段、权限、样本和占用状态 | 目标环境下最短验证路径 |
| `requirements/R1/STATUS.md` | 记录环境、轮次、原对象、最后证据与下一步，保留上轮结论 | 用原编号继续回查，避免重复发起任务 |
| `knowledge/history.md` | 记录每轮结果、清理状态和报告 | 同角色、同环境已跑通的步骤 |
| `knowledge/lessons.md`、`manual.md` | 纠正原用例，把确认过的方法写回手册 | 按现象检索误判，补前置条件或自动化断言 |

在私有工作区执行 `python3 qa.py daily`。它按内容比对文件，生成 **BOARD.md 待补交接** 和 **INDEX.md 检索索引**，发现漏卡、缺字段、失效证据和未提交的新材料。可在 Obsidian 中打开 `需求接班.base` 按环境查看。

例如周五接口刚受理，周一出现最终回执。先查是否为原环境、原对象和原轮次，再更新原卡。若回执属于另一批，保留原卡日期和未验证状态。核实后才用 `reviewed` 保存本轮比对基线。休假或证据不足不会丢掉未处理项。详见[工作日调度模板与核对命令](../skills/qa-cycle/references/daily.md)。

## 本地接口测试示例

在工具仓库根目录执行。示例使用虚构用户，只监听本机回环地址，无需模型。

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

打开输出目录里的 `FIRST-BOARD.md` 和 `BOARD.md` 对照首测与复测，再看 `requirements/PROFILE-1/reports/first.html` 和两轮 JSON 回执。需求、分析和[样例用例](../examples/profile_cases.json)为人工编写，[服务实现](../examples/profile.py)和[接口校验](../examples/check_profile.py)实际执行。Web 手测保留为未执行。示例不调用模型、不创建外部缺陷、不启用定时任务。
