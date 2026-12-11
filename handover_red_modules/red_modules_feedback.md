# Red modules → sim: decisions

Transcribed on 2026-12-11 from the annotated print of the plan page
(`Red modules → sim · plan after the testing workshop.pdf`, project folder; page `red_modules_plan.html`).
No export file was saved from the page, so the ticks and comments were read from the PDF.
Placeholder hints in empty comment boxes are not counted as comments.

| Item | Decision | Comment |
|---|---|---|
| I0 Re-pin the four start values | agree | — |
| I1 Wi-Fi + charging station (solar) | agree | — |
| I2 Parcel station + loading bay | agree | — |
| D1 Second-row delivery: one index, seven effects | agree | — |
| I3 Two roof sets with six options each | agree | — |
| I4 Solar effect | agree (option 1, feedback counter only) | "and mention in the documentation" |
| I5 Rooftop garden versus flat green roof: sources | agree | — |
| I6 Stacking building: 5 floors | agree | — |
| I7 Mobility hub floor and the second-row mini-game | **change** | "make them two different modules the parking and the mobility hub. If i place a parking in the stack of the mobility hub I the effect that you describe occurs. But the mobility hub alone only has the parcell effects." |
| I8 High-rise: 50/50 office and residential | agree | "make it the district scale" |
| I9 Functions versus residents (local capture rule) | agree | — |
| I10 Lot B: one switch, five options, club at the start | agree | — |
| I11 SP 7 on hold; delete the blanks | agree | "delete but commit before you do so" |
| I12 Heavy rain output | agree | — |
| I13 Everything at once | agree | — |
| Final comment | — | "sss" (read as a test entry, no instruction) |

## How the comments were implemented

- **I7**: two modules. `car_park_floors` (stack option "car park (+25 spaces)", merges the old car_park_upper / car_park_lower) adds 25 spaces per floor; `mobility_hub` (stack option "mobility hub (micro-hub)") has the parcel effects only (second-row stops −45 %, −12 vans/h). Hub + car park in the same stack together give the effect the draft described for the hub. Read as independent: a car park also works without a hub. If a car park should only count when the hub is in the stack, that is a one-line change (`25*car_park_floors*min(1, mobility_hub)`).
- **I8**: `district_scale` = 8 (start value). It multiplies every new trip source (roof extensions, high-rise, lot B housing and hotel), as in the draft formula.
- **I4**: `local_solar_kwh_day` (display only); the notes of `roofs_solar`, `local_solar_kwh_day` and the handover say that solar is a feedback counter with no sim link, and why.
- **I11**: commit 1 connects everything without deleting; commit 2 deletes the blank SP 7 entries and the options the plan merges or cuts.
