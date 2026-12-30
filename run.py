"""Run the synthetic QA workflow, or one component, offline."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from qa_workflow.exports import replay
from qa_workflow.report import report
from qa_workflow.review import assess, triage
from qa_workflow.speech import compare

BASE = Path(__file__).resolve().parent


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def run(mode: str, inputs: Path, output: Path) -> dict:
    data = {}
    if mode == "all":
        risks = triage(read(inputs / "reviews.json"))
    if mode in {"all", "speech"}:
        data["speech"] = compare(read(inputs / "speech.json"))
    if mode in {"all", "export"}:
        with TemporaryDirectory() as temp:
            data["export"] = replay(Path(temp) / "tasks.sqlite", read(inputs / "orders.json"))
    if mode == "all":
        data["risks"] = assess(risks, data["export"], data["speech"])
    output.mkdir(parents=True, exist_ok=True)
    (output / "report.html").write_text(report(data), encoding="utf-8")
    (output / "evidence.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return data


def main():
    parser = argparse.ArgumentParser(description="回放多 Agent 复核、异步任务回归和 ASR 评分")
    parser.add_argument("mode", nargs="?", default="all", choices=["all", "speech", "export"])
    parser.add_argument("--inputs", type=Path, default=BASE / "examples")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    output = args.out or BASE / "out" / args.mode
    data = run(args.mode, args.inputs, output)
    for risk in data.get("risks", []):
        print(risk["risk"], risk["status"], "→", risk["retest"])
    if "export" in data:
        print("异步导出", " → ".join(step["verdict"] for step in data["export"].values()))
    if "speech" in data:
        delta = data["speech"]["gap_pp"]
        print("全样本与剔除空转写的 CER 差值", f"{delta:.2f} 个百分点" if delta is not None else "无有效对照")
    print(output / "report.html")


if __name__ == "__main__":
    main()
