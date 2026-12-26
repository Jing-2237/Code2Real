"""Build GitHub-readable reviewer cards from the public benchmark. Standard library only."""
from html import escape

from sandbox import ROOT, CASES, Sandbox, read


OUT = ROOT / "docs" / "cases"
ROUTES = {
    "B": ("由整体深入细节", "先建立完整构图，再逐轮细化同一对象的结构、质感和光照。"),
    "C": ("由主体向周围纠偏", "首轮可以出现完整场景。已有物体就地修正，缺失才补。检查纠偏效果和原有关系是否保持，物体何时出现不计分。"),
    "D": ("从关键局部向外扩展", "先确定关键局部及其尺度，再沿接触、支承或视线关系向外扩展。"),
}
NOTICE = "**仅供编者与评委查阅。** 题卡包含后续资料、核对目标和评审判据。正式运行只向模型发放 [trial.py](../../trial.py) 当前返回的角色目录。"


def cell(text):
    return escape(text, quote=False).replace("|", "&#124;").replace("\n", " ")


def navigation(qid):
    n = CASES.index(qid)
    links = ["[全部题目](README.md)"]
    if n:
        links.append(f"[上一题 · {CASES[n-1]}]({CASES[n-1]}.md)")
    if n + 1 < len(CASES):
        links.append(f"[下一题 · {CASES[n+1]}]({CASES[n+1]}.md)")
    return "　·　".join(links)


def card(box, micro):
    q, task = box.id, box.task
    base = f"../../cases/{q}"
    source = read(box.folder / "sources.json")
    credits = {row["id"]: row for row in source["images"]}
    if set(credits) != set(box.images) or any(r["scope"] != "public" for r in credits.values()):
        raise ValueError(f"{q} contains unverified references")

    def image(key):
        item = box.images[key]
        if not box.image_path(item).is_file():
            raise FileNotFoundError(item["file"])
        return f"[{key}]({base}/{item['file']})"

    nav = navigation(q)
    content = [
        f"# {q} · {task['title']}", "", nav, "",
        f"{task['category']}　·　{task['location']}　·　每条路径 {task['rounds']} 轮　·　{len(micro)} 处微小结构",
        "", NOTICE, "",
        "[路径 B](#route-b)　·　[路径 C](#route-c)　·　[路径 D](#route-d)　·　[微小结构](#micro)　·　[文本](#texts)　·　[图注](#images)",
        "", "## 初始提示词", "", f"> {task['prompt']['zh']}", "",
        f"> {task['prompt']['en']}", "",
        f"[原始题意]({base}/task.json)　·　[参考线稿源码](../../reference/{q}/sketch.py)　·　[来源与署名]({base}/sources.json)",
        "", "单次实验选一种语言。下表的图文按实际返回顺序排列。点击图片编号打开原图，点击文本编号查看资料。", "",
    ]
    for route, (title, note) in ROUTES.items():
        content.extend([
            f'<a name="route-{route.lower()}"></a>', "", f"## {route} · {title}", "",
            f"{note} [检索计划]({base}/sandbox/{route}.json)", "",
            "| 轮次 | 检索词 | 编者核对目标 | 原图 | 文本 |",
            "|---|---|---|---|---|",
        ])
        for step in range(1, task["rounds"] + 1):
            packet = box.replay(route, step, private_plan=True)
            images = " ".join(image(r["id"]) for r in packet["images"])
            texts = " ".join(f"[{r['id']}](#{r['id'].lower()})" for r in packet["texts"])
            content.append(f"| R{step:02} | {cell(packet['query'])} | {cell(packet['goal'])} | {images} | {texts} |")
        content.append("")
    content.extend([
        '<a name="micro"></a>', "", "## 微小结构", "",
        f"轮次标记对应固定检索。B4 表示路径 B 的第 4 轮。[查看原图像素框、局部检索词和落笔说明](../../evaluation/{q}/micro.json)。", "",
        "| 结构与原图 | 轮次 | 观察依据 | 成片检查 |", "|---|---|---|---|",
    ])
    for m in micro:
        tags = " ".join(m["rounds"]) or "自由检索"
        content.append(f"| {cell(m['name'])} {image(m['image'])} | {tags} | {cell(m['look'])} | {cell(m['check'])} |")
    content.extend([
        "", '<a name="texts"></a>', "", "## 文本资料", "",
        f"来源代号可在[本题来源表]({base}/sources.json)的 documents 与 legend 中查阅。", "",
        "| 编号 | 类别 | 资料 | 来源 |", "|---|---|---|---|",
    ])
    for key, row in box.facts.items():
        anchor = f'<a name="{key.lower()}"></a>'
        content.append(f"| {anchor}{key} | {cell(row['kind'])} | {cell(row['text'])} | {cell(source['texts'][key])} |")
    content.extend([
        "", '<a name="images"></a>', "", "## 原图与图注", "",
        f"列出本题公开沙箱全部 {len(box.images)} 张检索图。每轮只返回其计划指定的三张。[作者、来源页面和许可]({base}/sources.json)", "",
        "| 原图 | 图注 |", "|---|---|",
    ])
    for key, row in box.images.items():
        content.append(f"| {image(key)} | {cell(row['caption'])} |")
    content.extend(["", nav, ""])
    return "\n".join(content)


def main():
    if read(ROOT / "manifest.json")["edition"] != "public":
        raise ValueError("Build these cards from the public checkout only")
    pages = {}
    index = ["# Code2Real · 公开版题卡", "", "[项目首页](../../README.md)　·　[运行入口](../../trial.py)　·　[数据清单](../../manifest.json)", "", NOTICE, "",
             "每题提供中英文题意、三条逐轮检索路径、原图、文本资料和微小结构检查。轮数按单条路径计，图数不含留出图。", ""]
    category = None
    for q in CASES:
        box = Sandbox(q)
        task = box.task
        micro = read(ROOT / "evaluation" / q / "micro.json")
        pages[q] = card(box, micro)
        if category != task["category"]:
            if category is not None:
                index.append("")
            category = task["category"]
            index.extend([f"## {category}", "", "| 题目 | 轮数 | 检索图 | 文本 | 微小结构 |",
                          "|---|---:|---:|---:|---:|"])
        index.append(f"| [{q} · {task['title']}]({q}.md) | {task['rounds']} | {len(box.images)} | {len(box.facts)} | {len(micro)} |")
    index.extend(["", "从仓库根目录运行 `python -B build_cards.py` 可按当前公开资料重新生成全部题卡。", ""])
    pages["README"] = "\n".join(index)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in pages.items():
        (OUT / f"{name}.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"Built {len(CASES)} public case cards and index.")


if __name__ == "__main__":
    main()
