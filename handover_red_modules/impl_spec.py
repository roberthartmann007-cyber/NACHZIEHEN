"""Implementation spec for the red-module plan, written into the feedback export so a
fresh session can implement without this conversation.

Formulas are read from the prototype (.tmp/meeting_plan/proto.json, built by
build_proto.py) and compared with update.json, so the spec always matches the code.
Spawn-map instructions are written by hand below.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = json.loads((ROOT / "update.json").read_text())
P = json.loads((ROOT / ".tmp" / "meeting_plan" / "proto.json").read_text())
UN = {n["id"]: n for n in U["nodes"]}
PN = {n["id"]: n for n in P["nodes"]}


def _expr(n):
    f = n.get("node_formula") or {}
    return f.get("expression", "") if f.get("enabled") else ""


def node_line(nid):
    n = PN[nid]
    head = f"`{nid}` ({n['type']}, {n['min']}–{n['max']}, start {n['baseline_value']}) · {n['label']}"
    e = _expr(n)
    if nid in UN:
        return f"- MODIFY {head}\n  - was: `{_expr(UN[nid])}`\n  - new: `{e}`"
    return f"- NEW {head}" + (f"\n  - formula: `{e}`" if e else "")


def edge_line(key):
    e = P["edge_heuristics"][key]
    f = e.get("formula") or {}
    form = f.get("expression") or (f"{f.get('type')} slope {f.get('slope')}" if f else "inert provenance edge")
    return f"- EDGE `{key}`: {form}" + (f" · note: {e['notes']}" if e.get("notes") else "")


def block(nodes=(), edges=(), spawn="", extra=""):
    out = [node_line(n) for n in nodes] + [edge_line(k) for k in edges]
    if spawn:
        out.append("- SPAWN MAP: " + spawn)
    if extra:
        out.append("- " + extra)
    return "\n".join(out)


SPEC = {
    "I0": block(extra="Run `.venv/bin/python handover_source_of_truth/set_start_state.py` after adding `\"local_services\": 1` to its START table. "
                      "Expected: school 0, park 0, protected_intersection 0, local_services 1 in both `value` and `baseline_value`."),
    "I1": block(["public_wifi", "space_activity_index"],
                spawn="SP 4, sub-element `id_345` (unlocked by a/f option `id_344`): option `id_348` → label "
                      "\"Wi-Fi + charging station (solar)\", node_id `public_wifi`, effects `[{node_id: public_wifi, op: set, value: 1}]`."),
    "I2": block(["parcel_station"],
                spawn="SP 4, `id_345`: option `id_347` → label \"parcel station + loading bay\", node_id `parcel_station`, effects set parcel_station = 1."),
    "D1": block(["second_row_blocking", "service_vehicle_delta", "amount_of_cars", "mob_attract_bikes", "mob_attract_bus",
                 "traffic_accidents", "car_attractivity_general", "displaced_cars"],
                ["second_row_blocking->noise_level", "second_row_blocking->no2", "second_row_blocking->pm25"],
                extra="No spawn change. Acceptance: index = 1.00 at the start; parcel + hub on today's street gives health about +1.8; "
                      "a painted bike lane on 1/8 gives index about 1.27."),
    "I3": block(["roof_a", "roof_b", "roofs_extended", "roofs_green", "roofs_garden", "roofs_solar", "visual_greenery_index"],
                ["roofs_green->temperature", "roofs_garden->temperature"],
                spawn="SP 5: replace element `id_362` (roof) with two elements, \"roof set A (3 roofs)\" (node roof_a) and \"roof set B (2 roofs)\" "
                      "(node roof_b), max_quantity 1, startingState \"normal roof\". Same 6 options in each, effect `set roof_x = code`: "
                      "0 normal roof (was `id_363`), 1 solar on old roof (was `id_365` solar_panels), 2 extension (was `id_462`), "
                      "3 extension + green roof (was `id_461` green_roof), 4 extension + solar (NEW option), 5 rooftop garden (was `id_364` roof_top_terasse). "
                      "The game copies each choice onto its set of roofs (3 and 2)."),
    "I4": block(extra="Only if approved (option 1): NEW passive `local_solar_kwh_day` = `roofs_solar*22*900/365` (kWh/day, display only, no outgoing link)."),
    "I5": block(["rain_retention"], ["roofs_green->temperature", "roofs_garden->temperature"],
                extra="Values per roof to replace with Max's sources if they arrive: 7.0 m³ (green roof) and 14 m³ (garden) of rain held; "
                      "−0.03 / −0.05 °C."),
    "I6": block(["local_work", "new_typologies"],
                spawn="SP 6: replace element `id_224` with 5 elements \"floor 1\" … \"floor 5\", each with `requires` on the floor below "
                      "(floor n requires floor n−1 any non-empty option). Options in every floor (node_id only, the game adds +1): "
                      "empty; kindergarten (node school, was `id_225`); sport hall (sport_facility, was `id_257`); co-working (local_work, was `id_371`); "
                      "makers space (local_work, was `id_374`); retail (local_services, was `id_366`, merges `id_369` retail_lower); "
                      "supermarket (supermarket, was `id_474`); mobility hub (mobility_hub, was `id_464`, merges `id_367` and `id_368` car parks). "
                      "DELETE `id_370` office (moves to I8), `id_372` spa, `id_373` data_center, `id_226` park (moves to I10)."),
    "I7": block(["mobility_hub", "parallel_parking"],
                extra="The micro-hub effect is in `second_row_blocking` (−45 % with mobility_hub ≥ 1) and `service_vehicle_delta` (−12 veh/h); see D1."),
    "I8": block(["high_rise", "new_residents", "district_scale", "new_trips_h"],
                spawn="SP 6: NEW element \"high-rise\" with `requires` [{elem: floor 5, any_of: every non-empty floor-5 option}]; options "
                      "\"no high-rise\" (start, set high_rise 0) and \"high-rise (50/50 office–residential)\" (set high_rise 1).",
                extra="district_scale stays 1 unless the feedback says otherwise (the page proposes 8 as the district reading). "
                      "Game message when displaced_cars rises > 10 % after the tower: \"Your traffic system is out of sync: many more people now live in the district.\""),
    "I9": block(["local_capture", "effective_trip_demand", "number_of_pedestrians"]),
    "I10": block(["lot_use", "greenery"],
                 spawn="SP 9, element `id_396`, startingState \"club\": `id_399` abandoned site → label \"club / bar\", set lot_use 0; "
                       "DELETE `id_400` gastronomy (merged into the club); `id_397` social housing → set lot_use 1; `id_398` luxury building → "
                       "label \"luxury housing\", set lot_use 2; `id_470` short-term apartments → label \"hotel / short-term apartments\", set lot_use 3; "
                       "`id_471` playground → set lot_use 4 AND set park 1. Every other option must also set park 0."),
    "I11": block(spawn="SP 7 stays as it is (on hold). If approved, delete only the blanks: option `id_469` (\"New option\"), and the empty "
                       "sub-element `id_401` with its option `id_402`; clear `unlockedElemId` on `id_393`."),
    "I12": block(["rain_retention"], extra="Output only (feedback for the rain event); nothing reads it yet."),
    "I13": block(extra="Run the checks under \"Acceptance\" below."),
}

_R = json.loads((ROOT / ".tmp" / "meeting_plan" / "results.json").read_text())["scenarios"]
_d = lambda i, k, ref=None: _R[i]["after"][k] - (_R[ref]["after"][k] if ref else _R[i]["before"][k])
SPOT = ("- Spot values (agreed start, district_scale 1), from run_proto.js: "
        f"Wi-Fi → space activity {_R['wifi']['after']['space_activity_index']:.1f}; "
        f"parcel + micro-hub on today's street → health {_d('sr_today_logi','health_index'):+.2f}, second-row index {_R['sr_today_logi']['after']['second_row_blocking']:.2f}; "
        f"roof sets A = 3, B = 5 → {_R['roof_mix']['after']['new_residents']:.0f} residents, rain held {_R['roof_mix']['after']['rain_retention']:.1f} %; "
        f"high-rise ×1 on 5 floors (working street) → cars {_d('tower_working_ds1','amount_of_cars','stack5_working_ds1'):+.0f}/h.")

GLOBAL = f"""## How to implement (self-contained)

