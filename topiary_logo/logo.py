"""The logo's letterforms: a hedge maze, seen from above, spelling "topiary".

Letters are laid out on a square grid of 22 by 8 cells, following the sketch
in the brief. Each hedge is one cell wide, and every letter is one cell (a
corridor) from its neighbours. Curved strokes are arcs centred on the grid,
breaking it only where their curves require.

The holed letters have "secret paths" through the maze: straight cuts
through the hedge, with parallel sides as if made with shears. A narrower
channel along each is kept clear of leaves, so however overgrown its hedge,
the way through stays open. The p and the a are related by a half turn
about the centre of the i's stem, bowls and secret paths alike.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from topiary_logo.geometry import Branch, Vec
from topiary_logo.regions import Difference, Ellipse, Region, Stroke, Union

COLUMNS = 22
ROWS = 8

HALF = 0.5
"""Half a hedge's width, in cells."""
GAP = 0.5
"""The width of a secret path's cut through a hedge, in cells."""
CLEAR = 0.3
"""The width of the channel along a secret path kept clear of leaves, in cells."""


@dataclass(frozen=True)
class Letter:
    name: str
    hedge: Region
    secret_paths: tuple[Branch, ...]
    """Centre-lines of the paths cut through the hedge."""
    unit: float

    @property
    def region(self) -> Region:
        cut: Region = self.hedge
        for path in self.secret_paths:
            cut = Difference(cut, Stroke(path, GAP / 2 * self.unit))
        return cut

    @property
    def keep_clear(self) -> tuple[Stroke, ...]:
        return tuple(Stroke(path, CLEAR / 2 * self.unit) for path in self.secret_paths)


def letters(unit: float, origin: Vec) -> tuple[Letter, ...]:
    """The letters with each grid cell `unit` wide and the grid's corner at `origin`."""

    def at(x: float, y: float) -> Vec:
        return origin + Vec(x, y) * unit

    def stroke(*pieces: Sequence[Vec]) -> Stroke:
        return Stroke(_join(pieces), HALF * unit)

    def line(*points: tuple[float, float]) -> list[Vec]:
        return [at(x, y) for x, y in points]

    def arc(cx: float, cy: float, radius: float, start: float, end: float) -> list[Vec]:
        """Clockwise on screen for increasing angles, which are in degrees."""
        samples = max(2, math.ceil(abs(end - start) / 7.5))
        branch = Branch.arc(
            at(cx, cy), radius * unit, math.radians(start), math.radians(end), samples
        )
        return list(branch.points)

    def path(x: float, top: float, bottom: float) -> Branch:
        """A vertical secret path, running from open space to open space."""
        return Branch((at(x, top), at(x, bottom)))

    def letter(name: str, hedge: Region, *paths: Branch) -> Letter:
        return Letter(name, hedge, paths, unit)

    t = letter(
        "t",
        Union((stroke(line((0.5, 0.5), (9.5, 0.5))), stroke(line((1.5, 0.5), (1.5, 7.5))))),
    )
    # A closed stadium, cut just right of the top and just left of the bottom.
    o = letter(
        "o",
        stroke(
            arc(4.5, 3.5, 1, 180, 360),
            line((5.5, 3.5), (5.5, 6.5)),
            arc(4.5, 6.5, 1, 0, 180),
            line((3.5, 6.5), (3.5, 3.5)),
        ),
        path(4.75, 1.9, 3.4),
        path(4.25, 6.6, 8.1),
    )
    # Each bowl is cut where it meets its stem.
    p = letter(
        "p",
        stroke(
            line((7.5, 7.5), (7.5, 2.5), (8, 2.5)),
            arc(8, 4, 1.5, -90, 90),
            line((8, 5.5), (7.5, 5.5)),
        ),
        path(8.25, 4.4, 6.3),
    )
    i = letter(
        "i",
        Union(
            (
                Ellipse(at(11.5, 0.5), Vec(HALF, HALF) * unit),
                stroke(line((11.5, 2.5), (11.5, 5.5))),
            )
        ),
    )
    a = letter(
        "a",
        stroke(
            line((14, 0.5), (14.5, 0.5)),
            arc(14.5, 1.5, 1, -90, 0),
            line((15.5, 1.5), (15.5, 5.5), (15, 5.5)),
            arc(15, 4, 1.5, 90, 270),
            line((15, 2.5), (15.5, 2.5)),
        ),
        path(14.75, 1.7, 3.6),
    )
    r = letter(
        "r",
        stroke(
            line((17.5, 5.5), (17.5, 1.5)),
            arc(18.5, 1.5, 1, 180, 270),
            line((18.5, 0.5), (19.5, 0.5)),
        ),
    )
    y = letter(
        "y",
        Union(
            (
                stroke(
                    line((19.5, 2.5), (19.5, 4.5)),
                    arc(20.5, 4.5, 1, 180, 90),
                    line((20.5, 5.5), (21.5, 5.5)),
                ),
                stroke(
                    line((21.5, 0.5), (21.5, 6.5)),
                    arc(20.5, 6.5, 1, 0, 90),
                    line((20.5, 7.5), (9.5, 7.5)),
                ),
            )
        ),
    )
    return (t, o, p, i, a, r, y)


def _join(pieces: Sequence[Sequence[Vec]]) -> Branch:
    """One branch through every piece in turn, without repeating shared ends."""
    points: list[Vec] = []
    for piece in pieces:
        for point in piece:
            if not points or (point - points[-1]).length > 1e-9:
                points.append(point)
    return Branch(tuple(points))
