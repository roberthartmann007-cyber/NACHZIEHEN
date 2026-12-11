// Checks for the red modules change (apply_red_modules.py) on the editor's CES engine.
// OLD = archive/update_before-red-modules.json (start values re-pinned, nothing connected), NEW = update.json.
// Writes handover_red_modules/results.json (scenarios + side-effect sweep).
// usage: node handover_red_modules/check_red_modules.js
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'BCC_Editor_BCC (1).html'), 'utf8');
const mod = { exports: {} };
new Function('module', 'globalThis', html.slice(html.indexOf('/*CES-ENGINE-BEGIN*/'), html.indexOf('/*CES-ENGINE-END*/')))(mod, {});
const CES = mod.exports;
const load = f => { const p = JSON.parse(fs.readFileSync(f, 'utf8')); return { p, raw: { nodes: p.nodes, edge_heuristics: p.edge_heuristics, system_rules: p.system_rules } }; };
const OLD = load(path.join(root, 'archive', 'update_before-red-modules.json'));
const NEW = load(path.join(root, 'update.json'));
const NODES = Object.fromEntries(NEW.p.nodes.map(n => [n.id, n]));

let fails = 0;
const out = { checks: [], scenarios: {}, sweep: {} };
const check = (ok, label, detail = '') => { out.checks.push({ ok, label, detail }); if (!ok) fails++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${detail !== '' ? ' — ' + detail : ''}`); };
const run = (m, ov = {}) => { const r = CES.solveRaw(m.raw, { overrides: ov }); if (!r.ok) throw new Error(r.error); return r; };
const near = (a, b, tol) => Math.abs(a - b) <= tol;

const SWITCHES = { public_wifi: 0, parcel_station: 0, roof_a: 0, roof_b: 0, local_work: 0, mobility_hub: 0, car_park_floors: 0, high_rise: 0, lot_use: 0 };
const HELPERS = ['roofs_extended', 'roofs_green', 'roofs_garden', 'roofs_solar', 'local_solar_kwh_day', 'new_residents', 'district_scale',
  'new_trips_h', 'local_capture', 'service_vehicle_delta', 'rain_retention', 'second_row_blocking'];

// ------------------------------------------------------------ 1. start state
console.log('\n# start state');
const AGREED = { school: 0, park: 0, protected_intersection: 0, local_services: 1, ...SWITCHES };
const drift = Object.entries(AGREED).filter(([k, v]) => !NODES[k] || NODES[k].value !== v || NODES[k].baseline_value !== v).map(([k]) => k);
check(!drift.length, 'agreed start values (I0) and every new switch at 0 in value and baseline_value', drift.join(', '));
check(NODES.district_scale && NODES.district_scale.value === 8 && NODES.district_scale.baseline_value === 8, 'district_scale = 8 (decision I8)');
const missing = HELPERS.filter(h => !NODES[h]);
check(!missing.length, `all ${Object.keys(SWITCHES).length} switches and ${HELPERS.length} helper nodes exist`, missing.join(', '));
const undocumented = [...Object.keys(SWITCHES), ...HELPERS].filter(k => !(NODES[k].notes || '').startsWith('2026-12-11 (red modules): NEW.'));
check(!undocumented.length, 'every new node carries a dated note', undocumented.join(', '));
const newEdges = Object.entries(NEW.p.edge_heuristics).filter(([k]) => !(k in OLD.p.edge_heuristics));
check(newEdges.every(([, e]) => (e.notes || '').startsWith('2026-12-11 (red modules)')), `every new edge (${newEdges.length}) carries a dated note`);

// Scenes with the kerb full and no E-W bike or bus lane. A bike or bus lane moves values on purpose
// (vans stand in it, D1); that is reported below as an intended change.
const scenes = [{}, { speed_limit: 1 }, { extreme_summer_heat: 1, neutral_weather: 0 }, { rain: 1 }, { cafe: 1, urban_furniture: 4 },
  { car_lanes_spawn_2: 1 }, { middle_part_covered_trees: 1 }, { ev_charger: 1 }, { green_facades: 1, blue_infrastructure: 2 },
  { bike_lanes_spawn_4: 1, car_lanes_spawn_4: 1 }, { ns_outer_parking_spawn_4: 0 }];
const moved = new Set();
for (const s of scenes) {
  const a = run(OLD, s).values, b = run(NEW, s).values;
  for (const [k, v] of a) if (Math.abs(v - b.get(k)) > 1e-6) moved.add(k);
}
check(!moved.size, `new switches off, kerb full: every existing node unchanged in ${scenes.length} scenes`, [...moved].join(', '));
for (const [lab, ov] of [['E-W bus lane on 2/7', { bus_lanes_spawn_2: 1, car_lanes_spawn_2: 1 }], ['painted E-W bike lane on 1/8', { bike_lanes_spawn_2: 1 }], ['carsharing (4/5 emptied, kerb occupancy 0.91)', { carsharing: 1 }]]) {
  const h = m => run(m, ov).values.get('health_index') - run(m).values.get('health_index');
  out.checks.push({ ok: true, label: `intended change: ${lab}`, detail: `health gain ${h(OLD).toFixed(2)} → ${h(NEW).toFixed(2)}` });
  console.log(`NOTE  intended change (D1: vans in the new lane / kerb pressure): ${lab}: health gain ${h(OLD).toFixed(2)} → ${h(NEW).toFixed(2)}`);
}
const r0 = run(NEW);
check(near(r0.values.get('second_row_blocking'), 1, 1e-9), 'second_row_blocking = 1.00 today', r0.values.get('second_row_blocking').toFixed(3));

// ------------------------------------------------------------ 2. graph and formulas
console.log('\n# graph');
const ids = new Set([...NEW.p.nodes.map(x => x.id), 'base', 'baseline', 'y', 'x', 'aggregate', 'computed']);
const bad = NEW.p.nodes.filter(n => n.node_formula?.enabled && !CES.validateExpression(n.node_formula.expression, false, ids).ok).map(n => n.id);
check(!bad.length, 'every node formula compiles in the game parser', bad.join(', '));
const badE = Object.entries(NEW.p.edge_heuristics).filter(([, e]) => e.formula?.type === 'equation' && !CES.validateExpression(e.formula.expression, true, ids).ok).map(([k]) => k);
check(!badE.length, 'every edge equation compiles', badE.join(', '));
const asym = [];
for (const n of NEW.p.nodes) {
  for (const d of n.influences) if (!NODES[d] || !NODES[d].influenced_by.includes(n.id)) asym.push(`${n.id}->${d}`);
  for (const s of n.influenced_by) if (!NODES[s] || !NODES[s].influences.includes(n.id)) asym.push(`${s}->${n.id}`);
}
check(!asym.length, 'influences / influenced_by in step on both ends of every link', asym.join(', '));
const noEdge = [];
for (const n of NEW.p.nodes) for (const s of n.influenced_by) if (!NEW.p.edge_heuristics[`${s}->${n.id}`]) noEdge.push(`${s}->${n.id}`);
const noEdgeOld = new Set(); for (const n of OLD.p.nodes) for (const s of n.influenced_by) if (!OLD.p.edge_heuristics[`${s}->${n.id}`]) noEdgeOld.add(`${s}->${n.id}`);
check(noEdge.every(k => noEdgeOld.has(k)), 'every new link has an edge entry', noEdge.filter(k => !noEdgeOld.has(k)).join(', '));
// every node id a changed/new formula reads is a parent (so the game orders it and the editor draws it)
const unlinked = [];
for (const n of NEW.p.nodes) {
  const was = OLD.p.nodes.find(o => o.id === n.id);
  const e = n.node_formula?.enabled ? n.node_formula.expression : '';
  if (!e || (was && was.node_formula?.expression === e)) continue;
  const before = new Set((was?.node_formula?.expression || '').match(/[A-Za-z_][A-Za-z0-9_]*/g) || []);
  for (const t of new Set(e.match(/[A-Za-z_][A-Za-z0-9_]*/g))) if (NODES[t] && t !== n.id && !before.has(t) && !n.influenced_by.includes(t)) unlinked.push(`${t}->${n.id}`);
}
check(!unlinked.length, 'every node a formula newly reads is linked as a parent', unlinked.join(', '));
const orphanLinks = Object.keys(NEW.p.edge_heuristics).filter(k => { const [s, d] = k.split('->'); return !NODES[s] || !NODES[d]; });
const orphanOld = Object.keys(OLD.p.edge_heuristics).filter(k => { const [s, d] = k.split('->'); return !OLD.p.nodes.some(n => n.id === s) || !OLD.p.nodes.some(n => n.id === d); });
check(orphanLinks.length === orphanOld.length, 'no new edge entry points at a missing node', orphanLinks.filter(k => !orphanOld.includes(k)).join(', '));

// ------------------------------------------------------------ 3. spawn map
console.log('\n# spawn map');
const sp = NEW.p.spawn, E = sp.elements, O = sp.options, P = sp.points;
const probs = [];
for (const [eid, e] of Object.entries(E)) {
  for (const oid of e.options) { if (!O[oid]) probs.push(`${eid} lists missing option ${oid}`); else if (O[oid].elemId !== eid) probs.push(`${oid}.elemId ≠ ${eid}`); }
  const labels = e.options.filter(o => O[o]).map(o => O[o].label);
  if (e.startingState && !labels.includes(e.startingState)) probs.push(`${eid} startingState '${e.startingState}' is not an option`);
  for (const r of e.requires || []) {
    if (!E[r.elem]) probs.push(`${eid} requires missing element ${r.elem}`);
    for (const o of r.any_of) if (!O[o] || O[o].elemId !== r.elem) probs.push(`${eid} requires ${o}, not an option of ${r.elem}`);
  }
  const inPoint = Object.values(P).some(p => p.elemIds.includes(eid));
  const unlocked = Object.values(O).some(o => o.unlockedElemId === eid);
  if (!inPoint && !unlocked) probs.push(`${eid} is reachable from no spawn point`);
}
for (const [oid, o] of Object.entries(O)) {
  if (!E[o.elemId] || !E[o.elemId].options.includes(oid)) probs.push(`option ${oid} not listed in its element ${o.elemId}`);
  if (o.node_id && !NODES[o.node_id]) probs.push(`${oid} node_id ${o.node_id} missing`);
  for (const f of o.effects || []) if (!NODES[f.node_id]) probs.push(`${oid} effect on missing node ${f.node_id}`);
  if (o.unlockedElemId && !E[o.unlockedElemId]) probs.push(`${oid} unlocks missing ${o.unlockedElemId}`);
}
for (const p of Object.values(P)) for (const e of p.elemIds) if (!E[e]) probs.push(`point ${p.id} lists missing element ${e}`);
const maxId = Math.max(...[...Object.keys(E), ...Object.keys(O), ...Object.keys(P)].map(k => +k.replace('id_', '')).filter(Number.isFinite));
if (+sp.uid < maxId) probs.push(`spawn.uid ${sp.uid} < highest id ${maxId}`);
check(!probs.length, 'spawn map is consistent (options, elements, requires, starting states, uid)', probs.join('; '));
const red = Object.entries(O).filter(([, o]) => !(o.node_id && NODES[o.node_id]) && !(o.effects && o.effects.length));
const redOutside = red.filter(([, o]) => E[o.elemId].spawnPointId !== 'id_379');
check(!redOutside.length, `red (cosmetic) options only at SP 7 (${red.length} red in total)`, redOutside.map(([k, o]) => `${k} '${o.label}'`).join(', '));
// stack chain: floor n requires floor n-1, high-rise requires floor 5
const floors = Object.values(E).filter(e => /^stack floor \d$/.test(e.name)).sort((a, b) => a.name.localeCompare(b.name));
const chainOk = floors.length === 5 && floors.every((f, i) => i === 0 ? !f.requires : f.requires?.[0]?.elem === floors[i - 1].id);
const hr = Object.values(E).find(e => e.name.startsWith('high-rise'));
check(chainOk && hr?.requires?.[0]?.elem === floors[4]?.id, 'SP 6: five chained floors and the high-rise on floor 5');
const lot = E.id_396;
check(lot.startingState === 'club / bar' && lot.options.every(o => O[o].effects?.some(f => f.node_id === 'park')), 'SP 9: club at the start; every lot option sets park');

// ------------------------------------------------------------ 4. scenarios (numbers for the handover)
console.log('\n# scenarios');
const KEYS = ['effective_trip_demand', 'amount_of_cars', 'displaced_cars', 'noise_level', 'no2', 'pm25', 'temperature', 'health_index',
  'public_space_quality', 'space_activity_index', 'number_of_pedestrians', 'visual_greenery_index', 'greenery', 'parallel_parking',
  'parking_occupancy', 'car_share', 'bike_share', 'bus_share', 'new_typologies', 'new_residents', 'new_trips_h', 'local_capture',
  'rain_retention', 'service_vehicle_delta', 'second_row_blocking', 'mob_attract_bikes', 'mob_attract_bus', 'traffic_accidents', 'local_solar_kwh_day'];
const pick = r => Object.fromEntries(KEYS.map(k => [k, +r.values.get(k)]));
const WORKING = { bike_lanes_spawn_2: 1, bus_lanes_spawn_2: 1, car_lanes_spawn_2: 1 };
const S = (id, label, ov0, ov1) => {
  const a = run(NEW, ov0), b = run(NEW, { ...ov0, ...ov1 });
  out.scenarios[id] = { label, base: ov0, change: ov1, before: pick(a), after: pick(b), passes: b.passes, converged: b.converged, outOfRange: b.outOfRange.map(o => o.id) };
  return out.scenarios[id];
};
const d = (s, k) => s.after[k] - s.before[k];
const AF = { ns_outer_parking_spawn_4: 0 };
const FIVE = { school: 1, sport_facility: 1, local_work: 2, mobility_hub: 1 }; // kita, sport, co-work, makers, hub
let s;
s = S('wifi', 'Wi-Fi + charging station on the freed a/f strip', AF, { public_wifi: 1 });
check(near(s.after.space_activity_index, 11.3, 0.05) && near(d(s, 'health_index'), 0.14, 0.02), 'I1 Wi-Fi: space activity 11.3, health +0.14 (plan)', `${s.after.space_activity_index.toFixed(1)}, ${d(s, 'health_index').toFixed(2)}`);
s = S('parcel', 'Parcel station + loading bay, street today', {}, { ...AF, parcel_station: 1 });
check(near(d(s, 'health_index'), 0.92, 0.02) && near(s.after.second_row_blocking, 0.70, 0.005), 'I2 parcel station: health +0.92, index 0.70 (plan)', `${d(s, 'health_index').toFixed(2)}, ${s.after.second_row_blocking.toFixed(2)}`);
s = S('hub_only', 'Mobility hub floor alone (micro-hub, no parking), street today', {}, { mobility_hub: 1 });
check(s.after.parallel_parking === s.before.parallel_parking && near(s.after.second_row_blocking, 0.55, 0.005) && near(d(s, 'service_vehicle_delta'), -12, 1e-9),
  'I7 change: hub alone has parcel effects only (no spaces; index 0.55; −12 vans/h)', `health ${d(s, 'health_index').toFixed(2)}`);
s = S('carpark_only', 'One car-park floor alone, street today', {}, { car_park_floors: 1 });
check(d(s, 'parallel_parking') === 25 && s.after.service_vehicle_delta === 0, 'I7 change: car-park floor alone adds 25 spaces and no parcel effect',
  `index ${s.after.second_row_blocking.toFixed(2)}, cars ${d(s, 'amount_of_cars').toFixed(0)}/h`);
s = S('hub_plus_park', 'Mobility hub + car-park floor in the stack', {}, { mobility_hub: 1, car_park_floors: 1 });
check(near(s.after.second_row_blocking, 0.48, 0.01), 'I7: hub + car park together reproduce the draft hub (index ≈ 0.48)', s.after.second_row_blocking.toFixed(3));
S('kerb_only', 'Kerb 1/8 turned into the sidewalk extension, no car park', {}, { sidewalk_extension_spawn_2: 1 });
s = S('carpark_kerb', 'Car-park floor on top of the kerb extension', { sidewalk_extension_spawn_2: 1 }, { car_park_floors: 1 });
check(near(d(s, 'amount_of_cars'), 180, 15), 'I7: the car park keeps about 180 cars/h on the street after the kerb extension (draft hub incl. micro-hub: 201)', d(s, 'amount_of_cars').toFixed(0));
s = S('logi_today', 'Parcel station + micro-hub, street today', {}, { ...AF, parcel_station: 1, mobility_hub: 1 });
check(near(s.after.second_row_blocking, 0.385, 0.01), 'D1: parcel + micro-hub on today\'s street lower the index to about 0.39 (draft 0.34 included 25 hub spaces)', `${s.after.second_row_blocking.toFixed(2)}, health ${d(s, 'health_index').toFixed(2)}`);
s = S('bike_paint', 'Painted bike lane on 1/8 (vans in the lane)', {}, { bike_lanes_spawn_2: 1 });
check(near(s.after.second_row_blocking, 1.27, 0.01), 'D1: a painted bike lane on 1/8 raises the index to about 1.27 (plan)', s.after.second_row_blocking.toFixed(2));
S('bike_prot', 'Protected bike lane (protection 4)', { bike_lanes_spawn_2: 1 }, { bike_lane_protection: 4 });
S('logi_working', 'Logistics on the working street', WORKING, { ...AF, parcel_station: 1, mobility_hub: 1 });
const ROOF = ['normal roof', 'solar on old roof', 'extension', 'extension + green roof', 'extension + solar', 'rooftop garden'];
ROOF.forEach((l, k) => S('roof_' + k, `Both roof sets: ${l}`, {}, { roof_a: k, roof_b: k }));
ROOF.forEach((l, k) => S('roofheat_' + k, `Both roof sets: ${l} (45 °C day)`, { extreme_summer_heat: 1, neutral_weather: 0 }, { roof_a: k, roof_b: k }));
s = S('roof_mix', 'Set A extension + green, set B rooftop garden', {}, { roof_a: 3, roof_b: 5 });
check(s.after.new_residents === 27 && near(s.after.rain_retention, 12.7, 0.05) && near(d(s, 'temperature'), -0.19, 0.005),
  'I3: roof sets A = 3, B = 5 → 27 residents, rain held 12.7 %, −0.19 °C (plan)', `trips ${s.after.new_trips_h.toFixed(0)}/h at ×8`);
check(near(out.scenarios.roof_1.after.local_solar_kwh_day, 271, 1) && out.scenarios.roof_1.after.health_index === out.scenarios.roof_1.before.health_index,
  'I4: five solar roofs show about 271 kWh/day and change nothing else', out.scenarios.roof_1.after.local_solar_kwh_day.toFixed(0));
S('kita', 'Stack: kindergarten floor', {}, { school: 1 });
s = S('kita2', 'Stack: a second kindergarten floor', { school: 1 }, { school: 2 });
check(near(d(s, 'health_index'), 0, 1e-9), 'I6: a second kindergarten floor adds nothing');
s = S('retail', 'Stack: retail floor (local_services already 1)', {}, { local_services: 2, supermarket: 2 });
check(near(d(s, 'health_index'), 0, 1e-9), 'I6: retail and supermarket floors are look-only (both exist today)');
S('cowork', 'Stack: co-working floor', {}, { local_work: 1 });
S('stack5', 'Stack: 5 public floors (kita, sport, co-work, makers, hub)', {}, FIVE);
for (const ctx of ['today', 'working']) {
  const base = ctx === 'today' ? FIVE : { ...WORKING, ...FIVE };
  for (const ds of [1, 8]) S(`tower_${ctx}_ds${ds}`, `High-rise on the 5 floors (${ctx} street), district ×${ds}`, { ...base, district_scale: ds }, { high_rise: 1 });
}
s = out.scenarios.tower_working_ds8;
const jump = d(s, 'displaced_cars') / s.before.displaced_cars;
check(jump > 0.10, 'I8: at ×8 the tower raises displaced cars by more than 10 %, so the game message fires', `${(100 * jump).toFixed(1)} %`);
out.counter = [];
for (const ds of [1, 8]) for (let n = 0; n <= 3; n++) {
  const v = pick(run(NEW, { ...WORKING, ...Object.assign({}, ...[{ school: 1 }, { sport_facility: 1 }, { local_work: 1 }].slice(0, n)), high_rise: 1, district_scale: ds }));
  out.counter.push({ ds, purposes: ['none', 'kindergarten', '+ sport', '+ co-working'][n], capture: v.local_capture, added: v.new_trips_h * (1 - v.local_capture),
    walked: v.new_trips_h * v.local_capture, cars: v.amount_of_cars, displaced: v.displaced_cars, health: v.health_index });
}
const LOT = ['club (start)', 'social housing', 'luxury housing', 'hotel / short-term apartments', 'playground'];
LOT.forEach((l, k) => S('lot_' + k, `SP 9 lot: ${l}`, {}, k === 4 ? { lot_use: 4, park: 1 } : { lot_use: k }));
s = out.scenarios.lot_4;
check(near(s.after.greenery, 5.22, 0.01) && near(s.after.rain_retention, 4.65, 0.05), 'I10: playground adds 5.22 % canopy and 4.7 % rain held (plan)');
s = S('all', 'All modules at once (working street)', WORKING, { ...AF, public_wifi: 1, parcel_station: 1, roof_a: 3, roof_b: 5, ...FIVE, car_park_floors: 0, high_rise: 1, lot_use: 1 });
s = S('all_max', 'Everything maxed, street today', {}, { ...AF, public_wifi: 1, parcel_station: 1, roof_a: 4, roof_b: 2, school: 1, sport_facility: 1, local_work: 1, mobility_hub: 1, car_park_floors: 1, high_rise: 1, lot_use: 3 });
const NOCAR = { car_lanes_spawn_2: 0, bus_lanes_spawn_2: 1, bike_lanes_spawn_2: 1, tram_line_center: 1, carsharing: 1, car_lanes_spawn_4: 0, bike_lanes_spawn_4: 1, bus_lanes_spawn_4: 1 };
s = S('nocar_hotel', 'Hotel on lot B, street with no car lanes', NOCAR, { lot_use: 3, ...AF, parcel_station: 1 });
check(s.after.amount_of_cars === 0 && s.after.traffic_accidents === 0 && s.after.noise_level === s.before.noise_level,
  'car-free street: hotel taxis and vans add no cars, accidents stay 0, no honking', `cars ${s.after.amount_of_cars}, accidents ${s.after.traffic_accidents.toFixed(2)}`);
const conv = Object.values(out.scenarios).filter(x => !x.converged || x.passes > CES.MAX_PASSES).map(x => x.label);
check(!conv.length, `every scenario settles within the game's ${CES.MAX_PASSES} passes`, conv.join(', ') || `max ${Math.max(...Object.values(out.scenarios).map(x => x.passes))}`);

// ------------------------------------------------------------ 5. side-effect sweep
console.log('\n# side-effect sweep');
let seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const ri = n => Math.floor(rnd() * (n + 1));
const STREET = () => {
  const lane18 = ri(2); // 0 parking, 1 extension, 2 bike lane
  const o = { sidewalk_extension_spawn_2: lane18 === 1 ? 1 : 0, bike_lanes_spawn_2: lane18 === 2 ? 1 : 0, bus_lanes_spawn_2: ri(1), ns_outer_parking_spawn_4: ri(1),
    speed_limit: ri(1), bike_lane_protection: ri(4), carsharing: ri(1), tram_line_center: 0, middle_part_covered_trees: ri(1), cafe: ri(1), urban_furniture: ri(6),
    blue_infrastructure: ri(2), bike_lanes_spawn_4: ri(1), ev_charger: ri(1), green_facades: ri(1), rain: rnd() < 0.2 ? 1 : 0 };
  o.car_lanes_spawn_2 = 2 - o.bus_lanes_spawn_2; o.car_lanes_spawn_4 = 2 - o.bike_lanes_spawn_4;
  if (rnd() < 0.2) Object.assign(o, { extreme_summer_heat: 1, neutral_weather: 0 });
  return o;
};
const MODS = () => {
  const af = ri(1) === 0;
  const floors = ri(5), pool = ['school', 'sport_facility', 'local_work', 'local_work', 'mobility_hub', 'car_park_floors', 'local_services', 'supermarket'];
  const o = { public_wifi: af ? ri(1) : 0, parcel_station: af ? ri(1) : 0, roof_a: ri(5), roof_b: ri(5), high_rise: 0, lot_use: ri(4), local_work: 0, mobility_hub: 0, car_park_floors: 0 };
  if (af) o.ns_outer_parking_spawn_4 = 0;
  for (let f = 0; f < floors; f++) { const k = pool[ri(pool.length - 1)]; o[k] = (o[k] || 0) + 1; }
  if (floors === 5) o.high_rise = ri(1);
  o.park = o.lot_use === 4 ? 1 : 0;
  return o;
};
const WATCH = ['health_index', 'amount_of_cars', 'displaced_cars', 'public_space_quality', 'no2', 'traffic_accidents', 'number_of_pedestrians', 'car_share'];
const issues = { nonconv: 0, nan: [], range: {}, rangeOld: {}, bounds: [] }, stats = {};
const N = 1500;
for (let i = 0; i < N; i++) {
  const st = STREET(), md = MODS();
  const r = run(NEW, { ...st, ...md });
  if (!r.converged || r.passes > CES.MAX_PASSES) issues.nonconv++;
  for (const [k, v] of r.values) if (!Number.isFinite(v)) issues.nan.push(k);
  for (const o of r.outOfRange) if (NODES[o.id].type !== 'active') issues.range[o.id] = (issues.range[o.id] || 0) + 1;
  const v = k => r.values.get(k);
  if (v('second_row_blocking') < 0.19 || v('second_row_blocking') > 1.5) issues.bounds.push(['second_row_blocking', v('second_row_blocking')]);
  if (v('rain_retention') > 100 || v('rain_retention') < 0) issues.bounds.push(['rain_retention', v('rain_retention')]);
  if (v('local_capture') > 0.5) issues.bounds.push(['local_capture', v('local_capture')]);
  if (v('amount_of_cars') < 0 || v('parking_occupancy') <= 0) issues.bounds.push(['cars/occupancy', v('amount_of_cars')]);
  // one-at-a-time module effects from this random state
  const o0 = run(OLD, st);
  for (const o of o0.outOfRange) if (NODES[o.id].type !== 'active') issues.rangeOld[o.id] = (issues.rangeOld[o.id] || 0) + 1;
  // each module from its off state (code 0 / one more floor), everything else as in this random state
  for (const [mk, mv] of [['public_wifi', 1], ['parcel_station', 1], ['mobility_hub', 1], ['car_park_floors', 1], ['roof_a', 2], ['roof_a', 3], ['roof_a', 5], ['lot_use', 1], ['lot_use', 2], ['lot_use', 3], ['lot_use', 4], ['high_rise', 1]]) {
    if ((mk === 'public_wifi' || mk === 'parcel_station') && md.ns_outer_parking_spawn_4 !== 0) continue;
    if (mk === 'high_rise' && md.high_rise !== 0) continue;
    const off = { ...st, ...md }, on = { ...st, ...md };
    if (mk === 'mobility_hub' || mk === 'car_park_floors') on[mk] = (md[mk] || 0) + 1;
    else { off[mk] = 0; on[mk] = mv; }
    if (mk === 'lot_use') { off.park = 0; on.park = mv === 4 ? 1 : 0; }
    const a = mk === 'mobility_hub' || mk === 'car_park_floors' || mk === 'high_rise' ? r : run(NEW, off);
    const b = run(NEW, on), key = `${mk}=${mv}`;
    stats[key] = stats[key] || Object.fromEntries(WATCH.map(w => [w, { min: Infinity, max: -Infinity, n: 0 }]));
    for (const w of WATCH) { const dv = b.values.get(w) - a.values.get(w); const x = stats[key][w]; x.min = Math.min(x.min, dv); x.max = Math.max(x.max, dv); x.n++; }
  }
}
check(!issues.nonconv, `sweep: ${N} random streets × module mixes all settle within ${CES.MAX_PASSES} passes`, issues.nonconv);
check(!issues.nan.length, 'sweep: no NaN or infinite value', [...new Set(issues.nan)].join(', '));
check(!issues.bounds.length, 'sweep: second-row index, rain retention, local capture, cars stay inside their bounds', JSON.stringify(issues.bounds.slice(0, 5)));
const rangeNew = Object.entries(issues.range).filter(([k]) => HELPERS.includes(k) || ['space_activity_index', 'parallel_parking', 'greenery'].includes(k));
check(!rangeNew.length, 'sweep: no new or changed node leaves its declared min/max', rangeNew.map(([k, n]) => `${k} ×${n}`).join(', '));
const rangeWorse = Object.entries(issues.range).filter(([k, n]) => !issues.rangeOld[k]).map(([k, n]) => `${k} ×${n}`);
console.log('NOTE  out of declared range with the modules but never on the same streets without them:', rangeWorse.join(', ') || 'none');
out.sweep = { N, outOfRange: issues.range, outOfRangeOld: issues.rangeOld, moduleEffects: stats };
console.log('\none-at-a-time module effects across the sweep (min … max change):');
for (const [k, ws] of Object.entries(stats)) console.log(`  ${k.padEnd(18)} ` + WATCH.map(w => `${w.replace('_index', '').replace('number_of_', '')} ${ws[w].min.toFixed(2)}…${ws[w].max.toFixed(2)}`).join(' | '));
console.log('out of declared range in the sweep, with modules:', JSON.stringify(issues.range));
console.log('out of declared range on the same streets, old file :', JSON.stringify(issues.rangeOld));

fs.writeFileSync(path.join(__dirname, 'results.json'), JSON.stringify(out, null, 1));
console.log(`\n${fails ? fails + ' check(s) failed' : 'all checks pass'} · wrote handover_red_modules/results.json`);
process.exitCode = fails ? 1 : 0;
