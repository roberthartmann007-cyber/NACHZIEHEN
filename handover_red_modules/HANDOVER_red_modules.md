# Red modules → sim: handover (2026-12-11)

Every red (cosmetic) spawn option outside SP 7 now reaches the sim, was merged into one that does, or was cut, as
decided after the testing workshop. SP 7 stays on hold. Decisions: `red_modules_feedback.md` (all items agreed except
I7 → changed; I8 → district scale; I4 → mention in the docs; I11 → commit before deleting).
Follow-up the same day: the remaining unconnected SP 7 options (kiosk ×5, kindergarten, bicycle shop, bakery) were also
taken off the map, so no red option is left. When SP 7 comes back, reconnect them as planned: kindergarten → school,
bakery → local_services, bicycle shop → bike_parking (+1), kiosk → community_pavilion.

- Apply: `.venv/bin/python handover_red_modules/apply_red_modules.py --delete` (reads `archive/update_before-red-modules.json`, writes `update.json`; re-runnable)
- Check: `node handover_red_modules/check_red_modules.js` (writes `results.json`; all checks pass)
- Start state: `handover_source_of_truth/set_start_state.py` now knows `local_services: 1` and every new switch
- Spawn tree: `.venv/bin/python spawn_tree/build_spawn_tree.py` → 133 options, none red
- Commits: `1eb490e` connects everything without deleting; the next commit deletes the merged/cut options and the SP 7 blanks.
- Note: `archive/` is git-ignored, so the backup only exists on this machine. It equals `update.json` at `ebe2845` plus the I0 re-pin.

## Versions (git tags)

- **`sim-working-2026-12-11`**: the fully working version. Every option on the spawn map reaches the sim, no red option is left,
  all checks pass. SP 7 keeps only its connected modules (café, unused ground floor, public space modules).
- **`basis-for-extra-public-space-layer-with-differing-NPC-behaviour`** (commit `a888e10`): basis for the extra public space layer
  with differing NPC behaviour, to be added later. The same sim, but SP 7 still holds the kiosk, kindergarten, bicycle shop and
  bakery options, which are not connected yet. Start from here (or reconnect them as listed above) when that layer is built.

## Map and sim: one shared basis (checked 2026-12-11)

Designer (spawn map) and developer (sim) both work from `update.json` at this commit.

- **Map → sim:** all 133 spawn options are valid. 127 point to an existing sim node, none to a missing one. The other 6 are
  empty states with no node on purpose: "nothing" ×2, "parking" ×3, "unused groundfloor".
- **Every placeable module has an effect on the sim**, except the public space modules: plaza_trees, quiet_garden,
  accessible_comfort_station, community_pavilion and playground. They sit in the public space elements (id_403, id_414,
  id_423, id_432, id_441); playground also in id_317 and id_376. They only feed the plaza budget nodes (`plaza_cells_used`,
  `plaza_modules_used`, `plaza_upkeep_used`, `plaza_income`, `plaza_check_*`), which feed nothing. This is on purpose: they
  wait for the extra funding for the public space layer, which will link them into the indices.
- **Sim nodes with no map spot** (not placeable, so no gap for the designer):
  - scenario inputs: neutral_weather, extreme_summer_heat, rain, traffic_demand_input;
  - model only for now: park, pharmacy_health, bus_lanes_spawn_4, bus_service_index, bus_service_gain;
  - leftovers: inclusive_play_court and separated_dog_garden are still in the file, although commit `72d4a20` says it
    deleted them. Both are 0 and have no spawn option; remove them with the public space layer.

## What changed

**I0 start values** (re-pinned with `set_start_state.py`): school 0 (was 1), park 0 (was 1), protected_intersection 0 (was 4),
local_services 1 (was 0). Today's street: health 23.56, cars 5,485/h, displaced 1,649/h.

**New player switches (9)**, all start at 0. Every one has a dated note with its effect, sources and [FLAG] estimates.

