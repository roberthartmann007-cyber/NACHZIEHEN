"""Connect the red (cosmetic) spawn modules to the sim: the plan after the testing workshop.

Decisions: red_modules_feedback.md (read from the annotated plan PDF, 2026-12-11). Every item
was agreed as drafted except I7 (parking and mobility hub become two separate modules) and
I8 (district_scale = 8). Draft code: build_proto.py. Numbers: check_red_modules.js.

Reads  archive/update_before-red-modules.json (made from update.json on the first run, after the
       I0 start-state re-pin), writes update.json. Re-runnable: it always starts from the backup.
Flags  --delete   also delete the spawn options that the plan merges or cuts, the blank
                  entries of I11 (done as a separate, second commit, as asked in the feedback)
                  and the remaining unconnected SP 7 options (kiosk, kindergarten, bicycle shop, bakery).

usage: .venv/bin/python handover_red_modules/apply_red_modules.py [--delete]
"""
import ast
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "update.json"
BACKUP = ROOT / "archive" / "update_before-red-modules.json"
TAG = "2026-12-11 (red modules): "
DELETE = "--delete" in sys.argv

if not BACKUP.exists():
    shutil.copy2(OUT, BACKUP)
    print(f"backup: {BACKUP.relative_to(ROOT)}")
data = json.loads(BACKUP.read_text())
nodes = {n["id"]: n for n in data["nodes"]}
edges = data["edge_heuristics"]

# ---------------------------------------------------------------- sources
# Numbered as on the plan page (red_modules_plan.html#sources), researched 2026-12-10.
S = {
    1: "Hampton, Livio & Sessions Goulet 2010, The Social Life of Wireless Urban Spaces, Journal of Communication 60(4):701–722, https://lirneasia.net/wp-content/uploads/2009/05/hampton.pdf",
    2: "IHK Berlin, BIEK & Fuhrgewerbe-Innung 2023, Pilotprojekt Ladezone Grunewaldstraße, https://www.ihk.de/berlin/politische-positionen-und-statistiken-channel/innovation/energie/pilotprojekt-ladezone-grunewaldstrasse-5071176",
    3: "ITF/OECD, Drop-off collection points / pick-up consolidation, https://www.itf-oecd.org/node/25137",
    4: "GWU/NUS model of Singapore's mixed locker and home delivery, https://business.gwu.edu/node/8636",
    5: "ADFC Fahrradklima-Test 2024, results, https://www.adfc.de/fileadmin/user_upload/Radwelt/Radwelt_2025/06-11_RW0325_FKT.pdf",
    6: "BVG 2026, bus lane campaign (about 1,600 blocked bus lanes a month), https://www.bvg.de/de/unternehmen/medienportal/pressemitteilungen/2026-10-05-pm-busspurkampagne",
    7: "UDV 2020, Unfallrisiko Parken für schwächere Verkehrsteilnehmer, Forschungsbericht 66, https://www.udv.de/resource/blob/81852/8d67339aacc9a8d2eb6862f79953ec7b/unfallristiko-parken-data.pdf",
    8: "Kladeftiras & Antoniou 2013, Simulation-Based Assessment of Double-Parking Impacts on Traffic and Environmental Conditions, TRR 2390:121–130, doi:10.3141/2390-13, https://trid.trb.org/view/1241177",
    9: "UTTRI 2017, Impacts of Illegal On-Street Parking on Toronto's CBD Congestion, https://uttri.utoronto.ca/files/2017/09/Impacts-of-Illegal-On-Street-Parking-on-Torontos-CBD-Congestion.pdf",
    10: "Abgeordnetenhaus Berlin, Drucksache 19/23548 (living space per resident 2024, Mitte 36.0 m²), https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-23548.pdf",
    11: "TU Darmstadt & Pestel-Institut 2019, Deutschland-Studie (housing potential from roof extensions), https://hausundgrund.de/sites/default/files/downloads/deutschlandstudiekurzfassung0_0.pdf",
    12: "Buildings 12(12):2159 (2022), green roofs in street canyons (ENVI-met): pedestrian-level cooling 0.10–0.30 °C, https://www.mdpi.com/2075-5309/12/12/2159",
    13: "Frontiers in Environmental Science 2022, Evaluating the Cooling Performance of Green Roofs under Extreme Heat, https://doi.org/10.3389/fenvs.2022.874614",
    14: "Umweltatlas Berlin, Solaranlagen: method (planning yield 900 kWh per kWp per year), https://www.berlin.de/umweltatlas/energie/solaranlagen/fortlaufend-aktualisiert/methode/",
    15: "Baunetz Wissen, Regenrückhaltung durch Gründächer (extensive 60–90 %, intensive almost 99 % annual retention; FLL runoff coefficient 0.3), https://www.baunetzwissen.de/flachdach/fachwissen/gruendaecher/regenrueckhaltung-retention-durch-und-auf-gruendaechern-7791892",
    16: "Umweltbundesamt 2026, Schwammstadt: Ausschreibungsempfehlung Gründach, https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-10/Schwammstadt_Ausschreibungsempfehlung_Gr%C3%BCndach.pdf",
    17: "Penn State Extension, Green Roofs (8–10 cm of medium holds about 25 mm per event), https://extension.psu.edu/green-roofs-benefits-and-design-considerations",
    18: "Stellplatzsatzung Heroldsberg 2025 (25 m² per space incl. access) and Munich, Studie Quartiersgaragen 2023, https://stadt.muenchen.de/dam/jcr:5a6bb8e1-b5d3-4d63-a183-21cea236119f/230420_Studie_Quartiersgaragen_komprimiert.pdf",
    19: "Senatsverwaltung UVK 2019, KoMoDo micro-depot pilot, Prenzlauer Berg, https://www.berlin.de/sen/uvk/presse/pressemitteilungen/2019/pressemitteilung.813512.php",
    20: "Land Berlin, Studie zu Potenzialen und Wirkungen von Mikro-Depots, https://www.berlin.de/sen/uvk/mobilitaet-und-verkehr/verkehrspolitik/forschungs-und-entwicklungsprojekte/abgeschlossene-projekte/mikro-depots-1639991.php",
    21: "Bremen, Richtlinie Flächenstandard Büroräume (at most 15 m² office area per workplace), https://umwelt-online.de/recht/bau/laender/hb/bueroflrl.htm",
    22: "SrV 2023 Berlin, Steckbrief (3.3 trips per person per day), https://www.berlin.de/sen/uvk/_assets/verkehr/verkehrsdaten/zahlen-und-fakten/mobilitaet-in-staedten-srv-2023/srv_2023_berlin_steckbrief.pdf",
    23: "Senatsverwaltung Stadtentwicklung, Hochhausleitbild für Berlin (mixed use required), https://www.berlin.de/sen/stadtentwicklung/planung/hochhausleitbild/",
    24: "Ewing et al. 2011, Traffic Generated by Mixed-Use Developments: Six-Region Study, J. Urban Planning and Development 137(3):248–261, doi:10.1061/(ASCE)UP.1943-5444.0000068, https://ascelibrary.com/doi/10.1061/%28ASCE%29UP.1943-5444.0000068",
    25: "Senatsverwaltung Wohnen, Wohnberechtigungsschein (one room per person), https://www.berlin.de/sen/wohnen/wissen-fuer-mieter/berliner-mietratgeber/wohnberechtigungsschein/",
    26: "CEQA hotel traffic study using ITE Trip Generation, land use 310 (ride-hailing about 10 % of vehicle trips; US upper bound), https://files.ceqanet.lci.ca.gov/256853-4/attachment/8n4oTM3tzCcmQxynWGTbAgZ9wYiHyCC5FS7IK2IvYU9-U2hvh2ba6yMeE4t3sX-eL8nO_sG6YClebzaf0",
    "CK": "Cervero & Kockelman 1997, Travel demand and the 3Ds, Transportation Research D 2(3):199–219; Ewing & Cervero 2010, Travel and the Built Environment, JAPA 76(3):265–294 (already behind substitutable_fraction)",
}


