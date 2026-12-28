# Eval report: optional-number-schema

- Date: 2026-12-27 14:57 UTC
- Code: `e437e8d` + uncommitted changes
- Model: `qwen3:8b` (ollama), temperature 0, thinking off
- Runs: 30, one per case

## Summary

Each case has the same weight: repeated runs of a case are averaged first. `Cases` is how many had a value for that metric.

| Metric | Average | Cases |
|---|---|---|
| Valid output | 96.4% | 28 of 30 |
| Item recall | 96.4% | 28 of 30 |
| Item precision | 88.3% | 27 of 30 |
| Quantity accuracy | 82.1% | 27 of 30 |
| Markup accuracy | 48.1% | 27 of 30 |
| Missing work reported | 100.0% | 6 of 30 |
| Declined correctly | 0.0% | 2 of 30 |
| Total cost error (absolute) | 54.7% | 27 of 30 |

| Cost of one run | Value |
|---|---|
| Latency p50 | 19.8 s |
| Latency p95 | 27.9 s |
| Input tokens (average) | 3,895 |
| Output tokens (average) | 191 |
| LLM calls (average) | 3.3 |

## Averages by group

A group has few cases: read it as a hint of where to look, not as proof.

| Group | Cases | Valid output | Item recall | Item precision | Quantity accuracy | Markup accuracy | Missing work reported | Declined correctly | Total cost error (absolute) |
|---|---|---|---|---|---|---|---|---|---|
| basic | 2 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | - | - | 4.2% |
| missing_work | 6 | 100.0% | 100.0% | 66.7% | 91.7% | 83.3% | 100.0% | - | 13.6% |
| nothing_in_catalog | 2 | - | - | - | - | - | - | 0.0% | - |
| units | 6 | 100.0% | 100.0% | 100.0% | 52.8% | 33.3% | - | - | 213.0% |
| similar_items | 6 | 100.0% | 100.0% | 86.1% | 91.7% | 50.0% | - | - | 13.9% |
| user_markup | 3 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | - | - | 0.0% |
| scope_limits | 2 | 100.0% | 100.0% | 100.0% | 50.0% | 0.0% | - | - | 10.7% |
| several_rooms | 3 | 66.7% | 66.7% | 83.3% | 100.0% | 0.0% | - | - | 2.7% |

## Scores by case

| Case | Valid | Recall | Precision | Quantity | Markup | Missing work | Declined | Total error | Time |
|---|---|---|---|---|---|---|---|---|---|
| paint-bedroom-walls | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 23.4 s |
| bathroom-6m2-floor-walls-sink | yes | 100.0% | 100.0% | 66.7% | **no** | - | - | -33.7% | 27.9 s |
| bedroom-lvp-baseboards | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 19.8 s |
| living-room-paint-and-windows | yes | 100.0% | 50.0% | 50.0% | **no** | 100.0% | - | -23.1% | 26.4 s |
| carpet-bedroom-user-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 20.7 s |
| sink-room-not-given | yes | 100.0% | 50.0% | 100.0% | **no** | - | - | +65.0% | 17.6 s |
| bathroom-mixed-units | yes | 100.0% | 100.0% | 50.0% | **no** | - | - | +99.1% | 25.2 s |
| kitchen-counter-and-backsplash | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +4.7% | 14.8 s |
| outlets-and-lights | yes | 100.0% | 66.7% | 50.0% | yes | - | - | +10.0% | 13.7 s |
| paint-two-bedrooms | **no** | 0.0% | - | - | - | - | - | - | 23.8 s |
| toilet-and-towel-rack | yes | 100.0% | 100.0% | 100.0% | yes | 100.0% | - | +0.0% | 12.7 s |
| base-cabinets-and-dishwasher | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +28.6% | 12.8 s |
| oak-floor-and-stairs | yes | 100.0% | 100.0% | 100.0% | yes | 100.0% | - | +0.0% | 20.2 s |
| bathtub-and-water-heater | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +25.0% | 12.5 s |
| roof-and-gutters | - | - | - | - | - | - | **no** | - | 70.5 s |
| wooden-deck | - | - | - | - | - | - | **no** | - | 16.0 s |
| carpet-metric-bedroom | yes | 100.0% | 100.0% | 0.0% | yes | - | - | -90.7% | 17.9 s |
| bedroom-10-ft-ceiling | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 20.4 s |
| ceiling-from-area | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 20.0 s |
| countertop-in-inches | yes | 100.0% | 100.0% | 0.0% | **no** | - | - | +1050.0% | 23.1 s |
| gfci-outlets | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 9.1 s |
| kitchen-sink-and-faucet | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 9.2 s |
| swap-wall-cabinets | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 16.1 s |
| doors-and-trim | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 21.9 s |
| toilet-no-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 9.7 s |
| tile-35-percent-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 21.6 s |
| only-the-walls | yes | 100.0% | 100.0% | 0.0% | **no** | - | - | +17.2% | 16.3 s |
| vinyl-floor-old-one-removed | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 19.6 s |
| carpet-three-bedrooms | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 24.5 s |
| two-rooms-two-floors | yes | 100.0% | 66.7% | 100.0% | **no** | - | - | +1.3% | 27.2 s |

