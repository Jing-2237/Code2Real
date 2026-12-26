"""Build reader/index.html and the per-case pages from the public edition.

Run python build_reader.py at any time after updating the case or review data.
The reader uses only HTML, inline CSS, SVG viewports and relative file links.
"""
from collections import defaultdict
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reader"
ROUTES = {"B": "由整体深入细节", "C": "由主体向周围纠偏", "D": "从关键局部向外扩展"}
CSS = """
*{box-sizing:border-box}html{scroll-padding-top:75px}
body{margin:0;background:#f3f6f6;color:#192f3e;font:15px/1.75 system-ui,'Microsoft YaHei',sans-serif}
a{color:#066962;text-underline-offset:4px;text-decoration-thickness:1px}
a:hover{color:#a34816}main,nav{width:min(1180px,93%);margin:auto}
header{background:#142b3b;color:white}header nav,footer,.flex,.pills{display:flex;align-items:center;gap:9px 16px;flex-wrap:wrap}
header nav{min-height:58px;justify-content:space-between;padding:8px 0}
header a{color:white;text-decoration:none}header a:hover{color:#a5dacc}
.brand{font-size:19px;font-weight:750;color:white}.brand b{color:#7ed1bf}
main{padding:20px 0 58px}h1,h2,h3,p,figure{margin:0}h1{font-size:clamp(23px,3.2vw,32px);line-height:1.36;margin:5px 0 10px}
h2{margin:26px 0 12px;font-size:21px}h3{font-size:17px;line-height:1.5}
.sub,small{color:#526875;font-size:13px}b,label{color:#096c63}
.pills{padding:10px 0;background:#f3f6f6;gap:8px}
.pills a,.chip{background:white;border-radius:7px;border:1px solid #d3dedf;padding:4px 11px;font-weight:600;font-size:14px;text-decoration:none}
.chip{background:#e4f3f0;color:#0b675e;border:0;display:inline-block;padding:2px 8px;margin-right:6px}
.pills a:hover{border-color:#0c746b;background:#e7f4f1}
.card,article,figure,.cover{background:white;border:1px solid #d8e2e3;border-radius:11px;overflow:hidden}
.card,article{padding:17px 20px;margin:10px 0 18px}
.card p+p{margin-top:12px}.en{color:#495f6f;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:14px 0}
.covers,.all{grid-template-columns:repeat(4,minmax(0,1fr))}
.cover{display:block;text-decoration:none;color:inherit}
.cover:hover,figure:hover{border-color:#308479}
.pic{display:block;background:#e8edee}
img{display:block;width:100%;height:208px;object-fit:contain;background:#e8edee}
.cover img{height:162px;object-fit:cover}
.cover div,figcaption{padding:10px 13px 13px}
.cover div{font-size:15px;font-weight:650}.cover small{display:block;font-weight:400;margin-top:5px}
figcaption{font-size:14px}figcaption p{margin:6px 0}
li{margin-bottom:8px}ul{list-style:none;padding:0;margin:12px 0 0}
.guide{background:#fff;border-left:4px solid #0b796e;padding:11px 16px;margin:14px 0}
.spread{justify-content:space-between}
footer{margin-top:20px;justify-content:space-between;padding:12px 0;border-top:1px solid #c7d6d7}
article:target,figure:target,li:target{outline:3px solid #bf7726;outline-offset:2px}
.micro-images{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);align-items:center;gap:18px;margin:14px 0}
.micro-images figure{border-radius:5px}.micro-images figure>svg{display:block;width:100%;height:clamp(180px,25vw,300px);background:#edf1f1}
.micro-images figcaption{padding:5px 10px;color:#526875;font-size:13px}
.micro-card p{margin:6px 0}.micro-card a{margin-right:8px}
.eave{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:12px 0}
.eave svg{display:block;width:100%;image-rendering:pixelated;aspect-ratio:91/41}
@media(max-width:700px){.eave{grid-template-columns:1fr}}
@media(max-width:600px){.micro-images{grid-template-columns:1fr;gap:8px}.micro-images figure+figure>svg{height:145px}}
@media(max-width:940px){.covers,.all{grid-template-columns:repeat(2,minmax(0,1fr))}img{height:164px}}
@media(max-width:715px){.grid{grid-template-columns:1fr}.covers{grid-template-columns:repeat(2,minmax(0,1fr))}.card,article{padding:14px}.cover img{height:130px}img{height:215px}.pills a{padding:4px 8px}}
@media(max-width:480px){.covers{grid-template-columns:1fr}.cover img{height:190px}}
@media print{body{background:white}header,.pills,footer{display:none}article,figure{break-inside:avoid}img{height:135px}}
.micro-card .sub{margin-top:12px}
nav a:focus-visible, a:focus-visible{outline:3px solid #cc8c32;outline-offset:2px}
"""


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def page(title, body, nav):
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Code2Real</title>
<style>{CSS}</style>
</head>
<body id="top">
<header><nav><a class="brand" href="index.html">Code<b>2</b>Real</a><div class="flex">{nav}</div></nav></header>
<main>
{body}
</main>
</body>
</html>
"""


def local_photo(src, alt):
    return (f'<a class="pic" href="{src}" target="_blank" rel="noopener">'
            f'<img src="{src}" alt="{escape(alt)}"></a>')


def micro_card(item, pictures, image_path):
    """Both the crop and the locator use the same asset, in original pixel coordinates."""
    key = item["image"]
    width, height = pictures[key]["width"], pictures[key]["height"]
    x, y, right, bottom = item["box"]
    if not (0 <= x < right <= width and 0 <= y < bottom <= height):
        raise ValueError(f"Invalid region in {image_path(key)}")
    cw, ch = right - x, bottom - y
    name = escape(item["name"])

    def figure(bounds, title, overlay=""):
        left, top, w, h = bounds
        view = f"{left} {top} {w} {h}"
        return (
            f'<figure><svg viewBox="{view}" role="img" aria-label="{name} · {title}">'
            f'<svg x="{left}" y="{top}" width="{w}" height="{h}" viewBox="{view}" overflow="hidden">'
            f'<image href="{image_path(key)}" width="{width}" height="{height}"/>'
            f'{overlay}</svg></svg><figcaption>{title}</figcaption></figure>'
        )

    frame = "".join(
        f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="none" stroke="{color}" '
        f'stroke-width="{weight}" vector-effect="non-scaling-stroke"/>'
        for color, weight in [("#17272f", 4), ("#ffd168", 2)]
    )
    crop = figure((x, y, cw, ch), "局部放大")
    overview = figure((0, 0, width, height), f"原图定位 · {key}", frame)
    links = "".join(f'<a href="#{r}">{r}</a>' for r in item["rounds"]) or "仅自由搜索"
    fields = [("原图证据", "look"), ("如何落笔", "draw"), ("成片检查", "check"), ("检索词", "term")]
    details = "".join(f'<p><b>{label}</b>　{escape(item[k])}</p>' for label, k in fields)
    return (
        f'<article class="micro-card" id="{item["id"]}"><h3>{item["id"]}　{name}</h3>'
        f'<div class="micro-images">{crop}{overview}</div>{details}'
        f'<p class="sub"><a href="#{key}">原图资料 {key}</a>　关联轮次　{links}</p></article>'
    )


def temple_demo():
    def side(src, title):
        return (f'<figure><svg viewBox="875 379 91 41" role="img" aria-label="{title}" overflow="hidden">'
                f'<image width="1585" height="992" href="../examples/{src}"/></svg>'
                f'<figcaption>{title}　<a href="../examples/{src}">打开全图</a></figcaption></figure>')

    stages = [
        ("首轮构图", "reference/Q03/stages/B1.png"),
        ("第一轮渲染", "examples/Q03-B2/r1.png"),
        ("在第一轮照片上补线", "examples/Q03-B2/guide.png"),
        ("第二轮渲染", "examples/Q03-B2/r2.png"),
    ]
    photos = "".join(
        f'<figure>{local_photo("../" + src, title)}<figcaption>{title}</figcaption></figure>'
        for title, src in stages
    )
    before = side("Q03-B2/r2.png", "第二轮渲染局部 · 91 × 41 像素")
    after = side("Q03-detail/guide.png", "同一底图叠加 22 笔 · 仅改变 66 个像素")
    return (
        '<h2 id="example">祈年殿两轮叠线示范</h2>'
        '<p>第二轮的四条线和四个点标记了中央石阶两处平台的位置。示范使用合成照片，未计入盲测。</p>'
        f'<div class="grid covers">{photos}</div>'
        '<article id="eave"><h3>祈年殿右下檐口 · 逐像素对照</h3>'
        f'<div class="eave">{before}{after}</div>'
        '<p>十段浅弧贴着瓦当，九个小尖落在两当之间。上方三笔短线只落在瓦槽内。'
        '右图为独立的补线练习，尚未再次渲染。</p></article>'
    )


def build_case(meta, nav):
    q = meta["id"]
    folder = ROOT / "cases" / q
    box = read(folder / "sandbox" / "index.json")
    pics = {i["id"]: i for i in box["images"]}
    facts = {i["id"]: i for i in box["texts"]}
    credits = {i["id"]: i for i in read(folder / "sources.json")["images"]}
    if any(credits[k]["scope"] != "public" for k in pics):
        raise ValueError(f"{q} includes a non-public image")
    task = read(folder / "task.json")
    study = read(ROOT / "evaluation" / q / "study.json")
    micro = read(ROOT / "evaluation" / q / "micro.json")
    paths = {s: read(folder / "sandbox" / f"{s}.json") for s in ROUTES}

    def src(key):
        return f'../cases/{q}/' + escape(pics[key]["file"])

    def photo(key, full=False):
        row = pics[key]
        url = src(key)
        picture = local_photo(url, key + " " + row["caption"])
        if full:
            by = credits[key]
            extra = (f'{row["width"]} × {row["height"]}　{escape(by["author"])}'
                     f' · {escape(by["license"])}')
            ident = f' id="{key}"'
        else:
            extra = f'<a href="#{key}">资料与署名</a>'
            ident = ""
        return (
            f'<figure{ident}>{picture}<figcaption><span class="chip">{key}</span>'
            f'<small>{escape(row.get("kind", ""))}</small><p>{escape(row["caption"])}</p>'
            f'<small><a href="{url}" target="_blank" rel="noopener">查看原图</a>　{extra}</small>'
            '</figcaption></figure>'
        )

    def fact(key, full=False):
        row = facts[key]
        ident = f' id="{key}"' if full else ""
        return (f'<li{ident}><span class="chip">{key}</span>'
                f'<small>{escape(row["kind"])}</small>　{escape(row["text"])}</li>')

    text = [
        f'<div class="sub">公开版　/　{q}　/　{escape(meta["category"])}　/　{escape(meta["location"])}</div>',
        f'<h1>{escape(meta["title"])}</h1>',
        f'<div class="card"><p><b>初始提示词</b>　{escape(task["prompt"]["zh"])}</p>'
        f'<p class="en" lang="en">{escape(task["prompt"]["en"])}</p></div>',
        '<div class="pills">',
    ]
    text.extend(f'<a href="#{s}">{s} · {title}</a>' for s, title in ROUTES.items())
    text.append(f'<a href="#micro">微小结构 {len(micro)}</a>')
    if q == "Q03":
        text.append('<a href="#example">两轮叠线示范</a><a href="#eave">檐口逐像素对照</a>')
    text.extend([
        f'<a href="#photos">全部图片 {len(pics)}</a><a href="#words">全部文本 {len(facts)}</a></div>',
        f'<p class="guide"><b>画前参考 · {escape(study["title"])}</b><br>{escape(study["guide"])}</p>',
        '<div class="grid">' + ''.join(photo(k) for k in study["images"]) + '</div>',
    ])
    for route, title in ROUTES.items():
        text.append(f'<h2 id="{route}">{route}　{title}</h2><div class="pills">')
        for row in paths[route]:
            n = row["round"]
            text.append(f'<a href="#{route}{n}">第 {n} 轮</a>')
        text.append('</div>')
        if route == "C":
            text.append('<p class="guide">首轮允许呈现完整场景。以下各轮指出当前核对的位置与关系，'
                        '物体可以在更早的画面中出现。已画对的保留，有偏差的就地校正，缺失才补。</p>')
        for row in paths[route]:
            tag = f'{route}{row["round"]}'
            text.extend([
                f'<article id="{tag}"><div class="flex spread"><h3><span class="chip">{tag}</span>'
                f'{escape(row["goal"])}</h3><a href="#top">回到页首</a></div>',
                f'<p><b>检索词</b>　{escape(row["query"])}</p>',
                '<div class="grid">' + ''.join(photo(k) for k in row["images"]) + '</div>',
                '<ul>' + ''.join(fact(k) for k in row["texts"]) + '</ul>',
            ])
            links = ''.join(f'<a href="#{m["id"]}">{escape(m["name"])} ↗</a>'
                            for m in micro if tag in m["rounds"])
            if links:
                text.append(f'<div class="pills">{links}</div>')
            text.append('</article>')

    if q == "Q03":
        text.append(temple_demo())
    text.append(f'<h2 id="micro">微小结构 · {len(micro)} 处</h2>')
    text.extend(micro_card(m, pics, src) for m in micro)
    text.extend([
        f'<h2 id="photos">全题图片 · {len(pics)} 张</h2><p class="sub">点击图片打开本地原图。'
        f'图号只在本题内使用。<a href="../cases/{q}/sources.json">来源与许可明细</a></p>',
        '<div class="grid all">' + ''.join(photo(k, True) for k in pics) + '</div>',
        f'<h2 id="words">全题文本 · {len(facts)} 条</h2>',
        '<ul class="card">' + ''.join(fact(k, True) for k in facts) + '</ul>',
        f'<footer><div class="flex">{nav}</div><a href="#top">回到页首 ↑</a></footer>',
    ])
    title = q + " " + meta["title"]
    cover = (
        f'<a class="cover" href="{q}.html"><img src="{src(paths["B"][0]["images"][0])}" alt="{q}">'
        f'<div><b>{q}</b>　{escape(meta["title"])}<small>{escape(meta["location"])}'
        f'　·　{len(pics)} 张图　{len(facts)} 条资料</small></div></a>'
    )
    return page(title, "\n".join(text), nav), cover


class Links(HTMLParser):
    """Check anchors, image paths and local navigation, including SVG images."""

    def __init__(self, page_text):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.feed(page_text)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            raise ValueError("Unexpected script in offline reader")
        for key, value in attrs:
            if key == "id":
                if value in self.ids:
                    raise ValueError(f"Duplicate id {value}")
                self.ids.add(value)
            if key in ("href", "src"):
                self.urls.append(value)


def validate(pages):
    anchors = {name: Links(body) for name, body in pages.items()}
    for name, page_links in anchors.items():
        for url in page_links.urls:
            path, _, target = url.partition("#")
            if path in pages or not path:
                if target and target not in anchors[path or name].ids:
                    raise ValueError(f"{name}: bad anchor {url}")
            else:
                file = (OUT / path).resolve()
                if not file.is_relative_to(ROOT) or not file.is_file():
                    raise ValueError(f"{name}: unavailable file {url}")
    return sum(len(info.urls) for info in anchors.values())


def main():
    manifest = read(ROOT / "manifest.json")
    if manifest["edition"] != "public":
        raise ValueError("This builder expects a public checkout")
    cases = manifest["cases"]
    pages, groups = {}, defaultdict(list)
    for i, case in enumerate(cases):
        nav = '<a href="index.html">全部题目</a>'
        if i:
            nav += f'<a href="{cases[i-1]["id"]}.html">← 上一题</a>'
        if i + 1 < len(cases):
            nav += f'<a href="{cases[i+1]["id"]}.html">下一题 →</a>'
        body, cover = build_case(case, nav)
        groups[case["category"]].append(cover)
        pages[case["id"] + ".html"] = body

    index = [
        f'<p class="sub">公开版 {escape(manifest["version"])}　/　离线阅读</p>',
        f'<h1>{len(cases)} 道写实图像生成题</h1>',
        '<p>选图查看中英文提示词、逐轮检索、图文证据和结构放大图。各轮核对重点与评分说明仅供编者参考。</p>',
        '<div class="pills">' + ''.join(f'<a href="#cat{i}">{escape(cat)}</a>'
                                        for i, cat in enumerate(groups)) + '</div>',
        '<p class="guide"><b>逐轮补线</b>　采用逐轮代码的条件先用白底线点稿生成照片。后续检索完成后，'
        'GPT-6.2 在上一轮的干净照片上补充线点，生图模型据此重新渲染。'
        '<a href="Q03.html#example">查看祈年殿两轮示范</a>　<a href="Q03.html#eave">查看檐口对照</a></p>',
    ]
    for i, (category, covers) in enumerate(groups.items()):
        index.append(f'<h2 id="cat{i}">{escape(category)}</h2><div class="grid covers">')
        index.extend(covers)
        index.append('</div>')
    index.append('<footer>Code2Real · 公开版<a href="#top">回到页首 ↑</a></footer>')
    nav = f'{len(cases)} 题　·　{len(ROUTES) * len(cases)} 条路径　·　{len(ROUTES) * sum(c["rounds"] for c in cases)} 轮检索'
    pages["index.html"] = page("离线阅读", "\n".join(index), nav)
    link_count = validate(pages)
    OUT.mkdir(exist_ok=True)
    for name, html in pages.items():
        (OUT / name).write_text(html, encoding="utf-8", newline="\n")
    print(f"Verified {link_count} local links and wrote {len(pages)} pages in reader/")


if __name__ == "__main__":
    main()
