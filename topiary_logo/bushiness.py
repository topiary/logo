"""Bushiness: how far a hedge has strayed from manicured to overgrown.

Bushiness is a field over the plane, from 0 (manicured) to 1 (overgrown).
It is the project's central metaphor: badly formatted code is overgrown,
and formatting brings it back into shape. Hedges consume it as a growth
field, by blending a manicured profile with an overgrown one.
"""

from collections.abc import Callable
from dataclasses import fields

from topiary_logo.geometry import Vec
from topiary_logo.hedge import Growth, GrowthField

type Bushiness = Callable[[Vec], float]


def uniform(bushiness: float) -> Bushiness:
    return lambda _: bushiness


def gradient(overgrown: Vec, manicured: Vec) -> Bushiness:
    """Bushiness falling linearly from 1 at `overgrown` to 0 at `manicured`.

    Points are measured along the line between the two, so the bushiness is
    constant across it, and holds at its extreme beyond either end.
    """
    axis = manicured - overgrown
    span = axis.dot(axis)
    return lambda p: 1 - min(max((p - overgrown).dot(axis) / span, 0.0), 1.0)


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
