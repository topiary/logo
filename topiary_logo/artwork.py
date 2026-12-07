"""Growing the logo: its letters clothed in hedge, then adorned."""

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace

from topiary_logo import flower, nest, randomness, style
from topiary_logo.blossom import Blossom, bloom
from topiary_logo.bushiness import Bushiness, growth_field
from topiary_logo.butterfly import Flight, fly
from topiary_logo.flower import Bloom
from topiary_logo.geometry import Vec, Vec3
from topiary_logo.hedge import Growth, Hedge, clothe
from topiary_logo.leaves import Leaf
from topiary_logo.logo import COLUMNS, ROWS, Letter, letters


def grow(
    letters: Sequence[Letter],
    bushiness: Bushiness,
    unit: float,
    seed: int,
    overgrown: Growth | None = None,
) -> tuple[Hedge, ...]:
    """Each letter as a hedge, seeded by name so each letter's look is independent of the others.

    The overgrown profile may be overridden, to compare candidates in review.
    """
    growth = growth_field(
        bushiness, style.manicured(unit), overgrown or style.overgrown(unit)
    )
    return tuple(
        clothe(
            letter.region,
            style.motif(unit),
            growth,
            style.hedge(unit),
            randomness.derive(seed, letter.name),
            letter.keep_clear,
        )
        for letter in letters
    )


@dataclass(frozen=True)
class Logo:
    """The whole logo, ready to draw: hedges, then the nest, the leaves
    settling it into its hedge, and blossom over everything."""

    hedges: tuple[Hedge, ...]
    nest: nest.Nest
    over_nest: tuple[Leaf, ...]
    blossoms: tuple[Bloom, ...]
    butterfly: Flight


def logo(unit: float, origin: Vec, seed: int) -> Logo:
    """The logo in the house style, with each grid cell `unit` wide and the
    grid's corner at `origin`."""
    shapes = letters(unit, origin)
    bushiness = style.logo_bushiness(origin, origin + Vec(COLUMNS, ROWS) * unit)
    hedges = grow(shapes, bushiness, unit, seed)

    # The nest sits in the T, the first letter.
    the_nest = nest.build(origin + style.NEST_CENTRE * unit, style.nest(), unit, seed)
    under, over = nest.nestle(hedges[0].leaves, the_nest, style.nest().overgrowth, seed)
    hedges = (replace(hedges[0], leaves=tuple(under)), *hedges[1:])

    blossoms = blooming(bloom(shapes, style.TIDIEST, style.blossom(), unit, origin, seed), seed)

    def at(cell: Vec) -> Vec:
        return origin + cell * unit

    butterfly = fly(
        at(style.BUTTERFLY_REST),
        [at(p) for p in style.BUTTERFLY_WAYPOINTS],
        style.WINGSPAN * unit,
        style.flight(),
    )
    return Logo(hedges, the_nest, tuple(over), blossoms, butterfly)


def blooming(blossoms: Sequence[Blossom], seed: int) -> tuple[Bloom, ...]:
    """Each blossom modelled in space and seen from above, leaning a little
    at random, as flowers on a hedge face this way and that."""
    view = flower.from_above()
    blooms = []
    for k, b in enumerate(blossoms):
        lean = 0.35 * randomness.unit(seed, "lean", k)
        way = 2 * math.pi * randomness.unit(seed, "lean-way", k)
        facing = Vec3(lean * math.cos(way), lean * math.sin(way), 1)
        blooms.append(
            flower.bloom(
                Vec3(b.centre.x, b.centre.y, 0), facing, b.radius, b.openness, b.rotation, view
            )
        )
    return tuple(blooms)
