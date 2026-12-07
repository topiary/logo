"""Clothing a region in foliage, so it looks like a hedge seen from above.

A hedge is made of sprigs: twigs clothed by the stage 1 brush. Edge sprigs
point outwards so their leaves form the hedge's edge, and interior sprigs,
each pointing in a random direction, cover the rest.

How the hedge grows varies from place to place, given by a growth field.
Unkemptness comes from the twigs: they wander, stray from pointing straight
out and occasionally grow into shoots beyond the edge, always carrying their
leaves with them. Overhang is bounded relative to the region's nominal edge,
not to any sprig, as it is the space between hedges that must stay clear:
any leaf that would reach beyond the local limit is pruned, which is also
what gives a manicured hedge its clipped edge. Likewise, any leaf that would
encroach on a path that must be kept clear is pruned.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass, replace
from itertools import pairwise

from topiary_logo import randomness
from topiary_logo.brush import TOWARDS_LIGHT, BrushParams, brush
from topiary_logo.geometry import Branch, Vec, inside_convex, segments_distance
from topiary_logo.leaves import Leaf
from topiary_logo.regions import Region, Shape, Stroke, Swollen, outward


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
    """The hedge's fixed structure. Lengths are absolute, in the region's units."""

    spacing: float
    """Distance between interior sprigs."""
    underlayer: Underlayer | None
    sprig_length: float
    edge_spacing: float
    """Distance between edge sprigs."""
    relief: float
    """Depth over which the hedge rises from its edge to its crown."""

    def __post_init__(self) -> None:
        if min(self.spacing, self.sprig_length, self.edge_spacing, self.relief) <= 0:
            raise ValueError("Spacings, sprig length and relief must be positive")


@dataclass(frozen=True, kw_only=True)
class Growth:
    """How a hedge grows at one place. Lengths are absolute; angles in radians."""

    swell: float
    """How far the hedge's shape has grown beyond its nominal edge.

    The hedge grows in the swollen shape, while `limit` is still measured
    from the nominal edge, so swelling uses up some of the same clearance as
    the fringe beyond it.
    """
    tuck: float
    """How far inside the edge an edge sprig ends; negative is beyond it."""
    twist: float
    """The furthest an edge sprig may turn from pointing straight out."""
    wander: float
    """How far a twig may bow sideways, as a fraction of its length."""
    shoot_rate: float
    """Probability that an edge sprig grows into a shoot."""
    shoot_reach: float
    """The furthest beyond the edge a shoot's twig may reach."""
    limit: float
    """The furthest any part of any leaf may reach beyond the nominal edge."""
    angle_jitter: float
    length_jitter: float
    shade_jitter: float
    """A neglected hedge is patchier in colour as well as shape."""

    def __post_init__(self) -> None:
        nonnegative = (
            self.swell,
            self.twist,
            self.wander,
            self.shoot_reach,
            self.limit,
            self.angle_jitter,
            self.shade_jitter,
        )
        if min(nonnegative) < 0:
            raise ValueError(
                "Swell, twist, wander, shoot reach, limit and jitters cannot be negative"
            )
        if not 0 <= self.shoot_rate <= 1:
            raise ValueError("Shoot rate must be a probability")
        if not 0 <= self.length_jitter < 1:
            raise ValueError("Length jitter must be in [0, 1)")


type GrowthField = Callable[[Vec], Growth]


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


def clothe(
    region: Region,
    motif: BrushParams,
    growth: GrowthField,
    params: HedgeParams,
    seed: int,
    keep_clear: tuple[Stroke, ...] = (),
) -> Hedge:
    def leaves_at(p: Vec) -> BrushParams:
        g = growth(p)
        return replace(
            motif,
            angle_jitter=g.angle_jitter,
            length_jitter=g.length_jitter,
            shade_jitter=g.shade_jitter,
        )

    body = _swollen(region, growth, params.edge_spacing)
    sprigs = _edge_sprigs(body, growth, params, seed) + _interior_sprigs(
        body, growth, params, seed
    )
    # The underlayer keeps to the nominal shape, which only puts it further
    # within the swollen body.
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
        for leaf in brush(sprig.branch, leaves_at, sprig.seed)
        if _within_limit(region, leaf, growth(leaf.base).limit)
        and all(_clear_of(leaf, path) for path in keep_clear)
    )
    return Hedge(underlayer, leaves)


