"""Build red_modules_plan.html: the plan for connecting the red spawn options to the sim,
following the meeting after the testing workshop. Numbers come from run_proto.js
(.tmp/meeting_plan/results.json), so rerun that first after changing the prototype.

Run: .venv/bin/python handover_red_modules/build_plan_page.py
"""
import html
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
R = json.loads((ROOT / ".tmp" / "meeting_plan" / "results.json").read_text())
U = json.loads((ROOT / "update.json").read_text())
SC = R["scenarios"]
esc = html.escape

# ---- sources (researched 2026-12-10). cite("KEY") cites; numbering follows first use. ----
SOURCES = {
 "hampton": ("Hampton, Livio & Sessions Goulet 2010, The Social Life of Wireless Urban Spaces, Journal of Communication 60(4):701–722 (Wi-Fi in 7 parks and plazas; over half the users were working; a narrower social mix than other visitors)", "https://lirneasia.net/wp-content/uploads/2009/05/hampton.pdf"),
 "itf": ("ITF/OECD, Drop-off collection points / pick-up consolidation (pickup points cut van-km by bundling stops; InPost: about 600 parcels/day on 70 km against 60 by home delivery)", "https://www.itf-oecd.org/node/25137"),
 "gwu": ("GWU / NUS model of Singapore's mixed locker and home delivery: distance +30 %, so lockers do not save van-km automatically", "https://business.gwu.edu/node/8636"),
 "ihk": ("IHK Berlin, BIEK & Fuhrgewerbe-Innung 2023, Pilotprojekt Ladezone Grunewaldstraße (about 90 % of 900 businesses depend on loading zones; missing or blocked zones mean second-row delivery)", "https://www.ihk.de/berlin/politische-positionen-und-statistiken-channel/innovation/energie/pilotprojekt-ladezone-grunewaldstrasse-5071176"),
 "komodo": ("Senatsverwaltung UVK 2019, KoMoDo: parcel delivery by cargo bike from shared micro-depots, Prenzlauer Berg (about 160,000 parcels and 38,000 cargo-bike km in one year)", "https://www.berlin.de/sen/uvk/presse/pressemitteilungen/2019/pressemitteilung.813512.php"),
 "mikro": ("Land Berlin, Studie zu Potenzialen und Wirkungen von Mikro-Depots", "https://www.berlin.de/sen/uvk/mobilitaet-und-verkehr/verkehrspolitik/forschungs-und-entwicklungsprojekte/abgeschlossene-projekte/mikro-depots-1639991.php"),
 "klad": ("Kladeftiras & Antoniou 2013, Simulation-Based Assessment of Double-Parking Impacts on Traffic and Environmental Conditions, TRR 2390:121–130, doi:10.3141/2390-13 (Athens: less double parking improves every traffic indicator and cuts CO₂, CO and HC)", "https://trid.trb.org/view/1241177"),
 "uttri": ("UTTRI 2017, Impacts of Illegal On-Street Parking on Toronto's CBD Congestion (summarises the Athens study as +10–15 % speed and −15–20 % delay)", "https://uttri.utoronto.ca/files/2017/09/Impacts-of-Illegal-On-Street-Parking-on-Torontos-CBD-Congestion.pdf"),
 "udv": ("UDV 2020, Unfallrisiko Parken für schwächere Verkehrsteilnehmer, Forschungsbericht 66 (18 % of crashes injuring pedestrians or cyclists involve parked vehicles, against 5 % in police statistics; for pedestrians the problem is blocked sight lines, whether the parking is legal or not)", "https://www.udv.de/resource/blob/81852/8d67339aacc9a8d2eb6862f79953ec7b/unfallristiko-parken-data.pdf"),
 "adfc": ("ADFC Fahrradklima-Test 2024, results (lack of checks on illegal parking in bike lanes is among the worst-rated items, grade 4.7)", "https://www.adfc.de/fileadmin/user_upload/Radwelt/Radwelt_2025/06-11_RW0325_FKT.pdf"),
 "bvg": ("BVG 2026, bus lane campaign (about 1,600 blocked bus lanes recorded per month); Tagesspiegel: parked vehicles in bus lanes are one of the main causes of BVG delays", "https://www.bvg.de/de/unternehmen/medienportal/pressemitteilungen/2026-10-05-pm-busspurkampagne"),
 "srv": ("SrV 2023 Berlin, Steckbrief (3.3 trips per person per day, all residents)", "https://www.berlin.de/sen/uvk/_assets/verkehr/verkehrsdaten/zahlen-und-fakten/mobilitaet-in-staedten-srv-2023/srv_2023_berlin_steckbrief.pdf"),
 "wohn": ("Abgeordnetenhaus Berlin, Drucksache 19/23548 (living space per resident by district, 2024: Mitte 36.0 m²)", "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/SchrAnfr/S19-23548.pdf"),
 "dstudie": ("TU Darmstadt & Pestel-Institut 2019, Deutschland-Studie: housing potential from roof extensions (summary)", "https://hausundgrund.de/sites/default/files/downloads/deutschlandstudiekurzfassung0_0.pdf"),
 "wbs": ("Senatsverwaltung Wohnen, Wohnberechtigungsschein (social housing is sized at one room per person)", "https://www.berlin.de/sen/wohnen/wissen-fuer-mieter/berliner-mietratgeber/wohnberechtigungsschein/"),
 "buero": ("Bremen, Richtlinie Flächenstandard Büroräume (on average at most 15 m² of office area per workplace; about 25 m² of floor area with circulation)", "https://umwelt-online.de/recht/bau/laender/hb/bueroflrl.htm"),
 "hhl": ("Senatsverwaltung Stadtentwicklung, Hochhausleitbild für Berlin (applies from about 35 m; mixed use required, commercial towers need a share of uses such as housing)", "https://www.berlin.de/sen/stadtentwicklung/planung/hochhausleitbild/"),
 "ewing": ("Ewing et al. 2011, Traffic Generated by Mixed-Use Developments: Six-Region Study, J. Urban Planning and Development 137(3):248–261, doi:10.1061/(ASCE)UP.1943-5444.0000068; EPA MXD model", "https://ascelibrary.com/doi/10.1061/%28ASCE%29UP.1943-5444.0000068"),
 "grcool": ("Buildings 12(12):2159 (2022), green roofs in street canyons (Hangzhou, ENVI-met): pedestrian-level cooling of about 0.10–0.30 °C", "https://www.mdpi.com/2075-5309/12/12/2159"),
 "grheat": ("Frontiers in Environmental Science 2022, Evaluating the Cooling Performance of Green Roofs under Extreme Heat (the effect weakens with building height; negligible above about 40–60 m)", "https://doi.org/10.3389/fenvs.2022.874614"),
 "baunetz": ("Baunetz Wissen, Regenrückhaltung durch Gründächer (annual retention: extensive 60–90 %, intensive almost 99 %; FLL runoff coefficient 0.3 for a 10–15 cm build-up)", "https://www.baunetzwissen.de/flachdach/fachwissen/gruendaecher/regenrueckhaltung-retention-durch-und-auf-gruendaechern-7791892"),
 "psu": ("Penn State Extension, Green Roofs: 3–4 in (8–10 cm) of growing medium holds about 25 mm of rain per event", "https://extension.psu.edu/green-roofs-benefits-and-design-considerations"),
 "uba": ("Umweltbundesamt 2026, Schwammstadt: tender recommendation for green roofs (retention roofs hold far more than simple extensive ones)", "https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-10/Schwammstadt_Ausschreibungsempfehlung_Gr%C3%BCndach.pdf"),
 "solar": ("Umweltatlas Berlin, Solaranlagen: method (planning yield 900 kWh per kW per year)", "https://www.berlin.de/umweltatlas/energie/solaranlagen/fortlaufend-aktualisiert/methode/"),
 "garage": ("Stellplatzsatzung Heroldsberg 2025 (25 m² per space including access) and Munich, Studie Quartiersgaragen 2023", "https://stadt.muenchen.de/dam/jcr:5a6bb8e1-b5d3-4d63-a183-21cea236119f/230420_Studie_Quartiersgaragen_komprimiert.pdf"),
 "ite": ("CEQA hotel traffic study using ITE Trip Generation, land use 310 (daily vehicle trips = 10.84 × rooms − 423.5; ride-hailing about 10 % of vehicle trips; a US setting, so an upper bound)", "https://files.ceqanet.lci.ca.gov/256853-4/attachment/8n4oTM3tzCcmQxynWGTbAgZ9wYiHyCC5FS7IK2IvYU9-U2hvh2ba6yMeE4t3sX-eL8nO_sG6YClebzaf0"),
}
_order = []