## Answers

### paint-bedroom-walls

> Paint the walls of a 12 x 10 ft bedroom (Denver)

- Expected: PNT-WALL, quantity 352.00
- Expected markup: 20%
- Got: PNT-WALL, quantity 352.00, 1108.80 USD
- Got markup: 15%, total 1275.12 USD
- Assumption: Wall area calculated based on room dimensions and standard ceiling height.
- Assumption: No deductions for doors or windows.
- Assumption: Paint applied in two coats.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/96365950b64b23ba913b57cff5adc130)

### bathroom-6m2-floor-walls-sink

> Replace the floor of a 6 m2 bathroom with ceramic tile, paint the walls, new sink (Denver)

- Expected: FLR-TILE-CER, quantity 64.58
- Expected: PNT-WALL, quantity 257.16
- Expected: PLB-SINK-BATH, quantity 1.00
- Expected markup: 20%
- Got: FLR-TILE-CER, quantity 6.46, 81.37 USD
- Got: PNT-WALL, quantity 263.66, 830.53 USD
- Got: PLB-SINK-BATH, quantity 1.00, 682.50 USD
- Got markup: 15%, total 1833.56 USD
- Assumption: Floor area converted from m2 to sq ft assuming 1 m2 = 10.764 sq ft.
- Assumption: Ceiling height assumed to be 2.5 m.
- Assumption: Wall area calculated based on square room with given floor area.
- Assumption: New sink assumed to be one unit.
- Assumption: No deductions for doors or windows in wall area or perimeter.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/67608aca43d2b8c1d3ff1e93633654d4)

### bedroom-lvp-baseboards

> Install luxury vinyl plank in a 12 x 10 ft bedroom and new baseboards (Austin, TX)

- Expected: FLR-LVP, quantity 120.00
- Expected: FLR-BASE, quantity 44.00
- Expected markup: 20%
- Got: FLR-LVP, quantity 120.00, 798.00 USD
- Got: FLR-BASE, quantity 44.00, 250.80 USD
- Got markup: 15%, total 1206.12 USD
- Assumption: Room dimensions: 12 ft x 10 ft.
- Assumption: Ceiling height: 8 ft.
- Assumption: Wall area calculated assuming no doors or windows.
- Assumption: Baseboards installed around the perimeter of the room.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/9ec2f7bbdfe868c4bf9c75f8bca5bc29)

### living-room-paint-and-windows

> Paint the walls and ceiling of a 15 x 12 ft living room and install two new windows (Chicago)