| node | range | spawn option(s) | sim effect |
|---|---|---|---|
| `public_wifi` | 0–1 | SP 4 a/f strip: "Wi-Fi + charging station (solar)" (`id_348`) | + 0.05 in space_activity_index |
| `parcel_station` | 0–1 | SP 4 a/f strip: "parcel station + loading bay" (`id_347`) | second-row stops × 0.70, −4 vans/h |
| `roof_a`, `roof_b` | code 0–5 | SP 5: "roof set A (3 roofs)" (`id_362`), "roof set B (2 roofs)" (`id_480`), six options each | via the roof counters |
| `local_work` | 0–5 floors | SP 6 floors: "co-working", "makers space" | 7th trip purpose in new_typologies |
| `mobility_hub` | 0–5 floors | SP 6 floors: "mobility hub (micro-hub)" | **parcel effects only** (I7): second-row × 0.55, −12 vans/h; first floor counts |
| `car_park_floors` | 0–5 floors | SP 6 floors: "car park (+25 spaces)" | **+25 spaces per floor** (I7) in parallel_parking |
| `high_rise` | 0–1 | SP 6: "high-rise (on top of floor 5)" (`id_523`) | 105 residents + 210 jobs → new trips |
| `lot_use` | code 0–4 | SP 9 "lot B" (`id_396`): club / bar (start), social housing, luxury housing, hotel, playground | residents, guests, taxis, park, trees, rain |

**New helper / output nodes (12)**: `second_row_blocking` (1 = today), `service_vehicle_delta`, `roofs_extended`, `roofs_green`,
`roofs_garden`, `roofs_solar`, `local_solar_kwh_day` (display only, I4), `new_residents`, `district_scale` (= 8, I8), `new_trips_h`,
`local_capture` (rule I9), `rain_retention` (I12).

**Changed formulas** (each with a dated note): `space_activity_index` (+ Wi-Fi), `amount_of_cars` (+ vans/taxis, only with car
traffic), `mob_attract_bikes` / `mob_attract_bus` (vans in an unprotected E-W bike lane / the E-W bus lane), `traffic_accidents`,
`car_attractivity_general`, `displaced_cars` (second-row effects), `parallel_parking` (+ car-park floors), `new_typologies`
(min(1, ·) per purpose + local_work), `effective_trip_demand` and `number_of_pedestrians` (rule I9), `greenery` (+ playground
trees; max raised 40 → 45), `visual_greenery_index` (+ rooftop gardens). New edges into `temperature` (green roofs −0.03, gardens
−0.05 °C each) and into `noise_level`, `no2`, `pm25` (second row). 50 new edges, each with a note and, where one exists, its source.

**Spawn map**: SP 4 a/f strip options connected; parking the a/f strip again (`id_349`) also sets public_wifi and parcel_station to 0.
SP 5 roof split into sets A/B with "extension + solar" as a new option. SP 6 `id_224` became "stack floor 1", plus floors 2–5
(each `requires` the floor below) and the high-rise element (`requires` floor 5). The SP 6 floors carry only a node_id (the game adds +1 per
placement); roof, lot and high-rise options set their code with `effects`. SP 9 lot options set `lot_use` and `park` (1 only for the
playground). Deleted in the second commit: `id_226` park (moved to the SP 9 playground), `id_368` car_park_lower, `id_369`
retail_lower (merged), `id_370` office (moved into the high-rise), `id_372` spa, `id_373` data_center (cut), `id_400` gastronomy
(merged into the club), the SP 7 blanks `id_469`, `id_401`/`id_402` (`id_393` no longer unlocks anything), and, in a follow-up
commit, the unconnected SP 7 options `id_411`, `id_421`, `id_430`, `id_439`, `id_448` (kiosk), `id_466` (kindergarten), `id_467`
(bicycle shop), `id_468` (bakery).

## Decisions from the feedback, as built

- **I7 (change)**: parking and mobility hub are two modules. The hub alone: health +1.41, second-row index 0.55, no spaces.
  A car park alone: +25 spaces, index 0.88 (more kerb gaps), cars +50/h. Both in the stack: health +1.34, index 0.48, the draft
  hub. I read the comment as "independent modules": a car park also works without a hub. If it should only count with a hub in the
  stack, change `25*car_park_floors` to `25*car_park_floors*min(1, mobility_hub)`.
