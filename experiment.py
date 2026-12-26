"""逐轮导出。把输入交给你选择的模型，本程序不会调用网络或执行模型代码。"""
from __future__ import annotations

import argparse
from pathlib import Path
from sandbox import CASES, ROOT, Sandbox, dump, read

CONDITIONS = ["text", "images"] + [s + n for s in "BCD" for n in "012"]
PHOTO = {
    "zh": "最终交付一张符合题意的真实摄影质感图像。证据图只按图注说明的用途参考。代码和线稿只用于规划，不在成片中保留线稿、标记或说明文字。",
    "en": "Deliver one photographic image. Use evidence only as described in each caption. Code and line sketches are planning tools. Keep diagram marks and explanatory labels out of the photograph.",
}
ACTION = {
    "zh": {
        "none": "本轮不写代码，不使用草稿。",
        "draw": "用简短的 Python 绘制结构草稿。单独命名物体、锚点和可调参数，保持遮挡和接触关系可修改。",
        "revise": "基于已有代码和本轮材料调整草稿。沿用已有的物体名称和接口，只修改相关参数或绘制函数。",
        "freeze": "沿用首轮草稿，不改代码或重画。用本轮信息补充成片细节。",
    },
    "en": {
        "none": "Use no code or sketch.",
        "draw": "Draw a structural sketch in simple Python. Name objects, anchors and parameters. Keep occlusion and contact editable.",
        "revise": "Revise the previous code using this round's evidence. Preserve names and interfaces. Change only the relevant parameters or drawing functions.",
        "freeze": "Keep the first sketch fixed. Use the new evidence without rewriting or redrawing it.",
    },
}
ROUTES = {
    "zh": {"B": "首轮安排完整场面，后续逐步细化已有对象。", "C": "按本轮检索加入新的对象或空间层，保留已有对象及自然遮挡。", "D": "从关键局部出发，沿物体间的关系向外补全场景。"},
    "en": {"B": "Arrange the full scene first, then refine objects already present.", "C": "Add objects or spatial layers suggested by this search, retaining earlier elements with natural occlusion.", "D": "Start with a key detail and expand outward to connected objects and surroundings."},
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
            # 使用同题 B 首轮三张图，图片基线不给图注、检索词或资料卡。
            for row in box.replay("B", 1, lang)["images"]:
                data["images"].append({k: row[k] for k in ("id", "file", "sha256")})
        action, route = "none", ""
    else:
        strategy, mode = condition
        data = box.replay(strategy, step, lang)
        route = ROUTES[lang][strategy]
        action = "none" if mode == "0" else "draw" if step == 1 else "freeze" if mode == "1" else "revise"
    data.update(condition=condition, action=action, final_round=step == end,
                instruction=" ".join(filter(None, [route, ACTION[lang][action], PHOTO[lang]])))
    # v1 只在需要新代码时分派编程模型。沿用首轮时禁止再次写代码。
    if action in ("draw", "revise"):
        rules = read(ROOT / "protocol.json")
        data["coder"] = {"model": rules["coder"], "brief": rules["brief"][lang],
                         "previous_code_required": action == "revise"}
    if action == "freeze":
        data["reuse_sketch_from_round"] = 1
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=CASES)
    ap.add_argument("condition", choices=CONDITIONS)
    ap.add_argument("step", type=int, nargs="?", default=1)
    ap.add_argument("--lang", choices=("zh", "en"), default="zh")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    box = Sandbox(args.case)
    data = packet(box, args.condition, args.step, args.lang)
    if args.out:
        box.export(data, args.out)
    print(dump(data))


if __name__ == "__main__":
    main()
