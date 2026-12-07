from functools import cache

import pytest

from topiary_logo import artwork, style
from topiary_logo.geometry import Vec
from topiary_logo.logo import letters
from topiary_logo.nest import NestParams, build

UNIT = 40
ORIGIN = Vec(0, 0)
T = letters(UNIT, ORIGIN)[0]
NEST = build(style.NEST_CENTRE * UNIT, style.nest(), UNIT, 1)


@cache
def adorned() -> artwork.Logo:
    return artwork.logo(UNIT, ORIGIN, 1)


def test_the_nest_lies_wholly_within_the_t() -> None:
    """Not overflowing the edges of the letter's hedge, as overgrown hedge
    swells it there."""
    assert T.name == "t"
    swell = style.overgrown(UNIT).swell
    assert T.region.signed_distance(NEST.centre) <= swell - NEST.radius


def test_eggs_lie_within_the_cup() -> None:
    for egg in NEST.eggs:
        assert (egg.centre - NEST.centre).length + egg.radii.x <= NEST.cup


def test_twigs_form_the_rim() -> None:
    for twig in NEST.twigs:
        for p in twig.points:
            distance = (p - NEST.centre).length
            assert NEST.cup * 0.85 <= distance <= NEST.radius * 1.15


def test_nestling_covers_no_more_than_the_rims_outer_half() -> None:
    art = adorned()
    inner_rim = (art.nest.cup + art.nest.radius) / 2
    for leaf in art.over_nest:
        for corner in leaf.corners():
            assert (corner - art.nest.centre).length >= inner_rim
    for leaf in art.hedges[0].leaves + art.over_nest:
        middle = leaf.base + Vec.polar(leaf.direction, leaf.length / 2)
        assert (middle - art.nest.centre).length >= art.nest.cup


def test_a_cup_wider_than_its_nest_is_rejected() -> None:
    with pytest.raises(ValueError):
        NestParams(
            radius=0.2,
            cup=0.3,
            twigs=1,
            lining=1,
            eggs=1,
            egg_length=0.1,
            speckles=1,
            overgrowth=0.1,
        )
