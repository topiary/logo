"""Blossom: the reward for tidiness.

Right at the manicured end, a few cherry blossoms bloom on the hedges:
features flowering in code that is now perfectly legible. They are guided
by a single isometric lattice laid over the whole logo, the formatter's
consistent layout, but nudged from it and varied in size and stage, so they
look grown rather than placed, as the leaves beneath them do.

Where they bloom is measured from the logo's tidiest corner rather than by
bushiness: the logo's sharpened bushiness is almost flat near that corner,
and its lines of equal bushiness run obliquely, so it cannot confine blossom
to the corner itself. Blossoms open fully near the corner and are still
budding at the edge of their reach.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from topiary_logo import randomness
from topiary_logo.geometry import Vec
from topiary_logo.logo import COLUMNS, ROWS, Letter


@dataclass(frozen=True, kw_only=True)
class BlossomParams:
    """Lengths are fractions of a grid cell."""

    radius: float
    size_jitter: float
    """Fraction by which a blossom's radius may vary either way."""
    position_jitter: float
    """The furthest a blossom may be nudged from its lattice site."""
    row_spacing: float
    """Distance between the lattice's rows. Its columns are spaced so that
    neighbouring sites form equilateral triangles."""
    angle: float
    """How far the lattice is turned from the letters' grid, in radians.

    Aligned with the grid, a horizontal stroke only staggers its blossoms
    when the rows are close enough for two to straddle it; turned, every
    stroke crosses the rows obliquely, so blossoms stagger at any spacing.
    """
    reach: float
    """How far from the tidiest corner blossom may appear, just budding."""
    full_bloom: float
    """How far from the tidiest corner blossoms are fully open."""
    overhang: float
    """How far a blossom may reach beyond its hedge's edge, as flowers on a
    clipped hedge do; no further than the hedge's own clipping."""

    def __post_init__(self) -> None:
        if not 0 < self.radius < 0.5 or not 0 <= self.size_jitter < 1:
            raise ValueError("Blossoms must fit within a hedge")
        if self.row_spacing <= 0 or not 0 <= self.full_bloom < self.reach:
            raise ValueError("Blossoms must open fully nearer the corner than they reach")
        if self.overhang < 0:
            raise ValueError("Overhang cannot be negative")
        # However they are nudged and sized, neighbours must never overlap.
        if 2 * (self.largest + self.position_jitter) > self.column_spacing:
            raise ValueError("Jitter too large for blossoms to stay apart")

    @property
    def column_spacing(self) -> float:
        return self.row_spacing * 2 / math.sqrt(3)

    @property
    def largest(self) -> float:
        return self.radius * (1 + self.size_jitter)


@dataclass(frozen=True)
class Blossom:
    centre: Vec
    radius: float
    openness: float
    """From just budding (above 0) to fully open (1)."""
    rotation: float


def lattice(params: BlossomParams) -> list[tuple[tuple[int, int], Vec]]:
    """Sites covering the logo's grid, in cells, keyed by lattice position.

    The lattice is turned about the grid's corner; alternate rows are offset
    by half a column. A single row of blossoms along a stroke's centre-line
    looked too neat.
    """
    # Enough of the lattice to cover the grid however it is turned.
    extent = math.hypot(COLUMNS, ROWS)
    rows = math.ceil(extent / params.row_spacing) + 1
    columns = math.ceil(extent / params.column_spacing) + 1
    return [
        (
            (i, j),
            Vec((i + (j % 2) / 2) * params.column_spacing, j * params.row_spacing).rotated(
                params.angle
            ),
        )
        for j in range(-rows, rows + 1)
        for i in range(-columns, columns + 1)
    ]


def bloom(
    letters: Sequence[Letter],
    corner: Vec,
    params: BlossomParams,
    unit: float,
    origin: Vec,
    seed: int,
) -> tuple[Blossom, ...]:
    """Blossoms near `corner`, the logo's tidiest point, in grid cells."""
    blossoms = []
    for key, site in lattice(params):

        def draw(purpose: str) -> float:
            return randomness.unit(seed, "blossom", *key, purpose)

        if (site - corner).length > params.reach + params.position_jitter:
            continue
        nudge = Vec.polar(2 * math.pi * draw("direction"), params.position_jitter * draw("nudge"))
        centre = site + nudge
        stage = openness((centre - corner).length, params) + 0.15 * (draw("stage") - 0.5)
        radius = params.radius * (1 + params.size_jitter * (2 * draw("size") - 1))
        p = origin + centre * unit
        # Wholly within a hedge but for a little overhang, so clear of the
        # corridors and of any secret path.
        allowed = (params.overhang - radius) * unit
        within = any(letter.region.signed_distance(p) <= allowed for letter in letters)
        if stage <= 0 or not within:
            continue
        rotation = 2 * math.pi * draw("rotation")
        blossoms.append(Blossom(p, radius * unit, min(stage, 1.0), rotation))
    return tuple(blossoms)


def openness(distance: float, params: BlossomParams) -> float:
    """How open a blossom is at a distance from the tidiest corner; 0 or less is none."""
    span = params.reach - params.full_bloom
    return min((params.reach - distance) / span, 1.0)
