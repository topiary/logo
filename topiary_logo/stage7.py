"""Stage 7 contact sheet: favicon and avatar, at their real sizes.

The favicon is a cube of hedge, shown at 16, 32 and 48 pixels and at 180
(the size of an iOS home-screen icon), at each of its levels of detail.
The avatars, a clipped topiary ball and a cube of hedge, are shown square
and with the circular mask GitHub gives user avatars.

Run with `python -m topiary_logo.stage7 [output path]`.
"""

import sys
from pathlib import Path

from topiary_logo import icons, svg
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Vec
from topiary_logo.leaves import SHAPES
from topiary_logo.palette import LEAFY
from topiary_logo.stage4 import MARGIN, SEED, UNIT

CELL_WIDTH = 260
CELL_HEIGHT = 220
TOP_LEFT = Vec(MARGIN, MARGIN)
AVATAR = 4 * UNIT
"""An avatar's side: four grid cells."""


def framed(size: float, view: str, body: str, circle: bool = False, key: str = "") -> str:
    """`body`, seen through `view`, drawn `size` pixels square in the middle of a cell."""
    x, y = (CELL_WIDTH - size) / 2, (CELL_HEIGHT - size) / 2
    vx, vy, vw, vh = (float(v) for v in view.split())
    clip = ""
    if circle:
        clip = (
            f'<clipPath id="round-{key}"><circle cx="{vx + vw / 2:.2f}" cy="{vy + vh / 2:.2f}" '
            f'r="{vw / 2:.2f}"/></clipPath>'
        )
        body = f'<g clip-path="url(#round-{key})">{body}</g>'
    return (
        f'<svg x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" viewBox="{view}">'
        f"{clip}{body}</svg>"
    )


def favicon(detail: icons.Detail) -> Row:
    key = f"cube-{detail.value}"
    defs = f'<defs><g id="{key}">{svg.cube(icons.cube(detail, SEED), LEAFY)}</g></defs>'
    view = f"0 0 {icons.FAVICON} {icons.FAVICON}"
    cells = [
        Cell(f"{size} px", (defs if k == 0 else "") + framed(size, view, f'<use href="#{key}"/>'))
        for k, size in enumerate((16, 32, 48, 180))
    ]
    return Row(f"Favicon: {detail.value}", cells)


def avatar(name: str, view: str, body_id: str) -> Row:
    key = name.replace(" ", "-")
    cells = [
        Cell(
            f"{size} px{', circular' if circle else ''}",
            framed(size, view, f'<use href="#{body_id}"/>', circle, f"{key}-{size}"),
        )
        for size in (200, 40)
        for circle in (False, True)
    ]
    return Row(f"Avatar: {name}", cells)


def sheet() -> str:
    hedge, blooms = icons.avatar_ball(UNIT, AVATAR, SEED)
    cube = icons.avatar_cube(UNIT, AVATAR, SEED)
    bodies = (
        f'<g id="ball">{svg.hedge(hedge, LEAFY)}{"".join(svg.bloom(b) for b in blooms)}</g>'
        f'<g id="cube">{svg.cube_avatar(cube, LEAFY)}</g>'
    )
    whole = f"0 0 {AVATAR} {AVATAR}"
    rows = [favicon(detail) for detail in icons.Detail] + [
        avatar("clipped ball", whole, "ball"),
        avatar("cube", whole, "cube"),
    ]
    return layout(
        "Topiary - Stage 7: Favicon and avatar",
        rows,
        CELL_WIDTH,
        CELL_HEIGHT,
        svg.leaf_defs(SHAPES) + svg.adornment_defs() + bodies,
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-7.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