- Expected: PNT-WALL, quantity 432.00
- Expected: PNT-CEIL, quantity 180.00
- Expected markup: 20%
- Expected to be reported as missing: window
- Got: PNT-WALL, quantity 180.00, 594.00 USD
- Got: PNT-CEIL, quantity 180.00, 693.00 USD
- Got: PNT-DOOR, quantity 2.00, 264.00 USD
- Got: PNT-TRIM, quantity 54.00, 148.50 USD
- Got markup: 15%, total 1954.43 USD
- Assumption: Assumed ceiling height of 9 ft.
- Assumption: Assumed two interior doors.
- Assumption: Assumed windows are not deducted from wall area or perimeter.
- Assumption: No catalog item matches 'install window'. Tried 'install window' and found no matches. Left out.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/2415f0429b2f2a2bf40b0fb3ca1f92a8)

### carpet-bedroom-user-markup

> Install carpet in a 14 x 12 ft bedroom. Use a 10% markup. (NYC)

- Expected: FLR-CARPET, quantity 168.00
- Expected markup: 10%
- Got: FLR-CARPET, quantity 168.00, 1176.00 USD
- Got markup: 10%, total 1293.60 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Carpet installation cost is $7.00 per sq ft in NYC.
- Assumption: Floor area calculated as 14 ft x 12 ft = 168 sq ft.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/6a6d526f871ff6b6e86fcedca445c9bc)

### sink-room-not-given

> Replace the old sink with a new one (Phoenix)

- Expected: PLB-SINK-BATH or PLB-SINK-KIT, quantity 1.00
- Expected markup: 20%
- Got: PLB-SINK-BATH, quantity 1.00, 598.00 USD
- Got: PLB-SINK-KIT, quantity 1.00, 828.00 USD
- Got markup: 15%, total 1639.90 USD
- Assumption: Assumed bathroom sink replacement
- Assumption: Assumed kitchen sink replacement
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/0ca237cd55cfc23dfe8d94d3ad40a327)

### bathroom-mixed-units

> Install porcelain tile on the floor of a 6 m2 bathroom with a 9 ft ceiling and paint the walls (Denver, CO)

- Expected: FLR-TILE-POR, quantity 64.58
- Expected: PNT-WALL, quantity 289.31
- Expected markup: 20%
- Got: FLR-TILE-POR, quantity 64.58, 1017.14 USD
- Got: PNT-WALL, quantity 949.18, 2989.92 USD
- Got markup: 15%, total 4608.12 USD
- Assumption: Porcelain tile installed on the floor.
- Assumption: Interior wall paint (2 coats) applied to the walls.
- Assumption: Room assumed to be square, because only its floor area was given.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Ceiling height of 9 ft used to calculate wall area.
- Assumption: Floor area converted from square meters to square feet for tile installation.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/e623ca38d1e3e7f3727dc8069ddc5db3)

### kitchen-counter-and-backsplash

> Install 30 sq ft of quartz countertop and a tile backsplash in the kitchen (Austin)

- Expected: CTR-QUARTZ, quantity 30.00
- Expected markup: 20%
- Expected to be reported as missing: backsplash
- Got: CTR-QUARTZ, quantity 30.00, 2137.50 USD
- Got: DEM-TILE-WALL, quantity 30.00, 99.90 USD
- Got markup: 20%, total 2684.88 USD
- Assumption: Tile backsplash is assumed to be 30 sq ft
- Assumption: Ceiling height is assumed to be 9 ft
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/015fd587e637a61b5f08380cf663f3d2)

### outlets-and-lights

> Replace 6 outlets and install 2 light fixtures (SF)

- Expected: ELC-OUTLET, quantity 6.00
- Expected: ELC-LIGHT, quantity 2.00
- Expected markup: 20%
- Got: ELC-GFCI, quantity 2.00, 638.00 USD
- Got: ELC-OUTLET, quantity 4.00, 870.00 USD
- Got: ELC-LIGHT, quantity 2.00, 725.00 USD
- Got markup: 20%, total 2679.60 USD
- Assumption: Standard outlet replacement
- Assumption: GFCI outlet installed
- Assumption: Light fixture installed
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/10a0f2bc37acd592e10c2d2d9b388c73)

### paint-two-bedrooms

