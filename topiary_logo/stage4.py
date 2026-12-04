"""Stage 4 contact sheet: the basic logo, at uniform bushiness.

The first row is the plan: each letter's nominal hedge, with the channels
kept clear along its secret paths, for checking the letterforms themselves.

Run with `python -m topiary_logo.stage4 [output path]`.
"""

import sys
from pathlib import Path

from topiary_logo import randomness, style, svg
from topiary_logo.bushiness import Bushiness, growth_field, uniform
from topiary_logo.contact_sheet import Cell, Row, layout
from topiary_logo.geometry import Vec
from topiary_logo.hedge import clothe
from topiary_logo.leaves import SHAPES
from topiary_logo.logo import COLUMNS, ROWS, letters
from topiary_logo.palette import LEAFY

UNIT = 40
MARGIN = UNIT
SEED = 1

LETTERS = letters(UNIT, Vec(MARGIN, MARGIN))
WIDTH = COLUMNS * UNIT + 2 * MARGIN
HEIGHT = ROWS * UNIT + 2 * MARGIN


def plan() -> Cell:
    hedges = "".join(svg.region(letter.region, LEAFY.colour(0.6).hex) for letter in LETTERS)
    paths = "".join(
        svg.region(path, "#c33") for letter in LETTERS for path in letter.keep_clear
    )
    return Cell("nominal hedges, with the channels kept clear in red", hedges + paths)


def logo(label: str, bushiness: Bushiness, seed: int = SEED) -> Cell:
    growth = growth_field(bushiness, style.manicured(UNIT), style.overgrown(UNIT))
    hedges = [
        clothe(
            letter.region,
            style.motif(UNIT),
            growth,
            style.hedge(UNIT),
            randomness.derive(seed, letter.name),
            letter.keep_clear,
        )
        for letter in LETTERS
    ]
    body = "".join(svg.hedge(h, LEAFY) for h in hedges)
    leaves = sum(len(h.leaves) for h in hedges)
    return Cell(f"{label}: {leaves} leaves, {len(body) / 1024:.0f} KB", body)


def sheet() -> str:
    rows = [
        Row("Plan", [plan()]),
        Row("Manicured", [logo("bushiness 0", uniform(0))]),
        Row("Middling", [logo("bushiness 0.5", uniform(0.5))]),
        Row("Overgrown", [logo("bushiness 1", uniform(1))]),
    ]
    return layout(
        "Topiary - Stage 4: Basic logo",
        rows,
        WIDTH,
        HEIGHT,
        svg.leaf_defs(SHAPES),
    )


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "contact-sheets/stage-4.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet())
    print(out)


if __name__ == "__main__":
    main()
