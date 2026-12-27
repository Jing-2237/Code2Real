"""Render individual, script-free GitHub pages from the archived HTML payloads."""
import html
import re
from audit import BASE, VIEW, CASES, MAIN, EXTRA, page, case_file, local

ROUTES = {"B": "同一场景逐层细化", "C": "由主体向周围纠偏", "D": "从关键接点向外展开"}
NOTICE = "以下成片均为 Emu 3.5 合成的压缩预览。文字观察来自知晓条件的过程复查，尚无独立盲评分数。"


def preview(label, src, prefix="../"):
    path = prefix + local(src)
    return f"[![{label}]({path})]({path})"


def material(row, prefix):
    files = dict(row["images"])
    items = [("上一轮", files.get("上轮成片")), ("自画原稿", files.get("Emu 自画稿")),
             ("提取层", row.get("extracted")), ("首稿", files.get("白底首稿")),
             ("线层", row.get("layer") if row["action"] == "overlay" else None),
             ("指导图", files.get("合成指导图"))]
    return " · ".join(f"[{label}]({prefix}{local(path)})" for label, path in items if path) or "—"


def cell(s):
    return html.unescape(re.sub("<[^>]*>", "", s)).strip().replace("|", "&#124;").replace("\n", " ")


def ordered_rows(chain, pilot=False):
    q, c = chain["case"], chain["condition"]
    prefix = "" if pilot else "../"
    anchor = (q + "-" if pilot else "") + c
    for row in chain["rows"]:
        n = row["n"]
        tag = f'<a name="{anchor.lower()}-r{n}"></a>{c} R{n}'
        links = material(row, prefix)
        if pilot:
            photo = preview(f"{q} {c} R{n}", row["photo"], prefix)
            yield f"| {tag} | {links} | {photo} | {cell(row['note'])} |"
            continue
        packet = row["x"]
        refs = " ".join(f"[{x['id']}]({prefix}{local(x['file'])})" for x in packet["images"])
        texts = " ".join(f"[{x['id']}](../../../docs/cases/{q}.md#{x['id'].lower()})" for x in packet["texts"])
        evidence = (refs + ("<br>" + texts if texts else "")) or "仅题意"
        result = f"[看成片]({prefix}{local(row['photo'])})" if row.get("photo") else cell(row["note"])
        yield f"| {tag} | {evidence} | {links} | {result} |"


