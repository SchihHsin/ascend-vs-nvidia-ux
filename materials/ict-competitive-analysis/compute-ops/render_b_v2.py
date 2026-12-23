"""Reproduce B's post-review layout, using only the original offline report and the Skill."""
import base64
from html import unescape
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPORTS = ROOT / "reports/ict-competitive-analysis-compute-ops"
sys.path.insert(0, str(ROOT / ".agents/skills/competitive-analysis/scripts"))
from report_html import build
from review import read


def between(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


def render():
    original = (REPORTS / "b-v1.html").read_text(encoding="utf-8")
    record = read(HERE / "review-v2.json")
    # Only decode the six already published images; never follow source URLs.
    gallery = between(original, '<aside id="screens"', '</aside>')
    figures = re.findall(r'<figure id="source-(\d+)">(.*?)</figure>', gallery, re.S)
    refs = [key for row in record["findings"].values() for key in row["refs"]
            if record["evidence"][key]["kind"] == "截图"]
    if len(figures) != len(refs):
        raise ValueError("原图数量与分析记录不一致")
    with TemporaryDirectory() as tmp:
        images = []
        for i, ((number, figure), key) in enumerate(zip(figures, refs), 1):
            if str(i) != number or f"<small>{key} · " not in figure:
                raise ValueError(f"{key} 与原稿图片不一致")
            path = Path(tmp) / key
            path.write_bytes(base64.b64decode(between(figure, ";base64,", '"'), validate=True))
            images.append(f"{key}={path}")
        page = build(record, images, unescape(between(original, "</h1>\n<p>", "</p>")),
                     "v2 · 图文修订版", unescape(between(original, '<p class="notes">', "</p>")))

    # Preserve the approved topology and callbacks verbatim, without v1's figure/card CSS.
    styles = ".sample{" + between(original, ".sample{", 'aside[aria-label="原始画面"]')
    mobile = "@media(max-width:1010px)" + between(original, "@media(max-width:1010px)", "</style>")
    styles += "\n".join(line for line in mobile.splitlines()
                        if ".zoom img" not in line and "原始画面" not in line)
    example = '<aside class="sample"' + between(original, '<aside class="sample"', "</aside>") + "</aside>"
    script = between(original, "<script>", "const dialog=")
    nav = '<a href="#example">' + between(original, '<a href="#example">', '<a href="#finding-F1">')
    page = page.replace('<a href="#finding-F1">', nav + '<a href="#finding-F1">', 1)
    page = page.replace("</style>", styles + "\n</style>", 1)
    page = page.replace("<script>\n", "<script>" + script, 1)

    # A compact original-image index keeps the old #screens link useful.
    index = ['<details id="screens"><summary>官方原图 · 6 张</summary><div class="facts">']
    for number, figure in figures:
        thumb = re.sub(r'src="data:image/[^"]+"', f'data-copy="image-{number}"', figure)
        index.append("<figure>" + thumb + "</figure>")
    index.append("</div></details>")
    page = page.replace("</style>", """
#screens{border-block:1px solid var(--line);padding:12px 0}
#screens summary{cursor:pointer;font-size:15px;font-weight:600}
#screens img{width:100%;height:160px;object-fit:contain;display:block}
#screens figcaption{display:flex;gap:4px 10px;flex-wrap:wrap;justify-content:space-between;margin-bottom:6px}
@media print{#screens{display:none}}
</style>""", 1)
    page = page.replace("</script>", """
function revealScreens(){
  if(location.hash==="#screens")document.getElementById("screens").open=true;
}
window.addEventListener("hashchange",revealScreens);
document.querySelector('nav a[href="#screens"]').addEventListener("click",()=>{
  document.getElementById("screens").open=true;
});
revealScreens();
</script>""", 1)
    return page.replace('<section id="finding-F1">', example + "\n" + "".join(index)
                        + '\n<section id="finding-F1">', 1)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else REPORTS / "b-v2.html"
    result = render()
    if target.exists():
        if target.read_text(encoding="utf-8") != result:
            sys.exit("文件已存在且有差异，请指定新的输出路径。")
    else:
        with target.open("x", encoding="utf-8") as output:
            output.write(result)
    print(target)
