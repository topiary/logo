"""Hedge drawn simply, for sizes at which leaves would be noise.

At favicon sizes a leaf is a pixel or less. Instead, a surface of hedge is
drawn in a few flat greens: a scalloped edge of overlapping bumps suggests
leaves without drawing them, edge bumps facing the light are a little
lighter, and, where there is room, a texture of smaller bumps breaks up
the flat interior, which otherwise stands out against the leafy edge.
"""

from dataclasses import dataclass

from topiary_logo import randomness
from topiary_logo.brush import TOWARDS_LIGHT
from topiary_logo.geometry import Vec
from topiary_logo.regions import Region, outward


@dataclass(frozen=True)
class Bump:
    centre: Vec
    radius: float
    shade: float


def scallops(region: Region, bump: float, shade: float, seed: int) -> tuple[Bump, ...]:
    """Bumps just inside the edge, reaching no more than 0.7 of their radius beyond it."""
    bumps = []
    for (i, j), p in _jittered(region, 0.9 * bump, seed, "scallop"):
        depth = -region.signed_distance(p)
        normal = outward(region, p)
        if not 0.3 * bump <= depth <= bump or normal is None:
            continue
        radius = bump * randomness.between(seed, 0.85, 1.0, "scallop", i, j, "radius")
        lit = normal.dot(TOWARDS_LIGHT)
        noise = randomness.between(seed, -0.04, 0.04, "scallop", i, j, "shade")
        bumps.append(Bump(p, radius, shade + 0.08 * lit + noise))
    # Lit bumps last, so the edge facing the light reads as on top.
    return tuple(sorted(bumps, key=lambda b: b.shade))


def texture(region: Region, spacing: float, radius: float, shade: float, seed: int) -> tuple[Bump, ...]:
    """Small bumps scattered over the interior, varying a little in shade."""
    return tuple(
        Bump(
            p,
            radius * randomness.between(seed, 0.7, 1.0, "texture", i, j, "radius"),
            shade + randomness.between(seed, -0.07, 0.07, "texture", i, j, "shade"),
        )
        for (i, j), p in _jittered(region, spacing, seed, "texture")
        if region.signed_distance(p) <= -radius
    )


def _jittered(region: Region, spacing: float, seed: int, kind: str) -> list[tuple[tuple[int, int], Vec]]:
    low, high = region.bounds
    columns = int((high.x - low.x) / spacing) + 2
    rows = int((high.y - low.y) / spacing) + 2
    return [
        (
            (i, j),
            low
            + (
                Vec(i, j)
                + Vec(
                    randomness.between(seed, -0.3, 0.3, kind, i, j, "x"),
                    randomness.between(seed, -0.3, 0.3, kind, i, j, "y"),
                )
            )
            * spacing,
        )
        for i in range(columns)
        for j in range(rows)
    ]