def src(*keys):
    return " · ".join(f"[{k}] {S[k]}" if isinstance(k, int) else S[k] for k in keys)


# ---------------------------------------------------------------- helpers
def _f(nid):
    f = nodes[nid].get("node_formula")
    if isinstance(f, str):  # some nodes store it as a python-literal string
        f = ast.literal_eval(f)
    return dict(f or {})


def expr(nid):
    return _f(nid)["expression"]


def set_formula(nid, e):
    f = _f(nid)
    f["enabled"] = True
    f["expression"] = e
    nodes[nid]["node_formula"] = f


def prepend(nid, text):
    n = nodes[nid]
    n["notes"] = TAG + text + ((" " + n["notes"]) if n.get("notes") else "")


_order = [max((n.get("active_order") or 0) for n in data["nodes"] if n["type"] == "active")]


def node(nid, label, typ, value, lo, hi, unit="", formula=None, notes="", near=None, dx=0, dy=0,
         kind="absolute", evidence="assumption"):
    assert nid not in nodes, nid
    ax, ay = (nodes[near]["_x"], nodes[near]["_y"]) if near else (0, 0)
    n = {
        "id": nid, "label": label, "type": typ, "status": "defined",
        "influences": [], "influenced_by": [], "notes": TAG + "NEW. " + notes, "priority": "",
        "value_kind": kind, "unit": unit, "passive_precision": "decimals",
        "node_formula": {"enabled": True, "expression": formula} if formula else None,
        "baseline_value": value, "value": value, "min": lo, "max": hi,
        "active_control": None, "active_order": None, "active_states": None,
        "evidence_status": evidence, "_x": ax + dx, "_y": ay + dy,
    }
    if typ == "active":
        _order[0] += 1
        n.update({"active_control": "slider", "active_order": _order[0], "active_states": {"a": lo, "b": hi}})
    data["nodes"].append(n)
    nodes[nid] = n
    return n


_pending = []


def link(*a, **k):
    """Edges are written once every node exists (flush_links, before the spawn map)."""
    _pending.append((a, k))


def _link(s, d, notes="", formula=None, source="", status="assumption", confidence="low"):
    assert s in nodes and d in nodes, (s, d)
    if d not in nodes[s]["influences"]:
        nodes[s]["influences"].append(d)
    if s not in nodes[d]["influenced_by"]:
        nodes[d]["influenced_by"].append(s)
    edges[f"{s}->{d}"] = {"value": "", "source": source, "notes": (TAG + notes) if notes else TAG.rstrip(": "),
                          "status": status, "confidence": confidence, "weight": 1, "formula": formula,
                          "color": "", "issue_status": "none", "issue_priority": 0}


# ================================================================ I1 · SP 4 Wi-Fi + charging station
node("public_wifi", "Module: Wi-Fi + charging station (solar)", "active", 0, 0, 1, "on/off", near="space_activity_index", dx=-450, dy=-300,
     notes="Player switch, SP 4 freed a/f strip (spawn option id_348). Adds a fifth term to space_activity_index: + 0.05·public_wifi, the same "
           "weight as the sidewalk-extension seating term. The meeting asked for a small rise in public space quality as a general score for "
           "positive use of public space. On today's street (a/f freed): space activity 0 → 11.3, public space quality +2.8, pedestrians +17/h, "
           "health +0.14. Feedback: NPCs gather around the station with their phones. "
           "'Solar-powered' is the look of the module only; it is not linked to the roof solar (I4 option 2 was not chosen). "
           "Source: " + src(1) + " (public Wi-Fi draws people to stay in a space; over half of users were working; a narrower social mix). "
           "[FLAG] estimate: the 0.05 weight is a design value, not measured.")
assert expr("space_activity_index").rstrip().endswith(")))"), expr("space_activity_index")
set_formula("space_activity_index", expr("space_activity_index").rstrip()[:-3] + " + 0.05*public_wifi )))")
link("public_wifi", "space_activity_index", "Term + 0.05·public_wifi inside the space activity index (same weight as the extension seating term) [estimate].",
     source=src(1))
prepend("space_activity_index", "New fifth term + 0.05·public_wifi (Wi-Fi + charging station on the SP 4 a/f strip, I1).")

# ================================================================ I2 · SP 4 parcel station + loading bay
node("parcel_station", "Module: parcel station + loading bay", "active", 0, 0, 1, "on/off", near="parking_occupancy", dx=-450, dy=300,
     notes="Player switch, SP 4 freed a/f strip (spawn option id_347): parcel lockers plus a two-van loading bay. Lockers bundle home deliveries "
           "and the bay gives vans a legal place to stop. Effects: second_row_blocking × 0.70 (−30 % second-row stops) and service_vehicle_delta "
           "−4 vans/h of destination traffic. On today's street: health +0.92, accidents −4.4, NO2 −0.94. "
           "Feedback: vans pull into the bay instead of the second row; people pick up parcels. "
           "Sources: " + src(2, 3, 4) + ". The Berlin loading-zone pilot found that deliveries happen in the second row because loading zones are "
           "missing or blocked (about 90 % of 900 businesses depend on them) [2]; a locker route serves about ten times as many parcels per km "
           "[3]; lockers alone do not always save van-km [4], so the module pairs them with a bay. "
           "[FLAG] estimate: the −30 % and −4 vans/h are values for this map.")

