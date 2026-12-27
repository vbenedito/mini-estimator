# Eval report: assumptions-list-schema

- Date: 2026-12-27 12:55 UTC
- Code: `a32e459` + uncommitted changes
- Model: `qwen3:8b` (ollama), temperature 0, thinking off
- Runs: 30, one per case

## Summary

Each case has the same weight: repeated runs of a case are averaged first. `Cases` is how many had a value for that metric.

| Metric | Average | Cases |
|---|---|---|
| Valid output | 92.9% | 28 of 30 |
| Item recall | 92.9% | 28 of 30 |
| Item precision | 86.5% | 26 of 30 |
| Quantity accuracy | 81.4% | 26 of 30 |
| Markup accuracy | 65.4% | 26 of 30 |
| Missing work reported | 100.0% | 6 of 30 |
| Declined correctly | 0.0% | 2 of 30 |
| Total cost error (absolute) | 58.7% | 26 of 30 |

| Cost of one run | Value |
|---|---|
| Latency p50 | 21.9 s |
| Latency p95 | 93.9 s |
| Input tokens (average) | 4,336 |
| Output tokens (average) | 214 |
| LLM calls (average) | 3.4 |

## Averages by group

A group has few cases: read it as a hint of where to look, not as proof.

| Group | Cases | Valid output | Item recall | Item precision | Quantity accuracy | Markup accuracy | Missing work reported | Declined correctly | Total cost error (absolute) |
|---|---|---|---|---|---|---|---|---|---|
| basic | 2 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | - | - | 4.2% |
| missing_work | 6 | 100.0% | 100.0% | 69.4% | 75.0% | 66.7% | 100.0% | - | 18.8% |
| nothing_in_catalog | 2 | - | - | - | - | - | - | 0.0% | - |
| units | 6 | 100.0% | 100.0% | 100.0% | 52.8% | 66.7% | - | - | 220.6% |
| similar_items | 6 | 83.3% | 83.3% | 93.3% | 90.0% | 80.0% | - | - | 2.8% |
| user_markup | 3 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | - | - | 0.0% |
| scope_limits | 2 | 100.0% | 100.0% | 75.0% | 100.0% | 50.0% | - | - | 11.6% |
| several_rooms | 3 | 66.7% | 66.7% | 58.3% | 100.0% | 50.0% | - | - | 22.4% |

## Scores by case

