"""Stage 5 contact sheet: the logo with a gradient of bushiness.

The gradient runs from overgrown at the top-left (the T's bar) to manicured
at the bottom-right (where the y's tail turns): from badly formatted code to
well formatted, corner to corner and sharpened. The plan shades the letters
by bushiness (darker is bushier) and marks lines of equal bushiness. The
logo follows at a few seeds.

Run with `python -m topiary_logo.stage5 [output path]`.
"""

import sys
from pathlib import Path

from topiary_logo import style, svg
from topiary_logo.bushiness import Linear, corner_to_corner, sharpened
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Vec
from topiary_logo.leaves import SHAPES
from topiary_logo.logo import COLUMNS, ROWS
from topiary_logo.palette import LEAFY
from topiary_logo.stage4 import HEIGHT, LETTERS, MARGIN, UNIT, WIDTH, logo

TOP_LEFT = Vec(MARGIN, MARGIN)
BOTTOM_RIGHT = TOP_LEFT + Vec(COLUMNS, ROWS) * UNIT

def level(field: Linear, linear: float) -> tuple[Vec, Vec]:
    """Where the linear field takes the given value, within the logo's grid."""
    s = field.slope
    c = (1 - linear) + s.dot(field.origin)
    ends = [
        Vec(x, (c - s.x * x) / s.y)
        for x in (TOP_LEFT.x, BOTTOM_RIGHT.x)
        if TOP_LEFT.y <= (c - s.x * x) / s.y <= BOTTOM_RIGHT.y
    ] + [
        Vec((c - s.y * y) / s.x, y)
        for y in (TOP_LEFT.y, BOTTOM_RIGHT.y)
        if TOP_LEFT.x <= (c - s.y * y) / s.x <= BOTTOM_RIGHT.x
    ]
    return ends[0], ends[-1]


def plan() -> Cell:
    """Letters shaded by the logo's bushiness, which sharpens a linear field."""
    field = corner_to_corner(TOP_LEFT, BOTTOM_RIGHT)

    def curve(b: float) -> float:
        return sharpened(b, style.STEEPNESS)

    start = field.origin
    end = start + field.slope * (1 / field.slope.dot(field.slope))
    stops = "".join(
        f'<stop offset="{t:g}" stop-color="{LEAFY.colour(1 - curve(1 - t)).hex}"/>'
        for t in (k / 20 for k in range(21))
    )
    shading = (
        '<defs><linearGradient id="bushiness" gradientUnits="userSpaceOnUse" '
        f'x1="{start.x:.2f}" y1="{start.y:.2f}" x2="{end.x:.2f}" y2="{end.y:.2f}">'
        f"{stops}</linearGradient></defs>"
    )
    letters = "".join(svg.region(letter.region, "url(#bushiness)") for letter in LETTERS)
    lines = ""
    for b in (0.75, 0.5, 0.25):
        # The linear value at which the sharpened bushiness is b.
        linear = min((k / 1000 for k in range(1001)), key=lambda x: abs(curve(x) - b))
        a, z = level(field, linear)
        lines += (
            f'<line x1="{a.x:.2f}" y1="{a.y:.2f}" x2="{z.x:.2f}" y2="{z.y:.2f}" '
            'stroke="#c33" stroke-width="1" stroke-dasharray="5 4"/>'
            + svg.text(a.x + 4, a.y - 4, f"{b:g}", size=10, anchor="start")
        )
    return Cell("plan: darker is bushier; dashes mark equal bushiness", shading + letters + lines)


def sheet() -> str:
    bushiness = style.logo_bushiness(TOP_LEFT, BOTTOM_RIGHT)
    rows = [Row("Plan", [plan()])] + [
        Row(f"Seed {seed}", [logo("logo", bushiness, seed)]) for seed in (1, 2, 3)
    ]
    return layout(
        "Topiary - Stage 5: Gradient logo",
        rows,
        WIDTH,
        HEIGHT,
        svg.leaf_defs(SHAPES),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-5.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
