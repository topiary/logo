"""Plane geometry in SVG's coordinate convention: x rightwards, y downwards.

Consequently a positive rotation is clockwise on screen, matching SVG's
`rotate()`, so angles computed here can be emitted without conversion.
"""

import math
from bisect import bisect_right
from dataclasses import dataclass, field
from itertools import pairwise


@dataclass(frozen=True, slots=True)
class Vec:
    x: float
    y: float

    @staticmethod
    def polar(angle: float, radius: float = 1.0) -> "Vec":
        return Vec(radius * math.cos(angle), radius * math.sin(angle))

    def __add__(self, other: "Vec") -> "Vec":
        return Vec(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec") -> "Vec":
        return Vec(self.x - other.x, self.y - other.y)

    def __mul__(self, k: float) -> "Vec":
        return Vec(self.x * k, self.y * k)

    __rmul__ = __mul__

    def dot(self, other: "Vec") -> float:
        return self.x * other.x + self.y * other.y

    @property
    def length(self) -> float:
        return math.hypot(self.x, self.y)

    @property
    def angle(self) -> float:
        return math.atan2(self.y, self.x)

    def normalised(self) -> "Vec":
        return self * (1 / self.length)

    def rotated(self, angle: float) -> "Vec":
        c, s = math.cos(angle), math.sin(angle)
        return Vec(self.x * c - self.y * s, self.x * s + self.y * c)


@dataclass(frozen=True)
class Branch:
    """A stem as a polyline, addressed by arc length from its base."""

    points: tuple[Vec, ...]
    _cumulative: tuple[float, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if len(self.points) < 2:
            raise ValueError("A branch needs at least two points")
        cumulative = [0.0]
        for a, b in pairwise(self.points):
            step = (b - a).length
            if step == 0:
                raise ValueError("A branch cannot have zero-length segments")
            cumulative.append(cumulative[-1] + step)
        object.__setattr__(self, "_cumulative", tuple(cumulative))

    @staticmethod
    def from_cubic(p0: Vec, p1: Vec, p2: Vec, p3: Vec, samples: int = 48) -> "Branch":
        def at(t: float) -> Vec:
            u = 1 - t
            return p0 * (u**3) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t**3)

        points = [at(i / samples) for i in range(samples + 1)]
        # A cusp can sample the same point twice; dropping repeats keeps every
        # segment's tangent well defined.
        deduplicated = [points[0]] + [b for a, b in pairwise(points) if b != a]
        return Branch(tuple(deduplicated))

    @staticmethod
    def arc(centre: Vec, radius: float, start: float, end: float, samples: int = 48) -> "Branch":
        """A circular arc, clockwise on screen from angle `start` to `end`."""
        return Branch(
            tuple(
                centre + Vec.polar(start + (end - start) * i / samples, radius)
                for i in range(samples + 1)
            )
        )

    @property
    def length(self) -> float:
        return self._cumulative[-1]

    def at(self, s: float) -> tuple[Vec, Vec]:
        """The point and unit tangent at arc length `s`, clamped to the branch."""
        s = min(max(s, 0.0), self.length)
        end = min(bisect_right(self._cumulative, s), len(self.points) - 1)
        a, b = self.points[end - 1], self.points[end]
        segment = b - a
        t = (s - self._cumulative[end - 1]) / segment.length
        return a + segment * t, segment.normalised()

    def distance_to(self, p: Vec) -> float:
        return min(distance_to_segment(p, a, b) for a, b in pairwise(self.points))


def distance_to_segment(p: Vec, a: Vec, b: Vec) -> float:
    ab = b - a
    t = min(max((p - a).dot(ab) / ab.dot(ab), 0.0), 1.0)
    return (p - (a + ab * t)).length


def segments_distance(a: Vec, b: Vec, c: Vec, d: Vec) -> float:
    """The distance between segments ab and cd."""
    if _cross(c, d, a) * _cross(c, d, b) < 0 and _cross(a, b, c) * _cross(a, b, d) < 0:
        return 0.0
    return min(
        distance_to_segment(a, c, d),
        distance_to_segment(b, c, d),
        distance_to_segment(c, a, b),
        distance_to_segment(d, a, b),
    )


def inside_convex(p: Vec, polygon: tuple[Vec, ...]) -> bool:
    signs = [_cross(a, b, p) for a, b in pairwise((*polygon, polygon[0]))]
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)


def _cross(o: Vec, a: Vec, b: Vec) -> float:
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)


@dataclass(frozen=True, slots=True)
class Vec3:
    """A point or direction in space: for things drawn in projection, such as a flower."""

    x: float
    y: float
    z: float

    def __add__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, k: float) -> "Vec3":
        return Vec3(self.x * k, self.y * k, self.z * k)

    __rmul__ = __mul__

    def dot(self, other: "Vec3") -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    @property
    def length(self) -> float:
        return math.sqrt(self.dot(self))

    def normalised(self) -> "Vec3":
        return self * (1 / self.length)
