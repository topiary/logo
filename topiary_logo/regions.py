"""Regions to be clothed in foliage, described by signed distance to their nominal edge.

The signed distance is negative inside, zero on the edge and positive
outside. Every region's distance changes no faster than the point moves, and
none overstates how far a point is outside, so they can be trusted for
clearance. Some understate it (a union inside, a difference near the corners
of its cut), which errs on the side of caution.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Protocol

from topiary_logo.geometry import Branch, Vec, distance_to_segment


@dataclass(frozen=True)
class Stroke:
    """A path of constant width with rounded ends, like a hedge planted along a line."""

    centre: Branch
    half_width: float

    def __post_init__(self) -> None:
        if self.half_width <= 0:
            raise ValueError("A stroke must have positive width")

    def signed_distance(self, p: Vec) -> float:
        return self.centre.distance_to(p) - self.half_width

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        low, high = _bounds(self.centre.points)
        margin = Vec(self.half_width, self.half_width)
        return low - margin, high + margin

    def shrunk(self, d: float) -> "Stroke":
        return Stroke(self.centre, self.half_width - d)

    def grown(self, d: float) -> "Stroke":
        return Stroke(self.centre, self.half_width + d)


@dataclass(frozen=True)
class Rectangle:
    corner: Vec
    size: Vec
    rounding: float = 0.0
    """The radius of its corners."""

    def __post_init__(self) -> None:
        if self.size.x <= 0 or self.size.y <= 0:
            raise ValueError("A rectangle must have positive size")
        if not 0 <= 2 * self.rounding <= min(self.size.x, self.size.y):
            raise ValueError("A rectangle's rounding must fit within it")

    def signed_distance(self, p: Vec) -> float:
        # A rounded rectangle is a sharp one, shrunk by the rounding, then
        # grown back by it.
        half = self.size * 0.5 - Vec(self.rounding, self.rounding)
        centre = self.corner + self.size * 0.5
        dx = abs(p.x - centre.x) - half.x
        dy = abs(p.y - centre.y) - half.y
        return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - self.rounding

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        return self.corner, self.corner + self.size

    def shrunk(self, d: float) -> "Rectangle":
        return Rectangle(
            self.corner + Vec(d, d), self.size - Vec(2 * d, 2 * d), max(self.rounding - d, 0.0)
        )


@dataclass(frozen=True)
class Ellipse:
    """An ellipse, measured as a finely sampled polygon.

    An ellipse has no closed-form distance function; the polygon's is exact,
    and differs from the true curve by far less than a leaf.
    """

    centre: Vec
    radii: Vec
    _outline: tuple[Vec, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.radii.x <= 0 or self.radii.y <= 0:
            raise ValueError("An ellipse must have positive radii")
        samples = 96
        outline = tuple(
            self.centre
            + Vec(self.radii.x * math.cos(t), self.radii.y * math.sin(t))
            for t in (2 * math.pi * i / samples for i in range(samples))
        )
        object.__setattr__(self, "_outline", outline)

    def signed_distance(self, p: Vec) -> float:
        return _polygon_signed_distance(self._outline, p)

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        return self.centre - self.radii, self.centre + self.radii

    def shrunk(self, d: float) -> "Ellipse":
        """Only approximately an inward offset, which suffices for a base fill."""
        return Ellipse(self.centre, self.radii - Vec(d, d))


@dataclass(frozen=True)
class Polygon:
    """A region bounded by straight sides, such as a face of a cube."""

    points: tuple[Vec, ...]

    def __post_init__(self) -> None:
        if len(self.points) < 3:
            raise ValueError("A polygon needs at least three points")

    def signed_distance(self, p: Vec) -> float:
        return _polygon_signed_distance(self.points, p)

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        return _bounds(self.points)

    def shrunk(self, d: float) -> "Polygon":
        """Only approximately an inward offset: drawn towards its centroid,
        which suffices for an underlayer."""
        centroid = sum(self.points, Vec(0, 0)) * (1 / len(self.points))
        extent = max((p - centroid).length for p in self.points)
        k = max(1 - d / extent, 0.0)
        return Polygon(tuple(centroid + (p - centroid) * k for p in self.points))


@dataclass(frozen=True)
class Union:
    """Several regions treated as one hedge, as with the strokes of a letter."""

    parts: tuple["Region", ...]

    def __post_init__(self) -> None:
        if not self.parts:
            raise ValueError("A union needs at least one part")

    def signed_distance(self, p: Vec) -> float:
        return min(part.signed_distance(p) for part in self.parts)

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        corners = [corner for part in self.parts for corner in part.bounds]
        return _bounds(corners)

    def shrunk(self, d: float) -> "Union":
        return Union(tuple(part.shrunk(d) for part in self.parts))


@dataclass(frozen=True)
class Difference:
    """A region with a path cut through it, as with shears through a hedge."""

    base: "Region"
    cut: Stroke

    def signed_distance(self, p: Vec) -> float:
        return max(self.base.signed_distance(p), -self.cut.signed_distance(p))

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        return self.base.bounds

    def shrunk(self, d: float) -> "Difference":
        return Difference(self.base.shrunk(d), self.cut.grown(d))


type Region = Stroke | Rectangle | Ellipse | Polygon | Union | Difference


class Shape(Protocol):
    """Anything measured by signed distance: a region, or one derived from it."""

    def signed_distance(self, p: Vec) -> float: ...

    @property
    def bounds(self) -> tuple[Vec, Vec]: ...


@dataclass(frozen=True)
class Swollen:
    """A shape grown outwards by an amount that varies from place to place.

    Its distance changes no faster than the point moves, give or take how
    quickly the swelling itself varies, which is gently. It is only for
    placing foliage, so it need not be drawable.
    """

    base: Shape
    swell: Callable[[Vec], float]
    margin: float
    """At least the greatest swelling, by which the base's bounds grow."""

    def signed_distance(self, p: Vec) -> float:
        return self.base.signed_distance(p) - self.swell(p)

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        low, high = self.base.bounds
        margin = Vec(self.margin, self.margin)
        return low - margin, high + margin


def outward(region: Shape, p: Vec) -> Vec | None:
    """The direction in which the signed distance grows fastest, if there is one.

    There is none on a region's medial axis, where it is ambiguous which part
    of the edge is nearest.
    """
    h = 1e-3
    gradient = Vec(
        region.signed_distance(p + Vec(h, 0)) - region.signed_distance(p - Vec(h, 0)),
        region.signed_distance(p + Vec(0, h)) - region.signed_distance(p - Vec(0, h)),
    )
    return gradient.normalised() if gradient.length > 1e-6 else None


def _bounds(points: list[Vec] | tuple[Vec, ...]) -> tuple[Vec, Vec]:
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    return Vec(min(xs), min(ys)), Vec(max(xs), max(ys))


def _polygon_signed_distance(outline: tuple[Vec, ...], p: Vec) -> float:
    edges = list(pairwise((*outline, outline[0])))
    distance = min(distance_to_segment(p, a, b) for a, b in edges)
    inside = False
    for a, b in edges:
        if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y):
            inside = not inside
    return -distance if inside else distance
