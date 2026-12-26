"""检查不透明白底是否有大块实色。只读图片，不加载生成的 Python 代码。"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from sandbox import dump


def inspect_lines(im):
    rgba = np.asarray(im.convert("RGBA"))
    rgb = rgba[:, :, :3]
    white = np.all(rgb == 255, axis=2)
    # 检测连续非白区。对细线抗锯齿边缘留出余量。
    ink = np.min(rgb, axis=2) < 238
    size = max(10, round(min(im.size) * .021))
    integral = ink.cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
    ii = np.pad(integral, ((1, 0), (1, 0)))
    windows = ii[size:, size:] - ii[:-size, size:] - ii[size:, :-size] + ii[:-size, :-size]
    blocks = int(np.sum(windows == size * size))
    fraction = float(white.mean())
    return dict(white_fraction=round(fraction, 4), inspection_window=size, solid_windows=blocks,
                passed=bool(np.all(rgba[:, :, 3] == 255) and fraction > .5 and ink.any() and blocks == 0))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    args = ap.parse_args()
    with Image.open(args.file) as im:
        result = inspect_lines(im)
    print(dump(result))
    raise SystemExit(0 if result["passed"] else 1)
