# 附录 · 两个独立练习

把多 Agent 的代码审查意见变成可以复测的用例。用一笔重复计入的订单和一条空转写，演示怎样区分静态风险、实测缺陷与证据不足。

**Python 3.10+ · 标准库 · 离线运行 · 全部使用虚构数据**

[看回放结果](docs/results.md) · [多 Agent 操作说明](prompts/review.md) · [知识库与交付模板](docs/handbook.md)

## 快速运行

在 examples/optional/ 目录执行以下命令。也可以直接在 PyCharm 中运行 `run.py`。

```bash
python3 run.py
python3 run.py export
python3 run.py speech
python3 -m unittest discover -s tests
```

第一条命令回放完整流程。打开 `out/all/report.html` 查看结果。第二、三条可单独运行异步回归和语音评分。

## 多 Agent 如何协作

```mermaid
flowchart TD
    S[核对需求、变更与历史复盘] --> A[三名 Agent 分别审查]
    A --> M[合并同一风险，保留原始依据]
    M --> B[三名新 Agent 逐项独立复核]
    B --> V{至少两票确认}
    V -->|否| K[保留意见与待查证据]
    V -->|是| T[生成验收用例与手测清单]
    T --> H[人工验证]
    T --> P[自动化执行]
    H --> E[对齐编号、样本、证据]
    P --> E
    E --> R{实测结果}
    R -->|失败| D[提交缺陷草稿，修复后原样本复测]
    R -->|未验证| W[保留现场和续查条件]
    R -->|通过| L[汇总发布风险与复盘]
    D --> L
    W --> L
    L --> U[更新用例、断言和知识库]
```

本地程序读取 [预置的审查和复核意见](examples/reviews.json)。5 条意见按事先标注的风险编号归成 4 组，3 组达到两票。程序实际执行 CSV 对账和字符错误率计算，人工项留待补证。运行不需要模型或 API 密钥。若要用真实 Agent 产出意见，按 [分工与输入约定](prompts/review.md) 在独立上下文里执行。

| 关注点 | 本次演示 | 实现 |
| --- | --- | --- |
| 复核意见怎样进入实测 | 三票确认的风险复现一次，两票确认的另一项仍缺证据 | [复核和判定](qa_workflow/review.py) |
| 导出任务中断后如何续查 | SQLite 保留原任务，等待文件可见，逐笔核对订单和金额 | [异步回归](qa_workflow/exports.py) |
| 为什么转写准确率会虚高 | 计算包含与剔除空转写的两组 CER，对比样本分母 | [ASR 评测](qa_workflow/speech.py) |
| 失败怎样交给下一轮 | 记录首测、复测、任务号、明细差异和人工待办 | [离线报告](qa_workflow/report.py) |

## 报告和证据

每次运行按模式写入 `out/all/`、`out/export/` 或 `out/speech/`。其中 `report.html` 可离线打开，`evidence.json` 可用于复查样本、评审意见和计算结果。演示数据库在单轮结束后自动清理。需要保留多轮结果时，用 `--out` 指定不同目录。

```bash
python3 run.py --inputs examples --out out/round-01
```

修改输入时请使用虚构数据。报告会展示输入文本。评审结果和业务判定保存在文件里，命令成功只表示回放完成。模拟首测故意包含失败样本，修复版用同一组订单重新验证。

## 适用范围

示例中的任务服务通过本地 SQLite 模拟，轮询次数代替实际调度时间。语音模块接收已配对的参考文本和识别结果，模型推理、真实外呼和外部缺陷提交均需由接入方另外实现。仓库只提供方法、示例和可执行校验。