# ================================================================ D1 · second-row delivery
# Today is already inside every calibrated number, so each effect reads (index − 1) or is gated by a
# lane the player builds: the start stays unchanged.
node("second_row_blocking", "Second-row delivery stops (1 = today)", "passive", 1, 0, 1.5, "index",
     "min(1.5, max(0.5, parking_occupancy/0.95)) * (1 - 0.30*parcel_station) * (1 - 0.45*min(1, mobility_hub))",
     near="parking_occupancy", dx=450, dy=300,
     notes="One index for delivery vans stopping in the traffic lanes: 1.0 = today (about 4 vans standing in the second row at a time). "
           "Lowered by the parcel station + loading bay (× 0.70) and the micro-hub of the mobility hub (× 0.55, first hub floor only). "
           "Raised or lowered by kerb pressure: × min(1.5, max(0.5, parking_occupancy / 0.95)); with no kerb gap vans stop in the lane, exactly "
           "what the Berlin loading-zone pilot found [2]. Turning lane 1/8 into a bike lane raises occupancy to 1.20 and the index to 1.27; "
           "car-park floors in the stack add spaces and lower it. "
           "Seven effects, each zero at index 1.0 with the kerb full: bikes (mob_attract_bikes, only with an unprotected E-W bike lane), "
           "buses (mob_attract_bus, only with an E-W bus lane), accidents, noise, NO2, PM2.5, and car flow as the honest downside "
           "(car_attractivity_general and the lane capacity in displaced_cars). Feedback: the number of vans in the second row follows the index; "
           "cyclists swerve round a van in a painted bike lane; honking gets quieter as the index falls. Mini-game (one-time challenge): the "
           "honking van drives into the micro-hub and two or three e-cargo bikes come out. "
           "Sources: " + src(2, 5, 6, 7, 8, 9) + ". [FLAG] estimate: the 0.95 reference, the 0.5–1.5 band and every weight are design values; "
           "the sources give the direction, not the size.")
for s in ["parking_occupancy", "parcel_station", "mobility_hub"]:
    link(s, "second_row_blocking", {
        "parking_occupancy": "Kerb pressure: no free kerb means vans stop in the lane (index × occupancy / 0.95, between 0.5 and 1.5) [estimate].",
        "parcel_station": "Parcel station + loading bay: −30 % second-row stops [estimate].",
        "mobility_hub": "Micro-hub (first mobility-hub floor): −45 % second-row stops [estimate].",
    }[s], source=src(2) if s == "parking_occupancy" else src(3) if s == "parcel_station" else src(19, 20))

node("service_vehicle_delta", "Delivery vans saved / taxis added (veh/h)", "passive", 0, -50, 50, "veh/h",
     "-4*parcel_station - 12*min(1, mobility_hub) + (lot_use == 3 ? 12 : 0)", near="amount_of_cars", dx=-450, dy=0,
     notes="Vehicles per hour added straight to amount_of_cars, outside the mode-share model: −4 vans/h with the parcel station (bundled "
           "deliveries), −12 vans/h with the micro-hub (e-cargo bikes take over the last mile; first hub floor only), +12 taxis/h with the hotel "
           "on lot B (about 80 guests, about 20 % of their trips by taxi, with empty returns). "
           "Sources: " + src(3, 19, 26) + ". [FLAG] estimate: all three numbers are values for this map; the ITE hotel rate [26] is a car-heavy "
           "US upper bound. The taxis are not multiplied by district_scale.")
# min(1, served_car): on a street with no car traffic (no car lanes) there are no vans to save and no taxis to add;
# without it the hotel's taxis kept 12 cars on a car-free street and the "no cars → no accidents" rule stopped firing.
set_formula("amount_of_cars", "max(0, served_car /1.1 + service_vehicle_delta*min(1, served_car))")
prepend("amount_of_cars", "+ service_vehicle_delta (vans saved by the parcel station / micro-hub, taxis added by the hotel), only while the "
        "street carries car traffic (× min(1, served_car)), floored at 0.")

set_formula("mob_attract_bikes", expr("mob_attract_bikes")
            + " - 5*second_row_blocking*min(1, bike_lanes_spawn_2)*(1 - min(1, bike_lane_protection/4))")
prepend("mob_attract_bikes", "New term − 5·second_row_blocking in an unprotected E-W bike lane: vans standing in the painted lane force cyclists "
        "into the car lane; physical protection (bike_lane_protection 4) removes it. Weight set like the N-S dooring term (−5.5) [estimate]. "
        "Source: " + src(5) + ".")
set_formula("mob_attract_bus", expr("mob_attract_bus") + " - 6*second_row_blocking*bus_lanes_spawn_2")
prepend("mob_attract_bus", "New term − 6·second_row_blocking with an E-W bus lane: vans in the bus lane delay the buses (a bus lane is worth +10; "
        "vans take up to about 60 % of that) [estimate]. Source: " + src(6) + ".")
set_formula("traffic_accidents", "(" + expr("traffic_accidents") + ") * (1 + 0.15*(second_row_blocking - 1))")
prepend("traffic_accidents", "× (1 + 0.15·(second_row_blocking − 1)): double-parked vans block sight lines; 18 % of crashes injuring pedestrians or "
        "cyclists involve parked vehicles [estimate for the 15 %]. Source: " + src(7) + ".")
set_formula("car_attractivity_general", expr("car_attractivity_general") + " + 3*(1 - second_row_blocking)")
prepend("car_attractivity_general", "+ 3·(1 − second_row_blocking): a cleared kerb lane makes driving a little easier, the honest downside of solving "
        "deliveries [estimate]. Source: " + src(8, 9) + ".")
_dc = expr("displaced_cars").replace("*800)", "*800*(1 + 0.10*(1 - second_row_blocking)))")
assert _dc.count("second_row_blocking") == 4, _dc
set_formula("displaced_cars", _dc)
prepend("displaced_cars", "Lane capacity × (1 + 0.10·(1 − second_row_blocking)): a lane without double-parked vans carries more cars "
        "(+10–15 % speed in the Athens study) [estimate]. Source: " + src(8, 9) + ".")
