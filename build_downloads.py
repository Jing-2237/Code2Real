"""Rebuild the public 20-case index and the small Emu handoff ZIP."""
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sandbox import CASES, ROOT, dump, read

DEST = ROOT / "downloads"
FILES = ("EMU_HANDOFF.md", "EMU_HANDOFF.pdf", "emu_input.py", "rehearse.py",
         "pilot.csv", "C-review.csv", "public-check.json", "research-check.json")


def index():
    manifest = read(ROOT / "manifest.json")
    if manifest["edition"] != "public":
        raise ValueError("Only export the public edition.")
    items = []
    for qid in CASES:
        folder = ROOT / "cases" / qid
        task = read(folder / "task.json")
        routes = {letter: read(folder / "sandbox" / f"{letter}.json") for letter in "BCD"}
        items.append({**task, "strategies": routes})
    return {
        "edition": manifest["edition"], "protocol": manifest["version"],
        "editor_only": True,
        "usage": "供编者查阅。C 从主体向周围逐步纠偏，首轮可出现所有对象。正式运行只发放 trial.py 返回的当前角色目录。",
        "items": items,
    }


def archive():
    with ZipFile(DEST / "Emu-Handoff.zip", "w") as bundle:
        for name in FILES:
            path = "Emu-Handoff/" + name
            info = ZipInfo(path, (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, (ROOT / path).read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    (DEST / "Code2Real-20.json").write_text(dump(index()) + "\n", "utf-8", newline="\n")
    archive()