def cite(*keys):
    out = []
    for k in keys:
        if k not in _order:
            _order.append(k)
        n = _order.index(k) + 1
        out.append(f"<a class='cite' href='#src-{k}' title='{html.escape(SOURCES[k][0])}'>[{n}]</a>")
    return "".join(out)


def tagged(text, kind):
    """kind: 'sourced' or 'estimate' badge."""
    return f"<span class='tag {kind}'>{'sourced' if kind == 'sourced' else 'estimate'}</span> {text}"


# ---- count red options in today's update.json (same rule as spawn_tree) ----
nodes = {n["id"] for n in U["nodes"]}
opts, elems, pts = U["spawn"]["options"], U["spawn"]["elements"], U["spawn"]["points"]


def sp_of(eid):
    e = elems[eid]
    while e.get("parentOptionId"):
        e = elems[opts[e["parentOptionId"]]["elemId"]]
    return pts[e["spawnPointId"]]["id"]


red = [(sp_of(o["elemId"]), o["label"].strip() or "(empty)") for o in opts.values()
       if not (o.get("node_id") in nodes) and not o.get("effects")]
red_unique = sorted(set(red))
red_by_sp = {}
for sp, lab in red_unique:
    red_by_sp.setdefault(sp, []).append(lab)

# ---- metric display: (key, label, unit, digits, good direction) ----
MET = {
    "amount_of_cars": ("cars", "veh/h", 0, -1),
    "displaced_cars": ("displaced cars", "veh/h", 0, -1),
    "effective_trip_demand": ("trip demand", "people/h", 0, -1),
    "noise_level": ("noise", "dB", 2, -1),
    "no2": ("NO₂", "µg/m³", 2, -1),
    "temperature": ("temperature", "°C", 2, -1),
    "health_index": ("health index", "", 2, 1),
    "public_space_quality": ("public space quality", "", 2, 1),
    "space_activity_index": ("space activity", "", 1, 1),
    "number_of_pedestrians": ("pedestrians", "/h", 0, 1),
    "visual_greenery_index": ("visual greenery", "", 1, 1),
    "greenery": ("canopy", "%", 2, 1),
    "parallel_parking": ("parking spaces", "", 0, 0),
    "parking_occupancy": ("parking occupancy", "", 2, 0),
    "car_share": ("car share", "%", 1, -1),
    "new_residents": ("new residents", "", 0, 0),
    "new_trips_h": ("new trips", "people/h", 0, 0),
    "local_capture": ("walked locally", "share", 2, 1),
    "rain_retention": ("rain held back", "%", 1, 1),
    "second_row_blocking": ("second-row stops (1 = today)", "index", 2, -1),
    "mob_attract_bikes": ("bike attractiveness", "", 1, 1),
    "mob_attract_bus": ("bus attractiveness", "", 1, 1),
    "bike_share": ("bike share", "%", 1, 1),
    "bus_share": ("bus share", "%", 1, 1),
    "traffic_accidents": ("accident index", "", 1, -1),
    "pm25": ("PM2.5", "µg/m³", 2, -1),
}


def fmt(v, d):
    return f"{v:,.{d}f}".replace(",", " ")


def delta_table(sid, keys=None, ref=None, title=None):
    s = SC[sid]
    b = SC[ref]["after"] if ref else s["before"]
    a = s["after"]
    rows = []
    for k, (lab, unit, d, good) in MET.items():
        if keys and k not in keys:
            continue
        if b.get(k) is None or a.get(k) is None:
            continue
        dv = a[k] - b[k]
        if not keys and round(dv, d) == 0:
            continue
        cls = "n" if good == 0 or round(dv, d) == 0 else ("g" if dv * good > 0 else "b")
        sign = "+" if dv > 0 else ("−" if dv < 0 else "±")
        rows.append(f"<tr><td>{esc(lab)}</td><td class='num'>{fmt(b[k], d)}</td><td class='num'>{fmt(a[k], d)}</td>"
                    f"<td class='num {cls}'>{sign}{fmt(abs(dv), d)} <span class='u'>{esc(unit)}</span></td></tr>")
    if not rows:
        rows.append("<tr><td colspan=4 class='muted'>no value moves</td></tr>")
    ctx = "street today" if s["ctx"] == "today" else "a street that already works (bike + bus lane, 1 car lane)"
    cap = title or s["label"]
    against = f"against “{SC[ref]['label']}”" if ref else f"against {ctx}"
    return (f"<table class='dt'><caption><b>{esc(cap)}</b> <span>{esc(against)}</span></caption>"
            f"<thead><tr><th></th><th>before</th><th>after</th><th>change</th></tr></thead><tbody>{''.join(rows)}</tbody></table>")


def chips(levels):
    m = {"S": ("sim", "Sim"), "G": ("game", "Game / mini-game"), "F": ("fb", "Feedback"), "H": ("hold", "On hold")}
    return "".join(f"<span class='chip {m[c][0]}'>{m[c][1]}</span>" for c in levels)


ITEMS = []  # (section, id, title) for the feedback form


def item(sec, iid, title, levels, modules, sim, why="", tables="", decision_hint=""):
    ITEMS.append((sec, iid, title))
    return f"""
<article class="item" id="{iid}">
  <header><span class="iid">{iid}</span><h3>{esc(title)}</h3><div class="chips">{chips(levels)}</div></header>
  <div class="cols">
    <div><h4>Modules</h4>{modules}</div>
    <div><h4>Sim effect</h4>{sim}</div>
  </div>
  {f'<div class="tables">{tables}</div>' if tables else ''}
  {f'<details><summary>Why, sources and flags</summary>{why}</details>' if why else ''}
  <div class="fb" data-item="{iid}">
    <div class="choice">
      <label><input type="radio" name="d-{iid}" value="agree"> agree</label>
      <label><input type="radio" name="d-{iid}" value="change"> change</label>
      <label><input type="radio" name="d-{iid}" value="drop"> drop</label>
      <label><input type="radio" name="d-{iid}" value="later"> later</label>
    </div>
    <textarea placeholder="{esc(decision_hint or 'Comment for the next session (optional)')}"></textarea>
  </div>
</article>"""


def mod_list(rows):
    """rows: (old red option(s), arrow-kind, new module, node)."""
    out = ["<table class='mt'><tbody>"]
    for old, kind, new, nd in rows:
        tag = {"link": "connect", "merge": "merge", "cut": "cut", "new": "new", "move": "move", "rename": "rename"}[kind]
        out.append(f"<tr><td class='old'>{old}</td><td><span class='k {tag}'>{tag}</span></td>"
                   f"<td>{new}</td><td><code>{nd}</code></td></tr>")
    out.append("</tbody></table>")
    return "".join(out)


def d(sid, k, digits=2, ref=None):
    b = SC[ref]["after"][k] if ref else SC[sid]["before"][k]
    v = SC[sid]["after"][k] - b
    return ("+" if v >= 0 else "−") + fmt(abs(v), digits)


# =====================================================================================
sections = []

# ---------- 0 · before anything ----------
sec = "Start"
sections.append(("start", "Before anything: fix the start", f"""
<p class="lede">Four start values have drifted since commit <code>72d4a20</code>, probably from editor
sliders that got saved. This matters here, because the SP 6 floors only have an effect when their
destination nodes start at 0.</p>
<table class="mt"><thead><tr><th>node</th><th>agreed start</th><th>in update.json now</th><th>effect of the drift</th></tr></thead><tbody>
<tr><td><code>school</code></td><td>0</td><td class="b">1</td><td>the kindergarten floor would add nothing</td></tr>
<tr><td><code>park</code></td><td>0</td><td class="b">1</td><td>the SP 9 playground would add nothing</td></tr>
<tr><td><code>protected_intersection</code></td><td>0</td><td class="b">4</td><td>bike attractiveness is too high at the start</td></tr>
<tr><td><code>local_services</code></td><td>1</td><td class="b">0</td><td>the retail floor would wrongly count as new</td></tr>
</tbody></table>
<p>All numbers on this page use the agreed start. The EV-switch handover figures (health 27.17 and
others) were measured on the drifted values.</p>
""" + item(sec, "I0", "Re-pin the four start values before connecting anything", "S",
           "<p>No module change.</p>",
           "<p>Rerun <code>set_start_state.py</code> and add <code>local_services: 1</code> to its table.</p>",
           decision_hint="Agree, or say which of the four really exist on Torstraße today")))