Project folder: the NACHZIEHEN repo. Base commit `{__import__('subprocess').run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()}`.
Files written for this plan (untracked until committed): `handover_red_modules/`
- `build_proto.py`: **reference implementation** of every node, formula and edge below. It writes a scratch copy to `.tmp/meeting_plan/proto.json`, never to update.json.
- `run_proto.js`: checks and scenarios on the editor's CES engine (`BCC_Editor_BCC (1).html`, between `/*CES-ENGINE-BEGIN*/` and `/*CES-ENGINE-END*/`).
- `build_plan_page.py` + `impl_spec.py`: this page and this export.

Rules (project CLAUDE.md): work only inside the project folder; Python via `.venv/bin/python`; temp files in `./.tmp/`; ask before deleting files or pushing.

Order:
1. Read every item below. **drop** = leave it out. **change** = follow the comment. **later** = leave it out but list it in the handover. **agree** or no answer = implement as specified.
2. Apply the decisions to `build_proto.py` first, rerun `node handover_red_modules/run_proto.js` and confirm all PASS.
3. I0 (start values) before anything else.
4. Write `handover_red_modules/apply_red_modules.py`: back up `update.json` to `archive/update_before-red-modules.json`, then apply the same changes as `build_proto.py` to `update.json`, plus the spawn-map edits listed per item. Write a dated note (`2026-12-xx (red modules): …`) with the sources and the remaining estimates into every new or changed node and edge. Keep `influences` and `influenced_by` in step on both nodes of every edge. New spawn ids: take them from `spawn.uid` and increment it.
5. Re-run the checks (Acceptance), rebuild `spawn_tree` (`.venv/bin/python spawn_tree/build_spawn_tree.py`): the only red left should be SP 7.
6. Write `handover_red_modules/HANDOVER_red_modules.md` (what changed, numbers before/after, remaining estimates) and commit when asked.

Acceptance:
- With every new switch at its start value and the kerb full, every existing node keeps its value (run_proto.js check 1; point OLD at the archive backup and NEW at update.json).
- Every node formula compiles in the game parser; every scenario settles within the game's 16 passes.
{SPOT}
"""
