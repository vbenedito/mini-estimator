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
]
