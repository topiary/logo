"""Laying out rows of labelled variations for design review."""

from collections.abc import Sequence
from dataclasses import dataclass

from topiary_logo import svg

HEADING_WIDTH = 170
LABEL_HEIGHT = 18
TITLE_HEIGHT = 40


@dataclass(frozen=True)
class Cell:
    label: str
    body: str
    """SVG drawn in cell-local coordinates."""


@dataclass(frozen=True)
class Row:
    heading: str
    cells: Sequence[Cell]


def layout(
    title: str,
    rows: Sequence[Row],
    cell_width: float,
    cell_height: float,
    defs: str,
) -> str:
    columns = max(len(row.cells) for row in rows)
    width = HEADING_WIDTH + columns * cell_width
    row_height = cell_height + LABEL_HEIGHT
    height = TITLE_HEIGHT + len(rows) * row_height

    parts = [
        f'<rect width="{width:g}" height="{height:g}" fill="#fff"/>',
        svg.text(16, 26, title, size=16, anchor="start"),
    ]
    for r, row in enumerate(rows):
        top = TITLE_HEIGHT + r * row_height
        parts.append(svg.text(16, top + cell_height / 2, row.heading, anchor="start"))
        for c, cell in enumerate(row.cells):
            left = HEADING_WIDTH + c * cell_width
            parts.append(
                f'<rect x="{left:g}" y="{top:g}" width="{cell_width:g}" '
                f'height="{cell_height:g}" fill="none" stroke="#eee"/>'
            )
            parts.append(f'<g transform="translate({left:g} {top:g})">{cell.body}</g>')
            parts.append(svg.text(left + cell_width / 2, top + cell_height + 13, cell.label))

    return svg.document(width, height, title, defs, "".join(parts))
