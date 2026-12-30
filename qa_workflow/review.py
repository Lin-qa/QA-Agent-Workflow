"""Join independent review decisions to evidence, keeping unknowns explicit."""
from collections import defaultdict

DISCOVERY = {"A1", "A2", "A3"}
REVIEW = {"B1", "B2", "B3"}


def triage(bundle: dict) -> list[dict]:
    grouped = defaultdict(list)
    for finding in bundle["findings"]:
        if finding["author"] not in DISCOVERY or not finding["evidence"].strip():
            raise ValueError("缺少有效的审查人或依据")
        grouped[finding["risk"]].append(finding)
    if set(bundle["reviews"]) != set(grouped):
        raise ValueError("风险和复核记录不匹配")
    result = []
    case_ids = set()
    for risk, findings in grouped.items():
        ballots = bundle["reviews"][risk]
        if set(ballots) != REVIEW:
            raise ValueError(f"{risk} 需要三名独立复核人")
        for decision, reason in ballots.values():
            if decision not in {"确认", "否决", "不确定"} or not reason.strip():
                raise ValueError(f"{risk} 复核意见无效")
        votes = sum(decision == "确认" for decision, reason in ballots.values())
        case = bundle["cases"].get(risk)
        if votes >= 2:
            if not case or not case["expect"] or not case["id"] or case["id"] in case_ids:
                raise ValueError(f"{risk} 缺少独立用例或预期")
            case_ids.add(case["id"])
        result.append({"risk": risk, "findings": findings, "votes": votes,
                       "reviews": ballots, "case": case if votes >= 2 else None})
    return result


def assess(risks: list[dict], export: dict, speech: dict) -> list[dict]:
    checks = {}
    if export:
        checks["export"] = (export["before"]["verdict"], export["after"]["verdict"])
    if speech:
        empty = [s for s in speech["samples"] if not s["transcript"]]
        valid = all(s["edits"] == len(s["reference"]) for s in empty)
        count = sum(len(s["reference"]) for s in speech["samples"])
        if empty:
            checks["speech"] = ("通过" if valid and speech["full"]["characters"] == count else "失败", "无需复测")
    rows = []
    for risk in risks:
        case = risk["case"]
        if case is None:
            status, retest = "保留意见", "—"
        else:
            status, retest = checks.get(case["check"], ("未验证", "待补证"))
        rows.append({**risk, "status": status, "retest": retest})
    return rows
