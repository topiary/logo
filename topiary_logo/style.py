"""The house style agreed in review, relative to the hedge width.

The hedge width is the logo's grid unit. Expressing everything relative to
it, via the leaf length, keeps the look the same at any scale.
"""

import math

from topiary_logo.brush import BrushParams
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
        tuck=0.3 * leaf,
        twist=0.15,
        wander=0.0,
        shoot_rate=0.0,
        shoot_reach=0.0,
        limit=0.2 * leaf,
        angle_jitter=math.radians(10),
        length_jitter=0.2,
    )


def overgrown(unit: float) -> Growth:
    """Wandering twigs reaching out to the edge, with shoots beyond it.

    The limit of a third of the hedge width keeps at least a third of every
    corridor clear, even between two overgrown hedges.
    """
    leaf = leaf_length(unit)
    return Growth(
        tuck=0.15 * leaf,
        twist=0.7,
        wander=0.35,
        shoot_rate=0.3,
        shoot_reach=0.6 * leaf,
        limit=unit / 3,
        angle_jitter=math.radians(25),
        length_jitter=0.4,
    )
