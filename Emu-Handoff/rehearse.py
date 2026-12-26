"""Offline controller and attachment rehearsal. No generated results or scores."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageChops

from emu_input import prepare, rgb_images


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def offline(event, args):
    if event.startswith("socket."):
        raise RuntimeError("No network in the rehearsal")


def replay_demo(root, tmp):
    """Only this fixture uses archived photographs. It ends at the R3 dispatch."""
    from trial import start, apply_input, digest
    example = root / "examples/Q03-B2"
    run = tmp / "archived"
    start(run, "Q03", "B2")
    apply_input(run, root / "reference/Q03/stages/B1.png", "guide")
    apply_input(run, example / "r1.png", "accept")
    apply_input(run, example / "marks.json", "guide")
    second = run / "round-02/renderer"
    req = prepare(second)
    guide = rgb_images(second, req)[0]
    with Image.open(example / "guide.png") as expected:
        require(guide.tobytes() == expected.convert("RGB").tobytes(), "Demo guide differs")
    with Image.open(run / "round-01/render.png") as base:
        delta = ImageChops.difference(guide, base)
        crop = delta.crop(delta.getbbox())
        count = sum(any(crop.getpixel((x, y))) for y in range(crop.height) for x in range(crop.width))
    require(count == 1420, "Unexpected demo overlay")
    state = apply_input(run, example / "r2.png", "accept")
    r2 = digest(run / "round-02/render.png")
    require(state["round"] == 3 and state["phase"] == "coder" and
            digest(run / "round-03/coder/previous.png") == r2 != digest(second / "guide.png"),
            "R3 did not start from the clean R2")
    return {"source": "archived imagegen example, not Emu", "R2_files": req["files"],
            "guide_changed_pixels": count, "R2_and_R3_previous_sha256": r2}


def walk(cases, tmp, lang):
    from trial import start, apply_input, digest, current
    from experiment import CONDITIONS
    from sandbox import Sandbox, read
    from score import form, score, micro_form, micro_score
    totals, images, longest = Counter(), Counter(), (0, "")
    evidence = {}
    # Deliberately tiny, synthetic fixtures for file and state transitions only.
    sketch = Image.new("RGB", (80, 64), "white")
    ImageDraw.Draw(sketch).line((3, 3, 75, 55), fill="black")
    sketch.save(tmp / "sketch.png")
    dot = [dict(name="test", type="dot", points=[[8, 8]], color="#ff00ff", width=2)]
    (tmp / "marks.json").write_text(json.dumps(dot), encoding="utf-8")
    for case in cases:
        box = Sandbox(case)
        for cond in CONDITIONS:
            n = box.task["rounds"] if cond[0] in "BCD" else 1
            with TemporaryDirectory(dir=tmp) as scratch:
                run = Path(scratch) / "run"
                state = start(run, case, cond, lang)
                for r in range(1, n + 1):
                    label = f"{case}/{cond}/R{r}"
                    require(r == state["round"], label)
                    folder = run / current(state)
                    nxt = run / f"round-{r+1:02d}"
                    coding = n > 1 and (cond[1] == "2" or (r == 1 and cond[1] == "1"))
                    if coding:
                        require(state["phase"] == "coder" and not (folder / "renderer").exists(), label)
                        coder = read(folder / "coder/input.json")
                        require(coder["model"] == "GPT-6.2", label)
                        if r > 1:
                            require(digest(folder / "coder/previous.png") == state["renders"][-1], label)
                        name = "marks.json" if r > 1 else "sketch.png"
                        state = apply_input(run, tmp / name, "guide")
                        totals["overlay" if r > 1 else "draw"] += 1
                    require(state["phase"] == "renderer" and not nxt.exists(), label)
                    view = folder / "renderer"
                    data = read(view / "input.json")
                    if cond[0] == "C":
                        require(state.get("c_revision") == "correction-1", label)
                        expected_phrase = (("完整场景" if r == 1 else "就地纠偏") if lang == "zh"
                                           else ("full scene" if r == 1 else "in place"))
                        for text in [data["instruction"]] + ([coder["instruction"]] if coding else []):
                            require(expected_phrase in text and "{focus}" not in text, label)
                            require("不要提前画入" not in text and "pre-empt" not in text, label)
                        totals["C_render_packets_checked"] += 1
                    req = prepare(view)
                    files = req["files"]
                    expected = "guide.png" if coding else ("previous.png" if r > 1 else None)
                    require(data.get("canvas", {}).get("file") == expected, label)
                    require(not ((view / "guide.png").exists() and (view / "previous.png").exists()), label)
                    if expected == "previous.png":
                        require(digest(view / expected) == state["renders"][-1], label)
                    if n > 1:
                        key = (case, cond[0], r)
                        fixed = {k: data[k] for k in ("prompt", "query", "images", "texts")}
                        require(evidence.setdefault(key, fixed) == fixed, label)
                        if coding:
                            require(all(coder[k] == v for k, v in fixed.items()), label)
                    require(len(files) == (0 if cond == "text" else 3 + int(bool(expected))), label)
                    frames = rgb_images(view, req)
                    require(all(im.mode == "RGB" for im in frames), label)
                    if n > 1:
                        for im, row in zip(frames[-3:], data["images"]):
                            require(im.size == (row["width"], row["height"]), label)
                    del frames
                    images[len(files)] += 1
                    longest = max(longest, (len(req["text"]), label))
                    totals["renderer"] += 1
                    fixture = Image.new("RGB", (70 + r, 64), (50, 110, 75))
                    ImageDraw.Draw(fixture).line((2, 3, 40, 45), fill="red", width=4)
                    fixture.save(tmp / "fixture.png")
                    state = apply_input(run, tmp / "fixture.png", "accept")
                require(state["phase"] == "done" and len(state["renders"]) == n, label)
                totals["done"] += 1
        # Arithmetic checks with fictitious ballots. Never score the fixtures.
        basic, micro = form(case), micro_form(case)
        for group in basic.values():
            for row in group:
                row["score"] = 0.5
        for row in micro["micro"]:
            row["score"] = 0.5
        require(score(case, basic)["total"] == micro_score(case, micro)["micro_percent"] == 50, case)
        totals["ballot_pairs_checked"] += 1
        print(case, "ok", file=sys.stderr, flush=True)
    if len(cases) == 20:
        require([totals[k] for k in ("done", "renderer", "draw", "overlay")] == [220,733,120,171], "budget")
        require(len(evidence) == 231 and images == {0:20, 3:80, 4:633}, "attachment count")
    return {**totals, "reference_parity_groups": len(evidence), "image_count_histogram": dict(images),
            "longest_fixture_request_chars": longest[0], "longest_fixture_request": longest[1]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True, help="Code2Real repository root")
    ap.add_argument("--all", action="store_true", help="All cases instead of Q01")
    ap.add_argument("--lang", choices=["zh", "en"], default="zh")
    ap.add_argument("--report", type=Path, help="New JSON file outside the role directories")
    args = ap.parse_args()
    sys.addaudithook(offline)
    root = args.repo.resolve(strict=True)
    sys.path.insert(0, str(root))
    from sandbox import CASES, read
    protocol = read(root / "protocol.json")
    cases = CASES if args.all else ["Q01"]
    with TemporaryDirectory(prefix="c2r-rehearsal-") as scratch:
        tmp = Path(scratch)
        summary = dict(edition=read(root / "manifest.json")["edition"], protocol=protocol["version"],
                       revision=protocol["evidence_revision"], c_revision=protocol["C"]["revision"],
                       lang=args.lang, cases=len(cases),
                       model_calls=0, archived_example=replay_demo(root, tmp),
                       synthetic_fixture_walk=walk(cases, tmp, args.lang))
    doc = json.dumps(summary, ensure_ascii=False, indent=2)
    print(doc)
    if args.report:
        with args.report.open("x", encoding="utf-8", newline="\n") as fp:
            fp.write(doc + "\n")


if __name__ == "__main__":
    main()
