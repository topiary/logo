from collections.abc import Sequence

import pytest

from topiary_logo import style
from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import Growth, clothe
from topiary_logo.leaves import Leaf
from topiary_logo.regions import Stroke

UNIT = 40
HEDGE = Stroke(Branch((Vec(0, 0), Vec(400, 0))), UNIT / 2)
SAMPLES = [Vec(100 + 2 * i, 0) for i in range(100)]
"""Along the middle of the hedge, away from its rounded ends."""


def covers(leaf: Leaf, p: Vec) -> bool:
    """Whether `p` lies within the leaf, taken as the ellipse inscribed in its outline.

    A symmetric cubic's widest point is three-quarters of its control
    points' offset, which bounds the ellipse's semi-minor axis.
    """
    local = (p - leaf.base).rotated(-leaf.direction) * (1 / leaf.length)
    semi_minor = 0.75 * leaf.shape.half_width
    return (local.x - 0.5) ** 2 / 0.25 + (local.y / semi_minor) ** 2 <= 1


def coverage(leaves: Sequence[Leaf], y: float) -> float:
    nearby = [leaf for leaf in leaves if abs(leaf.base.y - y) <= leaf.length]
    hits = sum(any(covers(leaf, p + Vec(0, y)) for leaf in nearby) for p in SAMPLES)
    return hits / len(SAMPLES)


def visible_half_width(growth: Growth) -> float:
    """How far from the centre-line leaves still cover most of the hedge's length."""
    hedge = clothe(HEDGE, style.motif(UNIT), lambda _: growth, style.hedge(UNIT), 1)
    for tenths in range(300, 0, -5):
        y = tenths / 10
        if (coverage(hedge.leaves, y) + coverage(hedge.leaves, -y)) / 2 >= 0.5:
            return y
    return 0.0


def test_manicured_hedges_are_as_wide_as_their_corridors() -> None:
    """The visible edge of a manicured hedge sits on its nominal edge."""
    assert visible_half_width(style.manicured(UNIT)) == pytest.approx(UNIT / 2, abs=1)


def test_overgrown_hedges_spread_into_their_corridors() -> None:
    manicured = visible_half_width(style.manicured(UNIT))
    assert visible_half_width(style.overgrown(UNIT)) >= 1.1 * manicured