# ---------- SP 4 ----------
sec = "SP 4"
sp4 = item(sec, "I1", "Wi-Fi + charging station (solar)", "SF",
           mod_list([("wifi_and_charging_solar_powered", "link", "Wi-Fi + charging station (solar-powered)", "public_wifi")]),
           f"""<p>The meeting asked for a small rise in public space quality, as a general score for
positive use of public space. The station adds a fifth term to the space activity index:
<code>+ 0.05·public_wifi</code>, the same weight as the sidewalk-extension seating term.</p>
<p>Space activity goes from 0 to 11.3, public space quality {d('wifi','public_space_quality')},
pedestrians {d('wifi','number_of_pedestrians',0)}/h, health {d('wifi','health_index')}.</p>
<p class="fbk"><b>Feedback:</b> NPCs gather around the station with their phones.</p>""",
           why=f"""<p>Public Wi-Fi does bring people into parks and plazas, but many come to work alone, and the social mix is narrower than
among other visitors {cite('hampton')}. That supports a small positive weight, not a large one. The size of the weight (0.05) is
still a design value <b>[estimate]</b>. It sits below a café (0.45) and seating (0.40), so the station can never beat real seats.
The effect is small because the street is still loud: public space quality is capped by the noise factor.</p>""",
           tables=delta_table("wifi"))
sp4 += item(sec, "I2", "Parcel station + loading bay", "SGF",
            mod_list([("parcel_station", "link", "Parcel station with a two-van loading bay", "parcel_station")]),
            f"""<p>Lockers bundle home deliveries, and the bay gives vans a legal place to stop. It cuts second-row stops by
<b>30 %</b> (see D1 for everything that follows from that), and removes about 4 vans/h of destination traffic.</p>
<p>On today's street: health {d('parcel','health_index')}, accidents {d('parcel','traffic_accidents',1)}, NO₂ {d('parcel','no2')}.
The first draft gave only {'+0.02'}.</p>
<p class="fbk"><b>Feedback:</b> vans pull into the bay instead of the second row; people pick up parcels.</p>""",
            why=f"""<p>The Berlin loading-zone pilot found that deliveries happen in the second row because loading zones are missing or blocked,
and that about 90 % of businesses depend on them {cite('ihk')}. Lockers bundle stops: one locker route serves about ten times as many
parcels per km as home delivery {cite('itf')}. Lockers alone do not save van-km in every network {cite('gwu')}, so this module pairs them with
a loading bay. The 30 % is the bay plus lockers on this map <b>[estimate]</b>.</p>""",
            tables=delta_table("parcel"))
sp4 += """<p class="note">Freeing the a/f strip on its own still changes nothing (the a/f spaces are not in
<code>parking_spaces_map</code>, an open item from the start-state plan). These two options are the
first things that make the freed strip count.</p>"""
sections.append(("sp4", "SP 4 · freed parking strip (a/f)", sp4))

# ---------- second-row delivery (rework) ----------
sec = "Second row"
chain = """<div class="chain">
<div class="cb in"><b>lowers it</b>parcel station + bay −30 %<br>micro-hub floor −45 %<br>hub car park: more kerb gaps</div>
<div class="arrow">→</div>
<div class="cb core"><b>second_row_blocking</b>1.0 = today<br>× kerb pressure (parking occupancy ÷ 0.95)</div>
<div class="arrow">→</div>
<div class="cb out"><b>effects</b>bike lane blocked · bus lane blocked · accidents · noise · NO₂ / PM2.5 · car flow (downside)</div>
</div>"""
eff_rows = [
    ("Bikes", "<code>mob_attract_bikes − 5 · index · (E-W bike lane) · (1 − protection/4)</code>",
     f"Vans in a painted bike lane: bike share {SC['sr_bike_paint']['before']['bike_share']:.1f} % → {SC['sr_bike_paint']['after']['bike_share']:.1f} %. Logistics bring it back to {SC['sr_bike_logi_vs']['after']['bike_share']:.1f} %; physical protection removes the effect.",
     f"Vans standing in the bike lane force cyclists into the car lane. Missing checks on illegal parking in bike lanes are among the worst-rated items in the ADFC test {cite('adfc')}. Weight set like the dooring term (−5.5) <b>[estimate]</b>."),
    ("Bus", "<code>mob_attract_bus − 6 · index · (E-W bus lane)</code>",
     f"Bus lane with logistics: bus attractiveness {d('sr_bus_new','mob_attract_bus',1)}.",
     f"The BVG records about 1,600 blocked bus lanes a month and counts them among its main causes of delay {cite('bvg')}. A bus lane is worth +10; vans take up to about 60 % of that <b>[estimate]</b>."),
    ("Accidents", "<code>× (1 + 0.15 · (index − 1))</code>",
     f"Full logistics: accident index {d('sr_today_logi','traffic_accidents',1)}.",
     f"18 % of crashes injuring pedestrians or cyclists involve parked vehicles (5 % in police statistics); for pedestrians it is the blocked sight line {cite('udv')}. +15 % at today's level <b>[estimate]</b>."),
    ("Noise", "<code>+ 0.8 · (index − 1) dB</code>",
     f"Full logistics: noise {d('sr_today_logi','noise_level')} dB.",
     f"Honking, braking and pulling out round a blockage. Less double parking means fewer stops {cite('klad')}; the dB value is not sourced <b>[estimate]</b>. The honking sound in VR follows the same index."),
    ("NO₂ / PM2.5", "<code>+8 % / +5 % of the traffic part per index point</code>",
     f"Full logistics: NO₂ {d('sr_today_logi','no2')}, PM2.5 {d('sr_today_logi','pm25')}.",
     f"Cutting double parking improves every traffic indicator and cuts CO₂, CO and HC {cite('klad')}: speed +10–15 %, delay and stopped time −15–20 % {cite('uttri')}. 8 % / 5 % sits inside that range <b>[estimate]</b>."),
    ("Car flow (downside)", "<code>car_attractivity_general + 3 · (1 − index)</code>; lane capacity in <code>displaced_cars</code> × (1 + 0.10 · (1 − index))",
     f"Full logistics: cars {d('sr_today_logi','amount_of_cars',0)}/h, displaced cars {d('sr_today_logi','displaced_cars',0)}/h.",
     f"A cleared lane carries more cars: +10–15 % speed in the Athens case {cite('klad','uttri')}. Driving gets a little easier; this is the honest downside, so solving deliveries is not a free win."),
    ("Kerb pressure", "<code>index × min(1.5, parking_occupancy / 0.95)</code>",
     f"Turning lane 1/8 into a bike lane raises occupancy to 1.20, and vans then stop in the new lane (index {SC['sr_bike_new']['after']['second_row_blocking']:.2f}).",
     f"No kerb gap means vans stop in the lane, exactly what the Berlin loading-zone pilot found {cite('ihk')}. This links the delivery problem to every kerb decision the player makes."),
]
er = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td class='small'>{w}</td></tr>" for a, b, c, w in eff_rows)
cmp_rows = [
    ("Parcel station, street today", "+0.02", d('parcel', 'health_index')),
    ("Mobility hub floor, street today", "−0.23", d('hub1', 'health_index')),
    ("Parcel station + micro-hub, street today", "≈ 0", d('sr_today_logi', 'health_index')),
    ("Parcel station + micro-hub, painted bike lane", "≈ 0", d('sr_bike_logi_vs', 'health_index')),
    ("Parcel station + micro-hub, working street", "≈ 0", d('sr_working_logi', 'health_index')),
]
cr = "".join(f"<tr><td>{a}</td><td class='num'>{b}</td><td class='num g'>{c}</td></tr>" for a, b, c in cmp_rows)
sr = item(sec, "D1", "Second-row delivery: one index, seven effects (rework)", "SGF",
          """<p>No new options. It is driven by the parcel station + loading bay (SP 4, I2) and the mobility hub's micro-hub floor
(SP 6, I7). One new node: <code>second_row_blocking</code>.</p>""" + chain,
          f"""<p>The first draft only counted vans that disappear (−4 and −12 vans/h): about 1 % of the cars, so almost nothing moved.
What actually hurts is <b>where the remaining vans stand</b>: in the bike lane, the bus lane, and the crossings.</p>
<table class="mt"><thead><tr><th>check</th><th>first draft (health)</th><th>rework (health)</th></tr></thead><tbody>{cr}</tbody></table>
<p class="small">Today's street is unchanged: every effect is 0 at index 1.0 with the kerb full, or needs a lane the player builds.</p>""",
          tables=f"""<table class="mt"><thead><tr><th>effect</th><th>formula</th><th>what it does</th><th>why</th></tr></thead><tbody>{er}</tbody></table>
<div class="tables2">{delta_table('sr_bike_paint', title='what vans in a painted bike lane cost')}
{delta_table('sr_bike_logi_vs', title='then adding parcel station + micro-hub')}
{delta_table('sr_working_logi')}
{delta_table('sr_today_logi')}</div>
<p class="fbk"><b>Feedback:</b> the number of vans standing in the second row follows the index (about 4 today); cyclists swerve round
a van in a painted bike lane; honking gets quieter as the index falls. <b>Mini-game</b> (one-time challenge): the honking van drives into
the micro-hub and two or three e-cargo bikes come out; the index drops visibly.</p>""",
          why=f"""<p>Sources are cited per row above. The <b>direction</b> of every effect is sourced; the <b>sizes</b> are estimates, set so that the
order matches the sources: bike and bus effects are the
largest, because those are what players build; environmental effects are second. Open: should the north-south bike lane also take the
penalty? (It already has dooring.) Should a protected bike lane push the vans into the car lane instead (a small car-flow cost)?</p>""",
          decision_hint="Are the weights the right size? Should the N-S street take the bike penalty too?")
