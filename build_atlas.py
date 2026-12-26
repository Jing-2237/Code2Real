"""Package the public microstructure cards in one self-contained offline HTML file."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from urllib.parse import urlsplit

from build_reader import CSS, ROOT, Links, micro_card, read

OUTPUT = ROOT / "downloads" / "Code2Real-Micro.html"
EXTRA_CSS = """
html{scroll-padding-top:12px}
.toc{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,248px),1fr));gap:8px;margin:10px 0 24px}
.toc a{display:block;background:#fff;border:1px solid #d3dedf;border-radius:8px;padding:10px;text-decoration:none;color:#192f3e}
.toc a:hover,.pills a:hover{background:#dbede8}
.micro-card footer{margin-top:10px;padding:9px 0 0;font-size:14px}
.micro-card .sub{font-size:13px;overflow-wrap:anywhere}
.micro-card h3{font-size:19px}.micro-card{margin-bottom:20px}
.micro-images figure>svg{height:clamp(185px,28vw,350px)}
"""


def source_link(url, label):
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError("Expected a source page or license URL")
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def asset(key, file, width, height, checksum=None):
    """Define a reusable SVG image once, with lossless file embedding."""
    data = file.read_bytes()
    if checksum and sha256(data).hexdigest() != checksum:
        raise ValueError(f"Checksum mismatch for {key}")
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}[file.suffix]
    uri = f"data:{mime};base64,{b64encode(data).decode('ascii')}"
    return f'<image id="{key}" width="{width}" height="{height}" href="{uri}"/>'


def eave_demo(definitions):
    for key, file in [("base", "Q03-B2/r2.png"), ("marks", "Q03-detail/layer.png")]:
        definitions[key] = asset(key, ROOT / "examples" / file, 1585, 992)

    def side(title, overlay):
        return (
            f'<figure><svg viewBox="875 379 91 41" role="img" aria-label="{title}" overflow="hidden">'
            f'<use href="#base"/>{overlay}</svg><figcaption>{title}</figcaption></figure>'
        )

    before = side("第二轮渲染局部 · 91 × 41 像素", "")
    after = side("同一底图叠加 22 笔 · 仅改变 66 个像素", '<use href="#marks"/>')
    return (
        '<article id="eave"><h3>祈年殿右下檐口 · 逐像素对照</h3>'
        f'<div class="eave">{before}{after}</div>'
        '<p>十段浅弧贴着瓦当，九个小尖落在两当之间。上方三笔只落在瓦槽内。'
        '底图为合成复原，叠线仅作独立示范，尚未再次渲染。</p></article>'
    )


def case_section(meta, definitions):
    q = meta["id"]
    folder = ROOT / "cases" / q
    pictures = {i["id"]: i for i in read(folder / "sandbox/index.json")["images"]}
    credits = {i["id"]: i for i in read(folder / "sources.json")["images"]}
    rows = read(ROOT / "evaluation" / q / "micro.json")
    prompt = read(folder / "task.json")["prompt"]["zh"]
    links = "".join(f'<a href="#{q}-{m["id"]}">{escape(m["name"])}</a>' for m in rows)
    parts = [
        f'<section id="{q}"><h2>{q}　{escape(meta["title"])}</h2>',
        f'<p>{escape(prompt)}</p><div class="pills">{links}</div>',
    ]
    for row in rows:
        image_id = row["image"]
        image = pictures[image_id]
        by = credits[image_id]
        key = f"{q}-{image_id}"
        file = (folder / image["file"]).resolve()
        if by["scope"] != "public" or file.parent != folder / "sandbox/images":
            raise ValueError(f"Image outside public sandbox: {key}")
        if key not in definitions:
            definitions[key] = asset(key, file, image["width"], image["height"], image["sha256"])

        # Keep the reader's evidence, boxes and text, but reuse a local SVG definition.
        item = {**row, "id": f'{q}-{row["id"]}'}
        card = micro_card(item, pictures, lambda _: "#" + key)
        card = card.replace('<image href=', '<use href=')
        markup, sep, _ = card.partition('<p class="sub">')
        if not sep:
            raise ValueError("Reader layout has changed")
        source = source_link(by["page"], "来源页")
        rights = source_link(by["license_url"] or by["page"], by["license"])
        rounds = " · ".join(row["rounds"]) or "仅自由搜索"
        parts.extend([
            markup,
            f'<p class="sub">{q} / {image_id}　{escape(image["caption"])}</p>',
            f'<p class="sub">{escape(by["author"])}　·　{source}　·　{rights}</p>',
            f'<footer><span>关联轮次　{rounds}</span><span><a href="#{q}">本题目录</a>'
            '<a href="#top">全部题目 ↑</a></span></footer></article>',
        ])
    parts.append('</section>')
    return "\n".join(parts)


def main():
    manifest = read(ROOT / "manifest.json")
    if manifest["edition"] != "public":
        raise ValueError("Expected the public edition")
    cases = manifest["cases"]
    definitions = {}
    demo = eave_demo(definitions)
    sections = "\n".join(case_section(case, definitions) for case in cases)
    count = sections.count('class="micro-card"')
    total = len(definitions) - 2
    if (len(cases), count, total) != (20, 117, 83):
        raise ValueError("Unexpected public atlas counts")
    toc = "\n".join(
        f'<a href="#{case["id"]}"><b>{case["id"]}</b>　{escape(case["title"].split("，")[0])}</a>'
        for case in cases
    )
    page = f"""<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Code2Real · {count} 处微小结构</title>
<style>{CSS}{EXTRA_CSS}</style></head>
<body id="top">
<header><nav><span class="brand">Code<b>2</b>Real</span><span>{len(cases)} 题　·　{total} 张参考图　·　{count} 处微小结构</span></nav></header>
<main>
<p class="sub">公开版　/　离线图册　/　编者评阅</p><h1>微小结构与补线对照</h1>
<p>黄框标出放大区域。补线时在上一轮渲染图上重新定位，按取景尺度保留可见起伏和接点。
图册内嵌原图，只有主动打开来源或授权链接时才需联网。落笔方法和检查项仅供评阅。</p>
<div class="pills"><a href="#eave">祈年殿的 22 笔补线</a><a href="#Q10">歌剧院的砖缝</a><a href="#Q13">样品箱搭扣</a><a href="#Q20">打桩机绳轮</a></div>
<div class="toc">{toc}</div>
{demo}
{sections}
</main></body></html>
"""
    # Validate the small document before inserting the large binary payload.
    links = Links(page)
    for url in links.urls:
        if url.startswith("#") and url[1:] not in links.ids and url[1:] not in definitions:
            raise ValueError(f"Bad link: {url}")
        if not url.startswith(("#", "https://", "http://")):
            raise ValueError(f"Unexpected dependency: {url}")
    defs = '\n'.join(definitions.values())
    svg = f'<svg aria-hidden="true" width="0" height="0" style="position:absolute"><defs>{defs}</defs></svg>'
    data = page.replace("<main>", svg + "\n<main>", 1).encode("utf-8")
    if len(data) >= 48_000_000:
        raise ValueError("Unexpected atlas size")
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(data)
    print(f"{OUTPUT.name}: {count} regions, {total} reference images, {len(data):,} bytes")


if __name__ == "__main__":
    main()
