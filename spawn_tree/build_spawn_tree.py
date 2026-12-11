"""Build spawn_choice_tree.html: a static tree of every choice at every spawn point.

Reads update.json. An option is cosmetic (red) when it has no simulation node
and sets no values. Run: .venv/bin/python spawn_tree/build_spawn_tree.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "spawn_choice_tree.html"

# Friendlier names for slots saved as "New element" / "New sub-element".
# (The red-module slots got real names in update.json on 2026-12-11.)
SLOT_NAMES = {
    "id_475": "intersection",
    "id_317": "middle lane",
    "id_336": "on the sidewalk extension",
    "id_214": "bike lane options",
    "id_401": "café extras",
    "id_326": "pocket modules (max 4)",
    "id_376": "middle lane",
}

data = json.loads((ROOT / "update.json").read_text())
spawn = data["spawn"]
nodes = {n["id"] for n in data["nodes"]}
elements, options = spawn["elements"], spawn["options"]


def is_cosmetic(opt):
    return not (opt.get("node_id") in nodes) and not opt.get("effects")


def elem_name(eid):
    e = elements[eid]
    name = SLOT_NAMES.get(eid, e["name"])
    for r in e.get("requires") or []:
        need = ", ".join(options[o]["label"] for o in r["any_of"])
        sp = spawn["points"][elements[r["elem"]]["spawnPointId"]]["id"]
        name += f" (needs {need} at SP {sp})"
    return name


def build_elem(eid, prefix=""):
    e = elements[eid]
    kids, seen = [], set()
    for oid in e["options"]:
        o = options[oid]
        label = o["label"].strip() or "(empty option)"
        if label in seen:  # same module listed twice in one slot
            continue
        seen.add(label)
        node = {"name": label, "red": is_cosmetic(o), "children": []}
        if o.get("unlockedElemId"):
            node["children"].append(build_elem(o["unlockedElemId"], "unlocks: "))
        kids.append(node)
    return {"name": prefix + elem_name(eid), "children": kids,
            "red": bool(kids) and all(k["red"] for k in kids)}


def build_point(p):
    title = f"SP {p['id']}"
    if p["label"].strip():
        short = p["label"].strip().split(".")[0]
        title += " · " + (short[:26] + "…" if len(short) > 26 else short)
    eids = p["elemIds"]
    kids, i = [], 0
    while i < len(eids):
        # Merge runs of identical slots (e.g. the four public space slots).
        sig = lambda x: (elements[x]["name"], tuple(options[o]["label"] for o in elements[x]["options"]))
        j = i
        while j + 1 < len(eids) and sig(eids[j + 1]) == sig(eids[i]):
            j += 1
        node = build_elem(eids[i])
        if j > i:
            node["name"] += f" ×{j - i + 1}"
        kids.append(node)
        i = j + 1
    if not kids:
        kids = [{"name": "no choices yet", "red": False, "children": [], "muted": True}]
    return {"name": title, "children": kids, "red": False}


points = sorted(spawn["points"].values(), key=lambda p: int(p["id"]))
tree = {"name": "street", "red": False, "children": [build_point(p) for p in points]}

# ---- tidy tree layout: leaves one row each, parents centred on children ----
COL, ROW = 230, 17
rows = [0]


def layout(n, depth):
    n["x"] = depth * COL
    if n["children"]:
        for c in n["children"]:
            layout(c, depth + 1)
        n["y"] = (n["children"][0]["y"] + n["children"][-1]["y"]) / 2
    else:
        n["y"] = rows[0] * ROW
        rows[0] += 1


layout(tree, 0)

links, dots = [], []


def walk(n):
    for c in n["children"]:
        mx = (n["x"] + c["x"]) / 2
        cls = ' class="r"' if c["red"] else ""
        links.append(f'<path{cls} d="M{n["x"]},{n["y"]:.1f}C{mx},{n["y"]:.1f} {mx},{c["y"]:.1f} {c["x"]},{c["y"]:.1f}"/>')
        walk(c)
    cls = "r" if n["red"] else ("m" if n.get("muted") else "")
    leaf = not n["children"]
    anchor = "start" if leaf else "end"
    dx = 6 if leaf else -6
    dots.append(f'<g class="{cls}"><circle cx="{n["x"]}" cy="{n["y"]:.1f}" r="2.6"/>'
                f'<text x="{n["x"] + dx}" y="{n["y"]:.1f}" dy="0.32em" text-anchor="{anchor}">{html.escape(n["name"])}</text></g>')


walk(tree)

height = rows[0] * ROW
max_depth = max(int(float(d.split('cx="')[1].split('"')[0])) for d in dots) // COL
vb = f"-330 -30 {max_depth * COL + 590} {height + 60}"

total = sum(1 for o in options.values())
red = sum(1 for o in options.values() if is_cosmetic(o))

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spawn Choice Tree</title>
<style>
  html, body {{ margin: 0; height: 100%; background: #fff; color: #000; font: 11px/1.3 Helvetica, Arial, sans-serif; }}
  svg {{ width: 100%; height: 100%; display: block; cursor: grab; }}
  svg:active {{ cursor: grabbing; }}
  path {{ fill: none; stroke: #000; stroke-width: 0.7; stroke-opacity: 0.45; }}
  path.r {{ stroke: #d00; stroke-opacity: 0.8; }}
  circle {{ fill: #000; }}
  .r circle {{ fill: #d00; }} .r text {{ fill: #d00; }}
  .m text {{ fill: #000; font-style: italic; opacity: 0.45; }}
  text {{ fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 3px; stroke-linejoin: round; }}
  #key {{ position: fixed; top: 12px; left: 16px; background: #fff; border: 1px solid #000; padding: 8px 10px; max-width: 300px; }}
  #key b {{ display: block; font-size: 13px; margin-bottom: 4px; }}
  #key .red {{ color: #d00; }}
  #key button {{ margin-top: 6px; font: inherit; background: #fff; border: 1px solid #000; padding: 2px 8px; cursor: pointer; }}
</style>
</head>
<body>
<div id="key">
  <b>Spawn points → slots → choices</b>
  Black: changes the simulation.<br>
  <span class="red">Red: cosmetic only, no effect on any value.</span><br>
  "unlocks:" is the slot a choice opens up.<br>
  {total} options in update.json, {red} cosmetic.<br>Scroll to zoom, drag to move.<br>
  <button id="reset">Reset view</button>
</div>
<svg id="c" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">
<g id="z">
{chr(10).join(links)}
{chr(10).join(dots)}
</g>
</svg>
<script>
  // Zoom and pan by changing the viewBox. Nothing else moves.
  const svg = document.getElementById('c');
  const start = svg.getAttribute('viewBox').split(' ').map(Number);
  let vb = start.slice();
  const set = () => svg.setAttribute('viewBox', vb.join(' '));
  const toSvg = (cx, cy) => {{
    const r = svg.getBoundingClientRect();
    const s = Math.max(vb[2] / r.width, vb[3] / r.height);
    const ox = vb[0] + (vb[2] - r.width * s) / 2, oy = vb[1] + (vb[3] - r.height * s) / 2;
    return [ox + (cx - r.left) * s, oy + (cy - r.top) * s, s];
  }};
  svg.addEventListener('wheel', e => {{
    e.preventDefault();
    const [x, y] = toSvg(e.clientX, e.clientY);
    const k = Math.exp(e.deltaY * 0.0015);
    vb = [x - (x - vb[0]) * k, y - (y - vb[1]) * k, vb[2] * k, vb[3] * k];
    set();
  }}, {{ passive: false }});
  let drag = null;
  svg.addEventListener('pointerdown', e => {{ drag = [e.clientX, e.clientY]; svg.setPointerCapture(e.pointerId); }});
  svg.addEventListener('pointermove', e => {{
    if (!drag) return;
    const s = toSvg(0, 0)[2];
    vb[0] -= (e.clientX - drag[0]) * s; vb[1] -= (e.clientY - drag[1]) * s;
    drag = [e.clientX, e.clientY]; set();
  }});
  svg.addEventListener('pointerup', () => drag = null);
  document.getElementById('reset').onclick = () => {{ vb = start.slice(); set(); }};
</script>
</body>
</html>
"""
OUT.write_text(page)
print(f"wrote {OUT.relative_to(ROOT)}: {total} options, {red} cosmetic, {rows[0]} rows")
