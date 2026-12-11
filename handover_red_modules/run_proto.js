// Runs the red-module prototype (.tmp/meeting_plan/proto.json) through the editor's CES engine
// and writes the scenario results the plan page shows. Read-only on update.json.
// usage: node handover_red_modules/run_proto.js
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'BCC_Editor_BCC (1).html'), 'utf8');
const mod = { exports: {} };
new Function('module', 'globalThis', html.slice(html.indexOf('/*CES-ENGINE-BEGIN*/'), html.indexOf('/*CES-ENGINE-END*/')))(mod, {});
const CES = mod.exports;
const load = f => { const p = JSON.parse(fs.readFileSync(f, 'utf8')); return { p, raw: { nodes: p.nodes, edge_heuristics: p.edge_heuristics, system_rules: p.system_rules } }; };
const OLD = load(path.join(root, 'update.json'));
const NEW = load(path.join(root, '.tmp', 'meeting_plan', 'proto.json'));

// Agreed start (set_start_state.py). Four values drifted in commit 72d4a20; pin them here.
const START = { protected_intersection: 0, school: 0, park: 0, local_services: 1 };
// A street that already works: bike lane on 1/8, bus lane on 2/7, one car lane (E-W).
const WORKING = { bike_lanes_spawn_2: 1, bus_lanes_spawn_2: 1, car_lanes_spawn_2: 1 };

const run = (m, ov) => { const r = CES.solveRaw(m.raw, { overrides: { ...START, ...ov } }); if (!r.ok) throw new Error(r.error); return r; };
const KEYS = ['effective_trip_demand', 'amount_of_cars', 'displaced_cars', 'noise_level', 'no2', 'pm25', 'temperature',
  'health_index', 'public_space_quality', 'space_activity_index', 'destination_density_index', 'number_of_pedestrians',
  'visual_greenery_index', 'greenery', 'parallel_parking', 'parking_occupancy', 'car_share', 'new_typologies',
  'new_residents', 'new_trips_h', 'local_capture', 'rain_retention', 'service_vehicle_delta', 'second_row_blocking', 'mob_attract_bikes', 'mob_attract_bus', 'bike_share', 'bus_share', 'traffic_accidents', 'pm25'];
const pick = r => Object.fromEntries(KEYS.map(k => [k, r.values.has(k) ? +r.values.get(k) : null]));

