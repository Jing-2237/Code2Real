"""将项目中的参考脚本渲染为编者用 PNG。修改后可以只刷新一题。"""
from argparse import ArgumentParser
from sandbox import CASES, ROOT, Sandbox
from render import sketch
from check_lines import inspect_lines


def refresh(qid):
    box = Sandbox(qid)
    folder = ROOT / "reference" / qid
    (folder / "stages").mkdir(exist_ok=True)
    for s in "BCD":
        for step in range(1, box.task["rounds"] + 1):
            im = sketch(qid, s, step)
            check = inspect_lines(im)
            if not check["passed"]:
                raise ValueError((qid, s, step, check))
            im.save(folder / "stages" / f"{s}{step}.png")
    sketch(qid).save(folder / "preview.png")
    sketch(qid, edit=True).save(folder / "edit.png")
    print(qid, flush=True)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("case", nargs="?", choices=CASES)
    args = ap.parse_args()
    for qid in ([args.case] if args.case else CASES):
        refresh(qid)
