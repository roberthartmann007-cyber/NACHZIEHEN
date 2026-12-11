"""Prototype of the red-module plan (meeting after the testing workshop).

Reads update.json, writes a SCRATCH copy to .tmp/meeting_plan/proto.json with the
proposed nodes, formula edits and edges. It never writes update.json: the plan
still needs the team's feedback (see red_modules_plan.html). The next session
turns this into the real apply script. SUPERSEDED on 2026-12-11 by apply_red_modules.py (the decisions applied).

Run: .venv/bin/python handover_red_modules/build_proto.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "update.json"
OUT = ROOT / ".tmp" / "meeting_plan" / "proto.json"

data = json.loads(SRC.read_text())
nodes = {n["id"]: n for n in data["nodes"]}
edges = data["edge_heuristics"]


def node(nid, label, typ, value, lo, hi, unit="", formula=None, notes=""):
    n = {
        "id": nid, "label": label, "type": typ, "status": "defined",
        "influences": [], "influenced_by": [], "notes": notes, "priority": "",
        "value_kind": "score", "unit": unit, "passive_precision": "decimals",
        "node_formula": {"enabled": True, "expression": formula} if formula else None,
        "baseline_value": value, "value": value, "min": lo, "max": hi,
        "active_control": None, "active_order": None, "active_states": None,
        "evidence_status": "", "_x": 0, "_y": 0,
    }
    data["nodes"].append(n)
    nodes[nid] = n
    return n


def link(src, dst, notes="", formula=None):
    if dst not in nodes[src]["influences"]:
        nodes[src]["influences"].append(dst)
    if src not in nodes[dst]["influenced_by"]:
        nodes[dst]["influenced_by"].append(src)
    e = {"value": "", "source": "", "notes": notes, "status": "assumption",
         "confidence": "low", "weight": 1, "color": "", "issue_status": "none",
         "issue_priority": 0}
    if formula:
        e["formula"] = formula
    edges[f"{src}->{dst}"] = e


def set_formula(nid, expr):
    f = nodes[nid]["node_formula"]
    if isinstance(f, str):  # some nodes store it as a python-literal string
        import ast
        f = ast.literal_eval(f)
    f = dict(f or {})
    f["enabled"] = True
    f["expression"] = expr
    nodes[nid]["node_formula"] = f


def expr(nid):
    f = nodes[nid]["node_formula"]
    if isinstance(f, str):
        import ast
        f = ast.literal_eval(f)
    return f["expression"]


# ---------------- new player switches (written by the spawn map) ----------------
node("public_wifi", "Module: public Wi-Fi + charging (solar)", "active", 0, 0, 1)
node("parcel_station", "Module: parcel station", "active", 0, 0, 1)
node("roof_a", "Roof set A (3 roofs): 0 normal, 1 solar, 2 extension, 3 ext+green, 4 ext+solar, 5 rooftop garden", "active", 0, 0, 5)
node("roof_b", "Roof set B (2 roofs): same codes as roof_a", "active", 0, 0, 5)
node("local_work", "Stack floors: co-working / makers space", "active", 0, 0, 5, "floors")
node("mobility_hub", "Stack floors: mobility hub (car-park layer + micro-hub)", "active", 0, 0, 5, "floors")
node("high_rise", "High-rise on the stack (50/50 office-residential)", "active", 0, 0, 1)
node("lot_use", "SP 9 lot: 0 club (start), 1 social housing, 2 luxury, 3 hotel / short-term, 4 playground", "active", 0, 0, 4)

# ---------------- helper / output nodes ----------------
ext = "((roof_a >= 2 && roof_a <= 4) ? 3 : 0) + ((roof_b >= 2 && roof_b <= 4) ? 2 : 0)"
node("roofs_extended", "Roofs with an extension (of 5)", "passive", 0, 0, 5, "roofs", ext)
node("roofs_green", "Roofs: extension with green roof (of 5)", "passive", 0, 0, 5, "roofs",
     "(roof_a == 3 ? 3 : 0) + (roof_b == 3 ? 2 : 0)")
node("roofs_garden", "Roofs: rooftop garden (of 5)", "passive", 0, 0, 5, "roofs",
     "(roof_a == 5 ? 3 : 0) + (roof_b == 5 ? 2 : 0)")
node("roofs_solar", "Roofs with solar (of 5) [effect open: Max]", "passive", 0, 0, 5, "roofs",
     "((roof_a == 1 || roof_a == 4) ? 3 : 0) + ((roof_b == 1 || roof_b == 4) ? 2 : 0)")
node("new_residents", "New residents (roofs, tower, lot)", "passive", 0, 0, 1000, "people",
     "9*roofs_extended + 105*high_rise + (lot_use == 1 ? 80 : 0) + (lot_use == 2 ? 40 : 0)")
node("district_scale", "District reading of new buildings (game decision)", "passive", 1, 1, 20, "x")
node("new_trips_h", "Peak-hour trips of new residents, workers, guests", "passive", 0, 0, 5000, "people/h",
     "district_scale * ( new_residents*3.3*0.10 + 210*high_rise*0.40 + (lot_use == 3 ? 80*4*0.10 : 0) )")
node("local_capture", "Share of new trips walked locally", "passive", 0.27, 0, 0.6, "share",
     "min(0.5, 0.15 + 0.35*destination_density_index/100)")
node("service_vehicle_delta", "Delivery vans saved / taxis added (veh/h)", "passive", 0, -50, 50, "veh/h",
     "-4*parcel_station - 12*min(1, mobility_hub) + (lot_use == 3 ? 12 : 0)")
node("rain_retention", "Heavy rain held back on the map (% of a 30 mm cloudburst)", "passive", 0, 0, 100, "%",
     "100*min(1, ( 7.0*roofs_green + 14*roofs_garden + 81*sidewalk_extension_spawn_2"
     " + 54*middle_part_covered_trees + 10*blue_infrastructure + 18*(lot_use == 4 ? 1 : 0) ) / 387)")

for s in ["roof_a", "roof_b"]:
    for d in ["roofs_extended", "roofs_green", "roofs_garden", "roofs_solar"]:
        link(s, d)
for s in ["roofs_extended", "high_rise", "lot_use"]:
    link(s, "new_residents")
for s in ["new_residents", "high_rise", "lot_use", "district_scale"]:
    link(s, "new_trips_h")
link("destination_density_index", "local_capture")
for s in ["parcel_station", "mobility_hub", "lot_use"]:
    link(s, "service_vehicle_delta")
for s in ["roofs_green", "roofs_garden", "sidewalk_extension_spawn_2", "middle_part_covered_trees",
          "blue_infrastructure", "lot_use"]:
    link(s, "rain_retention")

# ---------------- edits to existing formulas (start state unchanged) ----------------
set_formula("effective_trip_demand",
            "traffic_demand_input * (1 - substitutable_fraction) + new_trips_h*(1 - local_capture)")
link("new_trips_h", "effective_trip_demand"); link("local_capture", "effective_trip_demand")

e = expr("number_of_pedestrians")
assert e.endswith("* (1 - 0.20*rain)"), e
set_formula("number_of_pedestrians", e[: -len("* (1 - 0.20*rain)")].rstrip()
            .replace("400*(", "( 400*(", 1) + " + new_trips_h*local_capture ) * (1 - 0.20*rain)")
link("new_trips_h", "number_of_pedestrians"); link("local_capture", "number_of_pedestrians")

e = expr("space_activity_index")
assert e.endswith(")))"), e
set_formula("space_activity_index", e[:-3] + " + 0.05*public_wifi )))")
link("public_wifi", "space_activity_index")

set_formula("amount_of_cars", "max(0, served_car /1.1 + service_vehicle_delta)")
link("service_vehicle_delta", "amount_of_cars")

set_formula("parallel_parking", expr("parallel_parking") + " + 25*mobility_hub")
link("mobility_hub", "parallel_parking")

set_formula("new_typologies",
            "min(6, min(1,supermarket) + min(1,school) + min(1,sport_facility) + min(1,park)"
            " + min(1,pharmacy_health) + min(1,local_services) + min(1,local_work))")
link("local_work", "new_typologies")

set_formula("greenery", "100*(1790*middle_part_covered_trees + 2700*sidewalk_extension_spawn_2"
            " + 600*(lot_use == 4 ? 1 : 0))/11500")
link("lot_use", "greenery")

set_formula("visual_greenery_index", expr("visual_greenery_index").replace(
    "min(1,green_facades) )", "min(1,green_facades) + 0.06*min(1, roofs_garden/5) )"))
assert "roofs_garden" in expr("visual_greenery_index")
link("roofs_garden", "visual_greenery_index")

# Cooling: edges into temperature add to its base, like blue_infrastructure and facades.
link("roofs_green", "temperature", "−0.03 °C per extensive green roof; street-canyon studies give 0.10–0.30 °C at pedestrian level (Buildings 12:2159, 2022). Max may replace.",
     {"type": "linear_scale", "mode": "absolute", "slope": -0.03, "intercept": 0})
link("roofs_garden", "temperature", "−0.05 °C per rooftop garden (intensive roofs cool more than extensive ones). Max may replace.",
     {"type": "linear_scale", "mode": "absolute", "slope": -0.05, "intercept": 0})

# ---------------- second-row delivery (rework 2026-12-10) ----------------
# One index, 1.0 = today's double-parked delivery stops in the traffic lanes. Today is
# already inside every calibrated number, so each effect reads (index - 1) or is gated
# by a lane the player builds: the start stays unchanged.
nodes["parcel_station"]["label"] = "Module: parcel station + loading bay"
node("second_row_blocking", "Second-row delivery stops (1 = today)", "passive", 1, 0, 1.5, "index",
     "min(1.5, max(0.5, parking_occupancy/0.95)) * (1 - 0.30*parcel_station) * (1 - 0.45*min(1, mobility_hub))")
for s in ["parking_occupancy", "parcel_station", "mobility_hub"]:
    link(s, "second_row_blocking")

# 1 bikes: vans stand in an unprotected E-W bike lane (Torstraße is where the shops are)
set_formula("mob_attract_bikes", expr("mob_attract_bikes")
            + " - 5*second_row_blocking*min(1, bike_lanes_spawn_2)*(1 - min(1, bike_lane_protection/4))")
link("second_row_blocking", "mob_attract_bikes")
# 2 buses: vans stand in the E-W bus lane
set_formula("mob_attract_bus", expr("mob_attract_bus") + " - 6*second_row_blocking*bus_lanes_spawn_2")
link("second_row_blocking", "mob_attract_bus")
# 3 accidents: sight lines (people stepping out between vans), cyclists swerving
set_formula("traffic_accidents", "(" + expr("traffic_accidents") + ") * (1 + 0.15*(second_row_blocking - 1))")
link("second_row_blocking", "traffic_accidents")
# 4 flow: a cleared kerb lane carries more cars (downside: driving gets easier)
set_formula("car_attractivity_general", expr("car_attractivity_general") + " + 3*(1 - second_row_blocking)")
link("second_row_blocking", "car_attractivity_general")
set_formula("displaced_cars", expr("displaced_cars").replace("*800)", "*800*(1 + 0.10*(1 - second_row_blocking)))"))
assert expr("displaced_cars").count("second_row_blocking") == 4
link("second_row_blocking", "displaced_cars")
# 5 noise (honking, braking, pulling out) and 6 stop-and-go emissions
link("second_row_blocking", "noise_level", "+0.8 dB at today's level, falls as the second row clears [estimate]",
     {"type": "equation", "mode": "absolute", "expression": "y = baseline + 0.8*(x - 1)"})
link("second_row_blocking", "no2", "stop-and-go behind double-parked vans: +8 % of the traffic NO2 per index point (Kladeftiras & Antoniou 2013, TRR 2390) [estimate]",
     {"type": "equation", "mode": "absolute",
      "expression": "y = baseline + 0.08*(x - 1)*max(0, 0.00814*amount_of_cars - 4*speed_limit)"})
link("second_row_blocking", "pm25", "braking and pulling out: +5 % of the traffic PM2.5 per index point (Kladeftiras & Antoniou 2013, TRR 2390) [estimate]",
     {"type": "equation", "mode": "absolute", "expression": "y = baseline + 0.05*(x - 1)*0.00235*amount_of_cars"})

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data, ensure_ascii=False))
print(f"wrote {OUT.relative_to(ROOT)}: {len(data['nodes'])} nodes, {len(edges)} edges")
