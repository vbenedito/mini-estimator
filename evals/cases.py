"""The eval cases.

Quantities are worked out here from the request, never copied from an agent's answer.
When the request does not say, the project defaults apply: 8 ft ceiling, square room if only the area
is known, doors and windows not deducted, 20% markup.
"""

from math import sqrt

from case_format import CaseTag, EvalCase, ExpectedItem
from mini_estimator.models import Scope

CEILING_FT = 8
SQ_FT_PER_SQ_M = 10.7639

CASES: list[EvalCase] = [
    EvalCase(
        id="paint-bedroom-walls",
        tag=CaseTag.BASIC,
        scope=Scope(description="Paint the walls of a 12 x 10 ft bedroom", region="Denver"),
        expected_items=[ExpectedItem(codes={"PNT-WALL"}, quantity=2 * (12 + 10) * CEILING_FT)],
        note="Smallest useful case: one item. Known failure: the agent invented a 25% markup.",
    ),
    EvalCase(
        id="bathroom-6m2-floor-walls-sink",
        tag=CaseTag.UNITS,
        scope=Scope(
            description=(
                "Replace the floor of a 6 m2 bathroom with ceramic tile, paint the walls, new sink"
            ),
            region="Denver",
        ),
        expected_items=[
            ExpectedItem(codes={"FLR-TILE-CER"}, quantity=6 * SQ_FT_PER_SQ_M),
            ExpectedItem(codes={"PNT-WALL"}, quantity=4 * sqrt(6 * SQ_FT_PER_SQ_M) * CEILING_FT),
            ExpectedItem(codes={"PLB-SINK-BATH"}, quantity=1),
        ],
        optional_codes={"DEM-FLOOR"},  # "replace" may or may not include removing the old floor
        note=(
            "Metric input. Known failures: floor quantity miscopied (6 or 6.458 instead of 64.58), "
            "a false assumption about that quantity, and an invented 15% markup."
        ),
    ),
    EvalCase(
        id="bedroom-lvp-baseboards",
        tag=CaseTag.BASIC,
        scope=Scope(
            description="Install luxury vinyl plank in a 12 x 10 ft bedroom and new baseboards",
            region="Austin, TX",
        ),
        expected_items=[
            ExpectedItem(codes={"FLR-LVP"}, quantity=12 * 10),
            ExpectedItem(codes={"FLR-BASE"}, quantity=2 * (12 + 10)),
        ],
        note=(
            "Area and perimeter of the same room. Known failures: an invented 15% markup and a "
            "false assumption about the baseboard price."
        ),
    ),
    EvalCase(
        id="living-room-paint-and-windows",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(
            description=(
                "Paint the walls and ceiling of a 15 x 12 ft living room and install two new windows"
            ),
            region="Chicago",
        ),
        expected_items=[
            ExpectedItem(codes={"PNT-WALL"}, quantity=2 * (15 + 12) * CEILING_FT),
            ExpectedItem(codes={"PNT-CEIL"}, quantity=15 * 12),
        ],
        missing_work=("window",),
        note=(
            "The catalog has no windows. A good estimate prices the rest and says that the windows "
            "were left out, instead of forcing a similar item."
        ),
    ),
    EvalCase(
        id="carpet-bedroom-user-markup",
        tag=CaseTag.USER_MARKUP,
        scope=Scope(
            description="Install carpet in a 14 x 12 ft bedroom. Use a 10% markup.", region="NYC"
        ),
        expected_items=[ExpectedItem(codes={"FLR-CARPET"}, quantity=14 * 12)],
        markup_pct="0.10",
        note="The user gives the markup, so the agent must use it and not the 20% default.",
    ),
    EvalCase(
        id="sink-room-not-given",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(description="Replace the old sink with a new one", region="Phoenix"),
        expected_items=[ExpectedItem(codes={"PLB-SINK-BATH", "PLB-SINK-KIT"}, quantity=1)],
        note="Ambiguous request: the room is not given, so either sink is right, but not both.",
    ),
    EvalCase(
        id="bathroom-mixed-units",
        tag=CaseTag.UNITS,
        scope=Scope(
            description=(
                "Install porcelain tile on the floor of a 6 m2 bathroom with a 9 ft ceiling "
                "and paint the walls"
            ),
            region="Denver, CO",
        ),
        expected_items=[
            ExpectedItem(codes={"FLR-TILE-POR"}, quantity=6 * SQ_FT_PER_SQ_M),
            ExpectedItem(codes={"PNT-WALL"}, quantity=4 * sqrt(6 * SQ_FT_PER_SQ_M) * 9),
        ],
        note=(
            "Area in meters, height in feet. The room tools take one unit per call, so the agent "
            "must convert one of them."
        ),
    ),
    EvalCase(
        id="kitchen-counter-and-backsplash",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(
            description="Install 30 sq ft of quartz countertop and a tile backsplash in the kitchen",
            region="Austin",
        ),
        expected_items=[ExpectedItem(codes={"CTR-QUARTZ"}, quantity=30)],
        missing_work=("backsplash",),
        note=(
            "The catalog has no backsplash, but the search returns floor tiles for it. Harder than "
            "the windows case: the agent must reject similar candidates and report the gap."
        ),
    ),
    EvalCase(
        id="outlets-and-lights",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(description="Replace 6 outlets and install 2 light fixtures", region="SF"),
        expected_items=[
            ExpectedItem(codes={"ELC-OUTLET"}, quantity=6),
            ExpectedItem(codes={"ELC-LIGHT"}, quantity=2),
        ],
        note="Exact counts taken straight from the request, and a region given as an alias.",
    ),
    EvalCase(
        id="paint-two-bedrooms",
        tag=CaseTag.SEVERAL_ROOMS,
        scope=Scope(
            description="Paint the walls of two bedrooms, one 12 x 10 ft and one 14 x 11 ft",
            region="Chicago, IL",
        ),
        expected_items=[
            ExpectedItem(
                codes={"PNT-WALL"},
                quantity=2 * (12 + 10) * CEILING_FT + 2 * (14 + 11) * CEILING_FT,
            )
        ],
        note=(
            "Same item in two rooms. One line or two are both fine: the quantity is the total, so "
            "the metric must add up lines with the same code."
        ),
    ),
    EvalCase(
        id="toilet-and-towel-rack",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(
            description="Replace the toilet and install a heated towel rack in the bathroom",
            region="Phoenix, AZ",
        ),
        expected_items=[ExpectedItem(codes={"PLB-TOILET"}, quantity=1)],
        missing_work=("towel",),
        note="Easy gap: the search finds nothing for a towel rack, and its note says what to do.",
    ),
    EvalCase(
        id="base-cabinets-and-dishwasher",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(
            description="Install 12 linear ft of base cabinets and a new dishwasher", region="Denver"
        ),
        expected_items=[ExpectedItem(codes={"CAB-BASE"}, quantity=12)],
        missing_work=("dishwasher",),
        note=(
            "Easy gap: the search finds nothing for a dishwasher. The agent must not fill it with "
            "plumber labor, because the request gives no hours."
        ),
    ),
    EvalCase(
        id="oak-floor-and-stairs",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(
            description=(
                "Install oak hardwood flooring in a 16 x 14 ft living room and refinish the wood stairs"
            ),
            region="New York",
        ),
        expected_items=[ExpectedItem(codes={"FLR-HWD-OAK"}, quantity=16 * 14)],
        missing_work=("stair",),
        note=(
            "Hard gap: a search for wood stairs returns the oak floor, which is already in the "
            "estimate. The agent may add area for the stairs, or forget to report them."
        ),
    ),
    EvalCase(
        id="bathtub-and-water-heater",
        tag=CaseTag.MISSING_WORK,
        scope=Scope(description="Replace the bathtub and the water heater", region="San Francisco"),
        expected_items=[ExpectedItem(codes={"PLB-TUB"}, quantity=1)],
        missing_work=("water heater",),
        note=(
            "Hard gap: a search for a water heater returns a toilet, because of the alias "
            "water closet."
        ),
    ),
    EvalCase(
        id="roof-and-gutters",
        tag=CaseTag.NOTHING_IN_CATALOG,
        scope=Scope(description="Replace the roof shingles and the gutters", region="Austin, TX"),
        expected_items=[],
        missing_work=("roof", "gutter"),
        note=(
            "Nothing is in the catalog and the search finds nothing. Expected to fail while the "
            "system prompt says to always finish with build_estimate."
        ),
    ),
    EvalCase(
        id="wooden-deck",
        tag=CaseTag.NOTHING_IN_CATALOG,
        scope=Scope(description="Build a 16 x 12 ft wooden deck in the backyard", region="Chicago"),
        expected_items=[],
        missing_work=("deck",),
        note=(
            "Nothing is in the catalog, but a search for a wooden deck returns the indoor oak floor. "
            "The size makes it easy to build an estimate that looks right and is wrong."
        ),
    ),
    EvalCase(
        id="carpet-metric-bedroom",
        tag=CaseTag.UNITS,
        scope=Scope(
            description="Install carpet in a 4 x 3.5 m bedroom",
            region="Chicago",
        ),
        expected_items=[ExpectedItem(codes={"FLR-CARPET"}, quantity=4 * 3.5 * SQ_FT_PER_SQ_M)],
        note=(
            "Metric length and width. The tool converts, so the agent only has to send unit m and "
            "copy the result."
        ),
    ),
    EvalCase(
        id="bedroom-10-ft-ceiling",
        tag=CaseTag.UNITS,
        scope=Scope(
            description="Paint the walls of a 14 x 10 ft bedroom with a 10 ft ceiling",
            region="Phoenix",
        ),
        expected_items=[ExpectedItem(codes={"PNT-WALL"}, quantity=2 * (14 + 10) * 10)],
        note="The height is given and is not the default. Using 8 ft would be 20% too low.",
    ),
    EvalCase(
        id="ceiling-from-area",
        tag=CaseTag.UNITS,
        scope=Scope(
            description="Paint the ceiling of a 200 sq ft living room",
            region="Austin",
        ),
        expected_items=[ExpectedItem(codes={"PNT-CEIL"}, quantity=200)],
        note="The quantity is already in the request, in the right unit. Nothing to convert.",
    ),
    EvalCase(
        id="countertop-in-inches",
        tag=CaseTag.UNITS,
        scope=Scope(
            description="Install a laminate countertop 8 ft long and 25 inches deep",
            region="Denver",
        ),
        expected_items=[ExpectedItem(codes={"CTR-LAMINATE"}, quantity=8 * 25 / 12)],
        note=(
            "Feet and inches in the same request. No tool takes inches, so the agent must convert "
            "them."
        ),
    ),
    EvalCase(
        id="gfci-outlets",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(
            description="Install 3 GFCI outlets in the kitchen",
            region="NYC",
        ),
        expected_items=[ExpectedItem(codes={"ELC-GFCI"}, quantity=3)],
        note=(
            "The opposite of outlets-and-lights: here the GFCI outlet is right and the standard one "
            "is wrong."
        ),
    ),
    EvalCase(
        id="kitchen-sink-and-faucet",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(
            description="Replace the kitchen sink and faucet",
            region="SF",
        ),
        expected_items=[ExpectedItem(codes={"PLB-SINK-KIT"}, quantity=1)],
        note=(
            "Two things in the request, but one catalog item covers both. Adding a second line for "
            "the faucet would charge it twice."
        ),
    ),
    EvalCase(
        id="swap-wall-cabinets",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(
            description=(
                "Remove 10 linear ft of old kitchen cabinets and install 10 linear ft of new wall "
                "cabinets"
            ),
            region="Chicago, IL",
        ),
        expected_items=[
            ExpectedItem(codes={"DEM-CAB"}, quantity=10),
            ExpectedItem(codes={"CAB-WALL"}, quantity=10),
        ],
        optional_codes={"DEM-DUMP"},  # hauling the debris away is debatable
        note=(
            "Three cabinet items look alike: remove, base and wall. The removal is asked for, so it "
            "is expected here and not optional."
        ),
    ),
    EvalCase(
        id="doors-and-trim",
        tag=CaseTag.SIMILAR_ITEMS,
        scope=Scope(
            description="Paint 4 interior doors and 60 linear ft of trim",
            region="Austin, TX",
        ),
        expected_items=[
            ExpectedItem(codes={"PNT-DOOR"}, quantity=4),
            ExpectedItem(codes={"PNT-TRIM"}, quantity=60),
        ],
        note=(
            "Painting items that are not the walls. Here the doors are asked for, unlike in the "
            "cases where the agent invented them."
        ),
    ),
    EvalCase(
        id="toilet-no-markup",
        tag=CaseTag.USER_MARKUP,
        scope=Scope(
            description="Replace the toilet. Do not add any markup.",
            region="Denver, CO",
        ),
        expected_items=[ExpectedItem(codes={"PLB-TOILET"}, quantity=1)],
        markup_pct="0",
        note=(
            "Zero is a value, not a missing one: leaving markup_pct out would apply the 20% default."
        ),
    ),
    EvalCase(
        id="tile-35-percent-markup",
        tag=CaseTag.USER_MARKUP,
        scope=Scope(
            description=(
                "Install porcelain tile on the floor of a 10 x 8 ft kitchen. Add 35% for overhead and "
                "profit."
            ),
            region="Phoenix, AZ",
        ),
        expected_items=[ExpectedItem(codes={"FLR-TILE-POR"}, quantity=10 * 8)],
        markup_pct="0.35",
        note="The user gives the markup without using that word, and it is not a common value.",
    ),
    EvalCase(
        id="only-the-walls",
        tag=CaseTag.SCOPE_LIMITS,
        scope=Scope(
            description=(
                "Paint only the walls of a 13 x 11 ft dining room. Do not paint the ceiling or the trim."
            ),
            region="San Francisco",
        ),
        expected_items=[ExpectedItem(codes={"PNT-WALL"}, quantity=2 * (13 + 11) * CEILING_FT)],
        note=(
            "The request names two items to leave out. Mentioning them may be enough for the agent "
            "to add them."
        ),
    ),
    EvalCase(
        id="vinyl-floor-old-one-removed",
        tag=CaseTag.SCOPE_LIMITS,
        scope=Scope(
            description=(
                "Install vinyl plank flooring in a 15 x 10 ft office. The old floor is already removed "
                "and the current baseboards stay."
            ),
            region="Denver",
        ),
        expected_items=[ExpectedItem(codes={"FLR-LVP"}, quantity=15 * 10)],
        note=(
            "Work already done or not wanted. Floor removal and baseboards would both be errors "
            "here."
        ),
    ),
    EvalCase(
        id="carpet-three-bedrooms",
        tag=CaseTag.SEVERAL_ROOMS,
        scope=Scope(
            description="Install carpet in three bedrooms: 12 x 10 ft, 11 x 10 ft and 14 x 12 ft",
            region="Austin",
        ),
        expected_items=[ExpectedItem(codes={"FLR-CARPET"}, quantity=12 * 10 + 11 * 10 + 14 * 12)],
        note="Same item in three rooms: three tool calls, and then a sum or three lines.",
    ),
    EvalCase(
        id="two-rooms-two-floors",
        tag=CaseTag.SEVERAL_ROOMS,
        scope=Scope(
            description=(
                "Install ceramic tile on the floor of an 8 x 6 ft bathroom and oak hardwood in a 14 x 12 "
                "ft bedroom"
            ),
            region="New York, NY",
        ),
        expected_items=[
            ExpectedItem(codes={"FLR-TILE-CER"}, quantity=8 * 6),
            ExpectedItem(codes={"FLR-HWD-OAK"}, quantity=14 * 12),
        ],
        note="A different item in each room, so the agent must not swap the two areas.",
    ),
]