link("bike_lanes_spawn_2", "mob_attract_bikes", "Read by the new second-row term (vans only matter in an E-W bike lane). Named in the formula, so it adds "
     "nothing to `base`.", status="derived", confidence="high")
for d, txt, s in [("mob_attract_bikes", "− 5·index in an unprotected E-W bike lane [estimate].", src(5)),
                  ("mob_attract_bus", "− 6·index with an E-W bus lane [estimate].", src(6)),
                  ("traffic_accidents", "× (1 + 0.15·(index − 1)) [estimate].", src(7)),
                  ("car_attractivity_general", "+ 3·(1 − index): downside, driving gets easier [estimate].", src(8, 9)),
                  ("displaced_cars", "lane capacity × (1 + 0.10·(1 − index)) [estimate].", src(8, 9))]:
    link("second_row_blocking", d, txt, source=s)
link("second_row_blocking", "noise_level", "+0.8 dB at today's level, falls as the second row clears (honking, braking, pulling out). "
     "Only with car traffic (× min(1, amount_of_cars)): on a car-free street nobody honks at the vans. "
     "The honking sound in VR follows the same index. [FLAG] estimate: the dB value is not sourced.",
     {"type": "equation", "mode": "absolute", "expression": "y = baseline + 0.8*(x - 1)*min(1, amount_of_cars)",
      "label": "second-row delivery: +0.8 dB per index point (with car traffic)"},
     source=src(8))
link("second_row_blocking", "no2", "Stop-and-go behind double-parked vans: +8 % of the traffic NO2 per index point (speed +10–15 %, delay −15–20 % "
     "when double parking is cut). [FLAG] estimate: 8 % sits inside the range.",
     {"type": "equation", "mode": "absolute", "expression": "y = baseline + 0.08*(x - 1)*max(0, 0.00814*amount_of_cars - 4*speed_limit)",
      "label": "second-row delivery: ±8 % of the traffic NO2 per index point"}, source=src(8, 9))
link("second_row_blocking", "pm25", "Braking and pulling out: +5 % of the traffic PM2.5 per index point. [FLAG] estimate.",
     {"type": "equation", "mode": "absolute", "expression": "y = baseline + 0.05*(x - 1)*0.00235*amount_of_cars",
      "label": "second-row delivery: ±5 % of the traffic PM2.5 per index point"}, source=src(8, 9))
for d in ["noise_level", "no2", "pm25"]:
    prepend(d, "New input second_row_blocking (delivery vans in the second row; 0 at today's index 1.0).")

# ================================================================ I3 / I4 / I5 · SP 5 roofs
ROOF_CODES = "0 normal roof, 1 solar on the old roof, 2 extension, 3 extension + green roof, 4 extension + solar, 5 rooftop garden"
node("roof_a", "Roof set A (3 roofs): " + ROOF_CODES, "active", 0, 0, 5, "code", near="green_facades", dx=-900, dy=-450,
     notes="Player switch, SP 5 observation deck, element 'roof set A (3 roofs)'. Code: " + ROOF_CODES + ". The game copies the choice onto the "
           "3 roofs of set A (theatre, not film); set B (roof_b) holds the other 2. Players must prioritise: two choices for five roofs, and "
           "different options per set give the 50-50 mix. Green cannot go on the old flat roof (meeting decision), so a green roof needs the "
           "extension. Balance: no option wins on every metric (homes bring trips; the garden brings no homes; solar brings no green). "
           "The price tag / 'Copenhagen credits' question is paused and not modelled. Feedback: the final view from the apartment shows the "
           "roofs before and after.")
node("roof_b", "Roof set B (2 roofs): same codes as roof_a", "active", 0, 0, 5, "code", near="green_facades", dx=-900, dy=-300,
     notes="Player switch, SP 5 observation deck, element 'roof set B (2 roofs)'. Same codes as roof_a (" + ROOF_CODES + "); the game copies "
           "the choice onto the 2 roofs of set B.")
node("roofs_extended", "Roofs with an extension (of 5)", "passive", 0, 0, 5, "roofs",
     "((roof_a >= 2 && roof_a <= 4) ? 3 : 0) + ((roof_b >= 2 && roof_b <= 4) ? 2 : 0)", near="green_facades", dx=-450, dy=-600,
     notes="Counter: roofs with a 1–1.5 storey extension (codes 2, 3, 4). Each adds 9 residents to new_residents. "
           "A Torstraße block building is about 20 × 14 m; adding 1–1.5 floors gives about 330 m² of living space; Mitte averages 36 m² per "
           "resident [10], so about 9 people per roof, 45 for all five. Roof extensions add homes a little at a time [11]. Sources: " + src(10, 11) + ".")
node("roofs_green", "Roofs: extension with green roof (of 5)", "passive", 0, 0, 5, "roofs",
     "(roof_a == 3 ? 3 : 0) + (roof_b == 3 ? 2 : 0)", near="green_facades", dx=-450, dy=-450,
     notes="Counter: extensive green roofs on top of an extension (code 3). Cooling −0.03 °C per roof (edge to temperature) and 7 m³ of a "
           "30 mm cloudburst held per roof (rain_retention). Not visible from the street, so it does not enter visual_greenery_index. "
           "Sources: " + src(12, 13, 15, 17) + ". [FLAG] Max may replace the per-roof values (I5).")
node("roofs_garden", "Roofs: rooftop garden (of 5)", "passive", 0, 0, 5, "roofs",
     "(roof_a == 5 ? 3 : 0) + (roof_b == 5 ? 2 : 0)", near="green_facades", dx=-450, dy=-300,
     notes="Counter: intensive rooftop gardens (code 5) on the old roof volume, lush and visible from the street, used by the building like a "
           "community garden (references: Klunkerkranich; CaixaForum Madrid). Cooling −0.05 °C per roof, 14 m³ of rain held per roof, and "
           "+0.06·min(1, roofs_garden/5) in visual_greenery_index. No homes. Sources: " + src(12, 13, 15, 16) + ". [FLAG] Max may replace the "
           "per-roof values (I5).")
node("roofs_solar", "Roofs with solar (of 5)", "passive", 0, 0, 5, "roofs",
     "((roof_a == 1 || roof_a == 4) ? 3 : 0) + ((roof_b == 1 || roof_b == 4) ? 2 : 0)", near="green_facades", dx=-450, dy=-150,
     notes="Counter: roofs with solar panels (code 1 on the old roof, code 4 on top of an extension). Its only output is the display node "
           "local_solar_kwh_day (I4, option 1 agreed): solar is a feedback counter and is NOT linked to emissions, electric cars or the "
           "charging station. Options 2 (the roofs power the SP 4 charging station) and 3 (more electric cars, found far-fetched by the meeting) "
           "were not chosen.")
