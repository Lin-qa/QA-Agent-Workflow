"""Measure character error rate on aligned, scorable utterances."""
from dataclasses import dataclass
from itertools import groupby
from operator import attrgetter
import unicodedata


def normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("转写缺失或类型错误。已收到的空转写请明确传入空字符串")
    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(c for c in text if not c.isspace() and not unicodedata.category(c).startswith("P"))


def distance(left: str, right: str) -> int:
    """Levenshtein distance, with one row of auxiliary storage."""
    if len(left) < len(right):
        left, right = right, left
    row = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        diagonal, row[0] = row[0], i
        for j, b in enumerate(right, 1):
            above = row[j]
            row[j] = min(above + 1, row[j - 1] + 1, diagonal + (a != b))
            diagonal = above
    return row[-1]


@dataclass(frozen=True)
class Score:
    sample: str
    group: str
    reference: str
    transcript: str
    edits: int


def evaluate(samples: list[dict]) -> list[Score]:
    if not samples:
        raise ValueError("评测集为空")
    seen = set()
    scores = []
    for row in samples:
        sample = row["id"]
        if not sample or sample in seen:
            raise ValueError(f"样本编号为空或重复 {sample}")
        seen.add(sample)
        ref = normalize(row["reference"])
        if not ref:
            raise ValueError(f"{sample} 没有可评分的参考文本")
        hyp = normalize(row.get("transcript"))
        scores.append(Score(sample, row["group"], ref, hyp, distance(ref, hyp)))
    return scores


def summarize(scores: list[Score]) -> dict:
    characters = sum(len(s.reference) for s in scores)
    edits = sum(s.edits for s in scores)
    return dict(samples=len(scores), empty=sum(not s.transcript for s in scores),
                characters=characters, edits=edits,
                cer=edits / characters if characters else None)


def compare(samples: list[dict]) -> dict:
    scores = evaluate(samples)
    full = summarize(scores)
    filtered = summarize([s for s in scores if s.transcript])
    by_group = groupby(sorted(scores, key=attrgetter("group")), key=attrgetter("group"))
    delta = None if filtered["cer"] is None else 100 * (full["cer"] - filtered["cer"])
    return {"full": full, "filtered": filtered, "gap_pp": delta,
            "groups": {name: summarize(list(group)) for name, group in by_group},
            "samples": [vars(s) for s in scores]}
