"""Compose pixel-aligned guidance. Authors may return the same marks list as JSON
and as editable Python (marks = [...]). Pass only the JSON to load_marks.
"""
import json
import re

import numpy as np
from PIL import Image, ImageDraw


def load_marks(path):
    """Read UTF-8 JSON only. Validation against the actual image occurs in compose."""
    def unique_keys(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON key")
        return result

    with open(path, encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique_keys)


def compose(base: Image.Image, marks: list[dict]) -> tuple[Image.Image, Image.Image]:
    """Return transparent RGBA marks and their RGB composite. Width is in pixels."""
    if not isinstance(base, Image.Image) or base.mode != "RGB":
        raise ValueError("base must be an RGB image")
    if not isinstance(marks, list) or not marks:
        raise ValueError("expected a nonempty list of marks")

    w, h = base.size
    window = max(10, round(min(w, h) * 0.021))
    layer = Image.new("RGBA", base.size)
    draw = ImageDraw.Draw(layer)
    for mark in marks:
        if not isinstance(mark, dict) or set(mark) != {"name", "type", "points", "color", "width"}:
            raise ValueError("invalid mark fields")
        name, kind, pts, color, width = (mark[k] for k in ("name", "type", "points", "color", "width"))
        if not isinstance(name, str) or not name.strip() or kind not in ("line", "dot"):
            raise ValueError("mark needs a name and type line or dot")
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("color must be #rrggbb")
        if type(width) is not int or not 1 <= width < window:
            raise ValueError("width exceeds the fine-stroke range")
        if not isinstance(pts, list) or not pts:
            raise ValueError("points must be a nonempty list")
        coords = []
        for p in pts:
            if not isinstance(p, list) or len(p) != 2 or any(type(v) is not int for v in p):
                raise ValueError("absolute pixel coordinates must be integer pairs")
            x, y = p
            if not (0 <= x < w and 0 <= y < h):
                raise ValueError("point outside image")
            coords.append((x, y))
        if kind == "line":
            if len(set(coords)) < 2:
                raise ValueError("a line requires two distinct points")
            draw.line(coords, fill=color, width=width)
        else:
            for x, y in coords:
                if width == 1:
                    draw.point((x, y), fill=color)
                else:
                    left, top = x - width // 2, y - width // 2
                    draw.ellipse((left, top, left + width - 1, top + width - 1), fill=color)

    alpha = layer.getchannel("A")
    ink = np.asarray(alpha) != 0
    if ink.mean() >= 0.5:
        raise ValueError("marks cover too much of the image")
    if window <= min(w, h):
        sums = np.pad(ink, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        counts = sums[window:, window:] - sums[:-window, window:] - sums[window:, :-window] + sums[:-window, :-window]
        if np.any(counts == window * window):
            raise ValueError("marks form a solid block")

    guided = base.copy()
    guided.paste(layer.convert("RGB"), mask=alpha)
    if guided.tobytes() == base.tobytes():
        raise ValueError("marks do not change the base image")
    return layer, guided
