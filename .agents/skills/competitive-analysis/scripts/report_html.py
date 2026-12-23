"""Render a self-contained task report from validated review records (no network)."""
import base64
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit


def image_url(path):
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR":
        mime = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "webp"
    else:
        raise ValueError(f"{path.name} 需要真实 PNG、JPEG 或 WebP 原图")
    return f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")


def gallery(evidence, arguments):
    """Only embed images explicitly provided by the analyst, never paths in research data."""
    by_ref, groups = {}, {}
    for pair in arguments:
        key, _, filename = pair.partition("=")
        if key not in evidence or key in by_ref or not filename:
            raise ValueError(f"请为有效证据编号指定一次 --image ID=路径：{key}")
        path = Path(filename).resolve(strict=True)
        if not path.is_file():
            raise ValueError("只可附加本地图片文件")
        if path not in groups:
            groups[path] = []
        groups[path].append(key)
        by_ref[key] = list(groups).index(path) + 1
    body = []
    for number, (path, keys) in enumerate(groups.items(), 1):
        title = "、".join(dict.fromkeys(evidence[k]["product"] for k in keys))
        label = escape(f"{title} · {path.name}")
        body.append(f"""
        <figure id="source-{number}">
          <figcaption><b>{escape(title)}</b><small>{' / '.join(keys)}</small></figcaption>
          <button class="zoom" aria-label="放大 {label}" aria-haspopup="dialog">
            <img src="{image_url(path)}" alt="{label}"></button>
        </figure>""")
    if not body:
        return "", by_ref
    return ('<aside aria-label="原始画面"><div class="legend">原始画面'
            '<small>点击图片放大</small></div>' + "".join(body) + '</aside>'), by_ref


def source_label(value):
    url = urlsplit(value)
    if url.scheme in ("http", "https") and url.hostname and not url.username:
        return f'<a href="{escape(value)}" rel="noreferrer" target="_blank">{escape(url.hostname)} ↗</a>'
    if url.scheme == "file" or value.startswith(("/", "~")) or "\\" in value:
        value = value.replace("\\", "/").rsplit("/", 1)[-1]
    return escape(value)


def observation(key, item, images):
    loc = escape(item["location"])
    if key in images:
        loc = f'<a href="#source-{images[key]}">{loc} ↑</a>'
    note = ""
    if item["kind"] in ("抽帧", "视频", "实操"):
        note = '<p class="sequence">' + " → ".join(
            escape(item[k]) for k in ("before", "action", "feedback", "after")) + '</p>'
    if item["kind"] in ("抽帧", "视频"):
        note += '<small>起点 / 动作 / 终点（秒） ' + " / ".join(map(str, item["seconds"])) + "</small>"
    detail = " · ".join(escape(item[k]) for k in ("date", "context"))
    return f"""<article>
      <div class="legend"><b>{escape(item['product'])}</b><small>{key} · {escape(item['kind'])}</small></div>
      <p>{escape(item['observed'])}</p>{note}
      <div class="meta">{loc}<br>{source_label(item['source'])} · {detail}</div>
    </article>"""


def build(doc, images, summary, edition, notes=""):
    template = Path(__file__).resolve().parents[1] / "assets/task-report.html"
    scope = doc["scope"]
    sources, index = gallery(doc["evidence"], images)
    nav, parts = [], []
    for n, (key, row) in enumerate(doc["findings"].items(), 1):
        text = {k: escape(v) for k, v in row.items() if isinstance(v, str)}
        nav.append(f'<a href="#finding-{key}">{text["task"]}</a>')
        refs = "".join(observation(r, doc["evidence"][r], index) for r in row["refs"])
        parts.append(f"""
        <section id="finding-{key}">
          <header><span class="number">{n:02}</span><h2>{text['task']}</h2>
            <small>{key} · {text['status']}</small></header>
          <p class="claim">{text['claim']}</p>
          <div class="facts">{refs}</div>
          <div class="decision">
            <div><h3>对用户的影响</h3><p>{text['impact']}</p></div>
            <div><h3>设计建议</h3><p>{text['condition']}，<strong>{text['advice']}</strong></p>
              <p class="alt">{text['fallback']}</p></div>
            <div><h3>如何验证</h3><p>{text['verify']}</p></div>
          </div>
        </section>""")
    excluded = "、".join(scope["exclude"])
    return Template(template.read_text(encoding="utf-8")).substitute(
        title=escape(scope["decision"]), names=escape(" × ".join(scope["products"])),
        role=escape(scope["role"]), conditions=escape(scope["conditions"]),
        edition=escape(edition), summary=escape(summary), notes=escape(notes), nav="".join(nav),
        gallery=sources, findings="".join(parts),
        excluded=escape("不含：" + excluded if excluded else ""),
        acceptance=escape(scope["acceptance"]))
