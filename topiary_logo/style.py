"""The house style agreed in review, relative to the hedge width.

The hedge width is the logo's grid unit. Expressing everything relative to
it, via the leaf length, keeps the look the same at any scale.
"""

import math

from topiary_logo.blossom import BlossomParams
from topiary_logo.brush import BrushParams
from topiary_logo.butterfly import FlightParams
from topiary_logo.bushiness import Bushiness, corner_to_corner, sharpen
from topiary_logo.geometry import Vec
from topiary_logo.hedge import Growth, HedgeParams, Underlayer
from topiary_logo.logo import COLUMNS, ROWS
from topiary_logo.motif import MOTIF
from topiary_logo.nest import NestParams

LEAF_RATIO = 1 / 3
"""Leaf length as a fraction of hedge width: smaller looks too busy."""


def leaf_length(unit: float) -> float:
    return unit * LEAF_RATIO


def motif(unit: float) -> BrushParams:
    return MOTIF.scaled_to(leaf_length(unit))


def hedge(unit: float) -> HedgeParams:
    leaf = leaf_length(unit)
    return HedgeParams(
        spacing=0.8 * leaf,
        # Leaves an underlayer only 40% of a path's width, so its outline is
        # always buried under several leaves.
        underlayer=Underlayer(inset=0.3 * unit, shade=0.1),
        sprig_length=1.4 * leaf,
        edge_spacing=0.5 * leaf,
        relief=unit / 2,
    )


def manicured(unit: float) -> Growth:
    """Straight twigs ending just inside the edge, clipped just beyond it.

    Together these put the visible edge on the nominal edge, so that a
    manicured hedge is exactly as wide as its corridors.
    """
    leaf = leaf_length(unit)
    return Growth(
        swell=0.0,
        tuck=0.3 * leaf,
        twist=0.15,
        wander=0.0,
        shoot_rate=0.0,
        shoot_reach=0.0,
        limit=0.2 * leaf,
        angle_jitter=math.radians(10),
        length_jitter=0.2,
        shade_jitter=MOTIF.shade_jitter,
    )


def overgrown(unit: float) -> Growth:
    """Wandering, twisting twigs reaching beyond the edge, many grown into
    shoots, and patchier in colour, as a neglected hedge is.

    The hedge itself swells by 0.15 of its width, within a total encroachment
    of 0.45, keeping at least a tenth of every corridor clear, even between
    two overgrown hedges.
    """
    leaf = leaf_length(unit)
    return Growth(
        swell=0.15 * unit,
        tuck=-0.1 * leaf,
        twist=0.9,
        wander=0.5,
        shoot_rate=0.5,
        shoot_reach=0.9 * leaf,
        limit=0.45 * unit,
        angle_jitter=math.radians(35),
        length_jitter=0.5,
        shade_jitter=0.3,
    )


STEEPNESS = 3
"""How sharply the logo turns from overgrown to manicured around its middle."""


def logo_bushiness(top_left: Vec, bottom_right: Vec) -> Bushiness:
    """Overgrown at the top-left corner, manicured at the bottom-right, from
    badly formatted code to well formatted.

    Bushiness runs corner to corner, sharpened so that most of the logo is
    clearly one or the other, with a quicker change in the middle.
    """
    return sharpen(corner_to_corner(top_left, bottom_right), STEEPNESS)


def blossom() -> BlossomParams:
    """A handful of blossoms, around ten, large enough to read: from the y's
    fork down to its corner and a little along its tail.

    Their size and nudging vary just enough to look grown, never enough to
    look unkempt or to let two overlap.
    """
    return BlossomParams(
        radius=0.23,
        size_jitter=0.1,
        position_jitter=0.06,
        row_spacing=0.7,
        angle=math.radians(20),
        reach=3.7,
        full_bloom=1.8,
        overhang=0.05,
    )


TIDIEST = Vec(COLUMNS, ROWS)
"""The logo's tidiest point, in grid cells: the outside of the y's turn."""


NEST_CENTRE = Vec(1.62, 1.0)
"""Where the T's bar meets its stem, a little off-centre and down the stem,
in grid cells. Nestled into the inside corners of the junction, the nest
can be larger than the stem alone would allow."""


def nest() -> NestParams:
    return NestParams(
        radius=0.52,
        cup=0.32,
        twigs=190,
        lining=18,
        eggs=3,
        egg_length=0.29,
        overgrowth=0.3,
        speckles=9,
    )


BUTTERFLY_REST = Vec(8, 4) + Vec.polar(math.radians(50), 1.5)
"""On the downward curve of the p's bowl (centred at (8, 4), of radius 1.5),
beside its secret path, in grid cells."""

BUTTERFLY_WAYPOINTS = (
    Vec(10.3, 3.4),
    Vec(12.6, 1.7),
    Vec(11.2, 0.5),
    Vec(8.4, 1.3),
    Vec(6.7, 2.8),
    Vec(7.3, 4.5),
)
"""A loop up over the i and the p and back, well within the logo, in grid cells."""

WINGSPAN = 0.75
"""In grid cells: small, as a cabbage white is, but large enough to see."""


def flight() -> FlightParams:
    """Mostly resting, with a few slow folds of its wings; then, briefly, a flight."""
    return FlightParams(
        cycle=30,
        take_off=0.8,
        landing=0.96,
        folds=4,
        fold_time=2.4,
        flap_time=0.18,
        folded=0.2,
    )