sections.append(("second", "Second-row delivery (SP 4 + SP 6)", sr))

# ---------- SP 5 roofs ----------
sec = "SP 5"
roof_rows = []
ROOF = [("normal roof", "nothing", "nothing", "start"),
        ("solar on old roof", "energy (effect open, see I4)", "no homes, no green", "solar_panels"),
        ("extension", "+9 residents per roof", "more trips, no green", "roof_ extension"),
        ("extension + green roof", "+9 residents, −0.03 °C and rain retention per roof", "more trips; costs more (structural load)", "green_roof"),
        ("extension + solar", "+9 residents + energy", "more trips", "(new option)"),
        ("rooftop garden", "visible lush green, −0.05 °C per roof, most rain retention", "no homes; replaces the old roof volume (soil load)", "roof_top_terasse")]
for k, (lab, up, down, old) in enumerate(ROOF):
    s = SC[f"roof_{k}"]
    roof_rows.append(f"<tr><td><b>{k}</b></td><td>{esc(lab)}</td><td class='old'>{esc(old)}</td><td>{esc(up)}</td><td>{esc(down)}</td>"
                     f"<td class='num'>{d(f'roof_{k}','new_residents',0)}</td><td class='num'>{d(f'roofheat_{k}','temperature',2,'roofheat_0')}</td>"
                     f"<td class='num'>{d(f'roof_{k}','rain_retention',1)}</td><td class='num'>{d(f'roof_{k}','health_index')}</td></tr>")
sp5 = item(sec, "I3", "Two roof sets with six options each", "SGF",
           f"""<p>This combines both points from the meeting. There are <b>two roof locations</b> to choose for (Max: players must
prioritise), and each choice is copied onto its <b>set of roofs</b> (theatre, not film): <b>set A = 3 roofs</b> on one side,
<b>set B = 2 roofs</b> on the other. Choosing different options per set gives the 50-50 mix.</p>
<table class="mt"><thead><tr><th>code</th><th>option</th><th>was (red)</th><th>upside</th><th>downside</th>
<th>residents</th><th>°C on a 45 °C day</th><th>rain held</th><th>health</th></tr></thead><tbody>{''.join(roof_rows)}</tbody></table>
<p class="small">Each row shows both sets with the same option (5 roofs), against today. Green cannot go on the old flat roof
(meeting decision), so the old <code>green_roof</code> option becomes “extension + green roof”. <code>roof_top_terasse</code> becomes
the rooftop garden: lush, visible from the street, and used by the building like a community garden
(Klunkerkranich; CaixaForum Madrid).</p>""",
           """<p>Two switches, <code>roof_a</code> and <code>roof_b</code> (code 0–5, the option sets it with <code>set</code>), and four counters:
<code>roofs_extended</code>, <code>roofs_green</code>, <code>roofs_garden</code>, <code>roofs_solar</code>.</p>
<ul>
<li><b>Residents</b>: 9 per extended roof go to <code>new_residents</code>, then to trip demand (see I9).
The game shows them as more NPCs on more crowded pavements.</li>
<li><b>Cooling</b>: edges into <code>temperature</code>, −0.03 °C per green roof and −0.05 °C per garden, added to its base
like the water features and the facade.</li>
<li><b>Visible green</b>: gardens only, <code>+0.06·min(1, roofs_garden/5)</code> in <code>visual_greenery_index</code>.
A flat green roof is not visible from the street.</li>
<li><b>Heavy rain</b>: a new output <code>rain_retention</code> (see I13).</li>
<li><b>Solar</b>: counted in <code>roofs_solar</code>; no link until I4 is decided.</li>
</ul>
<p class="fbk"><b>Feedback:</b> the final view from the apartment shows the roofs before and after.</p>""",
           why=f"""<p><b>Residents per extended roof</b>: a Torstraße block building is about 20 × 14 m. Adding 1–1.5 floors gives about 330 m² of living
space; Mitte averages 36 m² per resident {cite('wohn')}, so about 9 people. Five roofs add 45 people, which barely moves traffic.
That is realistic: Berlin's roof-extension potential is real but adds homes a little at a time {cite('dstudie')}.</p>
<p><b>Cooling</b>: green roofs cool the street by about 0.10–0.30 °C in street-canyon simulations {cite('grcool')}, and the effect fades with
building height {cite('grheat')}. For five roofs on 5–6 storey buildings, −0.15 °C (green roof) and −0.25 °C (garden) sit inside that range.
For comparison, the one green facade is −0.15 °C.</p>
<p><b>Balance</b>: no option wins on every metric. Homes always bring trips; the garden brings no homes; solar brings no green.
The price tag / “Copenhagen credits” question is paused and not modelled.</p>""",
           tables=delta_table("roof_mix"))
sp5 += item(sec, "I4", "Solar effect: open (Max)", "SF",
            "<p>Solar on the old roof (1) and extension + solar (4).</p>",
            f"""<p>Three ways to connect it, with a recommendation:</p>
<ol>
<li><b>Recommended: a feedback counter only.</b> A display node <code>local_solar_kwh_day</code> = roofs_solar × about 22 kWp per roof
(about 110 m² of usable roof at about 0.2 kWp/m²) × 900 kWh/kWp per year {cite('solar')} ÷ 365, which is about 54 kWh per day per roof. All five roofs
make about 270 kWh a day, enough for about 1,500 km of electric driving: a good number to show players. It is honest and needs no invented link.</li>
<li><b>Powers the charging station</b>: Wi-Fi/charging on SP 4 counts as “solar-powered” only when roofs_solar ≥ 1. This is a game link, not a sim link.</li>
<li><b>More electric cars</b>: the meeting found this far-fetched. Not recommended.</li>
</ol>""",
            decision_hint="Max: which of 1–3, and a yield value if 1")
sp5 += item(sec, "I5", "Rooftop garden versus flat green roof: sources (Max)", "S",
            "<p>Options 3 and 5.</p>",
            f"""<p>The values make the garden worth about 1.7× a green roof for cooling (−0.05 against −0.03 °C per roof) and 2× for rain
(14 against 7 m³ held per roof). A garden has deep substrate (intensive) and a green roof thin substrate (extensive).</p>
<p>The sources support this: intensive roofs hold almost all of the annual rain, extensive ones 60–90 % {cite('baunetz')}; retention roofs beat
simple extensive ones {cite('uba')}.</p>""",
            why=f"""<p>Per event: about 25 l/m² for an 8–10 cm extensive build-up {cite('psu')} (FLL runoff coefficient 0.3 for 10–15 cm {cite('baunetz')}) and
about 50 l/m² for an intensive garden <b>[estimate: the FLL guideline itself is paywalled]</b>, on about 280 m² of roof. Max may still
replace these; the structure stays the same.</p>""",
            decision_hint="Max: sources and values per roof")
sections.append(("sp5", "SP 5 · observation deck: roofs", sp5))

