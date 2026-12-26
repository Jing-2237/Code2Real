"""Mark the lower eave of the fixed Q03 second-round image, in original pixels."""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
# Left to right along the sunlit right half of the lowest eave.
# Each point lands on the end of an existing blue roof rib.
ENDS = [(888, 403), (896, 404), (902, 404), (912, 404), (919, 405),
        (926, 405), (933, 406), (940, 406), (946, 407), (951, 407)]


def stroke(name, points, color):
    return dict(name=name, type="line", points=points, color=color, width=1)


def eave_marks():
    marks = []
    for i, (x, y) in enumerate(ENDS):
        # Only the lit rim survives at this scale, at most three pixels wide.
        marks.append(stroke(f"瓦当亮缘_{i+1}", [[x-1, y], [x, y-1], [x+1, y]], "#B2CEDE"))
        if i + 1 < len(ENDS):
            nx, ny = ENDS[i+1]
            mid = (x + nx) // 2
            # The drip tile occupies the trough between two raised tile ends.
            marks.append(stroke(f"两当间滴水_{i+1}",
                                [[mid-1, ny+1], [mid, ny+2], [mid+1, ny+1]],
                                "#619BAE"))
    # Three short overlap edges inside the widest visible trough.
    # Their midpoints shift with the local roof slope.
    for i, (x, y) in enumerate([(897, 392), (901, 396), (904, 399)]):
        marks.append(stroke(f"槽内搭边_{i+1}", [[x-1, y], [x, y+1], [x+1, y]],
                            "#879BAA"))
    return marks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=HERE.parents[1],
                        help="Code2Real directory containing guidance.py and examples/")
    args = parser.parse_args()
    repo = args.repo.resolve()
    sys.path.insert(0, str(repo))
    from guidance import compose

    with Image.open(repo / "examples" / "Q03-B2" / "r2.png") as image:
        base = image.convert("RGB")
    if base.size != (1585, 992):
        raise ValueError("The marks require the original 1585 by 992 second-round image.")
    marks = eave_marks()
    layer, guided = compose(base, marks)
    (HERE / "marks.json").write_text(json.dumps(marks, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    layer.save(HERE / "layer.png")
    guided.save(HERE / "guide.png")


if __name__ == "__main__":
    main()
