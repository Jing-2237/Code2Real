"""Inspect a Code2Real renderer directory. No network or vendor-specific inference."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image


def checked_file(root, rel):
    path = (root / rel).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Unexpected file: {rel}")
    return path


def prepare(folder):
    """Return text and ordered image paths. Resolve paths under this renderer only."""
    root = Path(folder).resolve()
    if root.name != "renderer":
        raise ValueError("Expected the renderer directory returned by trial.py")
    data = json.loads(checked_file(root, "input.json").read_text("utf-8"))
    allowed = {"case", "round", "prompt", "instruction", "query", "images", "texts", "canvas"}
    if set(data) - allowed:
        raise ValueError("Unexpected fields in renderer input")
    files = []
    lines = [data["prompt"], data["instruction"]]
    multi = "query" in data
    refs = data["images"]
    if multi:
        if len(refs) != 3 or len(data["texts"]) != 3:
            raise ValueError("Expected three references and three text records")
        lines += [f"round {data['round']}", data["query"]]
    elif data["texts"] or len(refs) not in (0, 3) or "canvas" in data:
        raise ValueError("Unexpected baseline evidence")
    if "canvas" in data:
        frame = data["canvas"]
        if frame["file"] not in ("previous.png", "guide.png"):
            raise ValueError("Invalid canvas")
        checked_file(root, frame["file"])
        files.append(frame["file"])
        lines.append(f"[1] {frame['file']} ({frame['width']} x {frame['height']})")
    for row in refs:
        rel = row["file"]
        if Path(rel).parent != Path("sandbox/images"):
            raise ValueError("Invalid reference location")
        image = checked_file(root, rel)
        if hashlib.sha256(image.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Reference checksum mismatch: {rel}")
        files.append(rel)
        if not multi:
            if set(row) != {"file", "id", "sha256"}:
                raise ValueError("The image baseline must not carry captions")
            continue
        lines.append(f"[{len(files)}] {row['id']} ({row['width']} x {row['height']}) "
                     + row.get("kind", "") + " " + row["caption"])
        for r in row.get("regions", []):
            if set(r) != {"name", "term", "box", "look"}:
                raise ValueError("Unexpected region fields")
            lines.append("  " + json.dumps(r, ensure_ascii=False))
    for fact in data["texts"]:
        lines.append(f"{fact['id']} {fact['kind']} {fact['text']}")
    if len(files) != len(set(files)):
        raise ValueError("Repeated image")
    return {"text": "\n".join(lines), "files": files}


def rgb_images(folder, request):
    """Pass these pixels in order to the real processor. Keep reference coordinates."""
    root = Path(folder).resolve()
    result = []
    for rel in request["files"]:
        with Image.open(checked_file(root, rel)) as src:
            # Two reference files mark orientation as 0 (unspecified). Keep stored pixels.
            if src.getexif().get(274, 1) not in (0, 1):
                raise ValueError(f"Check EXIF orientation and boxes: {rel}")
            if "A" in src.getbands() or "transparency" in src.info:
                rgba = src.convert("RGBA")
                out = Image.new("RGB", src.size, "white")
                out.paste(rgba, mask=rgba.getchannel("A"))
            else:
                out = src.convert("RGB")
            result.append(out)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renderer", type=Path)
    args = parser.parse_args()
    item = prepare(args.renderer)
    pixels = rgb_images(args.renderer, item)
    print(json.dumps({**item, "pixel_sizes": [img.size for img in pixels]},
                     ensure_ascii=False, indent=2))