# ---------- SP 6 stacking + tower ----------
sec = "SP 6"
sp6 = item(sec, "I6", "Stacking building: 5 floors, 7 options + empty", "SG",
           mod_list([
               ("school", "rename", "kindergarten", "school"),
               ("sport_facility", "link", "sport hall", "sport_facility"),
               ("co_work", "link", "co-working", "local_work (new)"),
               ("makers_space", "link", "makers space", "local_work (new)"),
               ("retail, retail_lower", "merge", "retail", "local_services"),
               ("supermarket", "link", "supermarket", "supermarket"),
               ("mobility hub, car_park_upper, car_park_lower", "merge", "mobility hub (car-park layer + micro-hub)", "mobility_hub (new)"),
               ("office", "move", "into the high-rise (I8)", "high_rise"),
               ("spa, data_center", "cut", "removed (meeting decision)", "—"),
               ("park", "move", "to the SP 9 playground (I12)", "park"),
           ]) + "<p class='small'>Five floor slots up to the 20 m line, each built on the one below (each element <code>requires</code> the slot under it), Tetris-style.</p>",
           f"""<p>Floors use the normal +1 per placement. <code>new_typologies</code> now reads <code>min(1, ·)</code> per purpose, so a second
kindergarten adds nothing (diversity, not quantity, as the node's own note says). Co-working joins as a 7th purpose, with the sum still
capped at 6.</p>
<p>One new purpose (kindergarten, sport or co-working): trip demand {d('kita','effective_trip_demand',0)}/h, cars
{d('kita','amount_of_cars',0)}/h, pedestrians {d('kita','number_of_pedestrians',0)}/h, health {d('kita','health_index')}.</p>
<p><b>No effect:</b> supermarket and retail, because both already exist in the neighbourhood (start 1). Either keep them as
look-only floors, or decide that they do not exist today.</p>""",
           why="""<p>The trip-purpose logic is already backed (Cervero & Kockelman 1997; Ewing & Cervero 2010; the 6 % SrV ceiling on
<code>substitutable_fraction</code>). Nothing new is invented here, only the min(1,·) guard and the 7th purpose.</p>""",
           tables=delta_table("stack5"),
           decision_hint="Supermarket / retail floors: look-only, or start them at 0?")
sp6 += item(sec, "I7", "Mobility hub floor and the second-row delivery mini-game", "SGF",
            "<p>The mobility hub merges three red options. Each hub floor is a car-park layer (+25 spaces).\nThe first floor also holds the micro-fulfilment hub.</p>",
            f"""<p><b>Parking</b>: <code>parallel_parking + 25·mobility_hub</code>. The hub lets players remove kerb parking without parking pressure.
That is its upside and also its downside: cars stay attractive.</p>
<p>The kerb 1/8 extension alone gives cars {d('kerb_only','amount_of_cars',0)}/h and health {d('kerb_only','health_index')}.
The same extension with a hub gives cars {d('hub1_kerb','amount_of_cars',0)}/h and health {d('hub1_kerb','health_index')}:
the hub keeps about {SC['hub1_kerb']['after']['amount_of_cars'] - SC['kerb_only']['after']['amount_of_cars']:.0f} cars/h on the street.</p>
<p><b>Deliveries</b>: the first hub floor holds the micro-hub. It cuts second-row stops by 45 % and removes about 12 vans/h
(see D1). On its own on today's street it now gives health {d('hub1','health_index')}; the first draft gave −0.23.</p>
<p class="fbk"><b>Mini-game (one-time challenge):</b> the honking van in the second row drives into the micro-hub, and two or three
e-cargo bikes come out.</p>""",
            why=f"""<p>“Adding a mobility hub reduces boulevard and/or kerbside parking” (Game Structure doc) is read here as: the hub <i>takes over</i> the
kerb cars, so the player can free the kerb. The other reading, where the hub removes kerb spaces automatically, would need an extra rule.
Say so if that is meant.</p>
<p>Floor size: about 700 m² at about 25 m² per space including aisles {cite('garage')}, so 25 spaces. Micro-hub: in the KoMoDo pilot,
cargo bikes from one shared micro-depot delivered about 160,000 parcels in a year {cite('komodo')}; Berlin has studied where micro-depots
fit best {cite('mikro')}. The −45 % of second-row stops and −12 vans/h are estimates for this map <b>[estimate]</b>.</p>""",
            tables=delta_table("hub1_kerb", ref="kerb_only", title="hub on top of the kerb extension"),
            decision_hint="Hub takes over kerb cars (as drafted), or removes kerb spaces itself?")

tw = SC
sp6 += item(sec, "I8", "High-rise: 50/50 office and residential (sim effect, Robert's task)", "SGF",
            """<p>A new element above floor 5 with “no high-rise” (start) and “high-rise”. It is offered only once all five floors are built,
and it comes whole or not at all. There is no choice of use: 50 % office, 50 % residential.</p>""",
            f"""<p><b>Proposal</b>: about 15 floors × 700 m² above the stack, half residential (about <b>105 residents</b>) and half office (about <b>210 jobs</b>).
Peak-hour trips: residents × 3.3 trips/day × 10 %, plus jobs × 40 % arriving at peak, which is about <b>{SC['tower_working_ds1']['after']['new_trips_h']:.0f} people/h</b>. They go into
<code>effective_trip_demand</code>, minus the share walked locally (I9).</p>
<p><b>Does it break a working street?</b> Built honestly (×1), no. On top of the 5 floors it adds cars
{d('tower_working_ds1','amount_of_cars',0,'stack5_working_ds1')}/h and displaced cars
{d('tower_working_ds1','displaced_cars',0,'stack5_working_ds1')}/h. Read at district scale (×8, see below), it adds cars
{d('tower_working_ds8','amount_of_cars',0,'stack5_working_ds8')}/h, displaced cars
{d('tower_working_ds8','displaced_cars',0,'stack5_working_ds8')}/h (+{(SC['tower_working_ds8']['after']['displaced_cars']/SC['stack5_working_ds8']['after']['displaced_cars']-1)*100:.0f} %), NO₂ {d('tower_working_ds8','no2',2,'stack5_working_ds8')}
and health {d('tower_working_ds8','health_index',2,'stack5_working_ds8')}.</p>
<p><b>Game message</b> when displaced cars rise more than 10 % after the tower goes up: “Your traffic system is out of sync: many
more people now live in the district.”</p>""",
            why=f"""<p><b>District reading</b>: <code>district_scale</code> multiplies the new trips. It follows the existing Tier 2 decision that “the
intersection stands for the whole city”. ×1 means this one building. ×8 means the district densifies like this, which is what the
message says <b>[game decision]</b>. One tower alone is about +1 % of the 10,008 people/h, which is too little to feel.</p>
<p><b>Numbers</b>: about 50 m² of floor area per resident including circulation (Mitte: 36 m² of living space per resident {cite('wohn')});
about 25 m² of floor area per office job (at most 15 m² of office area per workplace {cite('buero')}); 3.3 trips per person per day
{cite('srv')}; 10 % of daily trips in the peak hour and 40 % of office arrivals at peak <b>[estimate: common planning values, no source
found]</b>. The 50/50 mix fits the Berlin high-rise guideline, which asks for mixed use {cite('hhl')}. Office or residential towers near
Alexanderplatz: question for Kai.</p>""",
            tables=delta_table("tower_working_ds8", ref="stack5_working_ds8", title="high-rise ×8 on top of the 5 floors"),
            decision_hint="district_scale: 1 (honest), 8 (district), or another value?")

# counter table
crow = []
for c in R["counter"]:
    crow.append(f"<tr><td>×{c['ds']}</td><td>{esc(c['purposes'])}</td><td class='num'>{c['capture']*100:.0f} %</td>"
                f"<td class='num'>{c['demand_added']:.0f}</td><td class='num'>{c['walked']:.0f}</td>"
                f"<td class='num'>{c['cars']:.0f}</td><td class='num'>{c['displaced']:.0f}</td><td class='num'>{c['health']:.2f}</td></tr>")
base_w = SC["stack5_working_ds1"]["before"]
sp6 += item(sec, "I9", "How added functions and added residents counter each other (Robert's task)", "S",
            "<p>No module of its own: this is the rule behind I3, I8 and I10–I12.</p>",
            f"""<p><b>One rule</b>: new residents, workers and guests bring trips (<code>new_trips_h</code>). The more destinations there are
nearby, the more of those trips are walked instead of driven:</p>
<pre>local_capture = min(0.5, 0.15 + 0.35 · destination_density_index / 100)
effective_trip_demand = traffic_demand_input · (1 − substitutable_fraction) + new_trips_h · (1 − local_capture)
number_of_pedestrians = ( … today … + new_trips_h · local_capture ) · (1 − 0.20 · rain)</pre>
<p>So functions do two things. They lower the existing demand, through the existing <code>substitutable_fraction</code>, and they
keep the newcomers' trips on foot. This is why the tower can only come after the public floors.</p>
<table class="mt"><thead><tr><th>reading</th><th>floors under the tower</th><th>walked</th><th>trips added</th><th>trips walked</th><th>cars/h</th><th>displaced</th><th>health</th></tr></thead>
<tbody>{''.join(crow)}</tbody></table>
<p class="small">Working street without the tower: {base_w['amount_of_cars']:.0f} cars/h, {base_w['displaced_cars']:.0f} displaced,
health {base_w['health_index']:.2f}. At building scale (×1), three new purposes more than offset the tower. At district scale
(×8), they offset about a third.</p>""",
            why=f"""<p>The internal-capture idea comes from mixed-use trip generation: developments with diverse uses on site keep a large share
of trips internal, and standard ITE rates understate this {cite('ewing')}. It stacks on the existing, sourced
<code>substitutable_fraction</code> (Cervero & Kockelman 1997; Ewing & Cervero 2010). The 15 % floor and 50 % cap are design values
<b>[estimate]</b>; the EPA MXD spreadsheet from the same study could calibrate them.</p>""",
            decision_hint="Agree with the rule? Are the floor and cap (15 % / 50 %) OK?")
