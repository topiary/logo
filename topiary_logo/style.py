"""The house style agreed in review, relative to the hedge width.

The hedge width is the logo's grid unit. Expressing everything relative to
it, via the leaf length, keeps the look the same at any scale.
"""

import math

from topiary_logo.brush import BrushParams
from topiary_logo.bushiness import Bushiness, corner_to_corner, sharpen
from topiary_logo.geometry import Vec
from topiary_logo.hedge import Growth, HedgeParams, Underlayer
from topiary_logo.motif import MOTIF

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