def _swollen(region: Region, growth: GrowthField, spacing: float) -> Swollen:
    """The shape the hedge grows in: its region, swollen as its growth says."""
    low, high = region.bounds
    columns = math.ceil((high.x - low.x) / spacing) + 1
    rows = math.ceil((high.y - low.y) / spacing) + 1
    # Swelling varies gently, so its greatest value over the region's bounds
    # is close enough to its greatest just beyond them, which is all the
    # margin needs to cover for sprigs to be placed there.
    margin = max(
        growth(low + Vec(i, j) * spacing).swell for i in range(columns) for j in range(rows)
    )
    return Swollen(region, lambda p: growth(p).swell, margin)


def _within_limit(region: Region, leaf: Leaf, limit: float) -> bool:
    return all(region.signed_distance(c) <= limit for c in leaf.corners())


def _clear_of(leaf: Leaf, path: Stroke) -> bool:
    box = leaf.corners()
    centre = path.centre.points
    near = any(
        segments_distance(a, b, c, d) < path.half_width
        for a, b in pairwise((*box, box[0]))
        for c, d in pairwise(centre)
    )
    # The only way to overlap without an edge coming near is for the path to
    # lie wholly within the box.
    return not near and not inside_convex(centre[0], box)


def _grid(
    region: Shape, spacing: float, seed: int, kind: str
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


def _twig(start: Vec, end: Vec, wander: float, seed: int) -> Branch:
    """A twig from `start` to `end`, bowing sideways by up to `wander` of its length.

    The two bows are independent, so a wandering twig may curve or kink.
    """
    along = end - start
    sideways = Vec(-along.y, along.x)
    bows = (randomness.between(seed, -wander, wander, f"bow{i}") for i in (1, 2))
    c1, c2 = (
        start + along * fraction + sideways * bow for fraction, bow in zip((1 / 3, 2 / 3), bows)
    )
    return Branch.from_cubic(start, c1, c2, end, samples=8)


def _edge_sprigs(
    region: Shape, growth: GrowthField, params: HedgeParams, seed: int
) -> list[_Sprig]:
    sprigs = []
    for key, p in _grid(region, params.edge_spacing, seed, "edge"):
        depth = -region.signed_distance(p)
        normal = outward(region, p)
        if not 0 <= depth <= params.edge_spacing or normal is None:
            continue
        g = growth(p)
        sprig_seed = randomness.derive(seed, "edge", *key)

        def draw(purpose: str) -> float:
            return randomness.unit(sprig_seed, purpose)

        direction = normal.rotated((draw("twist") * 2 - 1) * g.twist)
        on_edge = p + normal * depth
        start = on_edge - normal * g.tuck - direction * params.sprig_length
        if draw("shoot") < g.shoot_rate:
            end = on_edge + normal * (g.shoot_reach * (0.5 + 0.5 * draw("reach")))
        else:
            end = on_edge - normal * g.tuck
        sprigs.append(
            _Sprig(
                branch=_twig(start, end, g.wander, sprig_seed),
                seed=sprig_seed,
                height=_height(region, end, params),
                facing=normal.dot(TOWARDS_LIGHT),
            )
        )
    return sprigs


def _interior_sprigs(
    region: Shape, growth: GrowthField, params: HedgeParams, seed: int
) -> list[_Sprig]:
    sprigs = []
    for key, p in _grid(region, params.spacing, seed, "interior"):
        # The edge is the edge sprigs' job; interior sprigs straddling it would
        # blur the distinction between a tidy edge and an unkempt one.
        if region.signed_distance(p) > -params.sprig_length / 2:
            continue
        g = growth(p)
        sprig_seed = randomness.derive(seed, "interior", *key)
        direction = Vec.polar(2 * math.pi * randomness.unit(sprig_seed, "angle"))
        half = direction * (params.sprig_length / 2)
        normal = outward(region, p)
        sprigs.append(
            _Sprig(
                branch=_twig(p - half, p + half, g.wander, sprig_seed),
                seed=sprig_seed,
                height=_height(region, p, params),
                facing=normal.dot(TOWARDS_LIGHT) if normal else 0.0,
            )
        )
    return sprigs


def _height(region: Shape, p: Vec, params: HedgeParams) -> float:
    return min(max(-region.signed_distance(p) / params.relief, 0.0), 1.0)


def _lit(leaf: Leaf, sprig: _Sprig) -> Leaf:
    """Shade a leaf for its place on the hedge: higher is lighter, and the
    slope facing the light is lighter still, fading out towards the flat crown."""
    shade = leaf.shade + 0.25 * (sprig.height - 0.5) + 0.15 * sprig.facing * (1 - sprig.height)
    return replace(leaf, shade=min(max(shade, 0.0), 1.0))
