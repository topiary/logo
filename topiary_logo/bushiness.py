"""Bushiness: how far a hedge has strayed from manicured to overgrown.

Bushiness is a field over the plane, from 0 (manicured) to 1 (overgrown).
It is the project's central metaphor: badly formatted code is overgrown,
and formatting brings it back into shape. Hedges consume it as a growth
field, by blending a manicured profile with an overgrown one.
"""

from collections.abc import Callable
from dataclasses import dataclass, fields

from topiary_logo.geometry import Vec
from topiary_logo.hedge import Growth, GrowthField

type Bushiness = Callable[[Vec], float]


def uniform(bushiness: float) -> Bushiness:
    return lambda _: bushiness


@dataclass(frozen=True)
class Linear:
    """Bushiness falling linearly from 1 to 0 as `slope . (p - origin)` rises from 0 to 1.

    It is constant along lines perpendicular to `slope`, and holds at its
    extreme beyond either end.
    """

    origin: Vec
    slope: Vec

    def __call__(self, p: Vec) -> float:
        return 1 - min(max(self.slope.dot(p - self.origin), 0.0), 1.0)


def gradient(overgrown: Vec, manicured: Vec) -> Linear:
    """Bushiness falling from 1 at `overgrown` to 0 at `manicured`, along the line between them."""
    axis = manicured - overgrown
    return Linear(overgrown, axis * (1 / axis.dot(axis)))


def corner_to_corner(overgrown: Vec, manicured: Vec) -> Linear:
    """Bushiness falling from 1 at one corner of a rectangle to 0 at the opposite one.

    Bushiness is constant parallel to the rectangle's other diagonal, so its
    other two corners are both half bushy, however wide the rectangle.
    """
    span = manicured - overgrown
    return Linear(overgrown, Vec(0.5 / span.x, 0.5 / span.y))


def sharpen(field: Bushiness, steepness: float) -> Bushiness:
    """Push bushiness towards whichever extreme is nearer, for a quicker change in the middle.

    Bushiness 0, 0.5 and 1 stay put; a steepness of 1 changes nothing.
    """
    if steepness < 1:
        raise ValueError("Steepness must be at least 1")
    return lambda p: sharpened(field(p), steepness)


def sharpened(bushiness: float, steepness: float) -> float:
    b = min(max(bushiness, 0.0), 1.0)
    rising, falling = b**steepness, (1 - b) ** steepness
    return rising / (rising + falling)


def blend(manicured: Growth, overgrown: Growth, bushiness: float) -> Growth:
    t = min(max(bushiness, 0.0), 1.0)
    return Growth(
        **{
            f.name: (1 - t) * getattr(manicured, f.name) + t * getattr(overgrown, f.name)
            for f in fields(Growth)
        }
    )


def growth_field(bushiness: Bushiness, manicured: Growth, overgrown: Growth) -> GrowthField:
    return lambda p: blend(manicured, overgrown, bushiness(p))
