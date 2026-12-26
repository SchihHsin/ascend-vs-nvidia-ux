"""生成独立的指标手册与试评记录。只读本地归档和已核对的两张原图。"""
import argparse
import base64
import json
from html import escape
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SKILL = ROOT / ".agents/skills/competitive-analysis"
REPORTS = ROOT / "reports"
sys.path.insert(0, str(SKILL / "scripts"))
from review import read, validate, unique_keys
from report_html import build
from ux_metrics import library, assess, VERSION, rule, MIN_ITEMS
from journey import plan
from rubric import DIMENSIONS, VERSION as METHOD_VERSION


def sample():
    source = read(HERE.parent / "compute-ops/review-v2.json")
    finding = source["findings"]["F2"]
    finding["assessment"] = json.loads((HERE / "ops-F2.json").read_text(encoding="utf-8"),
                                        object_pairs_hook=unique_keys)
    scope = dict(source["scope"], tasks=[finding["task"]],
                 decision="连接详情能否说明两端身份和收发方向？",
                 acceptance="只核对当前连接画面，不判断整款产品或真实故障。")
    record = dict(scope=scope, findings={"F2": finding},
                  evidence={ref: source["evidence"][ref] for ref in finding["refs"]})
    validate(record)
    return record


def trial(record):
    archived = (REPORTS / "ict-competitive-analysis-compute-ops/b-v2.html").read_text(encoding="utf-8")
    with TemporaryDirectory() as temp:
        images = []
        for key in ("C2", "N2"):
            block = archived.split(f'<article data-ref="{key}">', 1)[1].split("</article>", 1)[0]
            data = re.search(r'src="data:image/[^;]+;base64,([^"]+)"', block)
            if not data:
                raise ValueError("缺少原图 " + key)
            path = Path(temp) / key
            path.write_bytes(base64.b64decode(data[1], validate=True))
            images.append(f"{key}={path}")
        return build(record, images, "", "", "")


def local(name):
    return (HERE / name).read_text(encoding="utf-8")


def handbook(record):
    groups, catalog = library()
    payload = {}
    for key, group in groups.items():
        entry = {"name": group["name"], "status": group["status"],
                 "metrics": [dict(m, rule=rule(m)) for m in group["metrics"]]}
        if key != "general":
            route = plan(key)
            entry.update({k: route[k] for k in ("role", "goal", "stages")})
        payload[key] = entry
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    # 复用 Skill 生成的原图、核对表、来源及点击放大，不复制报告中的模拟拓扑。
    base = trial(record)
    example = base.split('<section id="finding-F2">', 1)[1].split("</section>", 1)[0]
    example = example.split("</header>", 1)[1].strip()
    page = local("guide.html")
    replacements = {
        "HEAD": base.split("<title>", 1)[0],
        "STYLE": base.split("<style>", 1)[1].split("</style>", 1)[0] + local("guide.css"),
        "VIEWER": "<dialog " + base.split("<dialog ", 1)[1].split("</body>", 1)[0],
        "SCRIPT": local("guide.js"), "DATA": data, "EXAMPLE": example,
        "METHOD": METHOD_VERSION,
        "AXES": "".join(f'<div><dt>{escape(axis["name"])}</dt><dd>{escape(axis["question"])}</dd></div>'
                        for axis in DIMENSIONS.values()),
        "ACTIONS": rule(catalog["G04"]), "SWITCHES": rule(catalog["G05"]),
        "VERSION": VERSION, "MIN": str(MIN_ITEMS), "SIZE": str(len(catalog)),
        "DOMAINS": str(len(payload) - 1),
        "STEPS": str(sum(len(stage["touchpoints"]) for g in payload.values()
                         for stage in g.get("stages", []))),
    }
    return re.sub(r"@@([A-Z]+)@@", lambda m: replacements[m[1]], page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只核对已有生成物")
    args = parser.parse_args()
    record = sample()
    outputs = {HERE / "ops-review.json": json.dumps(record, ensure_ascii=False, indent=2) + "\n",
               REPORTS / "ict-competitive-analysis-experience-metrics.html": handbook(record)}
    for path, content in outputs.items():
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"需重新生成：{path}")
        else:
            path.write_text(content, encoding="utf-8")
        print(path)
    scores = assess(record, record["findings"]["F2"])
    print("共同可测", scores["common"], "/", scores["applicable"], "均分", scores["totals"])


if __name__ == "__main__":
    main()
