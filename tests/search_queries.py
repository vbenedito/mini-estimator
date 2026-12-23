"""Search queries with the catalog items a good search must find.

DEV: used while writing the aliases and the ranking. A good score here is expected.
HELD_OUT: written before the aliases and never used to choose one. This is the honest score.
          If you add an alias because a HELD_OUT query failed, move that query to DEV.

An empty set means the catalog has no such item.
"""

COUNTERTOPS = {"CTR-QUARTZ", "CTR-GRANITE", "CTR-LAMINATE"}
SINKS = {"PLB-SINK-BATH", "PLB-SINK-KIT"}
FLOOR_TILES = {"FLR-TILE-CER", "FLR-TILE-POR"}

DEV: dict[str, set[str]] = {
    "new sink": SINKS,
    "vinyl floor": {"FLR-LVP"},
    "paint the walls": {"PNT-WALL"},
    "replace toilet": {"PLB-TOILET"},
    "remove old cabinets": {"DEM-CAB"},
    "hardwood floors": {"FLR-HWD-OAK"},
    "baseboards": {"FLR-BASE"},
    "quartz counters": {"CTR-QUARTZ"},
    "light fixtures": {"ELC-LIGHT"},
    "LVP": {"FLR-LVP"},
    "tear out the carpet": {"DEM-FLOOR"},
    "wood floor": {"FLR-HWD-OAK"},
    "skirting boards": {"FLR-BASE"},
    "commode": {"PLB-TOILET"},
    "worktop": COUNTERTOPS,
    "bath fan": {"ELC-FAN"},
    "demo tile": {"DEM-TILE-WALL", "DEM-FLOOR"},
    "roof shingles": set(),
    "new windows": set(),
    "drywall repair": set(),
    "tile backsplash": set(),
    "replace the front door": set(),
}

HELD_OUT: dict[str, set[str]] = {
    "ceramic tile flooring": {"FLR-TILE-CER"},
    "bathroom floor tiles": FLOOR_TILES,
    "wall painting": {"PNT-WALL"},
    "repaint bedroom ceiling": {"PNT-CEIL"},
    "washbasin": {"PLB-SINK-BATH"},
    "bathroom faucet": {"PLB-SINK-BATH"},
    "kitchen counters": COUNTERTOPS,
    "upper cabinets": {"CAB-WALL"},
    "lower kitchen cabinets": {"CAB-BASE"},
    "electrical sockets": {"ELC-OUTLET", "ELC-GFCI"},
    "ceiling lamp": {"ELC-LIGHT"},
    "bathroom ventilation": {"ELC-FAN"},
    "soaking tub": {"PLB-TUB"},
    "shower faucet": {"PLB-SHOWER-VALVE"},
    "wall-to-wall carpeting": {"FLR-CARPET"},
    "trash removal": {"DEM-DUMP"},
    "rip up old floor": {"DEM-FLOOR"},
    "parquet": {"FLR-HWD-OAK"},
    "water heater": set(),
    "fence": set(),
    "insulation": set(),
    "air conditioning": set(),
}
