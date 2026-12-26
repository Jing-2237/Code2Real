"""渲染仓库内的参考代码。单次运行只载入题号对应的 sketch.py。"""
import argparse
import importlib.util
import sys
from pathlib import Path
from sandbox import CASES, ROOT, Sandbox


def sketch(qid, strategy="B", step=None, edit=False):
    box = Sandbox(qid)
    folder = ROOT / "reference" / box.id
    spec = importlib.util.spec_from_file_location(qid, folder / "sketch.py")
    module = importlib.util.module_from_spec(spec)
    old = sys.modules.pop("pencil", None)
    sys.path.insert(0, str(folder))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
        sys.modules.pop("pencil", None)
        if old is not None:
            sys.modules["pencil"] = old
    return module.draw(edit=edit, strategy=strategy, round_no=step)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("strategy", choices=list("BCD"))
    p.add_argument("step", type=int)
    p.add_argument("--edit", action="store_true")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    image = sketch(a.case, a.strategy, a.step, a.edit)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("xb") as f:
        image.save(f, "PNG")