sections.append(("sp6", "SP 6 · new building A: stack and high-rise", sp6))

# ---------- SP 9 ----------
sec = "SP 9"
lot_rows = [("club (start)", "abandoned site + gastronomy", 0), ("social housing", "social housing", 1),
            ("luxury housing (one facade)", "luxury building", 2), ("hotel / short-term apartments", "short term appartements", 3),
            ("playground", "playground", 4)]
lr = []
for lab, old, k in lot_rows:
    sid = f"lot_{k}"
    lr.append(f"<tr><td><b>{k}</b></td><td>{esc(lab)}</td><td class='old'>{esc(old)}</td><td class='num'>{d(sid,'new_residents',0)}</td>"
              f"<td class='num'>{d(sid,'effective_trip_demand',0)}</td><td class='num'>{d(sid,'amount_of_cars',0)}</td>"
              f"<td class='num'>{d(sid,'greenery')}</td><td class='num'>{d(sid,'health_index')}</td></tr>")
sp9 = item(sec, "I10", "Lot B: one switch, five options, club at the start", "SGF",
           mod_list([("abandoned site, gastronomy", "merge", "club / bar (start state, an abandoned-style place)", "lot_use = 0"),
                     ("social housing", "link", "social housing / Baugruppe", "lot_use = 1"),
                     ("luxury building", "link", "luxury housing (one facade only)", "lot_use = 2"),
                     ("short term appartements", "merge", "hotel / short-term apartments", "lot_use = 3"),
                     ("playground", "link", "playground with greening", "lot_use = 4, park = 1")]),
           f"""<table class="mt"><thead><tr><th>code</th><th>option</th><th>was</th><th>residents</th><th>trip demand</th><th>cars/h</th><th>canopy %</th><th>health</th></tr></thead>
<tbody>{''.join(lr)}</tbody></table>
<p><b>Club</b>: it is the start state, so today is unchanged. It has no peak-hour effect, because the sim runs on a weekday morning, when
a club is closed. Its sim value is what you give up by replacing it. A space-activity hook is ready for the evening scene or mini-game
(meeting: “may come later”). Once removed, there is no replacement club (meeting decision).</p>
<p><b>Social and luxury</b>: about 2,400 m² of living space at 30 m² per person (80 people) or 60 m² per person (40 people).</p>
<p><b>Hotel</b>: about 80 guests at 4 trips/day, plus about 12 taxi trips/h (with empty returns) added to the cars. The lower public
space quality reaches the sim only through that traffic. Gentrification stays out (meeting).</p>
<p><b>Playground</b>: <code>park</code> = 1 (a destination) and 600 m² of trees in <code>greenery</code>. Players at the workshop liked
that the playground brings greening beyond itself.</p>
<p class="fbk"><b>Feedback:</b> NPCs standing around the club; more NPCs with the housing; taxis in front of the hotel.</p>
<p>One switch <code>lot_use</code> (0–4, <code>set</code>), read by <code>new_residents</code>, <code>new_trips_h</code>,
<code>service_vehicle_delta</code>, <code>greenery</code> and <code>rain_retention</code>.</p>""",
           why=f"""<p>Living space per person: Mitte averages 36 m² {cite('wohn')}. Social housing is allocated at one room per person {cite('wbs')},
so 30 m² is plausible; 60 m² for luxury housing <b>[estimate]</b>. Hotel: the ITE rate for US hotels is about 8–11 car trips per room per day,
with ride-hailing about 10 % of them {cite('ite')}. That is a car-heavy upper bound; 4 trips per guest and about 20 % by taxi are estimates
for Mitte <b>[estimate]</b>. Playground greening: 600 m² is a design value. The playground still needs a tree
for shade by law (as in <code>plaza_check_play_shade</code>).</p>""",
           tables=delta_table("lot_4"),
           decision_hint="Hotel: add a direct penalty on public space quality, or keep it traffic-only?")
sections.append(("sp9", "SP 9 · new building B: the lot", sp9))

# ---------- SP 7 on hold ----------
sec = "SP 7"
sp7 = item(sec, "I11", "Public space and ground floors: on hold", "H",
           "<p>Red at SP 7: " + ", ".join(f"<code>{esc(x)}</code>" for x in red_by_sp.get("7", [])) + ".</p>",
           """<p>On hold until the talks with Christoph and the extra funding (meeting decision). Nothing is connected now.</p>
<p><b>Ready for later</b>, without new nodes: kindergarten → <code>school</code>, bakery → <code>local_services</code>,
bicycle shop → <code>bike_parking</code> (+1), kiosk → <code>community_pavilion</code>.</p>
<p><b>Clean-up now</b>: delete the blank “New option” (<code>id_469</code>) and the empty café-extras sub-element
(<code>id_401</code> / <code>id_402</code>).</p>""",
           decision_hint="OK to delete the two blank entries now?")
sections.append(("sp7", "SP 7 · public space (on hold)", sp7))

# ---------- cross-cutting ----------
sec = "Shared"
cc = item(sec, "I12", "New output for the heavy rain event (Schwammstadt)", "SF",
          "<p>No module. It is fed by the green roofs, the rooftop gardens, the sidewalk extension, the green boulevard, the water features and the playground.</p>",
          f"""<p><code>rain_retention</code> = % of a 30 mm cloudburst on the map (plus the 5 roofs) that is held back. It starts at 0
(sealed street). It drives the feedback (puddles, flooded kerbs) in the planned rain event, and nothing else yet. The meeting asked for
sim feedback only.</p>
<p>Both sets as gardens give {d('roof_5','rain_retention',1)} %, the sidewalk extension {d('kerb_only','rain_retention',1)} %.</p>""",
          why=f"<p>Roof volumes are sourced in I5 {cite('psu','baunetz')}. Volumes for the street parts (tree pits, boulevard, water features) are estimates <b>[estimate]</b>.</p>")
cc += item(sec, "I13", "Everything at once (sanity check)", "S",
           "<p>Wi-Fi, roof sets A green / B garden, 5 floors + high-rise (×1), social housing, on a working street.</p>",
           "<p>Every scenario settles within 10 passes (the game's limit is 16). With every new switch off, all 142 existing nodes keep their values in 6 scenes.</p>",
           tables=delta_table("all"))
sections.append(("shared", "Shared parts", cc))

# ---------- summary strip ----------
n_red_inst = len(red)
summary = f"""
<div class="stats">
  <div><b>{n_red_inst}</b><span>red option slots today ({len(red_unique)} different labels)</span></div>
  <div><b>0</b><span>red after this plan, outside SP 7 (on hold)</span></div>
  <div><b>8</b><span>new player switches (nodes the spawn map writes)</span></div>
  <div><b>11</b><span>new helper / output nodes</span></div>
  <div><b>+1</b><span>new option (“extension + solar”); 7 options merged or cut</span></div>
  <div><b>±0</b><span>change to today's values: all checks pass</span></div>
</div>"""

decisions = """
<ul class="dec">
<li>All red modules get connected to the sim; each one is placed on the <b>sim / game / feedback</b> levels, shown as chips.</li>
<li>Roof options: normal, solar on the old roof, extension (plain, green or solar on top), rooftop garden.</li>
<li>The club is on the lot at the start; there is no replacement when it is removed.</li>
<li>The stack drops the data centre and spa, keeps co-working, and moves the office into the tower.</li>
<li>The high-rise is about 50/50 office and residential; the player does not choose.</li>
<li>SP 7 is on hold.</li>
<li>Open, answered here as proposals: the high-rise effect (I8), functions versus residents (I9). Still open: solar (I4), green roof versus garden (I5).</li>
</ul>"""

