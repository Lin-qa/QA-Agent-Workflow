"""Render local, self-contained evidence. All sample text is escaped."""
from html import escape


def table(headers, rows):
    headings = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{escape(str(value))}</td>" for value in row)
        body.append(f"<tr>{cells}</tr>")
    return f"<div><table><thead><tr>{headings}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"


def percent(number):
    return "无有效分母" if number is None else f"{number:.2%}"


def report(data):
    parts = ["""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QA Agent Workflow · 回放报告</title>
<style>
body{max-width:920px;margin:auto;padding:3vw 5vw 60px;color:#142d3e;font:16px/1.65 system-ui,sans-serif}
header{border-top:5px solid #06786e;padding-top:20px;color:#06786e;letter-spacing:.06em}
h1{font-size:1.85em;margin:.35em 0}h2{font-size:1.3em;margin-top:1.8em}
div{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.92em}
th,td{padding:.65em;text-align:left;border-bottom:1px solid #dee6eb;min-width:4em}
th{background:#e6f3f2}p{color:#405467}summary{cursor:pointer;color:#076a62}
details{padding:.7em 0}tr{break-inside:avoid}h2{break-after:avoid}
</style><body><header>QA AGENT WORKFLOW　/　离线回放</header>
<h1>从风险复核到回归验证</h1><p>虚构样本 · 本地执行 · 评审意见由示例文件提供</p>"""]
    if "risks" in data:
        risks = data["risks"]
        parts.append("<h2>独立复核与测试结论</h2>")
        parts.append(table(["风险","审查意见","确认票","用例","首测","复测"], [
            [r["risk"], len(r["findings"]), f'{r["votes"]}/3', (r["case"] or {}).get("id","—"),
             r["status"], r["retest"]] for r in risks]))
        for risk in risks:
            details = [[name, vote, reason] for name, (vote, reason) in risk["reviews"].items()]
            label = risk["risk"] + " · " + risk["findings"][0]["evidence"]
            expected = risk["case"]["expect"] if risk["case"] else "未达到两票，保留审查记录"
            parts.append(f"<details><summary>{escape(label)}</summary><p>{escape(expected)}</p>"
                         + table(["复核人","判定","依据"], details) + "</details>")
        if any(r["status"] == "未验证" for r in risks):
            parts.append("<p>仍有未验证项。发布前需补充证据并由 QA 复核。</p>")
    if "export" in data:
        tasks = data["export"]
        parts.append("<h2>异步导出 · 同一输入下的版本对照</h2>")
        rows = []
        for key, label in [("paused","首轮"),("before","原任务续查"),("after","修复后复测")]:
            event = tasks[key]
            rows.append([label, event["task"], " → ".join(event["history"]), event["verdict"],
                         event.get("expected_cents","—"),event.get("actual_cents","—")])
        parts.append(table(["执行","任务","回查轨迹","判定","预期 / 分","实际 / 分"], rows))
        extra = tasks["before"].get("extra", [])
        parts.append(table(["多出的订单","金额 / 分"],extra))
        parts.append("<p>WAIT_FOR_VIEW 表示任务已完成，文件尚未可见。续查时沿用任务号，待文件可见后核验 CSV。</p>")
    if "speech" in data:
        speech = data["speech"]
        parts.append("<h2>语音识别 · 评分口径对照</h2>")
        groups = [("全样本",speech["full"]),("剔除空转写",speech["filtered"]),*speech["groups"].items()]
        parts.append(table(["范围","样本","空转写","参考字数","编辑次数","CER"],[
            [label,s["samples"],s["empty"],s["characters"],s["edits"],percent(s["cer"])]
            for label,s in groups]))
        if speech["gap_pp"] is not None:
            parts.append(f'<p>全样本 CER 减去剔除空转写后的 CER，差值为 {speech["gap_pp"]:.2f} 个百分点。</p>')
        parts.append(table(["编号","参考文本","识别结果","编辑次数"],[
            [s["sample"],s["reference"],s["transcript"] or "（空）",s["edits"]] for s in speech["samples"]]))
    return "\n".join(parts) + "</body></html>\n"
