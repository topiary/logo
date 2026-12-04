"""Leaf shapes and placed leaves."""

import math
from dataclasses import dataclass

from topiary_logo.geometry import Vec


@dataclass(frozen=True)
class LeafShape:
    """A symmetric leaf outline in a unit frame: stalk at the origin, tip at (1, 0).

    Each half of the outline is one cubic Bezier from stalk to tip; `c1` and
    `c2` are its control points for the upper (negative y) half. Keeping the
    control points within 0 <= x <= 1 means the curve, which lies within its
    control polygon, never leaves the box returned by `half_width`.
    """

    name: str
    c1: Vec
    c2: Vec

    def __post_init__(self) -> None:
        if not all(0 <= c.x <= 1 for c in (self.c1, self.c2)):
            raise ValueError("Control points must lie within 0 <= x <= 1")

    @property
    def half_width(self) -> float:
        """A bound on |y| over the whole outline."""
        return max(abs(self.c1.y), abs(self.c2.y))

    @property
    def outline(self) -> str:
        """The outline as SVG path data."""
        c1, c2 = self.c1, self.c2
        return (
            f"M0,0 C{c1.x:g},{c1.y:g} {c2.x:g},{c2.y:g} 1,0 "
            f"C{c2.x:g},{-c2.y:g} {c1.x:g},{-c1.y:g} 0,0 Z"
        )


ELLIPTIC = LeafShape("elliptic", Vec(0.25, -0.32), Vec(0.75, -0.32))
LANCEOLATE = LeafShape("lanceolate", Vec(0.15, -0.3), Vec(0.55, -0.2))
OVATE = LeafShape("ovate", Vec(0.08, -0.42), Vec(0.7, -0.36))
OBOVATE = LeafShape("obovate", Vec(0.3, -0.15), Vec(1.0, -0.45))

SHAPES: tuple[LeafShape, ...] = (ELLIPTIC, LANCEOLATE, OVATE, OBOVATE)


@dataclass(frozen=True)
class Leaf:
    """A leaf placed in the plane."""

    shape: LeafShape
    base: Vec
    direction: float
    length: float
    shade: float
    """Lightness from 0 (darkest) to 1 (lightest); mapped to colour by a palette."""

    def corners(self) -> tuple[Vec, Vec, Vec, Vec]:
        """The corners of the shape's unit-frame bounding box, placed in the plane."""
        hw = self.shape.half_width
        return tuple(
            self.base + Vec(x, y).rotated(self.direction) * self.length
            for x, y in ((0, -hw), (1, -hw), (1, hw), (0, hw))
        )


def reach(shape: LeafShape) -> float:
    """The furthest any point of a unit-length leaf can be from its stalk."""
    return math.hypot(1, shape.half_width)