- **I8 (district scale)**: `district_scale` = 8. It multiplies **every** new trip source, as in the draft formula, so the roof
  extensions and lot B now weigh 8× what the plan page showed at ×1 (table below). Hotel taxis are not multiplied.
- **I4 (solar, documented)**: solar is a feedback counter only. `local_solar_kwh_day` = roofs_solar × 22 kWp × 900 kWh/kWp/yr ÷ 365
  ≈ 54 kWh/day per roof, 271 kWh/day for five (about 1,500 km of electric driving). No link to emissions, EVs or the charging station
  (options 2 and 3 not chosen). This is written in the notes of `roofs_solar` and `local_solar_kwh_day`.
- **I11 (commit first)**: commit `1eb490e` before any deletion; deletions in the following commit.

## Numbers (agreed start, district ×8; against the street named)

| scenario | health | cars/h | displaced | other |
|---|---|---|---|---|
| Wi-Fi on the freed a/f strip | +0.14 | −11 | −9 | space activity 0 → 11.3, PSQ +2.82, ped +17/h |
| parcel station + loading bay | +0.92 | +16 | −70 | index 0.70, accidents −4.4, NO2 −0.94 |
| mobility hub alone (micro-hub) | +1.41 | +18 | −105 | index 0.55, accidents −6.6 |
| one car-park floor alone | +0.08 | +50 | +6 | +25 spaces, index 0.88 |
| parcel + micro-hub, street today | +1.93 | +24 | −143 | index 0.39 (draft 0.34 included the hub's 25 spaces) |
| parcel + micro-hub, working street | +3.68 | −182 | −245 | index 0.49 |
| car park on top of the kerb extension | −0.68 | +180 | +94 | the downside: about 180 cars/h stay |
| roof sets: A ext + green, B garden | +0.55 | +30 | +25 | 27 residents, 71 trips/h (×8), −0.19 °C, rain 12.7 % |
| both sets: extension (any of 2/3/4) | −0.16 | +50 | +41 | 45 residents, 119 trips/h (×8; the plan showed ×1) |
| both sets: rooftop garden | +1.41 | 0 | 0 | −0.25 °C, PSQ +2.86, rain 18.1 % |
| both sets: solar (1) | 0 | 0 | 0 | 271 kWh/day display |
| one new purpose (kita / sport / co-work) | +0.33 | −33 | −27 | ped +32/h; a second floor of the same kind adds 0 |
| retail / supermarket floor | 0 | 0 | 0 | look-only: both exist today (start 1) |
| 5 floors (kita, sport, co-work, makers, hub) | +2.24 | −55 | −164 | ped +98/h, index 0.55 |
| high-rise ×8 on 5 floors, street today | −0.65 | +330 | +271 | 949 new trips/h, ped +375/h |
| high-rise ×8 on 5 floors, working street | −0.28 | +146 | +114 (+28 %) | the out-of-sync message fires (> 10 %) |
| lot: social housing / luxury / hotel | −0.29 / −0.15 / −0.42 | +88 / +45 / +119 | +72 / +37 / +88 | 211 / 106 / 256 new trips/h (×8) |
| lot: playground | +2.14 | −33 | −27 | canopy +5.22 %, −0.78 °C, PSQ +3.63, rain 4.7 % |
| all modules, working street | +4.44 | −32 | −128 | PSQ +5.12, ped +622/h, 1,232 new trips/h |

Rule I9 (tower on the working street, walked share / added trips / health): ×1 none 27 % / 86 / 45.71 → + kita, sport, co-work
40 % / 72 / 46.30; ×8 none 27 % / 691 / 45.04 → 40 % / 574 / 46.01 (working street without the tower: 45.84).

## Tests run and side effects found

`check_red_modules.js`, all pass: start values; every existing node unchanged in 11 scenes (kerb full, no E-W bike/bus lane);
formulas and edge equations compile in the game parser; influences/influenced_by in step; every new link has an edge with a dated
note; spawn map consistent (options, elements, `requires`, starting states, uid); no red option left; the plan's spot values
(Wi-Fi 11.3, parcel +0.92, roof mix 27 residents / 12.7 % / −0.19 °C, index 1.27 with a painted bike lane, playground 5.22 %);
every scenario settles within 10 of the game's 16 passes; a sweep of 1,500 random streets × module mixes: all settle, no NaN, no new
or changed node outside its range, no node out of range that was not already out of range on the same streets before.

Side effects, and what was done:

1. **Fixed: car-free street.** With no car lanes, the hotel's +12 taxis/h kept 12 cars on the street, so the "no cars → no accidents"
   rule stopped firing (accidents 0 → 9.2), and the vans' honking added +0.3 dB with no traffic. Vans/taxis now count only while the
   street carries cars (`× min(1, served_car)`), and the honking term only with cars. Regression check added.
2. **Fixed: greenery range.** The playground pushes canopy to 44.3 %, above the old max 40; max is now 45 (the visual greenery index
   still saturates at 39.04 %).
3. **Intended, but changes existing gameplay (D1):** building an E-W bus lane is now worth health +12.59 instead of +14.01, and a
   painted E-W bike lane +9.89 instead of +13.74, because today's delivery vans stand in the new lane. The parcel station, the
   micro-hub or (for bikes) physical protection win this back. Carsharing (4/5 emptied) changes slightly, +2.96 → +3.05, through kerb
   pressure.
4. **Strong under kerb pressure: car-park floors.** On a street where kerb parking was removed (bike lane on 1/8 + carsharing), one
   car-park floor adds up to about +350 to +490 cars/h and costs up to 4 health points, because the existing parking-availability
   elasticity (slope 48, capped at +8) applies to the new spaces. It saturates after about 2 floors; further floors only clear the
   second row, so floors 3–5 slightly improve health again. This is the plan's stated downside, just larger on a kerb-starved street.
   Say if it should be damped (for example counting garage spaces at half weight in parking_availability).
5. **District ×8 reaches beyond the tower.** Roof extensions and lot B housing/hotel also use ×8 (see the table). If ×8 should apply
   to the tower only, move `district_scale` inside the high-rise term of `new_trips_h`.
6. **Other checks:** the older handover checks fail exactly as before, except `check_ev_switch` "switch off: every node unchanged",
   which now fails because of the I0 re-pin (verified: it fails on the I0-only file too; the EV figures were measured on the drifted
   start), and one Tier 2 check that now passes.

## Left for the game (not sim)

- Message when displaced_cars rises > 10 % after the high-rise: "Your traffic system is out of sync: many more people now live in the district." (in the `high_rise` note).
- The game copies roof set A onto 3 roofs and set B onto 2; removing a lower stack floor should remove the floors above it and the high-rise.
- Feedback hooks: vans in the second row and honking follow `second_row_blocking`; puddles follow `rain_retention`; solar display follows `local_solar_kwh_day`; the second-row mini-game (van into the micro-hub, e-cargo bikes out).

## Remaining estimates ([FLAG] in the notes)

Wi-Fi weight 0.05; parcel −30 % / −4 vans; micro-hub −45 % / −12 vans; every second-row weight (0.95 reference, bikes −5, bus −6,
accidents +15 %, noise 0.8 dB, NO2 8 %, PM2.5 5 %, car flow +3 / +10 %); roof cooling −0.03 / −0.05 °C and rain 7 / 14 m³ per roof
(Max may replace); 22 kWp per roof; 10 % peak-hour share and 40 % office arrivals; local capture 15 % / 50 %; 60 m² per luxury
resident; 4 trips per hotel guest, 20 % by taxi; 600 m² of playground trees; district ×8 (game decision).

Open questions: car park only with a hub (point 4 above)? ×8 for the tower only (point 5)? Max: roof values (I5). Kai: office or
residential towers near Alexanderplatz. SP 7 waits for the talks with Christoph.