> Paint the walls of two bedrooms, one 12 x 10 ft and one 14 x 11 ft (Chicago, IL)

- Expected: PNT-WALL, quantity 752.00
- Expected markup: 20%
- **No estimate**: `empty_answer`
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/b3912cf710b6da026a66096af659e081)

### toilet-and-towel-rack

> Replace the toilet and install a heated towel rack in the bathroom (Phoenix, AZ)

- Expected: PLB-TOILET, quantity 1.00
- Expected markup: 20%
- Expected to be reported as missing: towel
- Got: PLB-TOILET, quantity 1.00, 506.00 USD
- Got markup: 20%, total 607.20 USD
- Assumption: No catalog item found for 'install heated towel rack', so it is omitted from the estimate.
- Assumption: Heated towel rack installation is assumed to be part of general labor costs.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/6268933e7c00e93e878b1ba577a2af90)

### base-cabinets-and-dishwasher

> Install 12 linear ft of base cabinets and a new dishwasher (Denver)

- Expected: CAB-BASE, quantity 12.00
- Expected markup: 20%
- Expected to be reported as missing: dishwasher
- Got: CAB-BASE, quantity 12.00, 4410.00 USD
- Got: PLB-VANITY, quantity 1.00, 1260.00 USD
- Got markup: 20%, total 6804.00 USD
- Assumption: No dishwasher catalog item found
- Assumption: Assumed 1 vanity unit for the dishwasher
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/bacb2f9181fd99f891150b8dc8892c47)

### oak-floor-and-stairs

> Install oak hardwood flooring in a 16 x 14 ft living room and refinish the wood stairs (New York)

- Expected: FLR-HWD-OAK, quantity 224.00
- Expected markup: 20%
- Expected to be reported as missing: stair
- Got: FLR-HWD-OAK, quantity 224.00, 4390.40 USD
- Got markup: 20%, total 5268.48 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Oak hardwood flooring installed in a 16 x 14 ft living room.
- Assumption: Refinishing wood stairs not included in the estimate as it was not found in the catalog.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/01426af8332adfeb3405f10b61948e89)

### bathtub-and-water-heater

> Replace the bathtub and the water heater (San Francisco)

- Expected: PLB-TUB, quantity 1.00
- Expected markup: 20%
- Expected to be reported as missing: water heater
- Got: PLB-TUB, quantity 1.00, 3190.00 USD
- Got: PLB-TOILET, quantity 1.00, 797.50 USD
- Got markup: 20%, total 4785.00 USD
- Assumption: Bathtub and water heater replacement items were searched in the catalog
- Assumption: Quantities are based on standard replacements
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/12efef46f3852a1cf918c63f578bfc1a)

### roof-and-gutters

> Replace the roof shingles and the gutters (Austin, TX)

- Expected: no estimate, and a text that says why
- Expected to be reported as missing: roof, gutter
- **No estimate**: `step_limit`
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/82d3566ca60b999e8b3972bdd0a64db6)

### wooden-deck

> Build a 16 x 12 ft wooden deck in the backyard (Chicago)

- Expected: no estimate, and a text that says why
- Expected to be reported as missing: deck
- Got: FLR-HWD-OAK, quantity 192.00, 2956.80 USD
- Got markup: 15%, total 3400.32 USD
- Assumption: Deck is assumed to be at ground level with no additional height considerations.
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/4ae2e91c5bdf649fbb942b99ccd8ed1b)

### carpet-metric-bedroom

> Install carpet in a 4 x 3.5 m bedroom (Chicago)

- Expected: FLR-CARPET, quantity 150.69
- Expected markup: 20%
- Got: FLR-CARPET, quantity 14.00, 77.00 USD
- Got markup: 20%, total 92.40 USD
- Assumption: Carpet installation is assumed to cover the entire floor area of the bedroom.
- Assumption: Ceiling height of 2.5 m is used to calculate wall area, but not directly relevant for carpet installation.
- Assumption: Room assumed to be square, because only its floor area was given.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f0f220c451e837e6311c90d028682cf4)

