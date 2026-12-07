"""Stage 2 contact sheet: paths and solids as hedges.

Each row is a test shape; each column a ratio of leaf length to hedge width,
with and without an underlayer. Labels give leaf counts and sizes, so the
choice of leaf size can weigh cost as well as looks.

Run with `python -m topiary_logo.stage2 [output path]`.
"""

import math
import sys
from fractions import Fraction
from pathlib import Path

from topiary_logo import svg
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import Growth, HedgeParams, Underlayer, clothe
from topiary_logo.leaves import SHAPES
from topiary_logo.motif import MOTIF
from topiary_logo.palette import LEAFY
from topiary_logo.regions import Ellipse, Rectangle, Region, Stroke, Union

CELL_WIDTH = 260
CELL_HEIGHT = 220
SEED = 1

UNIT = 40
"""Nominal hedge width, as on the logo's grid."""

HALF = UNIT / 2

SHAPE_ROWS: list[tuple[str, Region]] = [
    ("Straight path", Stroke(Branch((Vec(40, 110), Vec(220, 110))), HALF)),
    (
        "Curved path",
        Stroke(Branch.from_cubic(Vec(40, 150), Vec(100, 0), Vec(160, 220), Vec(220, 70)), HALF),
    ),
    ("Corner", Stroke(Branch((Vec(60, 40), Vec(60, 170), Vec(210, 170))), HALF)),
    (
        "T junction",
        Union(
            (
                Stroke(Branch((Vec(40, 45), Vec(220, 45))), HALF),
                Stroke(Branch((Vec(130, 45), Vec(130, 180))), HALF),
            )
        ),
    ),
    ("Rectangle", Rectangle(Vec(45, 45), Vec(170, 130))),
    ("Ellipse", Ellipse(Vec(130, 110), Vec(90, 65))),
    (
        "Ring with a gap",
        Stroke(Branch.arc(Vec(130, 110), 60, math.radians(-50), math.radians(260)), HALF),
    ),
]

# Well within the hedge's body: the inset leaves an underlayer only 40% of
# the width of a path, so its outline is always buried under several leaves.
UNDERLAYER = Underlayer(inset=0.3 * UNIT, shade=0.1)

COLUMNS: list[tuple[Fraction, Underlayer | None]] = [
    (Fraction(1, 3), None),
    (Fraction(1, 3), UNDERLAYER),
    (Fraction(1, 4), None),
    (Fraction(1, 4), UNDERLAYER),
]


def configuration(ratio: Fraction, underlayer: Underlayer | None) -> HedgeParams:
    """Hedge parameters for a leaf of `ratio` times the hedge width.

    Every length is relative to the leaf, so the look holds at any scale.
    """
    leaf = UNIT * float(ratio)
    return HedgeParams(
        spacing=0.8 * leaf,
        underlayer=underlayer,
        sprig_length=1.4 * leaf,
        edge_spacing=0.5 * leaf,
        relief=HALF,
    )


def growth(ratio: Fraction) -> Growth:
    """Uniform growth, before bushiness was introduced in stage 3."""
    leaf = UNIT * float(ratio)
    return Growth(
        swell=0.0,
        tuck=0.75 * leaf,
        twist=0.35,
        wander=0.0,
        shoot_rate=0.0,
        shoot_reach=0.0,
        limit=UNIT / 4,
        angle_jitter=MOTIF.angle_jitter,
        shade_jitter=MOTIF.shade_jitter,
        length_jitter=MOTIF.length_jitter,
    )


def cell(region: Region, ratio: Fraction, underlayer: Underlayer | None) -> Cell:
    motif = MOTIF.scaled_to(UNIT * float(ratio))
    uniform = growth(ratio)
    hedge = clothe(region, motif, lambda _: uniform, configuration(ratio, underlayer), SEED)
    body = svg.hedge(hedge, LEAFY)
    leaves = body.count("<use")
    variant = f"{ratio} + underlayer" if underlayer else f"{ratio}"
    return Cell(f"{variant}: {leaves} leaves, {len(body) / 1024:.0f} KB", body)


def sheet() -> str:
    rows = [
        Row(name, [cell(region, ratio, underlayer) for ratio, underlayer in COLUMNS])
        for name, region in SHAPE_ROWS
    ]
    return layout(
        "Topiary - Stage 2: Paths and solids (labels: leaf length / hedge width)",
        rows,
        CELL_WIDTH,
        CELL_HEIGHT,
        svg.leaf_defs(SHAPES),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-2.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
