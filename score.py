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


def micro_form(qid):
    if qid not in CASES:
        raise ValueError("题号错误")
    items = read(ROOT / "evaluation" / qid / "micro.json")
    return {"case": qid, "micro": [
        {**{key: item[key] for key in ("id", "name", "check", "image", "box")},
         "score": None, "na_type": "", "reason": ""} for item in items]}


def micro_score(qid, ballot):
    template = micro_form(qid)
    rows = ballot.get("micro") if isinstance(ballot, dict) else None
    if not isinstance(rows, list) or ballot.get("case") != qid or len(rows) != len(template["micro"]):
        raise ValueError("微结构题号或项目数不符")
    values, exclusions = [], []
    for row, expected in zip(rows, template["micro"]):
        if not isinstance(row, dict) or any(row.get(k) != expected[k] for k in ("id", "name", "check", "image", "box")):
            raise ValueError("微结构检查项不符")
        value = row.get("score")
        if value == "NA":
            kind, reason = row.get("na_type"), row.get("reason")
            if kind not in ("occlusion", "scale") or not isinstance(reason, str) or not reason.strip():
                raise ValueError("NA 须填 na_type（occlusion 或 scale），并在 reason 说明图中具体遮挡物或尺寸限制")
            exclusions.append({"id": row["id"], "na_type": kind, "reason": reason.strip()})
        elif type(value) in (int, float) and value in (0, .5, 1):
            values.append(value)
        else:
            raise ValueError("微结构分值须为 0、0.5、1 或 NA")
    return {"case": qid, "assessable": len(values), "items": len(rows),
            "coverage_percent": round(100 * len(values) / len(rows), 2),
            "micro_percent": round(100 * sum(values) / len(values), 2) if values else None,
            "exclusions": exclusions}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=CASES)
    ap.add_argument("--micro", action="store_true", help="独立生成或计算微结构评分单")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--blank", type=Path)
    mode.add_argument("--filled", type=Path)
    args = ap.parse_args()
    if args.blank:
        args.blank.parent.mkdir(parents=True, exist_ok=True)
        with args.blank.open("x", encoding="utf-8") as f:
            f.write(dump((micro_form if args.micro else form)(args.case)))
    else:
        print(dump((micro_score if args.micro else score)(args.case, read(args.filled))))
