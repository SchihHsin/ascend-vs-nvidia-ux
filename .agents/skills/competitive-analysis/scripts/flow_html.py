"""Render the actions and optional frame viewer within an existing journey grid."""
import json
from html import escape as esc

from journey import ACTION_TYPES, flow_paths

ICONS = {
    "read": '<circle cx="10" cy="10" r="3.3" fill="currentColor" stroke="none"/>',
    "pick": '<path d="M10 2.8 17.2 10 10 17.2 2.8 10Z"/>',
    "turn": '<path d="M5 17v-5a6 6 0 0 1 6-6h5m-4-4 4.4 4-4.4 4"/>',
    "back": '<path d="M4 6h8a5 5 0 0 1 0 10H8M8 2 3.5 6 8 10"/>',
    "stop": '<path d="M6 1h8l5 5v8l-5 5H6l-5-5V6Z" stroke="none" fill="currentColor"/>'
            '<path d="M6 10h8" stroke="white"/>',
}


def icon(kind):
    cue = ACTION_TYPES[kind]
    return (f'<svg class="jrn-icon {cue}" viewBox="0 0 20 20" aria-label="{kind}" role="img">'
            f'{ICONS[cue]}</svg>')


def legend():
    return '<div class="jrn-key">' + "".join(
        f'<span>{icon(kind)}{kind}</span>' for kind in ACTION_TYPES) + '</div>'


def stage_actions(doc, stage, index, images, lanes):
    """Link by explicit refs, not row position: products need not take the same route."""
    paths = flow_paths(stage)
    keys = stage["touchpoints"]
    owners = {ref: key for key in keys for ref in doc["findings"][key]["refs"]}
    question = doc["findings"][keys[0]]["walk"]["question"] if len(keys) == 1 else ""
    players, targets = [], {}
    for p in doc["scope"]["products"]:
        frames = []
        for i, action in enumerate(paths.get(p, paths.get(None))):
            if isinstance(action, str):
                continue
            for frame in action.get("frames", []):
                ref = frame["ref"]
                item = doc["evidence"][ref]
                if ref not in images or item["product"] != p:
                    continue
                targets.setdefault((p, i), (len(players), len(frames)))
                if None in lanes:
                    targets.setdefault((None, i), (len(players), len(frames)))
                frames.append(dict(frame, target="finding-" + owners[ref], kind=action["kind"],
                                   text=action["text"], note=frame.get("note", item["observed"])))
        if frames:
            players.append(dict(product=p, frames=frames))
    config = dict(title=stage["name"], question=question, paths=players)
    # Only the first button stores the stage metadata. Original bitmaps stay in the report.
    payload = esc(json.dumps(config, ensure_ascii=False, separators=(",", ":"))) if players else ""
    cells = []
    for lane, p in enumerate(lanes):
        nodes = []
        for i, action in enumerate(paths.get(p, paths.get(None))):
            # Legacy records didn't classify the actions. Render a neutral marker.
            if isinstance(action, str):
                kind, text, focus = None, action, None
            else:
                kind, text, focus = action["kind"], action["text"], action.get("focus")
            cue = ACTION_TYPES[kind] if kind else "plain"
            body = esc(text)
            if focus:
                before, _, after = text.partition(focus)
                body = f'{esc(before)}<strong>{esc(focus)}</strong>{esc(after)}'
            detail = f'<span class="jrn-node">{body}</span>'
            if kind:
                detail = icon(kind) + detail
            else:
                detail = '<i class="jrn-bullet" aria-hidden="true"></i>' + detail
            if (p, i) in targets:
                product, step = targets[p, i]
                data = f' data-walk="{payload}"' if payload else ""
                payload = ""
                detail = (f'<button type="button" class="jrn-act" data-stage="{index}"{data} '
                          f'data-product="{product}" data-step="{step}" aria-haspopup="dialog" '
                          f'title="查看界面走查">{detail}</button>')
            else:
                detail = f'<div class="jrn-desc">{detail}</div>'
            nodes.append(f'<li class="jrn-event {cue}">{detail}</li>')
        cells.append(f'<ol class="jrn-flow lane-{lane%2}">{"".join(nodes)}</ol>')
    return cells


def notes(value, label):
    if not value:
        return f'<span>暂无可确认的{label}</span>'
    items = [value] if isinstance(value, str) else value
    return '<ul>' + "".join(f'<li>{esc(x)}</li>' for x in items) + '</ul>'