const out = { checks: [], scenarios: {} };
const check = (ok, label, detail = '') => { out.checks.push({ ok, label, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${detail ? ' — ' + detail : ''}`); };

// 1. start unchanged: every old node, several scenes
// Scenes where the kerb stays full (parking occupancy 0.95). Freeing kerb space moves values on
// purpose (vans then stop in the lanes), so those scenes are reported in the second-row section.
const scenes = [{}, { speed_limit: 1 }, { extreme_summer_heat: 1, neutral_weather: 0 }, { rain: 1 }, { cafe: 1, urban_furniture: 4 }, { car_lanes_spawn_2: 1 }];
const moved = new Set();
for (const s of scenes) {
  const a = run(OLD, s).values, b = run(NEW, s).values;
  for (const [k, v] of a) if (Math.abs(v - b.get(k)) > 1e-6) moved.add(k);
}
check(!moved.size, 'all new switches off, kerb full: every existing node unchanged in 6 scenes', [...moved].join(', '));
const bad = NEW.p.nodes.filter(n => n.node_formula?.enabled && !CES.validateExpression(n.node_formula.expression, false,
  new Set([...NEW.p.nodes.map(x => x.id), 'base', 'baseline', 'y', 'x', 'aggregate', 'computed'])).ok).map(n => n.id);
check(!bad.length, 'every node formula compiles in the game parser', bad.join(', '));

// 2. scenarios, each against its context baseline
const S = (id, label, ov, ctx = 'today') => {
  const base = ctx === 'today' ? {} : WORKING;
  const r0 = run(NEW, base), r1 = run(NEW, { ...base, ...ov });
  out.scenarios[id] = { label, ctx, ov, before: pick(r0), after: pick(r1), passes: r1.passes, converged: r1.converged };
};
// second-row delivery: compare any two runs
const S2 = (id, label, m0, ov0, m1, ov1, note) => {
  const r0 = run(m0, ov0), r1 = run(m1, ov1);
  out.scenarios[id] = { label, ctx: note, ov: ov1, before: pick(r0), after: pick(r1), passes: r1.passes, converged: r1.converged };
};
const LOGI = { ns_outer_parking_spawn_4: 0, parcel_station: 1, mobility_hub: 1 };
const BIKE = { bike_lanes_spawn_2: 1 }, BUS = { bus_lanes_spawn_2: 1 };
S2('sr_today_logi', 'Parcel station + loading bay and micro-hub, street today', NEW, {}, NEW, LOGI, 'street today');
S2('sr_today_parcel', 'Parcel station + loading bay, street today', NEW, {}, NEW, { ns_outer_parking_spawn_4: 0, parcel_station: 1 }, 'street today');
S2('sr_bike_paint', 'Painted bike lane on 1/8: what the vans in it cost', OLD, BIKE, NEW, BIKE, 'the same bike lane without the second-row link');
S2('sr_bike_old', 'Painted bike lane on 1/8, today\'s model', OLD, {}, OLD, BIKE, 'street today');
S2('sr_bike_new', 'Painted bike lane on 1/8, with second-row delivery', NEW, {}, NEW, BIKE, 'street today');
S2('sr_bike_logi', 'Painted bike lane + parcel station + micro-hub', NEW, {}, NEW, { ...BIKE, ...LOGI }, 'street today');
S2('sr_bike_logi_vs', 'Adding the logistics to the painted bike lane', NEW, BIKE, NEW, { ...BIKE, ...LOGI }, 'the painted bike lane with today\'s deliveries');
S2('sr_bike_prot', 'Protected bike lane (protection 4), no logistics', NEW, BIKE, NEW, { ...BIKE, bike_lane_protection: 4 }, 'the painted bike lane');
S2('sr_bus_new', 'Bus lane on 2/7 + logistics', NEW, BUS, NEW, { ...BUS, ...LOGI }, 'the bus lane with today\'s deliveries');
S2('sr_working_logi', 'Logistics on the working street', NEW, WORKING, NEW, { ...WORKING, ...LOGI }, 'the working street with today\'s deliveries');
S('wifi', 'Wi-Fi + charging station on the freed a/f strip', { ns_outer_parking_spawn_4: 0, public_wifi: 1 });
S('strip_only', 'a/f strip freed, nothing placed', { ns_outer_parking_spawn_4: 0 });
S('parcel', 'Parcel station on the freed a/f strip', { ns_outer_parking_spawn_4: 0, parcel_station: 1 });
const ROOF = ['normal roof', 'solar on old roof', 'extension', 'extension + green roof', 'extension + solar', 'rooftop garden'];
ROOF.forEach((l, k) => S('roof_' + k, `Both roof sets: ${l}`, { roof_a: k, roof_b: k }));
ROOF.forEach((l, k) => S('roofheat_' + k, `Both roof sets: ${l} (45 °C day)`, { roof_a: k, roof_b: k, extreme_summer_heat: 1, neutral_weather: 0 }));
S('roof_mix', 'Set A extension + green, set B rooftop garden', { roof_a: 3, roof_b: 5 });
S('kita', 'Stack: kindergarten floor', { school: 1 });
S('sport', 'Stack: sport floor', { sport_facility: 1 });
S('cowork', 'Stack: co-working floor', { local_work: 1 });
S('hub1', 'Stack: one mobility hub floor', { mobility_hub: 1 });
S('hub1_kerb', 'Mobility hub + kerb 1/8 turned into the sidewalk extension', { mobility_hub: 1, sidewalk_extension_spawn_2: 1 });
S('kerb_only', 'Kerb 1/8 turned into the sidewalk extension, no hub', { sidewalk_extension_spawn_2: 1 });
const FLOORS = [{ school: 1 }, { sport_facility: 1 }, { local_work: 1 }, { mobility_hub: 1 }, { local_work: 2 }];
const stack = n => Object.assign({}, ...FLOORS.slice(0, n).map(f => f));
S('stack5', 'Stack: 5 public floors (kita, sport, co-work, hub, makers)', stack(5));
for (const ctx of ['today', 'working']) for (const ds of [1, 8]) {
  S(`tower_${ctx}_ds${ds}`, `5 public floors + high-rise, district reading ×${ds}`, { ...stack(5), high_rise: 1, district_scale: ds }, ctx);
  S(`stack5_${ctx}_ds${ds}`, `5 public floors only, district reading ×${ds}`, { ...stack(5), district_scale: ds }, ctx);
}
// counter-curve: the tower with 0..5 public floors under it (working street, district ×8)
out.counter = [];
const PURPOSES = [{ school: 1 }, { sport_facility: 1 }, { local_work: 1 }];
for (const ds of [1, 8]) for (let n = 0; n <= 3; n++) {
  const r = run(NEW, { ...WORKING, ...Object.assign({}, ...PURPOSES.slice(0, n)), high_rise: 1, district_scale: ds });
  const v = pick(r);
  out.counter.push({ ds, floors: n, purposes: ['none', 'kindergarten', '+ sport', '+ co-working'][n], demand_added: v.new_trips_h * (1 - v.local_capture), walked: v.new_trips_h * v.local_capture,
    capture: v.local_capture, cars: v.amount_of_cars, displaced: v.displaced_cars, health: v.health_index });
}
const LOT = ['club (start)', 'social housing', 'luxury housing', 'hotel / short-term apartments', 'playground'];
LOT.forEach((l, k) => S('lot_' + k, `SP 9 lot: ${l}`, k === 4 ? { lot_use: 4, park: 1 } : { lot_use: k }));
S('all', 'All drafts at once (working street)', { ns_outer_parking_spawn_4: 0, public_wifi: 1, roof_a: 3, roof_b: 5,
  ...stack(5), high_rise: 1, lot_use: 1, district_scale: 1 }, 'working');
const conv = Object.values(out.scenarios).filter(s => !s.converged).map(s => s.label);
check(!conv.length, 'every scenario settles', conv.join(', '));
const maxP = Math.max(...Object.values(out.scenarios).map(s => s.passes));
check(maxP <= CES.MAX_PASSES, `settles within the game's ${CES.MAX_PASSES} passes`, `max ${maxP}`);

fs.writeFileSync(path.join(root, '.tmp', 'meeting_plan', 'results.json'), JSON.stringify(out, null, 1));
console.log('wrote .tmp/meeting_plan/results.json');