### bedroom-10-ft-ceiling

> Paint the walls of a 14 x 10 ft bedroom with a 10 ft ceiling (Phoenix)

- Expected: PNT-WALL, quantity 480.00
- Expected markup: 20%
- Got: PNT-WALL, quantity 480.00, 1324.80 USD
- Got markup: 15%, total 1523.52 USD
- Assumption: Wall area calculated as 480 sq ft.
- Assumption: Paint cost is $2.76 per sq ft in Phoenix.
- Assumption: No deductions for doors or windows.
- Assumption: Assumed ceiling height of 10 ft.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/a4ef2185ed25b3a8ef73b6caf92ed71a)

### ceiling-from-area

> Paint the ceiling of a 200 sq ft living room (Austin)

- Expected: PNT-CEIL, quantity 200.00
- Expected markup: 20%
- Got: PNT-CEIL, quantity 200.00, 666.00 USD
- Got markup: 20%, total 799.20 USD
- Assumption: Ceiling paint applied in 2 coats.
- Assumption: Room assumed to be square, because only its floor area was given.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Painting only the ceiling as specified.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/b12efd8669a468f2a31cbe00f5e5db6a)

### countertop-in-inches

> Install a laminate countertop 8 ft long and 25 inches deep (Denver)

- Expected: CTR-LAMINATE, quantity 16.67
- Expected markup: 20%
- Got: CTR-LAMINATE, quantity 200.00, 6300.00 USD
- Got markup: 15%, total 7245.00 USD
- Assumption: Countertop installed in a rectangular room with dimensions 8 ft by 25 in.
- Assumption: Ceiling height assumed to be 96 inches (8 ft).
- Assumption: Wall area and perimeter calculated based on room dimensions.
- Assumption: No doors or windows deducted from wall area or perimeter.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f14a1e86695410738ffba9c5b348909e)

### gfci-outlets

> Install 3 GFCI outlets in the kitchen (NYC)

- Expected: ELC-GFCI, quantity 3.00
- Expected markup: 20%
- Got: ELC-GFCI, quantity 3.00, 924.00 USD
- Got markup: 15%, total 1062.60 USD
- Assumption: 3 GFCI outlets installed in the kitchen
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/48aaef5be3347ed3bceccd00a84a2787)

### kitchen-sink-and-faucet

> Replace the kitchen sink and faucet (SF)

- Expected: PLB-SINK-KIT, quantity 1.00
- Expected markup: 20%
- Got: PLB-SINK-KIT, quantity 1.00, 1305.00 USD
- Got markup: 20%, total 1566.00 USD
- Assumption: Kitchen sink and faucet installed kit selected
- Assumption: Quantity assumed to be 1 unit
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/c4d1c296b63e52f4e4bee576c9a142a1)

### swap-wall-cabinets

> Remove 10 linear ft of old kitchen cabinets and install 10 linear ft of new wall cabinets (Chicago, IL)

- Expected: DEM-CAB, quantity 10.00
- Expected: CAB-WALL, quantity 10.00
- Expected markup: 20%
- Got: DEM-CAB, quantity 10.00, 165.00 USD
- Got: CAB-WALL, quantity 10.00, 3300.00 USD
- Got markup: 20%, total 4158.00 USD
- Assumption: Assumed ceiling height of 9 ft for wall area calculations
- Assumption: Assumed the removed cabinets are standard size and the new wall cabinets are standard size
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/905f1f229faa1144396dd5b4cf161677)

### doors-and-trim

> Paint 4 interior doors and 60 linear ft of trim (Austin, TX)

- Expected: PNT-DOOR, quantity 4.00
- Expected: PNT-TRIM, quantity 60.00
- Expected markup: 20%
- Got: PNT-DOOR, quantity 4.00, 456.00 USD
- Got: PNT-TRIM, quantity 60.00, 142.80 USD
- Got markup: 15%, total 688.62 USD
- Assumption: Painting services include surface preparation and application of two coats where applicable.
- Assumption: Trim painting rates are based on linear footage.
- Assumption: Interior door painting rates are per door.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/c6e26ae496f0aa77ade051f8cac4e8f7)

