"""Export the image viewer data from the archived JSON literals without executing HTML."""
import argparse
import json
from pathlib import Path


def read_page(viewer, name):
    content = (viewer / "pages" / f"{name}.html").read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(content.split("const data=", 1)[1])[0]


def build(repo):
    viewer = repo / "results/emu35/viewer"
    images = {p.name for p in (viewer / "images").iterdir() if p.is_file()}
    used = set()

    def image(path):
        if not path:
            return ""
        name = Path(path).name
        if name not in images or path != "../images/" + name:
            raise ValueError(f"Invalid image path {path}")
        used.add(name)
        return name

    cases = []
    for path in sorted((repo / "cases").glob("Q*/task.json")):
        task = json.loads(path.read_text(encoding="utf-8"))
        cases.append(dict(id=task["id"], title=task["title"], category=task["category"],
                          prompt=task["prompt"]["zh"], rounds=task["rounds"]))
    tasks = {task["id"]: task for task in cases}
    data = {"cases": cases}
    gallery = read_page(viewer, "gallery")
    for batch in ("full", "pilot"):
        output = data[batch] = {}
        for key, chain in read_page(viewer, batch).items():
            case, condition = chain["case"], chain["condition"]
            task = tasks[case]
            failure = gallery[key].get("failure") if batch == "full" else None
            assert key == case + "-" + condition
            assert bool(failure) == chain["failed"]
            assert chain["total"] == (1 if condition in {"text", "images"} else task["rounds"])
            rows = []
            for i, row in enumerate(chain["rows"], 1):
                x, named = row["x"], dict(row["images"])
                assert row["n"] == i and task["prompt"] == x["prompt"]
                refs = []
                for src in x["images"]:
                    fields = {k: src.get(k) or "" for k in ("id", "caption", "credit", "url", "license")}
                    regions = [dict(name=r["name"], look=r["look"]) for r in src.get("regions", [])]
                    refs.append(dict(**fields, file=image(src["file"]), regions=regions))
                reason = failure["reason"] if failure and failure["at"] == i else ""
                item = dict(
                    n=i, action=row["action"], photo=image(row.get("photo")),
                    previous=image(named.get("上轮成片")),
                    guide=image(named.get("白底首稿") or named.get("合成指导图")),
                    layer=image(row.get("layer")), draft=image(named.get("Emu 自画稿")),
                    extracted=image(row.get("extracted")), failure=reason,
                    note=row.get("note") or "", query=x.get("query") or "",
                    refs=refs, texts=x["texts"],
                )
                assert item["previous"] == (rows[-1]["photo"] if rows else "")
                assert bool(item["photo"]) != bool(reason)
                assert all(Path(p).name in item.values() for p in named.values())
                rows.append(item)
            assert len(rows) == (failure["at"] if failure else chain["total"])
            output[key] = dict(case=case, condition=condition, total=chain["total"],
                               failed=chain["failed"], rows=rows)
        rounds = [r for chain in output.values() for r in chain["rows"]]
        counts = (len(output), len(rounds), sum(bool(r["photo"]) for r in rounds),
                  sum(bool(r["failure"]) for r in rounds))
        assert counts == ((340, 943, 845, 98) if batch == "full" else (8, 27, 27, 0))
        print(batch, "chains, rounds, renders, failures:", counts)
    assert len(cases) == 20
    assert used == images and len(used) == 1908, (len(used), len(images), images - used)
    print(len(used), "unique images, zero missing or unreferenced files")
    return data


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=here.parents[2])
    parser.add_argument("--output", type=Path, default=here / "data.js")
    args = parser.parse_args()
    text = json.dumps(build(args.repo), ensure_ascii=False, separators=(",", ":"))
    script = "window.FRAMES=" + text.replace("<", "\\u003c") + ";\n"
    args.output.write_text(script, encoding="utf-8", newline="\n")
    print(args.output, args.output.stat().st_size, "bytes")
