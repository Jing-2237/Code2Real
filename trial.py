"""Offline round controller. Give each model only its current role directory."""
import argparse
import hashlib
import os
import shutil
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from check_lines import inspect_lines
from experiment import CONDITIONS, packet
from sandbox import CASES, ROOT, Sandbox, dump, read


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(folder):
    return {file.relative_to(folder).as_posix(): digest(file)
            for file in folder.rglob("*") if file.is_file()}


@contextmanager
def locked(run):
    # OS releases the lock even when a worker exits mid-round.
    with (run / ".lock").open("a+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def current(state):
    return Path(f"round-{state['round']:02d}")


def publish(run, stage, state):
    # Role directories are committed as units. An interrupted identical retry
    # can finish publishing the remaining artifacts before advancing state.
    for item in sorted(stage.iterdir()):
        target = run / current(state) / item.name
        target.parent.mkdir(exist_ok=True)
        if target.exists():
            matches = (inventory(target) == inventory(item) if item.is_dir()
                       else digest(target) == digest(item))
            if not matches:
                raise ValueError(f"Existing output differs: {target}")
        else:
            item.rename(target)


def save(run, state):
    temp = run / ".state.tmp"
    temp.write_text(dump(state), encoding="utf-8")
    temp.replace(run / "state.json")


def checked_previous(run, state):
    if state["round"] == 1:
        return None
    prev = run / f"round-{state['round'] - 1:02d}" / "render.png"
    if digest(prev) != state["renders"][-1]:
        raise ValueError("Previous clean render checksum mismatch")
    return prev


def make_role(stage, run, state, box, data, guide=None):
    prev = checked_previous(run, state)
    if data["action"] not in ("draw", "overlay", "continue", "none"):
        raise ValueError("Unrecognized round action")
    coding = guide is None and data["action"] in ("draw", "overlay")
    role = "coder" if coding else "renderer"
    fields = ("case", "round", "prompt", "query", "images", "texts")
    visible = {k: data[k] for k in fields if k in data}
    if coding:
        visible["model"] = data["coder"]["model"]
        visible["instruction"] = data["coder"]["brief"]
    else:
        visible["instruction"] = data["instruction"]
    source = guide or prev
    if source:
        name = "guide.png" if guide else "previous.png"
        with Image.open(source) as frame:
            visible["canvas"] = dict(file=name, width=frame.width, height=frame.height)
    dest = stage / role
    box.export(visible, dest)
    if source:
        shutil.copyfile(source, dest / name)
    state.update(phase=role, inputs=inventory(dest))


def start(run, case, condition, lang="zh"):
    box = Sandbox(case)
    protocol = read(ROOT / "protocol.json")
    state = dict(case=case, condition=condition, lang=lang, round=1, renders=[],
                 version=protocol["version"], evidence_revision=protocol["evidence_revision"],
                 edition=read(ROOT / "manifest.json")["edition"])
    if condition.startswith("C"):
        state["c_revision"] = protocol["C"]["revision"]
    data = packet(box, condition, 1, lang)
    run.parent.mkdir(parents=True, exist_ok=True)
    if run.exists():
        raise ValueError("Choose a new RUN directory")
    with TemporaryDirectory(dir=run.parent) as tmp:
        draft = Path(tmp) / "run"
        stage = draft / current(state)
        stage.mkdir(parents=True)
        make_role(stage, draft, state, box, data)
        save(draft, state)
        draft.rename(run)
    return state


def load_image(file, formats):
    with Image.open(file) as im:
        if im.format not in formats or getattr(im, "n_frames", 1) != 1:
            raise ValueError(f"Expected one image in {formats}")
        return ImageOps.exif_transpose(im).copy()


def pixels(im):
    rgb = im.convert("RGB")
    return rgb.size, hashlib.sha256(rgb.tobytes()).digest()


def apply_input(run, file, command):
    with locked(run), TemporaryDirectory(dir=run) as tmp:
        stage = Path(tmp)
        state = read(run / "state.json")
        role = {"guide": "coder", "accept": "renderer"}[command]
        if state["phase"] != role:
            raise ValueError(f"Current phase: {state['phase']}")
        protocol = read(ROOT / "protocol.json")
        if state["condition"].startswith("C") and state.get("c_revision") != protocol["C"]["revision"]:
            raise ValueError("C instructions changed. Use the original checkout to resume this run.")
        if protocol["version"] != state["version"]:
            raise ValueError("Protocol version changed")
        if (protocol["evidence_revision"] != state.get("evidence_revision")
                or read(ROOT / "manifest.json")["edition"] != state.get("edition")):
            raise ValueError("Evidence changed. Resume in the original checkout or start a fresh run.")
        folder = run / current(state)
        if inventory(folder / role) != state["inputs"]:
            raise ValueError("Role inputs changed after dispatch")
        previous = checked_previous(run, state)
        box = Sandbox(state["case"])
        def this_round():
            return packet(box, state["condition"], state["round"], state["lang"])
        data = this_round()
        if command == "guide":
            guide = stage / "guide.png"
            if data["action"] == "draw":
                image = load_image(file, ("PNG",))
                if not inspect_lines(image)["passed"]:
                    raise ValueError("Expected a white-background line sketch")
                image.convert("RGB").save(guide)
            elif data["action"] == "overlay":
                from guidance import compose, load_marks
                marks = load_marks(file)
                with Image.open(previous) as base:
                    layer, guided = compose(base.convert("RGB"), marks)
                layer.save(stage / "layer.png")
                (stage / "marks.json").write_text(dump(marks), encoding="utf-8")
                guided.save(guide)
            else:
                raise ValueError("Unexpected guide action")
            make_role(stage, run, state, box, data, guide)
            # The renderer owns the copy. Keep no redundant top-level guide.
            guide.unlink()
            publish(run, stage, state)
        else:
            image = load_image(file, ("JPEG", "PNG"))
            if image.convert("RGBA").getchannel("A").getextrema() != (255, 255):
                raise ValueError("Expected an opaque render")
            image = image.convert("RGB")
            if all(lo == hi for lo, hi in image.getextrema()):
                raise ValueError("Empty render")
            fingerprint = pixels(image)
            candidates = list((folder / role).rglob("*.png"))
            candidates.extend((folder / role / row["file"]) for row in data["images"])
            if previous:
                candidates.append(previous)
            for candidate in candidates:
                with Image.open(candidate) as source:
                    if pixels(ImageOps.exif_transpose(source)) == fingerprint:
                        raise ValueError("Render duplicates an input image")
            image.save(stage / "render.png")
            state["renders"].append(digest(stage / "render.png"))
            publish(run, stage, state)
            if data["final_round"]:
                state.update(phase="done", inputs={})
            else:
                state["round"] += 1
                with TemporaryDirectory(dir=run) as next_tmp:
                    next_stage = Path(next_tmp)
                    make_role(next_stage, run, state, box, this_round())
                    publish(run, next_stage, state)
        save(run, state)
        return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    new = cmds.add_parser("start")
    new.add_argument("run", type=Path)
    new.add_argument("case", choices=CASES)
    new.add_argument("condition", choices=CONDITIONS)
    new.add_argument("--lang", choices=("zh", "en"), default="zh")
    for name in ("guide", "accept"):
        cmd = cmds.add_parser(name)
        cmd.add_argument("run", type=Path)
        cmd.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        state = (start(args.run, args.case, args.condition, args.lang)
                 if args.command == "start" else apply_input(args.run, args.file, args.command))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    result = args.run / current(state)
    print(result / ("render.png" if state["phase"] == "done" else state["phase"]))


if __name__ == "__main__":
    main()