steps = """
<ol class="steps">
<li>Read the exported feedback file and apply every “change” or “drop” to <code>handover_red_modules/build_proto.py</code>.</li>
<li>I0: rerun <code>set_start_state.py</code> with <code>local_services: 1</code> added.</li>
<li>Turn <code>build_proto.py</code> into an apply script. It writes <code>update.json</code>, backs up to
<code>archive/update_before-red-modules.json</code>, and writes a dated note with the sources below and the remaining estimates on every new node and edge.</li>
<li>Spawn map: set or add effects on SP 4 <code>id_345</code>; split SP 5 <code>id_362</code> into roof sets A/B; replace SP 6 <code>id_224</code>
with five chained floor elements and a high-rise element; set up SP 9 <code>id_396</code> as <code>lot_use</code> with the club as start;
delete <code>id_469</code>, <code>id_401</code>, <code>id_402</code>.</li>
<li>Run <code>node handover_red_modules/run_proto.js</code> (pointed at <code>update.json</code>), every <code>handover_*/check_*.js</code>,
and rebuild <code>spawn_tree</code>: the only red left should be at SP 7.</li>
<li>Write <code>HANDOVER_red_modules.md</code> (what changed, numbers, flags) and commit.</li>
</ol>"""

sources_html = ("<section id='sources'><h2>Sources</h2><p class='small'>Researched on 2026-12-10. Numbers in square brackets on the page link here. "
                "Where a source gives the direction but not the size, the page says “estimate”.</p><ol class='srcs'>"
                + "".join(f"<li id='src-{k}'>{esc(SOURCES[k][0])} · <a href='{esc(SOURCES[k][1])}' target='_blank' rel='noopener'>link</a></li>" for k in _order)
                + "</ol></section>")
