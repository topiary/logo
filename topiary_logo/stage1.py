"""Stage 1 contact sheet: single sprigs, varying one brush parameter per row.

Run with `python -m topiary_logo.stage1 [output path]`.
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

from topiary_logo import svg
from topiary_logo.brush import BrushParams, ParamsField, brush, constant
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Branch, Vec
from topiary_logo.leaves import ELLIPTIC, LANCEOLATE, OBOVATE, OVATE, SHAPES
from topiary_logo.palette import LEAFY

CELL_WIDTH = 220
CELL_HEIGHT = 170
SEED = 1

BRANCH = Branch.from_cubic(Vec(40, 120), Vec(85, 70), Vec(130, 125), Vec(180, 60))

# Reflects the preferences from reviewing this sheet.
DEFAULT = BrushParams(
    shapes=((OVATE, 2), (ELLIPTIC, 1), (LANCEOLATE, 1)),
    leaf_length=20,
    length_jitter=0.3,
    taper=0.4,
    spacing=5.5,
    angle=math.radians(55),
    angle_jitter=math.radians(15),
    overhang=2,
    stray_rate=0,
    stray_reach=0,
    shade_jitter=0.15,
)


def sprig(label: str, field: ParamsField, seed: int = SEED) -> Cell:
    body = svg.stem(BRANCH) + svg.leaves(brush(BRANCH, field, seed), LEAFY)
    return Cell(label, body)


def vary(label: str, **changes: object) -> Cell:
    return sprig(label, constant(replace(DEFAULT, **changes)))


def ramp(attribute: str, low: float, high: float) -> ParamsField:
    """A field varying one parameter linearly from the cell's left to its right."""

    def field(p: Vec) -> BrushParams:
        t = min(max(p.x / CELL_WIDTH, 0.0), 1.0)
        return replace(DEFAULT, **{attribute: low + (high - low) * t})

    return field


def unkempt(overhang: float, stray_rate: float, stray_reach: float) -> Cell:
    return vary(
        f"{overhang:g} / {stray_rate:g} / {stray_reach:g}",
        overhang=overhang,
        stray_rate=stray_rate,
        stray_reach=stray_reach,
    )


def sheet() -> str:
    rows = [
        Row(
            "Leaf shape",
            [
                vary(shape.name, shapes=((shape, 1),))
                for shape in (ELLIPTIC, LANCEOLATE, OVATE, OBOVATE)
            ]
            + [vary("mixed 2:1:1", shapes=DEFAULT.shapes)],
        ),
        Row(
            "Leaf angle (deg)",
            [vary(f"{d}", angle=math.radians(d)) for d in (25, 40, 55, 70, 85)],
        ),
        Row("Spacing", [vary(f"{s:g}", spacing=s) for s in (3, 4.5, 6, 8, 11)]),
        Row("Leaf length", [vary(f"{n:g}", leaf_length=n) for n in (10, 13, 16, 20, 24)]),
        Row("Taper", [vary(f"{t:g}", taper=t) for t in (0, 0.2, 0.4, 0.6, 0.8)]),
        Row(
            "Overhang / stray rate / stray reach",
            [
                unkempt(0, 0, 0),
                unkempt(2, 0, 0),
                unkempt(5, 0.05, 5),
                unkempt(8, 0.1, 9),
                unkempt(12, 0.15, 14),
            ],
        ),
        Row("Shade jitter", [vary(f"{j:g}", shade_jitter=j) for j in (0, 0.15, 0.3, 0.45, 0.6)]),
        Row("Seed", [sprig(f"{s}", constant(DEFAULT), seed=s) for s in (1, 2, 3, 4, 5)]),
        Row(
            "Spatial field (left to right)",
            [
                sprig("overhang 0 to 12", ramp("overhang", 0, 12)),
                sprig("stray rate 0 to 0.3", ramp("stray_rate", 0, 0.3)),
                sprig("leaf length 10 to 22", ramp("leaf_length", 10, 22)),
            ],
        ),
    ]
    return layout(
        "Topiary - Stage 1: Motif",
        rows,
        CELL_WIDTH,
        CELL_HEIGHT,
        svg.leaf_defs(SHAPES),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-1.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