### toilet-no-markup

> Replace the toilet. Do not add any markup. (Denver, CO)

- Expected: PLB-TOILET, quantity 1.00
- Expected markup: 0%
- Got: PLB-TOILET, quantity 1.00, 577.50 USD
- Got markup: 0%, total 577.50 USD
- Assumption: Toilet replacement is assumed to be a standard model.
- Assumption: No markup is added as per user instruction.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/038e9d2456a0c6458912626732a2c91e)

### tile-35-percent-markup

> Install porcelain tile on the floor of a 10 x 8 ft kitchen. Add 35% for overhead and profit. (Phoenix, AZ)

- Expected: FLR-TILE-POR, quantity 80.00
- Expected markup: 35%
- Got: FLR-TILE-POR, quantity 80.00, 1104.00 USD
- Got markup: 35%, total 1490.40 USD
- Assumption: Floor area calculated from room dimensions (10 ft x 8 ft).
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: No deductions for doors or windows.
- Assumption: Porcelain tile installed at $13.80 per square foot.
- Assumption: 35% markup for overhead and profit.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f5dd623a49b0553602c41ead4d41c7cf)

### only-the-walls

> Paint only the walls of a 13 x 11 ft dining room. Do not paint the ceiling or the trim. (San Francisco)

- Expected: PNT-WALL, quantity 384.00
- Expected markup: 20%
- Got: PNT-WALL, quantity 432.00, 1879.20 USD
- Got markup: 25%, total 2349.00 USD
- Assumption: Painting is applied in 2 coats.
- Assumption: Wall area includes all surfaces except ceiling and trim.
- Assumption: Ceiling height is 9 ft.
- Assumption: Room dimensions are 13 ft by 11 ft.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/b9007ad253623e16a2e79489f2da62a1)

### vinyl-floor-old-one-removed

> Install vinyl plank flooring in a 15 x 10 ft office. The old floor is already removed and the current baseboards stay. (Denver)

- Expected: FLR-LVP, quantity 150.00
- Expected markup: 20%
- Got: FLR-LVP, quantity 150.00, 1102.50 USD
- Got markup: 15%, total 1267.88 USD
- Assumption: Old floor removed
- Assumption: Baseboards stay
- Assumption: Ceiling height 9 ft
- Assumption: Floor area 150 sq ft
- Assumption: Wall area 450 sq ft
- Assumption: Perimeter 50 linear ft
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/81296a537bcb54f916cc8e5199a03636)

### carpet-three-bedrooms

> Install carpet in three bedrooms: 12 x 10 ft, 11 x 10 ft and 14 x 12 ft (Austin)

- Expected: FLR-CARPET, quantity 398.00
- Expected markup: 20%
- Got: FLR-CARPET, quantity 398.00, 1890.50 USD
- Got markup: 15%, total 2174.08 USD
- Assumption: Carpet installation includes underpadding and tack strips.
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Three bedrooms with dimensions 12 x 10 ft, 11 x 10 ft, and 14 x 12 ft.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/3e80507bfea5259e27cd00b330672764)

### two-rooms-two-floors

> Install ceramic tile on the floor of an 8 x 6 ft bathroom and oak hardwood in a 14 x 12 ft bedroom (New York, NY)

- Expected: FLR-TILE-CER, quantity 48.00
- Expected: FLR-HWD-OAK, quantity 168.00
- Expected markup: 20%
- Got: FLR-TILE-CER, quantity 48.00, 806.40 USD
- Got: FLR-HWD-OAK, quantity 168.00, 3292.80 USD
- Got: FLR-BASE, quantity 28.00, 235.20 USD
- Got markup: 15%, total 4984.56 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: No existing flooring removal required.
- Assumption: No baseboard installation for the bathroom.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f6ecb84e553656dfc9fd9825b1f7e2cd)