node("local_solar_kwh_day", "Solar on the roofs (kWh per day, display)", "passive", 0, 0, 300, "kWh/day",
     "roofs_solar*22*900/365", near="green_facades", dx=0, dy=-150,
     notes="Display only, no outgoing link (I4, option 1 agreed; to be mentioned in the documentation, as asked in the feedback). "
           "roofs_solar × about 22 kWp per roof (about 110 m² of usable roof at about 0.2 kWp/m²) × 900 kWh per kWp per year (Berlin planning "
           "yield [14]) ÷ 365 = about 54 kWh per day per roof. All five roofs give about 270 kWh a day, enough for about 1,500 km of electric "
           "driving: a number to show players. It is honest and needs no invented link. Source: " + src(14) + ". [FLAG] estimate: usable roof "
           "area and kWp per m² are typical values, not measured on these buildings.")
for s in ["roof_a", "roof_b"]:
    for d in ["roofs_extended", "roofs_green", "roofs_garden", "roofs_solar"]:
        link(s, d, "Counts the roofs of this set (A = 3, B = 2) that carry this option.", status="derived", confidence="high")
link("roofs_solar", "local_solar_kwh_day", "× 22 kWp × 900 kWh/kWp/yr ÷ 365 per roof [estimate for the kWp].", source=src(14))

prepend("visual_greenery_index", "New term + 0.06·min(1, roofs_garden/5): rooftop gardens are visible from the street; flat green roofs are not.")
set_formula("visual_greenery_index", expr("visual_greenery_index").replace(
    "min(1,green_facades) )", "min(1,green_facades) + 0.06*min(1, roofs_garden/5) )"))
assert "roofs_garden" in expr("visual_greenery_index")
link("roofs_garden", "visual_greenery_index", "+0.06·min(1, roofs_garden/5): only gardens are visible from the street [estimate].")
link("roofs_green", "temperature", "−0.03 °C per extensive green roof, added to the base like the water features and the facade. Street-canyon "
     "simulations give 0.10–0.30 °C at pedestrian level [12], and the effect fades with building height [13]; five roofs give −0.15 °C. "
     "For comparison the one green facade is −0.15 °C. [FLAG] Max may replace.",
     {"type": "linear_scale", "mode": "absolute", "slope": -0.03, "intercept": 0, "label": "−0.03 °C per green roof"}, source=src(12, 13))
link("roofs_garden", "temperature", "−0.05 °C per intensive rooftop garden (deep substrate cools more); five roofs give −0.25 °C, inside the "
     "0.10–0.30 °C range [12]. [FLAG] Max may replace.",
     {"type": "linear_scale", "mode": "absolute", "slope": -0.05, "intercept": 0, "label": "−0.05 °C per rooftop garden"}, source=src(12, 13))
prepend("temperature", "New inputs roofs_green (−0.03 °C each) and roofs_garden (−0.05 °C each), SP 5 roofs.")

# ================================================================ I6 / I7 · SP 6 stack
node("local_work", "Stack floors: co-working / makers space", "active", 0, 0, 5, "floors", near="new_typologies", dx=900, dy=300,
     notes="Player switch, SP 6 stack: +1 per co-working or makers-space floor (the game adds +1 per placement). A seventh trip purpose in "
           "new_typologies, read as min(1, ·), so a second floor of the same kind adds nothing (diversity, not quantity). "
           "One new purpose: trip demand −59/h, cars −33/h, pedestrians +32/h, health +0.33. Source: " + src("CK") + ".")
node("mobility_hub", "Stack floor: mobility hub (micro-hub for parcels)", "active", 0, 0, 5, "floors", near="parking_occupancy", dx=-450, dy=450,
     notes="Player switch, SP 6 stack: the mobility hub floor holds the micro-fulfilment hub: parcels arrive by van and leave by e-cargo bike. "
           "Parcel effects only (decision I7, 2026-12-11: parking and mobility hub are two different modules): second_row_blocking × 0.55 "
           "(−45 %) and −12 vans/h in service_vehicle_delta. Only the first hub floor counts (min(1, ·)). Parking spaces come from the separate "
           "car-park floor (car_park_floors); a car park placed in the same stack gives the parking effect on top. "
           "On today's street the hub alone gives health about +1.3. Mini-game (one-time challenge): the honking van in the second row drives "
           "into the micro-hub, and two or three e-cargo bikes come out. Sources: " + src(19, 20) + " (KoMoDo: about 160,000 parcels by "
           "cargo bike from one shared micro-depot in a year). [FLAG] estimate: −45 % and −12 vans/h are values for this map.")
node("car_park_floors", "Stack floors: car park (+25 spaces each)", "active", 0, 0, 5, "floors", near="parallel_parking", dx=-450, dy=-300,
     notes="Player switch, SP 6 stack: +1 per car-park floor (merges the old car_park_upper / car_park_lower options). Each floor adds 25 "
           "parking spaces to parallel_parking: about 700 m² per floor at about 25 m² per space including aisles [18]. "
           "Separate module since decision I7 (2026-12-11). Upside: the player can remove kerb parking without parking pressure, and with "
           "more kerb gaps fewer vans stop in the second row (via parking_occupancy → second_row_blocking). Downside: cars stay attractive. "
           "The kerb 1/8 extension alone gives cars −263/h; the same extension with one car-park floor keeps about 200 cars/h of that on the "
           "street. Reading of the Game Structure doc ('adding a mobility hub reduces boulevard and/or kerbside parking'): the car park takes "
           "over the kerb cars, so the player can free the kerb; it does not remove kerb spaces by itself. Source: " + src(18) + ".")
set_formula("parallel_parking", expr("parallel_parking") + " + 25*car_park_floors")
link("car_park_floors", "parallel_parking", "+25 spaces per car-park floor (about 700 m² at about 25 m² per space incl. aisles).", source=src(18),
     status="derived", confidence="medium")
prepend("parallel_parking", "+ 25·car_park_floors: car-park floors in the SP 6 stack (I7). Not counted as kerb space; they take over kerb cars.")
nodes["parallel_parking"]["max"] = max(nodes["parallel_parking"]["max"], 400)

set_formula("new_typologies", "min(6, min(1,supermarket) + min(1,school) + min(1,sport_facility) + min(1,park)"
            " + min(1,pharmacy_health) + min(1,local_services) + min(1,local_work))")
