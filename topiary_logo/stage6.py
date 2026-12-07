"""Stage 6 contact sheet: adornments.

The first rows show a blossom's stages from bud to fully open, and the
butterfly folding its wings. The logo follows, animated where the viewer
allows, then close-ups of its adornments and the butterfly's flight path.

Run with `python -m topiary_logo.stage6 [output path]`.
"""

import sys
from pathlib import Path

from topiary_logo import artwork, style, svg
from topiary_logo.blossom import Blossom
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Vec
from topiary_logo.butterfly import loop
from topiary_logo.leaves import SHAPES
from topiary_logo.logo import letters
from topiary_logo.palette import LEAFY
from topiary_logo.stage4 import HEIGHT, MARGIN, SEED, UNIT, WIDTH

TOP_LEFT = Vec(MARGIN, MARGIN)
CLOSE_UP = 2.4
"""Height of a close-up, in grid cells."""


def stages() -> Cell:
    openings = (0.05, 0.2, 0.4, 0.6, 0.8, 1.0)
    step = WIDTH / (len(openings) + 1)
    placed = [
        Blossom(Vec(step * (k + 1), HEIGHT / 2), 45, o, 0.3) for k, o in enumerate(openings)
    ]
    labels = "".join(
        svg.text(b.centre.x, HEIGHT / 2 + 75, f"openness {b.openness:g}") for b in placed
    )
    blooms = "".join(svg.bloom(b) for b in artwork.blooming(placed, SEED))
    return Cell("from bud to fully open", blooms + labels)


def folding() -> Cell:
    spans = (1.0, 0.6, 0.2)
    step = WIDTH / (len(spans) + 1)
    drawn = "".join(
        f'<g transform="translate({step * (k + 1):.1f} {HEIGHT / 2:.1f}) scale(260)">'
        f'<g transform="scale(1 {span})"><use href="#butterfly-wing"/>'
        '<use href="#butterfly-wing" transform="scale(1 -1)"/></g>'
        '<use href="#butterfly-body"/></g>'
        + svg.text(step * (k + 1), HEIGHT - 30, f"wings at {span:g} of their span")
        for k, span in enumerate(spans)
    )
    return Cell("a cabbage white, from above, facing right", drawn)


def flight_path() -> Cell:
    """The loop the butterfly flies, over the letters' plan."""
    plan = "".join(
        svg.region(letter.region, LEAFY.colour(0.85).hex) for letter in letters(UNIT, TOP_LEFT)
    )
    curve = loop(
        TOP_LEFT + style.BUTTERFLY_REST * UNIT,
        [TOP_LEFT + p * UNIT for p in style.BUTTERFLY_WAYPOINTS],
    )
    points = " ".join(f"{p.x:.1f},{p.y:.1f}" for p in curve)
    rest = curve[0]
    return Cell(
        "flight path, from and back to its resting place (dot)",
        plan
        + f'<polyline points="{points}" fill="none" stroke="#c33" stroke-width="1.5" '
        'stroke-dasharray="6 4"/>'
        + f'<circle cx="{rest.x:.1f}" cy="{rest.y:.1f}" r="4" fill="#c33"/>',
    )


def close_up(label: str, centre: Vec) -> Cell:
    """The logo drawn in the cell above, magnified around `centre` (in grid cells)."""
    height = CLOSE_UP * UNIT
    width = height * WIDTH / HEIGHT
    middle = TOP_LEFT + centre * UNIT
    view = f"{middle.x - width / 2:.2f} {middle.y - height / 2:.2f} {width:.2f} {height:.2f}"
    return Cell(
        label,
        f'<svg width="{WIDTH}" height="{HEIGHT}" viewBox="{view}"><use href="#logo"/></svg>',
    )


def sheet() -> str:
    art = artwork.logo(UNIT, TOP_LEFT, SEED)
    rows = [
        Row("Blossom stages", [stages()]),
        Row("Butterfly", [folding()]),
        Row("Logo", [Cell("adorned and animated", f'<g id="logo">{svg.logo(art, LEAFY)}</g>')]),
        Row("Nest", [close_up("close-up", style.NEST_CENTRE)]),
        Row("Butterfly at rest", [close_up("close-up", style.BUTTERFLY_REST)]),
        Row("Blossom", [close_up("close-up", style.TIDIEST - Vec(1.6, 1.3))]),
        Row("Flight", [flight_path()]),
    ]
    return layout(
        "Topiary - Stage 6: Adornments",
        rows,
        WIDTH,
        HEIGHT,
        svg.leaf_defs(SHAPES) + svg.adornment_defs(),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-6.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
