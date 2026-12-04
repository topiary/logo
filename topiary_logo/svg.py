"""Serialising to SVG.

Everything here returns strings; writing them anywhere is the caller's
concern. Numbers are formatted to a fixed precision so that the same inputs
always yield byte-identical output.
"""

import math
from collections.abc import Iterable, Sequence
from xml.sax.saxutils import escape, quoteattr

from topiary_logo.geometry import Branch
from topiary_logo.leaves import Leaf, LeafShape
from topiary_logo.palette import STEM, Palette


def leaf_id(shape: LeafShape) -> str:
    return f"leaf-{shape.name}"


def leaf_defs(shapes: Iterable[LeafShape]) -> str:
    """Each shape defined once, for leaves to reference.

    A plain group rather than a <symbol>, as a <symbol> clips to its own
    viewport and leaf outlines extend into negative y. The outline carries no
    fill, so it inherits each referencing leaf's own.
    """
    return "".join(
        f'<g id="{leaf_id(shape)}">'
        f'<path d="{shape.outline}"/>'
        '<path d="M0.08,0 L0.86,0" fill="none" stroke="#1a330b" '
        'stroke-opacity="0.3" stroke-width="0.04" stroke-linecap="round"/>'
        "</g>"
        for shape in shapes
    )


def leaves(placed: Sequence[Leaf], palette: Palette) -> str:
    return "".join(
        f'<use href="#{leaf_id(leaf.shape)}" fill="{palette.colour(leaf.shade).hex}" '
        f'transform="translate({leaf.base.x:.2f} {leaf.base.y:.2f}) '
        f'rotate({math.degrees(leaf.direction):.1f}) scale({leaf.length:.2f})"/>'
        for leaf in placed
    )


def stem(branch: Branch, width: float = 1.2) -> str:
    points = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in branch.points)
    return (
        f'<polyline points="{points}" fill="none" stroke="{STEM.hex}" '
        f'stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def text(x: float, y: float, content: str, size: float = 11, anchor: str = "middle") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size:g}" '
        f'fill="#444" text-anchor="{anchor}">{escape(content)}</text>'
    )


def document(width: float, height: float, title: str, defs: str, body: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width:g}" height="{height:g}" viewBox="0 0 {width:g} {height:g}" '
        f'role="img" aria-label={quoteattr(title)}>'
        f"<title>{escape(title)}</title>"
        f"<defs>{defs}</defs>"
        f"{body}"
        "</svg>\n"
    )