| Case | Valid | Recall | Precision | Quantity | Markup | Missing work | Declined | Total error | Time |
|---|---|---|---|---|---|---|---|---|---|
| paint-bedroom-walls | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 24.0 s |
| bathroom-6m2-floor-walls-sink | yes | 100.0% | 100.0% | 66.7% | **no** | - | - | -33.7% | 32.4 s |
| bedroom-lvp-baseboards | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 22.0 s |
| living-room-paint-and-windows | yes | 100.0% | 66.7% | 50.0% | **no** | 100.0% | - | +15.8% | 24.9 s |
| carpet-bedroom-user-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 21.3 s |
| sink-room-not-given | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 10.2 s |
| bathroom-mixed-units | yes | 100.0% | 100.0% | 50.0% | **no** | - | - | +99.1% | 24.1 s |
| kitchen-counter-and-backsplash | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +4.7% | 15.1 s |
| outlets-and-lights | yes | 100.0% | 66.7% | 50.0% | yes | - | - | +10.0% | 14.2 s |
| paint-two-bedrooms | **no** | 0.0% | - | - | - | - | - | - | 26.4 s |
| toilet-and-towel-rack | yes | 100.0% | 100.0% | 100.0% | yes | 100.0% | - | +0.0% | 72.4 s |
| base-cabinets-and-dishwasher | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +28.6% | 18.1 s |
| oak-floor-and-stairs | yes | 100.0% | 100.0% | 0.0% | **no** | 100.0% | - | +38.6% | 24.5 s |
| bathtub-and-water-heater | yes | 100.0% | 50.0% | 100.0% | yes | 100.0% | - | +25.0% | 14.5 s |
| roof-and-gutters | - | - | - | - | - | - | **no** | - | 93.9 s |
| wooden-deck | - | - | - | - | - | - | **no** | - | 16.1 s |
| carpet-metric-bedroom | yes | 100.0% | 100.0% | 0.0% | yes | - | - | -90.7% | 17.4 s |
| bedroom-10-ft-ceiling | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 53.7 s |
| ceiling-from-area | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 34.1 s |
| countertop-in-inches | yes | 100.0% | 100.0% | 0.0% | yes | - | - | +1100.0% | 20.9 s |
| gfci-outlets | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 24.3 s |
| kitchen-sink-and-faucet | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 8.2 s |
| swap-wall-cabinets | **no** | 0.0% | - | - | - | - | - | - | 120.3 s |
| doors-and-trim | yes | 100.0% | 100.0% | 100.0% | **no** | - | - | -4.2% | 21.9 s |
| toilet-no-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 7.6 s |
| tile-35-percent-markup | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 21.9 s |
| only-the-walls | yes | 100.0% | 100.0% | 100.0% | yes | - | - | +0.0% | 17.3 s |
| vinyl-floor-old-one-removed | yes | 100.0% | 50.0% | 100.0% | **no** | - | - | +23.2% | 18.5 s |
| carpet-three-bedrooms | yes | 100.0% | 50.0% | 100.0% | **no** | - | - | +34.2% | 32.2 s |
| two-rooms-two-floors | yes | 100.0% | 66.7% | 100.0% | yes | - | - | +10.7% | 29.8 s |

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
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/e83202cbf889f45435d1ef95ae7f25fd)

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
- Assumption: Floor area converted from square meters to square feet.
- Assumption: Ceiling height assumed to be 2.5 meters.
- Assumption: Wall area includes no deductions for doors or windows.
- Assumption: New sink is installed in the bathroom.
- Assumption: Ceramic tile floor is chosen over porcelain.
- Assumption: Interior wall paint is applied in two coats.
- Assumption: Floor tile installed includes baseboard.
- Assumption: No existing wall tile to remove.
- Assumption: No existing flooring to remove.
- Assumption: No baseboard to install.
- Assumption: No ceiling paint or door painting requested.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/d490a9411a63a384f1f3dd5033502c53)

### bedroom-lvp-baseboards

> Install luxury vinyl plank in a 12 x 10 ft bedroom and new baseboards (Austin, TX)

- Expected: FLR-LVP, quantity 120.00
- Expected: FLR-BASE, quantity 44.00
- Expected markup: 20%
- Got: FLR-LVP, quantity 120.00, 798.00 USD
- Got: FLR-BASE, quantity 44.00, 250.80 USD
- Got markup: 15%, total 1206.12 USD
- Assumption: Room dimensions provided: 12 ft x 10 ft.
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Wall area calculated assuming no doors or windows.
- Assumption: Baseboards installed around the perimeter of the room.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/741b40f6adb2ad80670b33bf11019473)

### living-room-paint-and-windows

> Paint the walls and ceiling of a 15 x 12 ft living room and install two new windows (Chicago)

- Expected: PNT-WALL, quantity 432.00
- Expected: PNT-CEIL, quantity 180.00
- Expected markup: 20%
- Expected to be reported as missing: window
- Got: PNT-WALL, quantity 486.00, 1603.80 USD
- Got: PNT-CEIL, quantity 180.00, 693.00 USD
- Got: PNT-DOOR, quantity 2.00, 264.00 USD
- Got markup: 15%, total 2944.92 USD
- Assumption: Assumed ceiling height of 9 ft.
- Assumption: Assumed two interior doors.
- Assumption: No catalog item for new windows. Include labor cost for installation.
- Assumption: Assumed wall area includes doors and windows.
- Assumption: Assumed floor area is 15 ft x 12 ft.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/7bd8ebcc35f12cf104f7c94fdb1ba4cf)

### carpet-bedroom-user-markup

> Install carpet in a 14 x 12 ft bedroom. Use a 10% markup. (NYC)

