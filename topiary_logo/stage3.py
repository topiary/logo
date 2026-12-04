"""Stage 3 contact sheet: bushiness, uniform and varying across the plane.

Run with `python -m topiary_logo.stage3 [output path]`.
"""

import math
import sys
from pathlib import Path

from topiary_logo import style, svg
from topiary_logo.bushiness import Bushiness, gradient, growth_field, uniform
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import clothe
from topiary_logo.leaves import SHAPES
from topiary_logo.palette import LEAFY
from topiary_logo.regions import Ellipse, Rectangle, Region, Stroke, Union

CELL_WIDTH = 260
CELL_HEIGHT = 220
SEED = 1

UNIT = 40
"""Nominal hedge width, as on the logo's grid."""

HALF = UNIT / 2

STRAIGHT = Stroke(Branch((Vec(40, 110), Vec(220, 110))), HALF)
RECTANGLE = Rectangle(Vec(50, 50), Vec(160, 120))

# The diagonal of the cell, as the logo's gradient runs from its top-left.
DIAGONAL = gradient(Vec(30, 30), Vec(230, 190))
LEFT_TO_RIGHT = gradient(Vec(40, 0), Vec(220, 0))

# Two hedges one corridor apart, with guides where the clearance limit lies.
CORRIDOR = Union(
    (
        Stroke(Branch((Vec(40, 70), Vec(220, 70))), HALF),
        Stroke(Branch((Vec(40, 150), Vec(220, 150))), HALF),
    )
)


def hedge_cell(label: str, region: Region, bushiness: Bushiness, seed: int = SEED) -> Cell:
    growth = growth_field(bushiness, style.manicured(UNIT), style.overgrown(UNIT))
    h = clothe(region, style.motif(UNIT), growth, style.hedge(UNIT), seed)
    return Cell(f"{label}: {len(h.leaves)} leaves", svg.hedge(h, LEAFY))


def corridor_cell(bushiness: float, seed: int) -> Cell:
    cell = hedge_cell(f"bushiness {bushiness:g}", CORRIDOR, uniform(bushiness), seed)
    limit = style.overgrown(UNIT).limit
    guides = "".join(
        f'<line x1="20" y1="{y:g}" x2="240" y2="{y:g}" stroke="#c33" '
        'stroke-width="0.75" stroke-dasharray="4 3"/>'
        for y in (70 + HALF + limit, 150 - HALF - limit)
    )
    return Cell(cell.label, cell.body + guides)


def sheet() -> str:
    levels = (0, 0.25, 0.5, 0.75, 1)
    rows = [
        Row(
            "Uniform: path",
            [hedge_cell(f"bushiness {b:g}", STRAIGHT, uniform(b)) for b in levels],
        ),
        Row(
            "Uniform: rectangle",
            [hedge_cell(f"bushiness {b:g}", RECTANGLE, uniform(b)) for b in levels],
        ),
        Row(
            "Gradient (overgrown at top-left or left)",
            [
                hedge_cell("path", STRAIGHT, LEFT_TO_RIGHT),
                hedge_cell(
                    "curve",
                    Stroke(
                        Branch.from_cubic(Vec(40, 150), Vec(100, 0), Vec(160, 220), Vec(220, 70)),
                        HALF,
                    ),
                    DIAGONAL,
                ),
                hedge_cell("rectangle", RECTANGLE, DIAGONAL),
                hedge_cell("ellipse", Ellipse(Vec(130, 110), Vec(90, 65)), DIAGONAL),
                hedge_cell(
                    "ring",
                    Stroke(
                        Branch.arc(Vec(130, 110), 60, math.radians(-50), math.radians(260)),
                        HALF,
                    ),
                    DIAGONAL,
                ),
            ],
        ),
        Row(
            "Clearance (dashes: limit)",
            [
                corridor_cell(0, 1),
                corridor_cell(1, 1),
                corridor_cell(1, 2),
                corridor_cell(1, 3),
            ],
        ),
    ]
    return layout(
        "Topiary - Stage 3: Bushiness",
        rows,
        CELL_WIDTH,
        CELL_HEIGHT,
        svg.leaf_defs(SHAPES),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-3.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
