"""Serialising to SVG.

Everything here returns strings; writing them anywhere is the caller's
concern. Numbers are formatted to a fixed precision so that the same inputs
always yield byte-identical output.
"""

import hashlib
import math
from collections.abc import Iterable, Sequence
from xml.sax.saxutils import escape, quoteattr

from topiary_logo.geometry import Branch
from topiary_logo.hedge import Hedge
from topiary_logo.leaves import Leaf, LeafShape
from topiary_logo.palette import STEM, Palette
from topiary_logo.regions import Difference, Ellipse, Rectangle, Region, Stroke, Union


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


def region(r: Region, fill: str) -> str:
    match r:
        case Stroke(centre, half_width):
            points = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in centre.points)
            return (
                f'<polyline points="{points}" fill="none" stroke="{fill}" '
                f'stroke-width="{2 * half_width:.2f}" stroke-linecap="round" '
                'stroke-linejoin="round"/>'
            )
        case Rectangle(corner, size):
            return (
                f'<rect x="{corner.x:.2f}" y="{corner.y:.2f}" '
                f'width="{size.x:.2f}" height="{size.y:.2f}" fill="{fill}"/>'
            )
        case Ellipse(centre, radii):
            return (
                f'<ellipse cx="{centre.x:.2f}" cy="{centre.y:.2f}" '
                f'rx="{radii.x:.2f}" ry="{radii.y:.2f}" fill="{fill}"/>'
            )
        case Union(parts):
            return "".join(region(part, fill) for part in parts)
        case Difference(base, cut):
            # Identified by content, so the same cut always gets the same id
            # and output stays reproducible.
            mask = "cut-" + hashlib.blake2b(repr(r).encode(), digest_size=6).hexdigest()
            low, high = base.bounds
            size = high - low
            return (
                f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="{low.x:.2f}" '
                f'y="{low.y:.2f}" width="{size.x:.2f}" height="{size.y:.2f}">'
                f'<rect x="{low.x:.2f}" y="{low.y:.2f}" width="{size.x:.2f}" '
                f'height="{size.y:.2f}" fill="#fff"/>{region(cut, "#000")}</mask>'
                f'<g mask="url(#{mask})">{region(base, fill)}</g>'
            )


def hedge(h: Hedge, palette: Palette) -> str:
    under = h.underlayer
    fill = region(under.region, palette.colour(under.shade).hex) if under else ""
    return fill + leaves(h.leaves, palette)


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
