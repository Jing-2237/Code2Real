"""预览固定检索索引。正式实验使用 trial.py，逐轮接收真实渲染。"""
import argparse
from sandbox import CASES, ROOT, Sandbox, dump, read

CONDITIONS = ["text", "images"] + [s + n for s in "BCD" for n in "012"]
PHOTO = {
    "zh": "现在生成并交回一张符合题意的干净写实照片。证据图按所附图注参考，成片中去除线点、图解标记和说明文字。",
    "en": "Generate and return one clean, realistic photograph now. Follow available evidence captions and remove all guide strokes, dots, diagram marks and explanatory labels from the photograph.",
}
ROUTES = {
    "zh": {"B": "首轮安排完整场面，后续逐轮细化已出现的同一实例。", "D": "从关键局部开始，首轮构图为向外扩展留足空间，后续沿局部关系补全周围场景。"},
    "en": {"B": "Compose the whole scene first, then progressively refine the same existing instances.", "D": "Start from a key detail, leaving space in the original composition for later rounds to expand outward into the surroundings."},
}
INPUTS = {
    "zh": {"none": "", "draw": "使用 guide.png 的白底彩线点布局构图。", "overlay": "guide.png 是上一轮实际照片与本轮新增线点的合成图。把线点所指结构融入自然场景。", "continue": "使用上一轮实际干净照片 previous.png 和本轮资料继续生成。"},
    "en": {"none": "", "draw": "Use the colored lines and dots on white in guide.png to compose the scene.", "overlay": "Use guide.png, the last actual photograph with only this round’s new marks overlaid. Integrate the indicated structure into the natural scene.", "continue": "Continue from the last actual clean photograph previous.png and this round’s evidence."},
}


def packet(box, condition, step, lang="zh"):
    if condition not in CONDITIONS:
        raise ValueError("未知实验条件")
    single = condition in ("text", "images")
    end = 1 if single else box.task["rounds"]
    if not 1 <= step <= end:
        raise ValueError("该条件没有这一轮")
    if single:
        data = dict(case=box.id, prompt=box.task["prompt"][lang], images=[], texts=[], round=1)
        if condition == "images":
            for row in box.replay("B", 1, lang)["images"]:
                data["images"].append({k: row[k] for k in ("id", "file", "sha256")})
        action, route = "none", ""
    else:
        strategy, mode = condition
        data = box.replay(strategy, step, lang)
        rules = read(ROOT / "protocol.json")
        if strategy == "C":
            route = rules["C"]["first" if step == 1 else "later"][lang]
        else:
            route = ROUTES[lang][strategy]
        if step == 1:
            action = "none" if mode == "0" else "draw"
        else:
            action = "overlay" if mode == "2" else "continue"
    renderer_input = {"draw": "guide.png", "overlay": "guide.png",
                      "continue": "previous.png", "none": None}[action]
    data.update(condition=condition, action=action, final_round=step == end,
                previous_render_round=step - 1 if step > 1 else None,
                renderer_input=renderer_input, render_required=True,
                instruction=" ".join(filter(None, [route, INPUTS[lang][action], PHOTO[lang]])))
    if any(i.get("regions") for i in data["images"]):
        data["instruction"] += " " + (
            "regions 的框只定位参考照片上的证据。按成片机位和真实可见尺度还原接点与遮挡，细到无法分辨的结构仅保留明暗节奏，不画框。"
            if lang == "zh" else "Region boxes locate evidence in reference photos. Respect visibility, junctions and occlusion in the target view. Merge unresolved details into tonal variations. Never render a box.")
    if action in ("draw", "overlay"):
        template = rules["brief" if action == "draw" else "overlay_brief"][lang]
        focus = rules["C" if strategy == "C" else "BD"][action][lang]
        brief = template.replace("{focus}", focus)
        data["coder"] = {"model": rules["coder"], "brief": route + " " + brief}
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=CASES)
    ap.add_argument("condition", choices=CONDITIONS)
    ap.add_argument("step", type=int, nargs="?", default=1)
    ap.add_argument("--lang", choices=("zh", "en"), default="zh")
    args = ap.parse_args()
    data = packet(Sandbox(args.case), args.condition, args.step, args.lang)
    print(dump({"index_preview": True, "run_with": "trial.py", "case": args.case,
                "condition": args.condition, "round": args.step, "action": data["action"],
                "images": [row["id"] for row in data["images"]],
                "texts": [row["id"] for row in data["texts"]]}))


if __name__ == "__main__":
    main()