def case_page(q, full, gallery, observations):
    task = case_file(q, "task")
    by = {c: full[q + "-" + c] for c in MAIN + EXTRA}
    count = sum(not chain["failed"] for chain in by.values())
    nav = [f"[在线逐轮看图](https://jing-2237.github.io/Code2Real/#q={q}&arm=B2&r=1&view=flow)",
           "[20 题总览](../README.md)", f"[题意与各轮检索](../../../docs/cases/{q}.md)",
           "[全量报告](../REPORT.md)", "[预试](../PILOT.md)"]
    idx = CASES.index(q)
    for pos, label in [(idx-1, "上一题"), (idx+1, "下一题")]:
        if 0 <= pos < len(CASES):
            nav.append(f"[{label}]({CASES[pos]}.md)")
    lines = [f"# {q} · {task['title']}", "", "　·　".join(nav), "",
             f"全量实验 · {count}/17 条链有终图。{NOTICE}", "", "> " + task["prompt"]["zh"], "",
             "## 观察记录", ""]
    lines.extend("- " + cell(s) for s in observations)
    lines.extend(["", "## 单次生成", "", "| 仅题意 · text | 题意与三张无图注参考图 · images |", "|---|---|",
                  "| " + " | ".join(preview(c, by[c]["rows"][0]["photo"]) for c in MAIN[:2]) + " |", "",
                  "## 原方案终图", "", "点击成片查看大图。各路径的 1 与 2 分别绘制了首稿，起始画面可能不同。", "",
                  "| 路径 | 0 · 不画稿 | 1 · 只画首稿 | 2 · 首稿与续轮补线 |", "|---|---|---|---|"])
    for p, name in ROUTES.items():
        cells = [f"[{p}](#{p.lower()}0-r1) · {name}"]
        for c in (p + str(i) for i in range(3)):
            cells.append(preview(c, by[c]["rows"][-1]["photo"]) + f"<br>[{c} 逐轮](#{c.lower()}-r1)")
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(["", "## 新增的 Emu 自画条件", "",
                  "E1 仅首轮自画，E2 逐轮自画。提取失败即停止，失败轮没有成片。已生成的中间图仅供过程诊断。", "",
                  "| 条件 | 已生成轮次 | 末轮结果或停止原因 | 自画原稿 |", "|---|---:|---|---|"])
    for c in EXTRA:
        summary = gallery[q + "-" + c]
        fail = summary.get("failure")
        end = by[c]["rows"][-1]
        draft = summary["sketches"][-1]
        result = (f"R{fail['at']} 停止 · {fail['reason']}" if fail else
                  f"[终图](../{local(end['photo'])})")
        lines.append(f"| [{c}](#{c.lower()}-r1) | {len(summary['photos'])}/{summary['rounds']} | "
                     f"{result} | [R{draft['step']} 原稿](../{local(draft['file'])}) |")
    lines += ["", "## 逐轮材料", "",
              "I 编号打开本轮参考图，T 编号跳到题卡原文。线层为透明 PNG，请结合指导图查看。[图片署名与许可](../credits.csv)", ""]
    for p, title in [("", "单次基线"), *ROUTES.items()]:
        lines += ["### " + (p + " · " if p else "") + title, "",
                  "| 条件和轮次 | 参考资料 | 底图和画稿 | 本轮结果 |", "|---|---|---|---|"]
        for c in MAIN + EXTRA:
            if (p and c.startswith(p)) or (not p and c in MAIN[:2]):
                lines.extend(ordered_rows(by[c]))
        lines.append("")
    return "\n".join(lines + ["　·　".join(nav), ""])


def pilot_page(pilot):
    lines = ["# 独立预试 · 8 条链，27 轮", "",
             "[预试报告](PILOT-REPORT.md) · [预试计划](../../Emu-Handoff/pilot.csv) · [全量结果](README.md)", "",
             NOTICE + " 预试与全量分开归档，不能当作不同种子的两次重复。点击成片查看大图。", ""]
    for entry in pilot.values():
        q, c = entry["case"], entry["condition"]
        lines += [f"## {q} · {c} · {case_file(q, 'task')['title']}", "",
                  f"[在线逐轮看图](https://jing-2237.github.io/Code2Real/#q={q}&arm={c}&r=1&view=flow&set=pilot) · "
                  f"[题卡](../../docs/cases/{q}.md) · [同条件的全量记录](cases/{q}.md#{c.lower()}-r1)", "",
                  "| 条件和轮次 | 输入材料 | 合成照片 | 来件观察 |", "|---|---|---|---|",
                  *ordered_rows(entry, True), ""]
    return "\n".join(lines)


if __name__ == "__main__":
    full, gallery = page("full"), page("gallery")
    notes = (VIEW / "pages/cases.html").read_text("utf8").split("</details>")[-1]
    (BASE / "cases").mkdir(exist_ok=True)
    for q in CASES:
        block = notes.split(f'<h2 id="{q.lower()}">')[1].split("<h2")[0].split("</article>")[0]
        observations = re.findall(r"<li>(.*?)</li>", block, re.S)
        if not observations:  # Q18 uses plain hyphens inside a paragraph.
            observations = re.findall(r"^- (.*)$", block, re.M)
        if not observations:
            raise ValueError(q)
        content = case_page(q, full, gallery, observations)
        (BASE / "cases" / (q + ".md")).write_text(content, encoding="utf8", newline="\n")
    (BASE / "PILOT.md").write_text(pilot_page(page("pilot")), encoding="utf8", newline="\n")
