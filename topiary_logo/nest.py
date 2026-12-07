"""The nest: where code begins, in the shaggiest part of the hedge.

A bird's nest, seen from above, sits in the T where its bar meets its stem:
a rim of woven twigs around a dark cup lined with grass, holding a clutch
of pale blue, speckled eggs. It is nestled into the hedge rather than laid
on it: no leaves grow within the cup, and some around the rim overlap it.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from topiary_logo import randomness
from topiary_logo.brush import TOWARDS_LIGHT
from topiary_logo.geometry import Vec
from topiary_logo.leaves import Leaf


@dataclass(frozen=True, kw_only=True)
class NestParams:
    """Lengths are fractions of a grid cell."""

    radius: float
    cup: float
    """The cup's radius, within the rim."""
    twigs: int
    lining: int
    """How many strands of grass line the cup."""
    eggs: int
    egg_length: float
    speckles: int
    """Speckles on each egg."""
    overgrowth: float
    """The fraction of leaves around the rim drawn over it."""

    def __post_init__(self) -> None:
        if not 0 < self.cup < self.radius:
            raise ValueError("The cup must lie within the nest")
        if not 0 <= self.overgrowth <= 1:
            raise ValueError("Overgrowth must be a fraction")
        if min(self.twigs, self.lining, self.eggs, self.speckles) < 0:
            raise ValueError("Counts cannot be negative")


@dataclass(frozen=True)
class Twig:
    points: tuple[Vec, ...]
    width: float
    shade: float
    """From 0 (darkest) to 1 (lightest), mapped to colour by a palette."""


@dataclass(frozen=True)
class Egg:
    centre: Vec
    radii: Vec
    rotation: float
    speckles: tuple[tuple[Vec, float], ...]
    """Positions within the egg's unit circle, and radii as fractions of its length."""


@dataclass(frozen=True)
class Nest:
    centre: Vec
    radius: float
    cup: float
    twigs: tuple[Twig, ...]
    lining: tuple[Twig, ...]
    eggs: tuple[Egg, ...]


def build(centre: Vec, params: NestParams, unit: float, seed: int) -> Nest:
    """A nest at `centre`, in absolute units with each grid cell `unit` wide."""
    radius, cup = params.radius * unit, params.cup * unit

    def draw(*key: int | str) -> float:
        return randomness.unit(seed, "nest", *key)

    twigs = tuple(
        _woven(centre, cup + (radius - cup) * draw("twig", k, "radius"), seed, "twig", k)
        for k in range(params.twigs)
    )
    lining = tuple(
        _woven(centre, cup * (0.8 + 0.2 * draw("lining", k, "radius")), seed, "lining", k)
        for k in range(params.lining)
    )

    # Eggs lie together near the middle of the cup, each turned its own way.
    length = params.egg_length * unit
    turn = 2 * math.pi * draw("eggs")
    eggs = []
    for k in range(params.eggs):
        angle = turn + 2 * math.pi * k / max(params.eggs, 1) + 0.3 * (draw("egg", k, "angle") - 0.5)
        offset = Vec.polar(angle, 0.45 * length) if params.eggs > 1 else Vec(0, 0)
        size = 1 + 0.08 * (draw("egg", k, "size") - 0.5)
        speckles = tuple(
            (
                Vec.polar(
                    2 * math.pi * draw("egg", k, "speckle", s, "angle"),
                    0.85 * math.sqrt(draw("egg", k, "speckle", s, "distance")),
                ),
                0.03 + 0.04 * draw("egg", k, "speckle", s, "size"),
            )
            for s in range(params.speckles)
        )
        eggs.append(
            Egg(
                centre=centre + offset,
                radii=Vec(length / 2, length * 0.37) * size,
                rotation=2 * math.pi * draw("egg", k, "rotation"),
                speckles=speckles,
            )
        )
    return Nest(centre, radius, cup, twigs, lining, tuple(eggs))


def _woven(centre: Vec, radius: float, seed: int, kind: str, k: int) -> Twig:
    """A twig curving around the nest, wavering in and out as it goes."""

    def draw(purpose: str) -> float:
        return randomness.unit(seed, "nest", kind, k, purpose)

    start = 2 * math.pi * draw("start")
    sweep = math.radians(35 + 45 * draw("sweep")) * (1 if draw("direction") < 0.5 else -1)
    waver = 0.12 * radius
    points = tuple(
        centre
        + Vec.polar(
            start + sweep * t,
            radius + waver * math.sin(math.pi * t * (1 + 2 * draw("waves")) + 6 * draw("phase")),
        )
        for t in (i / 6 for i in range(7))
    )
    # The rim is a low mound: its side towards the light is lighter.
    middle = points[len(points) // 2] - centre
    lit = middle.normalised().dot(TOWARDS_LIGHT)
    shade = 0.55 * draw("shade") + 0.45 * (lit + 1) / 2
    return Twig(points, width=radius * (0.08 + 0.06 * draw("width")), shade=shade)


def nestle(
    leaves: Sequence[Leaf], nest: Nest, overgrowth: float, seed: int
) -> tuple[list[Leaf], list[Leaf]]:
    """Leaves to draw beneath the nest and over it, in drawing order.

    None grow within the cup, where the nest sits in a hollow. A few around
    the rim, `overgrowth` of them, are drawn over it, settling it into the
    hedge; but none reaches past the rim's outer half, as more looked as if
    the hedge were consuming the nest.
    """
    inner_rim = (nest.cup + nest.radius) / 2
    under, over = [], []
    for k, leaf in enumerate(leaves):
        middle = leaf.base + Vec.polar(leaf.direction, leaf.length / 2)
        distance = (middle - nest.centre).length
        if distance < nest.cup:
            continue
        outer = all((c - nest.centre).length >= inner_rim for c in leaf.corners())
        overlapping = distance < nest.radius * 1.1
        if overlapping and outer and randomness.unit(seed, "nestle", k) < overgrowth:
            over.append(leaf)
        else:
            under.append(leaf)
    return under, over