- Expected: FLR-CARPET, quantity 168.00
- Expected markup: 10%
- Got: FLR-CARPET, quantity 168.00, 1176.00 USD
- Got markup: 10%, total 1293.60 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Carpet installation cost is $7.00 per sq ft in NYC.
- Assumption: Markup of 10% applied to total cost.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/4ee51c7903eaf14e855f362c0fed1190)

### sink-room-not-given

> Replace the old sink with a new one (Phoenix)

- Expected: PLB-SINK-BATH or PLB-SINK-KIT, quantity 1.00
- Expected markup: 20%
- Got: PLB-SINK-BATH, quantity 1.00, 598.00 USD
- Got markup: 20%, total 717.60 USD
- Assumption: Replacing an old bathroom sink with a new one
- Assumption: Standard installation and plumbing work required
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/ab3315dbd67a8e70e38633bc6feaa2b1)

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
- Assumption: Existing flooring and wall tile removed as part of the renovation.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/d54c30c17671f16f46e9df549830f64b)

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
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/91fe166dde1cf40f456ebc5dc2ef3902)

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
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/74afbf70204478228296ee0e6b785b92)

### paint-two-bedrooms

> Paint the walls of two bedrooms, one 12 x 10 ft and one 14 x 11 ft (Chicago, IL)

- Expected: PNT-WALL, quantity 752.00
- Expected markup: 20%
- **No estimate**: `empty_answer`
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/0148fb0db669d3d2c8bd205eb411d2cf)

### toilet-and-towel-rack

> Replace the toilet and install a heated towel rack in the bathroom (Phoenix, AZ)

- Expected: PLB-TOILET, quantity 1.00
- Expected markup: 20%
- Expected to be reported as missing: towel
- Got: PLB-TOILET, quantity 1.00, 506.00 USD
- Got markup: 20%, total 607.20 USD
- Assumption: No catalog item matches 'heated towel rack'. This work is omitted.
- Assumption: Heated towel rack is not included in the estimate.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/5bc08d2d7d4a77f6451de4efab55862e)

### base-cabinets-and-dishwasher

> Install 12 linear ft of base cabinets and a new dishwasher (Denver)

- Expected: CAB-BASE, quantity 12.00
- Expected markup: 20%
- Expected to be reported as missing: dishwasher
- Got: CAB-BASE, quantity 12.00, 4410.00 USD
- Got: PLB-VANITY, quantity 1.00, 1260.00 USD
- Got markup: 20%, total 6804.00 USD
- Assumption: No dishwasher catalog item found
- Assumption: Dishwasher installed as a single unit
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/57ac9af67c29fcb24252854bfce909fd)

### oak-floor-and-stairs

> Install oak hardwood flooring in a 16 x 14 ft living room and refinish the wood stairs (New York)

- Expected: FLR-HWD-OAK, quantity 224.00
- Expected markup: 20%
- Expected to be reported as missing: stair
- Got: FLR-HWD-OAK, quantity 224.00, 4390.40 USD
- Got: FLR-HWD-OAK, quantity 100.00, 1960.00 USD
- Got markup: 15%, total 7302.96 USD
- Assumption: Oak hardwood flooring installed in the living room.
- Assumption: Refinished wood stairs assumed to be 100 sq_ft.
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/d3f4c40d3e5c99b9ea01d6c5574f59b6)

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
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/ae0439c04116316333e5fbffada2368f)

### roof-and-gutters

> Replace the roof shingles and the gutters (Austin, TX)

- Expected: no estimate, and a text that says why
- Expected to be reported as missing: roof, gutter
- **No estimate**: `step_limit`
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/7834d481050c35d74c07070622f2e371)

### wooden-deck

> Build a 16 x 12 ft wooden deck in the backyard (Chicago)

- Expected: no estimate, and a text that says why
- Expected to be reported as missing: deck
- Got: FLR-HWD-OAK, quantity 192.00, 2956.80 USD
- Got markup: 20%, total 3548.16 USD
- Assumption: Deck built on ground level with no additional structural support required.
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Wooden deck installed on ground level with no additional structural support required.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/1fdba9cf8e639bf3a674894f816d602f)

### carpet-metric-bedroom