nav = "".join(f"<a href='#{sid}'>{esc(t.split(' · ')[0])}</a>" for sid, t, _ in sections)
body = "".join(f"<section id='{sid}'><h2>{esc(t)}</h2>{c}</section>" for sid, t, c in sections)
import impl_spec  # noqa: E402  (same folder)
items_js = json.dumps([{"sec": s, "id": i, "title": t, "impl": impl_spec.SPEC.get(i, "")} for s, i, t in ITEMS])
export_head_js = json.dumps(impl_spec.GLOBAL)
sources_md_js = json.dumps("## Sources\n\n" + "\n".join(f"{n + 1}. {SOURCES[k][0]}: {SOURCES[k][1]}" for n, k in enumerate(_order)))

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Red modules → sim · plan after the testing workshop</title>
<style>
:root {{ --ink:#111; --mute:#6b6b6b; --line:#e2e2e2; --red:#A40130; --sim:#111; --game:#2d4fd8; --fb:#1f7a4d; --hold:#9a9a9a; --bg:#fbfaf7; --good:#1f7a4d; --bad:#b3261e; }}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 "Helvetica Neue", Helvetica, Arial, sans-serif; }}
nav {{ position:sticky; top:0; z-index:5; background:rgba(251,250,247,.94); backdrop-filter:blur(6px); border-bottom:1px solid var(--line); display:flex; gap:4px; padding:10px 28px; flex-wrap:wrap; }}
nav a {{ color:var(--ink); text-decoration:none; font-size:13px; padding:4px 10px; border:1px solid var(--line); border-radius:99px; background:#fff; }}
nav a:hover {{ border-color:var(--ink); }}
nav .x {{ margin-left:auto; background:var(--ink); color:#fff; border-color:var(--ink); }}
main {{ max-width:1120px; margin:0 auto; padding:36px 28px 120px; }}
h1 {{ font-size:40px; line-height:1.08; letter-spacing:-.02em; margin:0 0 10px; font-weight:700; max-width:860px; }}
h1 em {{ font-style:normal; color:var(--red); }}
.meta {{ color:var(--mute); font-size:13px; margin-bottom:26px; }}
h2 {{ font-size:24px; letter-spacing:-.01em; margin:56px 0 14px; padding-top:14px; border-top:2px solid var(--ink); }}
h3 {{ font-size:18px; margin:0; }}
h4 {{ font-size:11px; letter-spacing:.08em; text-transform:uppercase; color:var(--mute); margin:0 0 6px; }}
.lede {{ font-size:17px; max-width:820px; }}
.stats {{ display:grid; grid-template-columns:repeat(6,1fr); gap:10px; margin:22px 0 8px; }}
.stats div {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:12px 14px; }}
.stats b {{ display:block; font-size:28px; letter-spacing:-.02em; }}
.stats span {{ font-size:12px; color:var(--mute); line-height:1.3; display:block; }}
.dec li {{ margin:3px 0; }}
.item {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:20px 22px; margin:16px 0; }}
.item header {{ display:flex; align-items:center; gap:12px; flex-wrap:wrap; margin-bottom:14px; }}
.iid {{ font:600 12px/1 ui-monospace, Menlo, monospace; background:var(--ink); color:#fff; padding:5px 7px; border-radius:6px; }}
.chips {{ display:flex; gap:6px; margin-left:auto; }}
.chip {{ font-size:11px; font-weight:600; padding:3px 9px; border-radius:99px; border:1.5px solid; }}
.chip.sim {{ color:var(--sim); }} .chip.game {{ color:var(--game); }} .chip.fb {{ color:var(--fb); }} .chip.hold {{ color:var(--hold); }}
.cols {{ display:grid; grid-template-columns:1fr 1fr; gap:26px; }}
.cols p {{ margin:0 0 9px; }}
.tables {{ margin-top:12px; }}
table {{ border-collapse:collapse; width:100%; font-size:13px; }}
.mt th, .mt td, .dt th, .dt td {{ border-bottom:1px solid var(--line); padding:5px 8px 5px 0; text-align:left; vertical-align:top; }}
.mt th, .dt th {{ font-size:11px; color:var(--mute); font-weight:600; text-transform:uppercase; letter-spacing:.05em; }}
.dt {{ max-width:620px; }}
.dt caption {{ text-align:left; padding:0 0 6px; font-size:13px; }} .dt caption span {{ color:var(--mute); }}
.num {{ text-align:right !important; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.g {{ color:var(--good); font-weight:600; }} .b {{ color:var(--bad); font-weight:600; }} .n {{ color:var(--mute); }}
.u {{ color:var(--mute); font-weight:400; font-size:11px; }}
td.old {{ color:var(--red); font-family:ui-monospace, Menlo, monospace; font-size:12px; }}
.k {{ font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:.05em; padding:2px 6px; border-radius:4px; background:#eee; }}
.k.cut {{ background:#fbe3e1; color:var(--bad); }} .k.merge {{ background:#e9edfb; color:var(--game); }} .k.move {{ background:#fff2d6; color:#8a5a00; }}
.k.connect, .k.rename {{ background:#e3f3ea; color:var(--fb); }}
code {{ font:12px ui-monospace, Menlo, monospace; background:#f2f1ec; padding:1px 4px; border-radius:4px; }}
pre {{ font:12px/1.5 ui-monospace, Menlo, monospace; background:#f2f1ec; padding:10px 12px; border-radius:8px; overflow:auto; }}
.small, .note {{ font-size:13px; color:var(--mute); }}
.fbk {{ border-left:3px solid var(--fb); padding-left:10px; }}
.muted {{ color:var(--mute); }}
details {{ margin-top:12px; font-size:13px; }} summary {{ cursor:pointer; color:var(--mute); }}
.fb {{ margin-top:16px; padding-top:14px; border-top:1px dashed var(--line); display:grid; grid-template-columns:auto 1fr; gap:14px; align-items:start; }}
.choice {{ display:flex; flex-direction:column; gap:3px; font-size:13px; min-width:92px; }}
textarea {{ width:100%; min-height:58px; font:14px/1.45 inherit; font-family:inherit; border:1px solid var(--line); border-radius:8px; padding:8px 10px; resize:vertical; background:#fcfcfa; }}
textarea:focus {{ outline:2px solid var(--ink); outline-offset:-1px; }}
.item.done {{ border-color:#b9d8c6; }}
#final {{ background:var(--ink); color:#fff; border-radius:16px; padding:26px 26px 22px; margin-top:56px; }}
#final h2 {{ border:0; margin:0 0 6px; padding:0; color:#fff; }}
#final p {{ color:#cfcfcf; margin:0 0 12px; }}
#final textarea {{ min-height:140px; background:#1d1d1d; color:#fff; border-color:#333; }}
.btns {{ display:flex; gap:10px; margin-top:12px; flex-wrap:wrap; align-items:center; }}
button {{ font:600 14px inherit; font-family:inherit; padding:10px 16px; border-radius:99px; border:1px solid #fff; background:#fff; color:var(--ink); cursor:pointer; }}
button.ghost {{ background:transparent; color:#fff; }}
#status {{ font-size:13px; color:#bbb; }}
#outbox {{ margin-top:14px; }} #outbox textarea {{ min-height:260px; font:12px/1.45 ui-monospace, Menlo, monospace; }}
.steps li {{ margin:5px 0; }}
.cite {{ font-size:11px; color:var(--game); text-decoration:none; margin-left:2px; vertical-align:super; }}
.srcs li {{ margin:4px 0; font-size:13px; }} .srcs a {{ color:var(--game); }}
.chain {{ display:flex; align-items:stretch; gap:8px; margin-top:12px; flex-wrap:wrap; }}
.cb {{ flex:1; min-width:150px; border:1px solid var(--line); border-radius:10px; padding:9px 11px; font-size:12.5px; line-height:1.4; background:#fcfcfa; }}
.cb b {{ display:block; font-size:12px; margin-bottom:3px; }}
.cb.core {{ border-color:var(--ink); background:#fff; }} .cb.in {{ border-color:#b9d8c6; }} .cb.out {{ border-color:#f0c2bd; }}
.arrow {{ align-self:center; font-size:18px; color:var(--mute); }}
.tables2 {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:14px; }}
@media (max-width:860px) {{ .tables2 {{ grid-template-columns:1fr; }} }}
@media (max-width:860px) {{ .cols {{ grid-template-columns:1fr; }} .stats {{ grid-template-columns:repeat(2,1fr); }} h1 {{ font-size:30px; }} }}
</style></head><body>
<nav>{nav}<a href="#sources">Sources</a><a href="#steps">Steps</a><a class="x" href="#final">Comment + export</a></nav>
<main>
<h1>Connecting the <em>red</em> modules to the sim</h1>
<div class="meta">Draft plan · {date.today().isoformat()} · decisions from the meeting after the testing workshop · model <code>update.json</code>
(HEAD) · numbers from the editor's CES engine on a scratch copy (<code>.tmp/meeting_plan/proto.json</code>); <code>update.json</code> is unchanged</div>
<p class="lede">Each red option now either connects to a node already in the sim, merges into one that does, or is cut by the meeting.
The draft adds as little as possible: 8 switches and 10 small helper nodes. Every new module comes with a sim link, a game role and/or
feedback, and an upside and a downside. Choose agree / change / drop / later under each item, add a comment, and export at the end.
The next session implements from that file.</p>
{summary}
<h2>Meeting decisions this plan follows</h2>{decisions}
<p class="small">Chips: <span class="chip sim">Sim</span> changes values · <span class="chip game">Game / mini-game</span> spawn-map or
gameplay logic · <span class="chip fb">Feedback</span> what players see and hear · <span class="chip hold">On hold</span>.
Red monospace = the option as it is named in update.json today. Green change = better, red = worse.</p>
{body}
{sources_html}
<section id="steps"><h2>Implementation steps for the next session</h2>{steps}
<p class="small">Files: <code>handover_red_modules/build_proto.py</code> (the draft as code), <code>run_proto.js</code> (checks and scenarios),
<code>build_plan_page.py</code> (this page).</p></section>
<section id="final">
<h2>Final comment</h2>
<p>Anything not covered above: priorities, things to try first, questions for David, Christoph, Max or Kai.</p>
<textarea id="general" placeholder="General feedback for the next session…"></textarea>
<div class="btns"><button id="save">Save to project folder</button><button class="ghost" id="exp">Download .md</button>
<button class="ghost" id="copy">Copy to clipboard</button><button class="ghost" id="show">Show text</button>
<button class="ghost" id="clear">Clear</button><span id="status"></span></div>
<div id="outbox" hidden><p>Export text. Select all (⌘A) and copy (⌘C) if the buttons above do not work in this browser.</p><textarea id="outtext" readonly></textarea></div>
</section>
</main>
<script>
const ITEMS = {items_js};
const EXPORT_HEAD = {export_head_js};
const SOURCES_MD = {sources_md_js};
const KEY = 'red-modules-plan-feedback-v1';
const load = () => {{ try {{ return JSON.parse(localStorage.getItem(KEY)) || {{}}; }} catch (e) {{ return {{}}; }} }};
const state = load();
const save = () => localStorage.setItem(KEY, JSON.stringify(state));
document.querySelectorAll('.fb').forEach(box => {{
  const id = box.dataset.item, s = state[id] || {{}};
  const ta = box.querySelector('textarea');
  ta.value = s.comment || '';
  box.querySelectorAll('input[type=radio]').forEach(r => {{ if (r.value === s.decision) r.checked = true;
    r.addEventListener('change', () => {{ state[id] = {{...state[id], decision: r.value}}; save(); mark(box); }}); }});
  ta.addEventListener('input', () => {{ state[id] = {{...state[id], comment: ta.value}}; save(); mark(box); }});
  mark(box);
}});
function mark(box) {{ const s = state[box.dataset.item] || {{}}; box.closest('.item').classList.toggle('done', !!(s.decision || s.comment)); }}
const gen = document.getElementById('general');
gen.value = state.__general || '';
gen.addEventListener('input', () => {{ state.__general = gen.value; save(); }});
function build() {{
  const lines = ['# Red modules → sim: feedback + implementation spec', '', 'Source page: handover_red_modules/red_modules_plan.html', 'Exported: ' + new Date().toISOString(), '',
    'This file is self-contained: a new session can implement from it alone. Decisions and comments override the spec under each item.', '',
    EXPORT_HEAD, '', '## Items', ''];
  let sec = '';
  for (const it of ITEMS) {{
    if (it.sec !== sec) {{ sec = it.sec; lines.push('## ' + sec, ''); }}
    const s = state[it.id] || {{}};
    lines.push(`### ${{it.id}} · ${{it.title}}`, `- decision: **${{s.decision || 'no answer'}}**`);
    if (s.comment && s.comment.trim()) lines.push('- comment: ' + s.comment.trim().replace(/\\n/g, '\\n  '));
    if (it.impl) lines.push('', '**Implementation**', '', it.impl);
    lines.push('');
  }}
  lines.push('## General', '', (state.__general || '').trim() || '(none)', '');
  lines.push(SOURCES_MD, '');
  lines.push('```json', JSON.stringify({{ items: ITEMS.map(it => ({{ id: it.id, ...(state[it.id] || {{}}) }})), general: state.__general || '' }}, null, 1), '```');
  return lines.join('\\n');
}}
const status = (t, keep) => {{ const el = document.getElementById('status'); el.textContent = t; if (!keep) setTimeout(() => {{ if (el.textContent === t) el.textContent = ''; }}, 6000); }};
window.addEventListener('error', e => status('Page error: ' + e.message, true));
function showText(md) {{
  const box = document.getElementById('outbox'), ta = document.getElementById('outtext');
  ta.value = md; box.hidden = false; ta.focus(); ta.select(); box.scrollIntoView({{block: 'nearest'}});
}}
function safeBuild() {{ try {{ return build(); }} catch (e) {{ status('Could not build the export: ' + e.message, true); throw e; }} }}
document.getElementById('save').onclick = async () => {{
  const md = safeBuild();
  status('Saving…', true);
  try {{
    const r = await fetch('http://127.0.0.1:8001/save', {{ method: 'POST', headers: {{ 'Content-Type': 'text/plain;charset=utf-8' }}, body: md }});
    if (!r.ok) throw new Error('HTTP ' + r.status);
    status('Saved: ' + await r.text());
  }} catch (e) {{
    status('Save helper not reachable (' + e.message + '). Showing the text instead: copy it, or use Download.', true);
    showText(md);
  }}
}};
document.getElementById('exp').onclick = () => {{
  const md = safeBuild();
  try {{
    const url = URL.createObjectURL(new Blob([md], {{type: 'text/markdown;charset=utf-8'}}));
    const a = document.createElement('a');
    a.href = url; a.download = 'red_modules_feedback.md'; a.style.display = 'none';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    status('Download started: red_modules_feedback.md (if nothing appears, use Save or Show text)');
  }} catch (e) {{ status('Download blocked (' + e.message + '). Showing the text instead.', true); showText(md); }}
}};
document.getElementById('copy').onclick = async () => {{
  const md = safeBuild();
  try {{ await navigator.clipboard.writeText(md); status('Copied to clipboard'); }}
  catch (e) {{
    showText(md);
    try {{ document.execCommand('copy') ? status('Copied to clipboard') : status('Copy blocked: the text is shown below, copy it by hand', true); }}
    catch (e2) {{ status('Copy blocked: the text is shown below, copy it by hand', true); }}
  }}
}};
document.getElementById('show').onclick = () => showText(safeBuild());
document.getElementById('clear').onclick = () => {{ if (!confirm('Clear all answers and comments on this page?')) return; localStorage.removeItem(KEY); location.reload(); }};
</script>
</body></html>"""

out = HERE / "red_modules_plan.html"
out.write_text(page)
print(f"wrote {out.relative_to(ROOT)}: {len(ITEMS)} items, {n_red_inst} red slots ({len(red_unique)} labels)")
print("red by SP:", {k: len(v) for k, v in red_by_sp.items()})