link("local_work", "new_typologies", "Co-working / makers space is a seventh trip purpose (min(1, ·): diversity, not quantity).", source=src("CK"))
prepend("new_typologies", "Each purpose now reads min(1, ·), so a second floor of the same kind adds nothing; local_work (co-working / makers "
        "space) is a seventh purpose; the sum stays capped at 6. supermarket and local_services start at 1 (they exist on Torstraße today), "
        "so the supermarket and retail floors of the stack add nothing to the sim (look-only).")
prepend("school", "SP 6 stack option renamed 'kindergarten' (node unchanged). Start 0 (re-pinned 2026-12-11, I0).")
prepend("local_services", "Start 1: retail and services exist on Torstraße today (re-pinned 2026-12-11, I0); the stack's retail floor adds nothing.")
prepend("supermarket", "Start 1: a supermarket exists nearby today, so the stack's supermarket floor adds nothing (look-only).")

# ================================================================ I8 / I9 · high-rise and the counter rule
node("high_rise", "High-rise on the stack (50/50 office–residential)", "active", 0, 0, 1, "on/off", near="effective_trip_demand", dx=-900, dy=-600,
     notes="Player switch, SP 6: a new element above floor 5, offered only once all five floors are built, whole or not at all. No choice of "
           "use: about 15 floors × 700 m², half residential (about 105 residents at about 50 m² of floor area each, incl. circulation; Mitte 36 "
           "m² living space per resident [10]) and half office (about 210 jobs at about 25 m² of floor area each [21]). Peak-hour trips: "
           "residents × 3.3 trips/day [22] × 10 % + jobs × 40 % arriving at peak, about 119 people/h at building scale, × district_scale (8). "
           "The 50/50 mix fits the Berlin high-rise guideline, which asks for mixed use [23]. "
           "GAME MESSAGE: when displaced_cars rises more than 10 % after the tower goes up, show 'Your traffic system is out of sync: many more "
           "people now live in the district.' Sources: " + src(10, 21, 22, 23) + ". [FLAG] estimate: 10 % of daily trips in the peak hour and 40 % "
           "of office arrivals at peak are common planning values, no source found. Office or residential towers near Alexanderplatz: question for Kai.")
node("lot_use", "SP 9 lot B: 0 club (start), 1 social housing, 2 luxury housing, 3 hotel / short-term, 4 playground", "active", 0, 0, 4, "code",
     near="effective_trip_demand", dx=-900, dy=-300,
     notes="Player switch, SP 9 lot B (one element, five options). 0 club / bar (start state, an abandoned-style place; merges the old "
           "'abandoned site' and 'gastronomy' options): no peak-hour effect because the sim runs on a weekday morning when a club is closed; its "
           "value is what you give up by replacing it; once removed there is no replacement club (meeting decision). A space-activity hook for "
           "the evening scene may come later. 1 social housing / Baugruppe: about 2,400 m² of living space at 30 m² per person = 80 residents "
           "(one room per person [25]). 2 luxury housing (one facade only): 60 m² per person = 40 residents [estimate]. 3 hotel / short-term "
           "apartments: about 80 guests at 4 trips/day, plus about 12 taxis/h (service_vehicle_delta); gentrification stays out (meeting); the "
           "lower public space quality reaches the sim only through that traffic. 4 playground with greening: park = 1 (a destination, set by "
           "the spawn option) and 600 m² of trees in greenery; players at the workshop liked that the playground brings greening beyond itself. "
           "The playground still needs a tree for shade by law (as in plaza_check_play_shade). Feedback: NPCs standing around the club; more NPCs "
           "with the housing; taxis in front of the hotel. Sources: " + src(10, 25, 26) + ". [FLAG] estimate: 60 m² per luxury resident, 4 trips "
           "per guest, 20 % by taxi, 600 m² of trees.")
node("new_residents", "New residents (roofs, high-rise, lot B)", "passive", 0, 0, 1000, "people",
     "9*roofs_extended + 105*high_rise + (lot_use == 1 ? 80 : 0) + (lot_use == 2 ? 40 : 0)", near="effective_trip_demand", dx=-450, dy=-600,
     notes="People who move into the new buildings, at building scale (not multiplied by district_scale): 9 per extended roof, about 105 in the "
           "high-rise, 80 in social housing or 40 in luxury housing on lot B. The game shows them as more NPCs on more crowded pavements. "
           "Sources: " + src(10, 25) + ".")
node("district_scale", "District reading of new buildings (×, game decision)", "passive", 8, 1, 20, "x", near="effective_trip_demand", dx=-450, dy=-450,
     notes="Multiplies new_trips_h. Set to 8, the district reading (decision I8, 2026-12-11: 'make it the district scale'): a new building "
           "stands for the district densifying like this, following the Tier 2 decision that 'the intersection stands for the whole city'. "
           "×1 would be this one building only: one tower alone is about +1 % of the 10,008 people/h, too little to feel. Applies to every new "
           "trip source (roof extensions, the high-rise, lot B housing and hotel guests), not to the hotel taxis. [game decision]")
node("new_trips_h", "Peak-hour trips of new residents, workers and guests", "passive", 0, 0, 5000, "people/h",
     "district_scale * ( new_residents*3.3*0.10 + 210*high_rise*0.40 + (lot_use == 3 ? 80*4*0.10 : 0) )", near="effective_trip_demand", dx=-450, dy=-300,
     notes="Peak-hour trips the newcomers bring: residents × 3.3 trips/day [22] × 10 % in the peak hour, + 210 office jobs × 40 % arriving at "
           "peak, + 80 hotel guests × 4 trips/day × 10 %; all × district_scale. The share local_capture is walked (added to "
           "number_of_pedestrians), the rest joins effective_trip_demand and the mode-share model. Source: " + src(22) + ". [FLAG] estimate: the "
           "10 % / 40 % peak shares and 4 trips per guest.")
node("local_capture", "Share of new trips walked locally", "passive", 0.27, 0, 0.6, "share",
     "min(0.5, 0.15 + 0.35*destination_density_index/100)", near="effective_trip_demand", dx=-450, dy=-150,
     notes="Rule I9 (how added functions and added residents counter each other): the more destinations nearby, the more of the newcomers' trips "
           "are walked instead of driven. local_capture = min(0.5, 0.15 + 0.35·destination_density_index/100), 0.27 today. So functions do "
           "two things: they lower the existing demand (substitutable_fraction) and they keep the newcomers' trips on foot. That is why the "
           "tower can only come after the public floors. Internal capture comes from mixed-use trip generation: developments with diverse uses "
           "keep a large share of trips internal, and standard ITE rates understate this [24]. Sources: " + src(24, "CK") + ". [FLAG] estimate: "
           "the 15 % floor and 50 % cap are design values; the EPA MXD spreadsheet could calibrate them.")
