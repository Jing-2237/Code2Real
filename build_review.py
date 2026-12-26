"""从各题 JSON 重新生成本地编者页面。内嵌文字和相对路径，不内嵌图像字节。"""
import json
from base64 import b64encode
from sandbox import ROOT, CASES, read, Sandbox


def data():
    rows = []
    for q in CASES:
        box = Sandbox(q)
        rubric = read(ROOT / "evaluation" / q / "rubric.json")
        notes = {k: rubric[k] for k in ("focus", "edit_probe", "review_note")}
        strategies = {k: read(box.folder / "sandbox" / (k + ".json")) for k in "BCD"}
        details = rubric["checks"]["fidelity"][-rubric["detail_count"]:]
        study = read(ROOT / "evaluation" / q / "study.json")
        micro = read(ROOT / "evaluation" / q / "micro.json")
        rows.append(dict(box.task, **box.index, **notes, strategies=strategies, details=details,
                         study=study, micro=micro))
        if q == "Q03":
            layer = ROOT / "examples" / "Q03-detail" / "layer.png"
            rows[-1]["eaveLayer"] = "data:image/png;base64," + b64encode(layer.read_bytes()).decode()
    return rows


def page():
    file = ROOT / "index.html"
    html = file.read_text(encoding="utf-8")
    start = html.index("const tasks = ")
    end = html.index("\n", start)
    encoded = json.dumps(data(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return html[:start] + "const tasks = " + encoded + ";" + html[end:]


if __name__ == "__main__":
    (ROOT / "index.html").write_text(page(), encoding="utf-8", newline="\n")