> Install carpet in a 4 x 3.5 m bedroom (Chicago)

- Expected: FLR-CARPET, quantity 150.69
- Expected markup: 20%
- Got: FLR-CARPET, quantity 14.00, 77.00 USD
- Got markup: 20%, total 92.40 USD
- Assumption: Carpet installation assumed to cover the entire floor area of the bedroom.
- Assumption: Ceiling height of 2.5 m assumed for wall area calculation.
- Assumption: Room assumed to be square, because only its floor area was given.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/ee19ce039209347edd40d22a3963d6b1)

### bedroom-10-ft-ceiling

> Paint the walls of a 14 x 10 ft bedroom with a 10 ft ceiling (Phoenix)

- Expected: PNT-WALL, quantity 480.00
- Expected markup: 20%
- Got: PNT-WALL, quantity 480.00, 1324.80 USD
- Got markup: 20%, total 1589.76 USD
- Assumption: Paint applied in 2 coats
- Assumption: Wall area calculated as 480 sq ft
- Assumption: Ceiling height of 10 ft
- Assumption: No deductions for doors or windows
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/3ada4d4d1b380b1b2df3596f8a737fa4)

### ceiling-from-area

> Paint the ceiling of a 200 sq ft living room (Austin)

- Expected: PNT-CEIL, quantity 200.00
- Expected markup: 20%
- Got: PNT-CEIL, quantity 200.00, 666.00 USD
- Got markup: 20%, total 799.20 USD
- Assumption: Ceiling paint applied in 2 coats.
- Assumption: Wall area calculated assuming a square room with 9 ft ceiling height.
- Assumption: No doors or windows deducted from wall area or perimeter.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/a7995abe125ddb13ca1acb654b2961ef)

### countertop-in-inches

> Install a laminate countertop 8 ft long and 25 inches deep (Denver)

- Expected: CTR-LAMINATE, quantity 16.67
- Expected markup: 20%
- Got: CTR-LAMINATE, quantity 200.00, 6300.00 USD
- Got markup: 20%, total 7560.00 USD
- Assumption: Countertop installed in a rectangular room with 8 ft length and 25 inches depth converted to feet.
- Assumption: Ceiling height assumed to be 96 inches (8 ft).
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/8c782d4161999a87c6dd8229fa6355b0)

### gfci-outlets

> Install 3 GFCI outlets in the kitchen (NYC)

- Expected: ELC-GFCI, quantity 3.00
- Expected markup: 20%
- Got: ELC-GFCI, quantity 3.00, 924.00 USD
- Got markup: 20%, total 1108.80 USD
- Assumption: 3 GFCI outlets installed in the kitchen
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/73903c02b51415ab6546948dcfff3101)

### kitchen-sink-and-faucet

> Replace the kitchen sink and faucet (SF)

- Expected: PLB-SINK-KIT, quantity 1.00
- Expected markup: 20%
- Got: PLB-SINK-KIT, quantity 1.00, 1305.00 USD
- Got markup: 20%, total 1566.00 USD
- Assumption: Kitchen sink and faucet installed kit selected
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/acb7aa803e6085a794707004b8306b15)

### swap-wall-cabinets

> Remove 10 linear ft of old kitchen cabinets and install 10 linear ft of new wall cabinets (Chicago, IL)

- Expected: DEM-CAB, quantity 10.00
- Expected: CAB-WALL, quantity 10.00
- Expected markup: 20%
- **No estimate**: `step_limit`
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/aab197601a472793c1c7509d3a58a9d9)

### doors-and-trim

> Paint 4 interior doors and 60 linear ft of trim (Austin, TX)

- Expected: PNT-DOOR, quantity 4.00
- Expected: PNT-TRIM, quantity 60.00
- Expected markup: 20%
- Got: PNT-DOOR, quantity 4.00, 456.00 USD
- Got: PNT-TRIM, quantity 60.00, 142.80 USD
- Got markup: 15%, total 688.62 USD
- Assumption: Trim painting is priced per linear foot as specified
- Assumption: Interior door painting is priced per door as specified
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/dcd83e9072a784cd43d3819c050be7d4)

