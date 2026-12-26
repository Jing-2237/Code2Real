"""断开 Python 套接字后，自检离线题包。--render 还会运行仓库内的参考草稿。"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from sandbox import CASES, ROOT, Sandbox, dump, read
from experiment import CONDITIONS, packet
from score import form, score, micro_form, micro_score
from build_review import page


def offline(event, args):
    if event.startswith("socket."):
        raise RuntimeError("自检禁止网络请求")


def check(value, message):
    if not value:
        raise ValueError(message)


def render_check(box, stats):
    from render import sketch
    from check_lines import inspect_lines
    q = box.id
    original, edited = sketch(q), sketch(q, edit=True)
    reference = original.tobytes()
    check(reference != edited.tobytes(), q + " 编辑无变化")
    check(inspect_lines(edited)["passed"], q + " 编辑线稿检查未通过")
    for s in "BCD":
        prev = None
        for i in range(1, box.task["rounds"] + 1):
            image = sketch(q, s, i)
            report = inspect_lines(image)
            check(report["passed"], f"{q}/{s}{i} 线稿异常 {report}")
            pixels = image.tobytes()
            check(pixels != prev, f"{q}/{s}{i} 相邻草稿相同")
            prev = pixels
            stats["reference_geometry_checks"] += 1
        check(prev == reference, q + s + " 末轮与目标构图不同")
    stats["edited_sketches"] += 1


def references(folder, rows, prefix, known, public, stats):
    source = read(folder / "sources.json")
    credits = {row["id"]: row for row in source["images"]}
    check(len(rows) == len(credits), str(folder))
    files = set()
    for item in rows:
        key = item["id"]
        check(key.startswith(prefix) and item["caption"].strip(), str(item))
        path = folder / item["file"]
        base = folder / ("images" if prefix == "H" else "sandbox/images")
        check(path.resolve().parent == base.resolve(), str(path))
        check(path.is_file() and not path.is_symlink(), str(path))
        checksum = sha256(path.read_bytes()).hexdigest()
        check(checksum == item["sha256"] and checksum not in known, f"{path} 重图或校验失败")
        known.add(checksum)
        files.add(path)
        with Image.open(path) as im:
            im.load()
            check(im.size == (item["width"], item["height"]), str(path))
        by = credits[key]
        check(by["license"] and by["author"] and by["page"].startswith("http"), str(by))
        if by["scope"] != "public":
            check(not public and by["scope"] == "local_only", str(path))
            stats["local_only"] += 1
        stats["images" if prefix == "I" else "holdout"] += 1
    check(files == {p for p in base.iterdir() if p.is_file() and not p.name.startswith(".")
                    and p.name.lower() != "thumbs.db"}, f"{folder} 文件与索引不一致")
    return source


def micro_check(box, stats):
    q = box.id
    rows = read(ROOT / "evaluation" / q / "micro.json")
    check(len(rows) >= 5, q + " 细部资料不足")
    check(len(set(row["term"] for row in rows)) == len(rows), q + " 检索词重复")
    stats["micro_checks"] += len(rows)
    stats["micro_images"] += len(set(row["image"] for row in rows))
    expected = {}
    for j, item in enumerate(rows, 1):
        i = item["image"]
        img = box.images[i]
        x, y, right, bottom = item["box"]
        check(item["id"] == f"M{j:02}" and all(item[k].strip() for k in ("look", "draw", "check", "name", "term")), q)
        check(all(type(v) is int for v in item["box"]) and
              0 <= x < right <= img["width"] and 0 <= y < bottom <= img["height"], q + i)
        check(box.search(item["term"], 1)["images"][0]["id"] == i, q + i + " 检索错位")
        region = {k: item[k] for k in ("name", "term", "box", "look")}
        check(dict(region, rounds=item["rounds"]) in img["regions"], q + i + " 图注不同步")
        if not item["rounds"]:
            stats["micro_search_only"] += 1
        for tag in item["rounds"]:
            check(tag != "B1" and tag[0] in "BCD" and 1 <= int(tag[1:]) <= box.task["rounds"], q + tag)
            expected.setdefault(tag, {}).setdefault(i, []).append(region)
    ballot = micro_form(q)
    for item in ballot["micro"]:
        item["score"] = 1
    result = micro_score(q, ballot)
    check(result["micro_percent"] == result["coverage_percent"] == 100, q)
    return expected


def validate_case(meta, public, known, stats, temp):
    q = meta["id"]
    box = Sandbox(q)
    n = box.task["rounds"]
    folder = box.folder
    ev = ROOT / "evaluation" / q
    regions = micro_check(box, stats)
    rubric = read(ev / "rubric.json")
    holdout = rubric["holdout"]
    check(3 <= n <= 5 and meta["rounds"] == n, q)
    check(len(box.images) == meta["images"] >= 22 and len(box.facts) == meta["texts"] >= 20, q)
    check(len(holdout) == meta["holdout"] >= 3, q)
    check((folder / "sandbox.py").read_bytes() == (ROOT / "sandbox.py").read_bytes(), q + " 入口漂移")
    refs = references(folder, box.index["images"], "I", known, public, stats)
    references(ev, holdout, "H", known, public, stats)
    study = read(ev / "study.json")
    gallery = study["images"]
    check(study["title"] and study["guide"] and len(gallery) == len(set(gallery)) >= 4, q)
    check(set(gallery) <= set(box.images), q + " 画前参考图号错误")
    check(all(refs["round_candidates"].get(k) for k in box.images), q + " 缺少适用轮次")
    stats["study_galleries"] += 1
    stats["study_images"] += len(gallery)
    check(set(refs["texts"]) == set(box.facts), q)
    check(len(refs["detail_evidence"]) == rubric["detail_count"] >= 2, q)
    for key, ids in refs["detail_evidence"].items():
        check(key in box.facts and ids and all(i in box.images for i in ids), q + key)
    stats["detail_checks"] += rubric["detail_count"]
    check(len(set(v["text"] for v in box.facts.values())) == len(box.facts), q)
    check(all(k in refs["legend"] or k in refs["documents"] for k in refs["texts"].values()), q)
    stats["texts"] += len(box.facts)
    ballot = form(q)
    for group in ballot.values():
        for row in group:
            row["score"] = 1
            stats["checks"] += 1
    check(score(q, ballot)["total"] == 100, q)
    check(packet(box, "text", 1)["images"] == [], q)
    baseline = packet(box, "images", 1)
    check(len(baseline["images"]) == 3 and not baseline["texts"] and
          all("caption" not in r and "regions" not in r for r in baseline["images"]), q)
    for s in "BCD":
        plan = read(folder / "sandbox" / (s + ".json"))
        check(len(plan) == n, q)
        for r, stage in enumerate(plan, 1):
            tag = s + str(r)
            check(stage["round"] == r and stage["goal"] and stage["query"], q + tag)
            check(len(stage["images"]) == len(set(stage["images"])) == 3, q + tag)
            check(len(stage["texts"]) == len(set(stage["texts"])) == 3, q + tag)
            with Image.open(ROOT / "reference" / q / "stages" / (tag + ".png")) as im:
                im.verify()
            for key in stage["images"] + stage["texts"]:
                check(tag in refs["round_candidates"][key], q + tag + key)
            data = box.replay(s, r)
            actual = {i["id"]: i["regions"] for i in data["images"] if "regions" in i}
            check(actual == regions.get(tag, {}), q + tag + " 局部越界或遗漏")
            if actual:
                stats["micro_rounds"] += 1
                stats["micro_returns"] += sum(len(v) for v in actual.values())
            check("goal" not in data and data["prompt"] == box.task["prompt"]["zh"], q + tag)
            for mode in "012":
                p = packet(box, s + mode, r)
                check(all(p[k] == v for k, v in data.items()), q + tag + mode)
                check(p["final_round"] == (r == n), q + tag)
                expected = (["none", "draw", "draw"] if r == 1 else ["continue", "continue", "overlay"])
                check(p["action"] == expected[int(mode)], q + tag)
                check(p["render_required"] and p["previous_render_round"] == (r-1 or None), q + tag)
                check("reuse_sketch_from_round" not in p, q + tag)
                if p["action"] in ("draw", "overlay"):
                    check(p["coder"]["model"] == "GPT-6.2", q + tag)
                    check(p["renderer_input"] == "guide.png", q + tag)
                    check(("previous.png" in p["coder"]["brief"]) == (r > 1), q + tag)
                    stats["planned_" + p["action"]] += 1
                    stats["planned_coder_calls"] += 1
                else:
                    check("coder" not in p, q + tag)
                    check(p["renderer_input"] == ("previous.png" if r > 1 else None), q + tag)
                stats["planned_renders"] += 1
            dest = box.export(data, temp / q / tag)
            expected = {"input.json"} | {i["file"] for i in data["images"]}
            real = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}
            check(real == expected and read(dest / "input.json") == data, q + tag + " 导出越界")
            first = box.search(stage["query"])
            check(first == box.search(stage["query"]) and first["images"], q + tag)
            stats["rounds"] += 1
        stats["routes"] += 1
    for filename in ["preview.png", "edit.png"]:
        with Image.open(ROOT / "reference" / q / filename) as im:
            im.verify()
    stats["cases"] += 1
    stats["conditions"] += len(CONDITIONS)
    stats["planned_renders"] += 2  # 两个单次基线
    return box


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    sys.addaudithook(offline)
    manifest = read(ROOT / "manifest.json")
    check(manifest["version"] == read(ROOT / "protocol.json")["version"] == "1.1", "协议版本不匹配")
    public = manifest["edition"] == "public"
    check([m["id"] for m in manifest["cases"]] == CASES, "题号不完整")
    check((ROOT / "index.html").read_text(encoding="utf-8") == page(), "请运行 build_review.py 同步页面")
    seen = set()
    stats = Counter()
    with TemporaryDirectory(prefix="code2real-") as tmp:
        for meta in manifest["cases"]:
            box = validate_case(meta, public, seen, stats, Path(tmp))
            if args.render:
                render_check(box, stats)
    check(stats["rounds"] == 231 and stats["checks"] == 363, "总数不符")
    check(stats["micro_checks"] == 117 and stats["micro_images"] == 83, "微小结构数量不符")
    check(stats["planned_coder_calls"] == 291, "代码轮次数量不符")
    check((stats["planned_renders"], stats["planned_draw"], stats["planned_overlay"]) ==
          (733, 120, 171), "逐轮渲染或叠线次数不符")
    report = {"edition": manifest["edition"], "status": "passed", "network": "Python sockets blocked",
              "unique_image_files": len(seen), **stats}
    if args.report:
        args.report.write_text(dump(report) + "\n", encoding="utf-8", newline="\n")
    print(dump(report))


if __name__ == "__main__":
    main()
