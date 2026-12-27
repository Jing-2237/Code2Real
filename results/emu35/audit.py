"""Reconcile the Emu 3.5 sharing bundle with the public benchmark, without executing HTML."""
import argparse
import csv
import hashlib
import io
import json
import re
import statistics
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
VIEW = BASE / "viewer"
PATHS = "BCD"
MAIN = ["text", "images"] + [p + n for p in PATHS for n in "012"]
EXTRA = [p + "E" + n for p in PATHS for n in "12"]
CASES = [f"Q{i:02d}" for i in range(1, 21)]


def check(ok, context):
    if not ok:
        raise ValueError(f"Archive mismatch at {context}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def page(name):
    s = (VIEW / "pages" / (name + ".html")).read_text("utf8")
    # Only read the JSON literal. Never run script tags.
    return json.JSONDecoder().raw_decode(s.split("const data=", 1)[1])[0]


@lru_cache(maxsize=None)
def case_file(q, name):
    return json.loads((ROOT / "cases" / q / (name + ".json")).read_text("utf8"))


def check_packet(q, cond, step, x, credits):
    label = f"{q}/{cond}/R{step}"
    base = cond in ("text", "images")
    route = "B" if base else cond[0]
    plan = case_file(q, "sandbox/" + route)[step - 1]
    index = case_file(q, "sandbox/index")
    texts = {v["id"]: v for v in index["texts"]}
    images = {v["id"]: v for v in index["images"]}
    sources = {v["id"]: v for v in case_file(q, "sources")["images"]}
    check(x["prompt"] == case_file(q, "task")["prompt"]["zh"], label + " prompt")
    check(x["query"] == (None if base else plan["query"]), label + " query")
    check(x["texts"] == ([] if base else [texts[t] for t in plan["texts"]]), label + " texts")
    ids = [ref["id"] for ref in x["images"]]
    check(ids == ([] if cond == "text" else plan["images"]), label + " refs")
    for ref in x["images"]:
        ident = ref["id"]
        image, source = images[ident], sources[ident]
        file = f"ref-{image['sha256'][:16]}.webp"
        check(ref["file"] == "../images/" + file and source["scope"] == "public", label)
        check(ref["url"] == source["page"] and ref["license"] == source.get("license_url", ""), label)
        check(ref["credit"] == source["author"] + " · " + source["license"], label)
        check(ref["caption"] == (None if base else image["caption"]), label + " caption")
        visible = [{k: r[k] for k in ("name", "look")} for r in image.get("regions", [])
                   if route + str(step) in r["rounds"]]
        check(ref["regions"] == ([] if base else visible), label + " regions")
        if file not in credits:
            original = f"cases/{q}/{image['file']}"
            check(digest(ROOT / original) == image["sha256"], original)
            credits[file] = dict(preview="viewer/images/" + file, case=q, image=ident,
                                 original=original, original_sha256=image["sha256"],
                                 credit=ref["credit"], source=ref["url"], license=ref["license"])
        check((credits[file]["case"], credits[file]["image"]) == (q, ident), file)
    return " ".join(ids), " ".join(t["id"] for t in x["texts"])


def local(path):
    if not path:
        return ""
    check(re.fullmatch(r"\.\./images/[a-z]+-[a-f0-9]{16}\.(webp|png)", path), path)
    return "viewer/" + path[3:]


def code_mask(layer, action, sensitivity):
    with Image.open(BASE / layer) as im:
        arr = np.asarray(im)
        mask = np.any(arr[:, :, :3] != 255, axis=2) if action == "draw" else arr[:, :, 3] > 0
    h, w = mask.shape
    cells = int(mask.reshape(h // 16, 16, w // 16, 16).any(axis=(1, 3)).sum())
    if sensitivity:
        check(cells == sensitivity["touched"] and h*w//256 == sensitivity["total"], layer)
    return int(mask.sum()), cells


def review_chain(batch, key, chain, gallery, credits):
    q, c = chain["case"], chain["condition"]
    expected = 1 if c in ("text", "images") else case_file(q, "task")["rounds"]
    check(key == q + "-" + c and chain["total"] == expected, key)
    rows, failed = chain["rows"], chain["failed"]
    check(0 < len(rows) <= expected and (failed or len(rows) == expected), key)
    reason = ""
    if batch == "full":
        g = gallery[key]
        check(g["rounds"] == expected and (g["state"] == "failed") == failed, key)
        check(g["photos"] == [dict(file=r["photo"], step=r["n"]) for r in rows if r.get("photo")], key)
        if failed:
            check(c in EXTRA and g["failure"]["at"] == len(rows), key)
            reason = g["failure"]["reason"]
            check(reason in rows[-1]["note"], key)
    previous = ""
    for n, r in enumerate(rows, 1):
        where = f"{batch}/{key}/R{n}"
        x, action = r["x"], r["action"]
        first = "self" if c in EXTRA else "draw" if c.endswith(("1", "2")) else "none"
        later = "retouch" if c.endswith("E2") else "overlay" if c.endswith("2") else "continue"
        check(n == r["n"] and action == (first if n == 1 else later), where)
        refs, texts = check_packet(q, c, n, x, credits)
        images = {title: local(v) for title, v in r["images"]}
        check(images.get("上轮成片", "") == previous, where + " previous")
        photo, layer = local(r.get("photo")), local(r.get("layer"))
        check(images.get("Emu 成片", "") == photo and bool(photo) != (failed and n == len(rows)), where)
        guide = images.get("合成指导图", images.get("白底首稿", ""))
        sketch = images.get("Emu 自画稿", "")
        check(bool(sketch) == (action in ("self", "retouch")), where)
        check(bool(guide) == bool(layer) == (bool(photo) and action not in ("none", "continue")), where)
        if photo:
            check(r["inputs"] == len(x["images"]) + int(bool(guide or previous)), where + " count")
            check(bool(x["canvas"]) == bool(guide or previous), where + " canvas")
        px = cells = ""
        sig = r.get("sensitivity", {})
        if action in ("draw", "overlay"):
            px, cells = code_mask(layer, action, sig)
        yield dict(batch=batch, case=q, condition=c, step=n, action=action, references=refs,
                   texts=texts, inputs=r.get("inputs", ""), previous=previous, draft_emu=sketch,
                   extracted=local(r.get("extracted")), layer=layer, guide=guide, photo=photo,
                   final=int(bool(photo) and n == expected), failure=reason if not photo else "",
                   code_pixels=px, cells_16=cells, reported_changed_touched=sig.get("changed_touched", ""),
                   reported_changed_total=sig.get("changed", ""))
        previous = photo


def to_csv(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def summarize(rows):
    layers = [r for r in rows if r["action"] == "overlay"]
    return dict(chains=len({(r["case"], r["condition"]) for r in rows}),
                completed=sum(r["final"] for r in rows), rounds=len(rows),
                photo_records=sum(bool(r["photo"]) for r in rows),
                distinct_photo_paths=len({r["photo"] for r in rows if r["photo"]}),
                render_inputs=dict(sorted(Counter(r["inputs"] for r in rows if r["photo"]).items())),
                actions=dict(sorted(Counter(r["action"] for r in rows).items())),
                stopped_by_reason=dict(sorted(Counter(r["failure"] for r in rows if r["failure"]).items())),
                overlay_pixels=sum(r["code_pixels"] for r in layers),
                overlay_median=statistics.median(r["code_pixels"] for r in layers) if layers else None,
                overlay_cells=sum(r["cells_16"] for r in layers))


def audit():
    full, pilot, gallery = page("full"), page("pilot"), page("gallery")
    expected = {q + "-" + c for q in CASES for c in MAIN + EXTRA}
    check(set(full) == set(gallery) == expected and gallery == page("compare"), "condition matrix")
    credits, rows = {}, []
    for batch, data in [("pilot", pilot), ("full", full)]:
        for key, chain in data.items():
            rows.extend(review_chain(batch, key, chain, gallery, credits))
    with (ROOT / "Emu-Handoff/pilot.csv").open(encoding="utf-8-sig") as stream:
        plan = list(csv.DictReader(stream))
    trial = [r for r in rows if r["batch"] == "pilot"]
    check(len(plan) == len(trial), "pilot length")
    for p, r in zip(plan, trial):
        check(all(str(r[k]) == p[k] for k in ("case", "condition", "step", "action", "references", "texts"))
              and str(r["inputs"]) == p["total_images"] and bool(r["final"]) == (p["final"] == "True"), p)
    runs = [r for r in rows if r["batch"] == "full"]
    files = {r[k] for r in rows for k in ("photo", "guide", "layer", "draft_emu", "extracted") if r[k]}
    files.update(v["preview"] for v in credits.values())
    check(files == {p.relative_to(BASE).as_posix() for p in (VIEW/"images").iterdir()}, "image inventory")
    for name in sorted(files):
        with Image.open(BASE / name) as im:
            im.load()
    # Digest the unmodified files in stable relative-path order, independent of ZIP metadata.
    tree = hashlib.sha256()
    for f in sorted(p for p in VIEW.rglob("*") if p.is_file()):
        tree.update(f"{digest(f)}  {f.relative_to(VIEW).as_posix()}\n".encode())
    summary = dict(html=len(list(VIEW.rglob("*.html"))), images=len(files), references=len(credits),
                   viewer_sha256=tree.hexdigest(), pilot=summarize(trial), full=summarize(runs),
                   original=summarize([r for r in runs if r["condition"] in MAIN]),
                   E1=summarize([r for r in runs if r["condition"].endswith("E1")]),
                   E2=summarize([r for r in runs if r["condition"].endswith("E2")]))
    first = {(r["case"], r["condition"]): r for r in runs if r["step"] == 1}
    for typ, field in [("", "layer"), ("E", "draft_emu"), ("E", "photo")]:
        summary["same_R1_" + field] = sum(
            bool(first[q, p+typ+"1"][field]) and first[q, p+typ+"1"][field] == first[q, p+typ+"2"][field]
            for q in CASES for p in PATHS)
    return {"rounds.csv": to_csv(rows),
            "credits.csv": to_csv(sorted(credits.values(), key=lambda r: (r["case"], r["image"]))),
            "summary.json": json.dumps(summary, indent=2, ensure_ascii=False) + "\n"}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Refresh the three derived data files")
    output = cli.parse_args().write
    for name, content in audit().items():
        file = BASE / name
        if output:
            file.write_text(content, encoding="utf8", newline="\n")
        else:
            check(file.read_bytes() == content.encode("utf8"), name)
        print("Wrote" if output else "Verified", name)
