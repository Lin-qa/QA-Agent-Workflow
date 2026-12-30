"""Deterministic export service, durable task ids and a separate reconciliation check."""
from collections import Counter
from contextlib import closing
import csv
import io
import json
import sqlite3
from pathlib import Path


def check_orders(rows: list[dict]) -> None:
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("输入须包含唯一的订单编号")
    for row in rows:
        if not row["id"] or type(row["amount_cents"]) is not int or row["amount_cents"] < 0:
            raise ValueError("订单编号或金额无效")


class ExportService:
    """Local simulator. One poll advances one tick, even after reopening the DB."""
    def __init__(self, path: Path):
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS exports(
                task INTEGER PRIMARY KEY, batch TEXT UNIQUE NOT NULL,
                payload TEXT NOT NULL, variant TEXT NOT NULL, tick INTEGER DEFAULT 0)""")

    def submit(self, batch: str, orders: list[dict], variant: str) -> int:
        if not batch.strip() or variant not in {"normal", "duplicate", "missing", "failed"}:
            raise ValueError("批次或场景无效")
        check_orders(orders)
        payload = json.dumps(orders, sort_keys=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""INSERT INTO exports(batch, payload, variant) VALUES (?, ?, ?)
                          ON CONFLICT(batch) DO NOTHING""", (batch, payload, variant))
            task, saved, mode = db.execute(
                "SELECT task, payload, variant FROM exports WHERE batch=?", (batch,)
            ).fetchone()
            if (saved, mode) != (payload, variant):
                raise ValueError("同一批次不能替换输入数据或版本")
            return task

    def poll(self, task: int) -> dict:
        with closing(sqlite3.connect(self.path)) as db, db:
            changed = db.execute("UPDATE exports SET tick=min(tick+1,3) WHERE task=?", (task,))
            if not changed.rowcount:
                raise KeyError(task)
            tick, payload, variant = db.execute(
                "SELECT tick, payload, variant FROM exports WHERE task=?", (task,)
            ).fetchone()
        if tick == 1:
            return {"status": "RUNNING"}
        if variant == "failed":
            return {"status": "FAILED", "reason": "模拟导出服务失败"}
        if tick == 2:
            return {"status": "COMPLETED", "visible": False}
        rows = json.loads(payload)
        # Simulate two independent failures at export time.
        if variant == "duplicate":
            rows.append(rows[0])
        if variant == "missing":
            rows.pop()
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=["id", "amount_cents"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return {"status": "COMPLETED", "visible": True, "csv": buf.getvalue(),
                "total_cents": sum(r["amount_cents"] for r in rows)}


def reconcile(orders: list[dict], result: dict) -> dict:
    """Compare actual CSV rows as multisets so duplicates survive comparison."""
    expected = Counter((r["id"], r["amount_cents"]) for r in orders)
    try:
        reader = csv.DictReader(io.StringIO(result["csv"]), strict=True)
        if reader.fieldnames != ["id", "amount_cents"]:
            raise ValueError("导出列名错误")
        actual = Counter()
        for row in reader:
            if None in row or not row["id"]:
                raise ValueError("字段数或订单编号错误")
            actual[row["id"], int(row["amount_cents"])] += 1
    except (KeyError, TypeError, ValueError, csv.Error):
        return {"verdict": "失败", "reason": "无法解析导出文件"}
    total = sum(r["amount_cents"] for r in orders)
    matches = expected == actual and total == result.get("total_cents")
    return {"verdict": "通过" if matches else "失败",
            "expected_cents": total, "actual_cents": result.get("total_cents"),
            "extra": list((actual - expected).elements()),
            "missing": list((expected - actual).elements())}


def verify(service: ExportService, task: int, orders: list[dict], budget: int) -> dict:
    if budget < 1:
        raise ValueError("查询次数必须为正数")
    history = []
    for _ in range(budget):
        result = service.poll(task)
        state = result["status"]
        history.append("WAIT_FOR_VIEW" if state == "COMPLETED" and not result["visible"] else state)
        if state == "FAILED":
            return {"task": task, "history": history, "verdict": "失败", "reason": result["reason"]}
        if state == "COMPLETED" and result["visible"]:
            return {"task": task, "history": history, **reconcile(orders, result)}
    return {"task": task, "history": history, "verdict": "未验证", "reason": "等待原任务结果"}


def replay(path: Path, orders: list[dict]) -> dict:
    # A fresh file keeps each demonstration independent of previous runs.
    if path.exists():
        raise FileExistsError("请为本次回放指定新的数据库文件")
    service = ExportService(path)
    task = service.submit("before", orders, "duplicate")
    paused = verify(service, task, orders, 1)
    resumed = ExportService(path)
    before = verify(resumed, task, orders, 2)
    fixed = resumed.submit("after", orders, "normal")
    after = verify(resumed, fixed, orders, 3)
    return {"paused": paused, "before": before, "after": after}