### toilet-no-markup

> Replace the toilet. Do not add any markup. (Denver, CO)

- Expected: PLB-TOILET, quantity 1.00
- Expected markup: 0%
- Got: PLB-TOILET, quantity 1.00, 577.50 USD
- Got markup: 0%, total 577.50 USD
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f209af519d6979e524cf04eaa2397318)

### tile-35-percent-markup

> Install porcelain tile on the floor of a 10 x 8 ft kitchen. Add 35% for overhead and profit. (Phoenix, AZ)

- Expected: FLR-TILE-POR, quantity 80.00
- Expected markup: 35%
- Got: FLR-TILE-POR, quantity 80.00, 1104.00 USD
- Got markup: 35%, total 1490.40 USD
- Assumption: Porcelain tile installed at $13.80 per square foot.
- Assumption: Floor area of 80 square feet calculated from room dimensions 10 ft x 8 ft.
- Assumption: Markup of 35% added for overhead and profit.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/6d0c050b8332e295455ed2c269f36819)

### only-the-walls

> Paint only the walls of a 13 x 11 ft dining room. Do not paint the ceiling or the trim. (San Francisco)

- Expected: PNT-WALL, quantity 384.00
- Expected markup: 20%
- Got: PNT-WALL, quantity 384.00, 1670.40 USD
- Got markup: 20%, total 2004.48 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Painting only the walls of the dining room, no ceiling or trim.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f58a1d06e37ba8bc9ae141e81bf7189d)

### vinyl-floor-old-one-removed

> Install vinyl plank flooring in a 15 x 10 ft office. The old floor is already removed and the current baseboards stay. (Denver)

- Expected: FLR-LVP, quantity 150.00
- Expected markup: 20%
- Got: FLR-LVP, quantity 150.00, 1102.50 USD
- Got: FLR-BASE, quantity 50.00, 315.00 USD
- Got markup: 15%, total 1630.13 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Old flooring removed as part of the scope.
- Assumption: Baseboards stay and are reused.
- Assumption: Vinyl plank flooring installed over existing baseboards.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/ff01e09d330a57ce3600d71f7d9afc08)

### carpet-three-bedrooms

> Install carpet in three bedrooms: 12 x 10 ft, 11 x 10 ft and 14 x 12 ft (Austin)

- Expected: FLR-CARPET, quantity 398.00
- Expected markup: 20%
- Got: FLR-CARPET, quantity 398.00, 1890.50 USD
- Got: DEM-FLOOR, quantity 398.00, 756.20 USD
- Got markup: 15%, total 3043.71 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Carpet installation includes underpadding and tack strips.
- Assumption: Three bedrooms with dimensions 12x10 ft, 11x10 ft, and 14x12 ft.
- Assumption: Floor area calculated as sum of individual room areas: 120 + 110 + 168 = 398 sq ft.
- Assumption: Demolition of existing flooring for all three bedrooms.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/b8aae0ff013fed3a42e9b645b8d64a55)

### two-rooms-two-floors

> Install ceramic tile on the floor of an 8 x 6 ft bathroom and oak hardwood in a 14 x 12 ft bedroom (New York, NY)

- Expected: FLR-TILE-CER, quantity 48.00
- Expected: FLR-HWD-OAK, quantity 168.00
- Expected markup: 20%
- Got: FLR-TILE-CER, quantity 48.00, 806.40 USD
- Got: FLR-HWD-OAK, quantity 168.00, 3292.80 USD
- Got: FLR-BASE, quantity 52.00, 436.80 USD
- Got markup: 20%, total 5443.20 USD
- Assumption: Ceiling height assumed to be 8 ft.
- Assumption: Doors and windows not deducted from wall area or perimeter.
- Assumption: Ceramic tile and oak hardwood are installed as specified.
- Assumption: Baseboard is installed along the perimeter of both rooms.
- Assumption: Default markup of 20% applied.
- [Trace](https://us.cloud.langfuse.com/project/cmxqol6jf04jrad0ei01klvh9/traces/f44dc1ddc8497544d8f35085d65fbbc6)
