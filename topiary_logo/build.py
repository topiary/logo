"""Build the finished artwork as standalone SVG files.

Run with `python -m topiary_logo.build [output directory]`.
"""

import sys
from pathlib import Path

from topiary_logo import artwork, icons, svg
from topiary_logo.geometry import Vec
from topiary_logo.leaves import SHAPES
from topiary_logo.logo import COLUMNS, ROWS
from topiary_logo.palette import LEAFY

UNIT = 40
AVATAR = 4 * UNIT
"""An avatar's side: four grid cells."""
MARGIN = 0.5
"""In grid cells: room for the most overgrown fringe beyond the letters."""
SEED = 1


def logo(art: artwork.Logo, animated: bool) -> str:
    """The full logo, adorned, on a transparent background.

    The animated version is for pages that put the SVG in the page itself,
    like the project website. Shown as an image (as a GitHub README does),
    every frame redraws every leaf and the butterfly judders, so the static
    version is for those.
    """
    return svg.document(
        (COLUMNS + 2 * MARGIN) * UNIT,
        (ROWS + 2 * MARGIN) * UNIT,
        "Topiary",
        svg.leaf_defs(SHAPES) + svg.adornment_defs(),
        svg.logo(art, LEAFY, animated),
    )


def favicon(detail: icons.Detail) -> str:
    """The cube of hedge: textured for browser tabs, where browsers use one
    SVG at every size; flowering for home-screen icons, seen larger."""
    side = icons.FAVICON
    return svg.document(
        side, side, "Topiary", svg.adornment_defs(), svg.cube(icons.cube(detail, SEED), LEAFY)
    )


def avatar_ball() -> str:
    hedge, blooms = icons.avatar_ball(UNIT, AVATAR, SEED)
    body = svg.hedge(hedge, LEAFY) + "".join(svg.bloom(b) for b in blooms)
    return svg.document(AVATAR, AVATAR, "Topiary", svg.leaf_defs(SHAPES) + svg.adornment_defs(), body)


def avatar_cube() -> str:
    body = svg.cube_avatar(icons.avatar_cube(UNIT, AVATAR, SEED), LEAFY)
    return svg.document(AVATAR, AVATAR, "Topiary", svg.leaf_defs(SHAPES) + svg.adornment_defs(), body)


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "artwork")
    out.mkdir(parents=True, exist_ok=True)
    art = artwork.logo(UNIT, Vec(MARGIN, MARGIN) * UNIT, SEED)
    outputs = {
        "topiary.svg": logo(art, animated=True),
        "topiary-static.svg": logo(art, animated=False),
        "favicon.svg": favicon(icons.Detail.TEXTURED),
        "touch-icon.svg": favicon(icons.Detail.FLOWERING),
        "avatar-ball.svg": avatar_ball(),
        "avatar-cube.svg": avatar_cube(),
    }
    for name, content in outputs.items():
        path = out / name
        path.write_text(content)
        print(path)


if __name__ == "__main__":
    main()