for s in ["roofs_extended", "high_rise", "lot_use"]:
    link(s, "new_residents", {"roofs_extended": "9 residents per extended roof (330 m² at 36 m² per resident) [10].",
                              "high_rise": "about 105 residents (half of 15 × 700 m² at 50 m² each) [10].",
                              "lot_use": "80 (social housing, 30 m²/person) or 40 (luxury, 60 m²/person) residents [25]."}[s],
         source=src(10) if s != "lot_use" else src(25))
for s in ["new_residents", "high_rise", "lot_use", "district_scale"]:
    link(s, "new_trips_h", {"new_residents": "× 3.3 trips/day × 10 % in the peak hour [22].",
                            "high_rise": "210 office jobs × 40 % arriving at peak [estimate].",
                            "lot_use": "hotel: 80 guests × 4 trips/day × 10 % [estimate].",
                            "district_scale": "× 8, district reading (decision I8)."}[s], source=src(22) if s == "new_residents" else "")
link("destination_density_index", "local_capture", "More destinations nearby → more of the new trips walked [24].", source=src(24))
for s in ["parcel_station", "mobility_hub", "lot_use"]:
    link(s, "service_vehicle_delta", {"parcel_station": "−4 vans/h (bundled deliveries) [estimate].",
                                      "mobility_hub": "−12 vans/h (e-cargo bikes from the micro-hub, first floor only) [estimate].",
                                      "lot_use": "+12 taxis/h with the hotel (lot_use 3) [estimate]."}[s],
         source={"parcel_station": src(3), "mobility_hub": src(19), "lot_use": src(26)}[s])
link("service_vehicle_delta", "amount_of_cars", "Added straight to the vehicles per hour (vans, taxis), outside the mode-share model.")

set_formula("effective_trip_demand", "traffic_demand_input * (1 - substitutable_fraction) + new_trips_h*(1 - local_capture)")
link("new_trips_h", "effective_trip_demand", "The newcomers' trips that are not walked join the demand (rule I9).", source=src(24))
link("local_capture", "effective_trip_demand", "Share of the new trips that stays on foot (rule I9).", source=src(24))
prepend("effective_trip_demand", "+ new_trips_h·(1 − local_capture): trips of new residents, workers and guests that are not walked (rule I9).")

_p = expr("number_of_pedestrians")
assert _p.endswith("* (1 - 0.20*rain)"), _p
set_formula("number_of_pedestrians", _p[: -len("* (1 - 0.20*rain)")].rstrip().replace("400*(", "( 400*(", 1)
            + " + new_trips_h*local_capture ) * (1 - 0.20*rain)")
link("new_trips_h", "number_of_pedestrians", "The walked share of the new trips adds pedestrians (rule I9).", source=src(24))
link("local_capture", "number_of_pedestrians", "Share of the new trips walked (rule I9).", source=src(24))
prepend("number_of_pedestrians", "+ new_trips_h·local_capture inside the rain factor: the newcomers' walked trips (rule I9).")

# ================================================================ I10 · lot B greenery
set_formula("greenery", "100*(1790*middle_part_covered_trees + 2700*sidewalk_extension_spawn_2 + 600*(lot_use == 4 ? 1 : 0))/11500")
link("lot_use", "greenery", "Playground on lot B (lot_use 4): 600 m² of trees [estimate, design value].")
prepend("greenery", "+ 600 m² of trees when lot B is the playground (lot_use 4): 5.22 % of the map. Maximum now 44.26 % "
        "(15.57 + 23.48 + 5.22), so max raised from 40 to 45; visual_greenery_index still saturates at 39.04 %.")
nodes["greenery"]["max"] = max(nodes["greenery"]["max"], 45)

# ================================================================ I12 · heavy rain output
node("rain_retention", "Heavy rain held back on the map (% of a 30 mm cloudburst)", "passive", 0, 0, 100, "%",
     "100*min(1, ( 7.0*roofs_green + 14*roofs_garden + 81*sidewalk_extension_spawn_2"
     " + 54*middle_part_covered_trees + 10*blue_infrastructure + 18*(lot_use == 4 ? 1 : 0) ) / 387)",
     near="greenery", dx=450, dy=300,
     notes="Schwammstadt output for the planned heavy-rain event: % of a 30 mm cloudburst on the map plus the five roofs (11,500 m² + 5 × 280 m² = "
           "12,900 m² × 30 mm = 387 m³) that is held back. Starts at 0 (sealed street). Held per element: green roof 7 m³ (about 25 l/m² for "
           "an 8–10 cm extensive build-up [17], FLL runoff coefficient 0.3 [15], on 280 m²); rooftop garden 14 m³ (about 50 l/m², intensive; "
           "intensive roofs hold almost all of the annual rain, extensive ones 60–90 % [15]; retention roofs beat simple extensive ones [16]); "
           "sidewalk extension 81 m³ (2,700 m² unsealed); green boulevard 54 m³ (1,790 m²); water features 10 m³ per unit; playground 18 m³ "
           "(600 m²). Drives the feedback only (puddles, flooded kerbs); nothing reads it yet, as the meeting asked. Sources: " + src(15, 16, 17)
           + ". [FLAG] estimate: 50 l/m² for the garden (the FLL guideline itself is paywalled); Max may replace the per-roof values.")
for s, txt in [("roofs_green", "7 m³ per green roof (25 l/m² on 280 m²)"), ("roofs_garden", "14 m³ per rooftop garden (50 l/m² on 280 m²) [estimate]"),
               ("sidewalk_extension_spawn_2", "81 m³: 2,700 m² unsealed × 30 mm"), ("middle_part_covered_trees", "54 m³: 1,790 m² of tree pits × 30 mm"),
               ("blue_infrastructure", "10 m³ per water feature [estimate]"), ("lot_use", "18 m³ with the playground (600 m² × 30 mm)")]:
    link(s, "rain_retention", txt + ".", source=src(15, 16, 17) if s.startswith("roofs") else "")

for a, k in _pending:
    _link(*a, **k)

# ================================================================ spawn map
sp = data["spawn"]
E, O, P = sp["elements"], sp["options"], sp["points"]
_uid = [int(sp["uid"])]


def new_id():
    while True:
        _uid[0] += 1
        i = f"id_{_uid[0]}"
        if i not in E and i not in O and i not in P:
            return i


