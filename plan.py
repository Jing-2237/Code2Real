"""列举所有试验的可见输入摘要，便于编排与复查。无需调用任何模型。"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from sandbox import ROOT, CASES, Sandbox, read
from experiment import packet, CONDITIONS


def schedule(lang="zh"):
    edition = read(ROOT / "manifest.json")["edition"]
    for q in CASES:
        box = Sandbox(q)
        for condition in CONDITIONS:
            n = 1 if condition in ("images", "text") else box.task["rounds"]
            for step in range(1, n + 1):
                p = packet(box, condition, step, lang)
                evidence = {key: p.get(key) for key in ("prompt", "query", "images", "texts")}
                signature = json.dumps(evidence, ensure_ascii=False, sort_keys=True).encode()
                yield dict(edition=edition, lang=lang, case=q, condition=condition, step=step,
                           images=[i["id"] for i in p["images"]], texts=[t["id"] for t in p["texts"]],
                           evidence_sha256=sha256(signature).hexdigest(), action=p["action"],
                           coder=p.get("coder", {}).get("model"), final=p["final_round"],
                           previous_render_round=p["previous_render_round"],
                           renderer_input=p["renderer_input"], render_required=p["render_required"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--lang", choices=("zh", "en"), default="zh")
    args = ap.parse_args()
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with args.out.open("x", encoding="utf-8", newline="\n") as f:
        for row in schedule(args.lang):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
