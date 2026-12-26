"""生成空白人工评分单或计算总分。每项填 0、0.5 或 1。"""
import argparse
from pathlib import Path
from sandbox import ROOT, CASES, read, dump


def form(qid):
    if qid not in CASES:
        raise ValueError("题号错误")
    rubric = read(ROOT / "evaluation" / qid / "rubric.json")
    return {section: [{"check": item, "score": None} for item in checks]
            for section, checks in rubric["checks"].items()}


def score(qid, ballot):
    blank = form(qid)
    rubric = read(ROOT / "evaluation" / qid / "rubric.json")
    weights = rubric["weights"]
    parts = {}
    if set(ballot) != set(blank):
        raise ValueError("评分维度不符")
    for section, rows in blank.items():
        filled = ballot[section]
        if [x["check"] for x in filled] != [x["check"] for x in rows]:
            raise ValueError("题目或检查项不符")
        values = [r["score"] for r in filled]
        if any(type(v) not in (int, float) or v not in (0, .5, 1) for v in values):
            raise ValueError("请逐项填入 0、0.5 或 1")
        parts[section] = weights[section] * sum(values) / len(rows)
    details = ballot["fidelity"][-rubric["detail_count"]:]
    detail_score = 100 * sum(r["score"] for r in details) / len(details)
    return {"case": qid, "total": round(sum(parts.values()), 2),
            "detail_percent": round(detail_score, 2),
            "components": {k: round(v, 2) for k, v in parts.items()}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=CASES)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--blank", type=Path)
    mode.add_argument("--filled", type=Path)
    args = ap.parse_args()
    if args.blank:
        args.blank.parent.mkdir(parents=True, exist_ok=True)
        with args.blank.open("x", encoding="utf-8") as f:
            f.write(dump(form(args.case)))
    else:
        print(dump(score(args.case, read(args.filled))))
