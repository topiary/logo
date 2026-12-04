"""Clothing a region in foliage, so it looks like a hedge seen from above.

A hedge is made of sprigs: short branches clothed by the stage 1 brush.
Edge sprigs point outwards so their leaves form the hedge's edge, and
interior sprigs, each pointing in a random direction, cover the rest.
Overhang is bounded relative to the region's nominal edge, not to any
sprig, as it is the space between hedges that must stay clear: any leaf
that would reach further is pruned.
"""

import math
from dataclasses import dataclass, replace

from topiary_logo import randomness
from topiary_logo.brush import TOWARDS_LIGHT, ParamsField, brush
from topiary_logo.geometry import Branch, Vec
from topiary_logo.leaves import Leaf
from topiary_logo.regions import Region, outward


@dataclass(frozen=True)
class Underlayer:
    """A dark fill beneath the leaves, so gaps between them look like shadowy
    depths rather than showing the ground through.

    The inset must keep it well within the hedge's body: anywhere near the
    edge, its smooth outline would be conspicuous among the leaves.
    """

    inset: float
    shade: float


@dataclass(frozen=True, kw_only=True)
class HedgeParams:
    """Lengths are absolute, in the region's units."""

    spacing: float
    """Distance between interior sprigs."""
    underlayer: Underlayer | None
    sprig_length: float
    edge_spacing: float
    """Distance between edge sprigs."""
    tuck: float
    """How far inside the edge an edge sprig ends, so its leaves reach about to the edge."""
    relief: float
    """Depth over which the hedge rises from its edge to its crown."""
    limit: float
    """The furthest any part of any leaf may reach beyond the nominal edge."""

    def __post_init__(self) -> None:
        if min(self.spacing, self.sprig_length, self.edge_spacing, self.relief) <= 0:
            raise ValueError("Spacings, sprig length and relief must be positive")
        if self.tuck < 0 or self.limit < 0:
            raise ValueError("Tuck and limit cannot be negative")


@dataclass(frozen=True)
class Fill:
    region: Region
    shade: float


@dataclass(frozen=True)
class Hedge:
    underlayer: Fill | None
    leaves: tuple[Leaf, ...]
    """In drawing order, back to front, all drawn over the underlayer."""


@dataclass(frozen=True)
class _Sprig:
    branch: Branch
    seed: int
    height: float
    """From 0 at the edge to 1 at the crown."""
    facing: float
    """How directly the hedge's slope here faces the light, from -1 to 1."""


def clothe(region: Region, field: ParamsField, params: HedgeParams, seed: int) -> Hedge:
    sprigs = _edge_sprigs(region, params, seed) + _interior_sprigs(region, params, seed)
    underlayer = (
        Fill(region.shrunk(params.underlayer.inset), params.underlayer.shade)
        if params.underlayer
        else None
    )

    # Lower sprigs, nearer the edge, are drawn first so the crown covers them.
    sprigs.sort(key=lambda s: s.height + 0.15 * randomness.unit(s.seed, "order"))

    leaves = tuple(
        _lit(leaf, sprig)
        for sprig in sprigs
        for leaf in brush(sprig.branch, field, sprig.seed)
        if all(region.signed_distance(c) <= params.limit for c in leaf.corners())
    )
    return Hedge(underlayer, leaves)


def _grid(
    region: Region, spacing: float, seed: int, kind: str
) -> list[tuple[tuple[int, int], Vec]]:
    """Jittered grid points over the region's bounds, keyed by grid position.

    Keying draws by grid position keeps each sprig stable when the region
    changes elsewhere.
    """
    low, high = region.bounds
    columns = math.ceil((high.x - low.x) / spacing) + 1
    rows = math.ceil((high.y - low.y) / spacing) + 1
    points = []
    for i in range(columns):
        for j in range(rows):
            jitter = Vec(
                randomness.between(seed, -0.4, 0.4, kind, i, j, "x"),
                randomness.between(seed, -0.4, 0.4, kind, i, j, "y"),
            )
            points.append(((i, j), low + (Vec(i, j) + jitter) * spacing))
    return points


def _edge_sprigs(region: Region, params: HedgeParams, seed: int) -> list[_Sprig]:
    sprigs = []
    for key, p in _grid(region, params.edge_spacing, seed, "edge"):
        depth = -region.signed_distance(p)
        normal = outward(region, p)
        if not 0 <= depth <= params.edge_spacing or normal is None:
            continue
        twist = randomness.between(seed, -0.35, 0.35, "edge", *key, "twist")
        direction = normal.rotated(twist)
        tip = p + normal * (depth - params.tuck)
        sprigs.append(
            _Sprig(
                branch=Branch((tip - direction * params.sprig_length, tip)),
                seed=randomness.derive(seed, "edge", *key),
                height=_height(region, tip, params),
                facing=normal.dot(TOWARDS_LIGHT),
            )
        )
    return sprigs


def _interior_sprigs(region: Region, params: HedgeParams, seed: int) -> list[_Sprig]:
    sprigs = []
    for key, p in _grid(region, params.spacing, seed, "interior"):
        if region.signed_distance(p) > -params.tuck:
            continue
        direction = Vec.polar(randomness.between(seed, 0, 2 * math.pi, "interior", *key, "angle"))
        half = direction * (params.sprig_length / 2)
        normal = outward(region, p)
        sprigs.append(
            _Sprig(
                branch=Branch((p - half, p + half)),
                seed=randomness.derive(seed, "interior", *key),
                height=_height(region, p, params),
                facing=normal.dot(TOWARDS_LIGHT) if normal else 0.0,
            )
        )
    return sprigs


def _height(region: Region, p: Vec, params: HedgeParams) -> float:
    return min(max(-region.signed_distance(p) / params.relief, 0.0), 1.0)


def _lit(leaf: Leaf, sprig: _Sprig) -> Leaf:
    """Shade a leaf for its place on the hedge: higher is lighter, and the
    slope facing the light is lighter still, fading out towards the flat crown."""
    shade = leaf.shade + 0.25 * (sprig.height - 0.5) + 0.15 * sprig.facing * (1 - sprig.height)
    return replace(leaf, shade=min(max(shade, 0.0), 1.0))
