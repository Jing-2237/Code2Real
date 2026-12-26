"""Code2Real. 只在一个题包内检索。Python 3.10+ 标准库。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = [f"Q{i:02}" for i in range(1, 21)]


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2)


def features(s):
    """汉字双字组和拉丁词。固定排序，完全离线。"""
    words = re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+", s.lower())
    for w in words:
        if len(w) < 2 or w.isascii():
            yield w
        else:
            yield from (w[i:i+2] for i in range(len(w)-1))


class Sandbox:
    def __init__(self, qid=None):
        if (ROOT / "task.json").is_file():
            self.folder = ROOT
        elif qid in CASES:
            self.folder = ROOT / "cases" / qid
        else:
            raise ValueError("指定一个题号 Q01 … Q20")
        self.task = read(self.folder / "task.json")
        self.id = self.task["id"]
        if qid and self.id != qid:
            raise ValueError("题号不匹配")
        self.index = read(self.folder / "sandbox" / "index.json")
        self.images = {r["id"]: r for r in self.index["images"]}
        self.facts = {r["id"]: r for r in self.index["texts"]}

    def image_path(self, row):
        p = (self.folder / row["file"]).resolve()
        if p.parent != (self.folder / "sandbox" / "images").resolve():
            raise ValueError("图片超出题库目录")
        return p

    @staticmethod
    def visible_image(row, tag=None):
        """图注只附这次能看到的局部。自由搜索不使用轮次过滤。"""
        image = dict(row)
        regions = image.pop("regions", [])
        visible = [{k: r[k] for k in ("name", "term", "box", "look")}
                   for r in regions if tag is None or tag in r["rounds"]]
        if visible:
            image["regions"] = visible
        return image

    def replay(self, strategy, step, lang="zh", private_plan=False):
        """只返回本轮信息。传给生图端时用默认值，避免返回策划说明。"""
        strategy = strategy.upper()
        if strategy not in ("B", "C", "D") or not 1 <= step <= self.task["rounds"]:
            raise ValueError("策略或轮数超出本题范围")
        plan = read(self.folder / "sandbox" / (strategy + ".json"))[step - 1]
        packet = {
            "case": self.id, "prompt": self.task["prompt"][lang],
            "strategy": strategy, "round": step, "query": plan["query"],
            "images": [self.visible_image(self.images[i], strategy + str(step)) for i in plan["images"]],
            "texts": [self.facts[i] for i in plan["texts"]],
        }
        if private_plan:
            packet["goal"] = plan["goal"]
        return packet

    def search(self, query, k=4):
        """自由搜索仅作扩展。查询没有命中时返回空列表。"""
        if k < 1 or k > 20:
            raise ValueError("k 应在 1 至 20 之间")
        keys = set(features(query))
        tags = {}
        for s in "BCD":
            for plan in read(self.folder / "sandbox" / (s + ".json")):
                for i in plan["images"] + plan["texts"]:
                    tags.setdefault(i, set()).update(features(plan["query"]))

        def rank(records, key):
            def score(row):
                content = row[key] + " " + row.get("kind", "")
                base = 3 * len(keys.intersection(features(content))) + len(keys & tags.get(row["id"], set()))
                detail = 0
                for region in row.get("regions", []):
                    words = region["name"] + " " + region["term"] + " " + region["look"]
                    exact = query.strip() in (region["name"], region["term"])
                    detail = max(detail, 6 * len(keys.intersection(features(words))) + 1000 * exact)
                return base + detail
            matched = [row for row in records.values() if score(row)]
            return sorted(matched, key=lambda x: (-score(x), x["id"]))[:k]
        return {"case": self.id, "query": query,
                "images": [self.visible_image(i) for i in rank(self.images, "caption")],
                "texts": rank(self.facts, "text")}

    def export(self, packet, destination):
        """把可见输入复制到新目录。绝不覆盖既有实验，也不复制隐藏答案。"""
        dest = Path(destination)
        dest.mkdir(parents=True, exist_ok=False)
        for row in packet["images"]:
            original = self.image_path(row)
            if hashlib.sha256(original.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"图片校验失败 {row['id']}")
            target = dest / row["file"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
        (dest / "input.json").write_text(dump(packet), encoding="utf-8")
        return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", nargs="?", choices=CASES)
    act = ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--round", nargs=2, metavar=("B/C/D", "N"))
    act.add_argument("--search", metavar="关键词")
    act.add_argument("--prompt", action="store_true")
    ap.add_argument("--lang", choices=("zh", "en"), default="zh")
    ap.add_argument("--out", type=Path, help="导出全新的单轮输入目录")
    ap.add_argument("-k", type=int, default=4)
    args = ap.parse_args()
    s = Sandbox(args.case)
    if args.round:
        data = s.replay(args.round[0], int(args.round[1]), args.lang)
    elif args.search is not None:
        data = s.search(args.search, args.k)
    else:
        data = {"case": s.id, "prompt": s.task["prompt"][args.lang], "images": [], "texts": []}
    if args.out:
        s.export(data, args.out)
    print(dump(data))


if __name__ == "__main__":
    main()