def opt(oid, label, node_id, effects, elem):
    o = O.get(oid) or {"id": oid, "unlockedElemId": None}
    o.update({"id": oid, "label": label, "elemId": elem})
    if node_id is not None:
        o["node_id"] = node_id
    if effects is not None:
        o["effects"] = [{"node_id": k, "op": "set", "value": v} for k, v in effects]
    O[oid] = o
    return oid


def element(eid, name, point, x, y, options, start="", requires=None):
    e = E.get(eid) or {"id": eid, "type": "lane", "parentOptionId": None, "node_id": "", "max_quantity": 1}
    e.update({"id": eid, "name": name, "startingState": start, "spawnPointId": point, "x": x, "y": y, "options": options})
    e.setdefault("max_quantity", 1)
    e.setdefault("node_id", "")
    if requires:
        e["requires"] = requires
    E[eid] = e
    if not e.get("parentOptionId") and eid not in P[point]["elemIds"]:
        P[point]["elemIds"].append(eid)
    return eid


# SP 4 · freed a/f strip (sub-element id_345, unlocked by a/f option id_344)
opt("id_348", "Wi-Fi + charging station (solar)", "public_wifi", [("public_wifi", 1)], "id_345")
opt("id_347", "parcel station + loading bay", "parcel_station", [("parcel_station", 1)], "id_345")
E["id_345"]["name"] = "freed a/f strip"
# Parking the a/f strip again takes both modules away.
O["id_349"]["effects"] = [{"node_id": "ns_outer_parking_spawn_4", "op": "set", "value": 1},
                          {"node_id": "public_wifi", "op": "set", "value": 0}, {"node_id": "parcel_station", "op": "set", "value": 0}]

# SP 5 · two roof sets with six options each
ROOFS = [("normal roof", "id_363"), ("solar on old roof", "id_365"), ("extension", "id_462"),
         ("extension + green roof", "id_461"), ("extension + solar", None), ("rooftop garden", "id_364")]
roof_a = [opt(oid or new_id(), lab, "roof_a", [("roof_a", k)], "id_362") for k, (lab, oid) in enumerate(ROOFS)]
pt5 = E["id_362"]["spawnPointId"]
element("id_362", "roof set A (3 roofs)", pt5, E["id_362"]["x"], E["id_362"]["y"], roof_a, "normal roof")
set_b = new_id()
roof_b = [opt(new_id(), lab, "roof_b", [("roof_b", k)], set_b) for k, (lab, _) in enumerate(ROOFS)]
element(set_b, "roof set B (2 roofs)", pt5, E["id_362"]["x"] + 0.06, E["id_362"]["y"], roof_b, "normal roof")

# SP 6 · five chained floors + the high-rise
FLOOR = [("kindergarten", "school", "id_225"), ("sport hall", "sport_facility", "id_257"), ("co-working", "local_work", "id_371"),
         ("makers space", "local_work", "id_374"), ("retail", "local_services", "id_366"), ("supermarket", "supermarket", "id_474"),
         ("mobility hub (micro-hub)", "mobility_hub", "id_464"), ("car park (+25 spaces)", "car_park_floors", "id_367")]
CUT6 = ["id_226", "id_368", "id_369", "id_370", "id_372", "id_373"]  # park→SP 9, car_park_lower, retail_lower, office→high-rise, spa, data centre
pt6 = E["id_224"]["spawnPointId"]
x6, y6 = E["id_224"]["x"], E["id_224"]["y"]
floors = []
for f in range(1, 6):
    eid = "id_224" if f == 1 else new_id()
    opts = [opt(oid if f == 1 else new_id(), lab, nid, None, eid) for lab, nid, oid in FLOOR]
    if f == 1:
        # Floor options only carry a node_id: the game adds +1 per placement.
        for o in opts:
            O[o].pop("effects", None)
        opts += [o for o in E["id_224"]["options"] if o in CUT6 and not DELETE]
    req = [{"elem": floors[-1], "any_of": [o for o in E[floors[-1]]["options"] if o not in CUT6]}] if floors else None
    element(eid, f"stack floor {f}", pt6, x6, y6 - 0.035 * (f - 1), opts, "", req)
    floors.append(eid)
hr = new_id()
element(hr, "high-rise (on top of floor 5)", pt6, x6, y6 - 0.035 * 5,
        [opt(new_id(), "no high-rise", "high_rise", [("high_rise", 0)], hr),
         opt(new_id(), "high-rise (50/50 office–residential)", "high_rise", [("high_rise", 1)], hr)],
        "no high-rise", [{"elem": floors[-1], "any_of": list(E[floors[-1]]["options"])}])

# SP 9 · lot B: one switch, five options, club at the start
LOT = [("id_399", "club / bar", 0), ("id_397", "social housing / Baugruppe", 1), ("id_398", "luxury housing (one facade)", 2),
       ("id_470", "hotel / short-term apartments", 3), ("id_471", "playground with greening", 4)]
for oid, lab, k in LOT:
    opt(oid, lab, "lot_use", [("lot_use", k), ("park", 1 if k == 4 else 0)], "id_396")
E["id_396"]["name"] = "lot B"
E["id_396"]["startingState"] = "club / bar"
E["id_396"]["options"] = [o for o, _, _ in LOT] + ([] if DELETE else ["id_400"])

# Deletions (second commit): merged / cut options and the blank SP 7 entries (I11)
if DELETE:
    # SP 7 options that reach no node (kiosk ×5, kindergarten, bicycle shop, bakery): taken off the map on
    # 2026-12-11 at the user's request, since SP 7 stays on hold. When SP 7 comes back, reconnect them as
    # planned (kindergarten → school, bakery → local_services, bicycle shop → bike_parking, kiosk → community_pavilion).
    SP7_RED = ["id_411", "id_421", "id_430", "id_439", "id_448", "id_466", "id_467", "id_468"]
    gone = set(CUT6 + ["id_400", "id_469", "id_402"] + SP7_RED)
    for oid in gone:
        O.pop(oid, None)
    E.pop("id_401", None)
    O["id_393"]["unlockedElemId"] = None
    for e in E.values():
        e["options"] = [o for o in e["options"] if o not in gone]
sp["uid"] = _uid[0]

# ---------------------------------------------------------------- write
end = "\n" if OUT.read_text().endswith("\n") else ""
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + end)
print(f"wrote update.json: {len(data['nodes'])} nodes, {len(edges)} edges, spawn uid {sp['uid']}"
      + (" (with deletions)" if DELETE else ""))
