"""The brush: clothing a branch in leaves.

Parameters are not given to the brush directly, but as a field: a function
from position to parameters, consulted wherever a leaf is attached. A constant
field gives a uniform sprig; later stages vary bushiness across the plane by
supplying a different field, without changing the brush.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace

from topiary_logo import randomness
from topiary_logo.geometry import Branch, Vec
from topiary_logo.leaves import Leaf, LeafShape, reach

TOWARDS_LIGHT = Vec(-1, -1).normalised()
"""Light falls from the top-left."""


@dataclass(frozen=True, kw_only=True)
class BrushParams:
    """How a sprig grows at a given point.

    Distances are in the branch's units and angles in radians. The "edge" of
    a sprig is where the tips of full-sized leaves attached to the stem lie;
    `overhang` and the stray parameters push leaves out beyond it.
    """

    shapes: tuple[tuple[LeafShape, float], ...]
    """Leaf shapes, each with its relative likelihood."""
    leaf_length: float
    length_jitter: float
    """Fraction by which a leaf may fall short of `leaf_length`."""
    taper: float
    """Fraction by which leaves shrink from the base of the branch to its tip."""
    spacing: float
    """Arc length between successive pairs of leaves."""
    angle: float
    """Mean angle between a leaf and the stem, towards the tip."""
    angle_jitter: float
    overhang: float
    """Furthest an ordinary leaf may be pushed out beyond the edge."""
    stray_rate: float
    """Probability that a leaf is a stray."""
    stray_reach: float
    """How much further than `overhang` a stray may reach."""
    shade_jitter: float

    def __post_init__(self) -> None:
        if not self.shapes:
            raise ValueError("At least one leaf shape is required")
        if any(weight <= 0 for _, weight in self.shapes):
            raise ValueError("Leaf shape weights must be positive")
        if self.leaf_length <= 0 or self.spacing <= 0:
            raise ValueError("Leaf length and spacing must be positive")
        if min(self.overhang, self.stray_reach, self.angle_jitter, self.shade_jitter) < 0:
            raise ValueError("Overhang, stray reach and jitters cannot be negative")
        if not all(0 <= f < 1 for f in (self.length_jitter, self.taper)):
            raise ValueError("Length jitter and taper must be in [0, 1)")
        if not 0 <= self.stray_rate <= 1:
            raise ValueError("Stray rate must be a probability")

    @property
    def envelope(self) -> float:
        """The furthest any part of any leaf can be from the branch."""
        longest = self.leaf_length * max(reach(s) for s, _ in self.shapes)
        return longest + self.overhang + self.stray_reach

    def scaled_to(self, leaf_length: float) -> "BrushParams":
        """The same sprig grown at a different size: every length scales with the leaves."""
        k = leaf_length / self.leaf_length
        return replace(
            self,
            leaf_length=leaf_length,
            spacing=self.spacing * k,
            overhang=self.overhang * k,
            stray_reach=self.stray_reach * k,
        )


type ParamsField = Callable[[Vec], BrushParams]


def constant(params: BrushParams) -> ParamsField:
    return lambda _: params


def brush(branch: Branch, field: ParamsField, seed: int) -> list[Leaf]:
    """Clothe a branch in leaves, returned in drawing order (back to front)."""
    placed: list[tuple[float, Leaf]] = []

    s, node = 0.0, 0
    while s <= branch.length:
        point, tangent = branch.at(s)
        params = field(point)
        progress = s / branch.length
        for side in (-1, 1):
            placed.append(_leaf(seed, node, side, point, tangent, progress, params))
        s += params.spacing
        node += 1

    point, tangent = branch.at(branch.length)
    placed.append(_leaf(seed, node, 0, point, tangent, 1.0, field(point)))

    placed.sort(key=lambda pair: pair[0])
    return [leaf for _, leaf in placed]


def _leaf(
    seed: int,
    node: int,
    side: int,
    point: Vec,
    tangent: Vec,
    progress: float,
    params: BrushParams,
) -> tuple[float, Leaf]:
    """One leaf attached at `point`, and its depth in the bush (0 deepest).

    `side` is -1 or 1 for a leaf either side of the stem, or 0 for the
    terminal leaf continuing it.
    """

    def draw(purpose: str) -> float:
        return randomness.unit(seed, node, side, purpose)

    shape = _choose(params.shapes, draw("shape"))
    jitter = (draw("angle") * 2 - 1) * params.angle_jitter
    direction = tangent.angle + side * params.angle + jitter
    length = (
        params.leaf_length
        * (1 - params.taper * progress)
        * (1 - params.length_jitter * draw("length"))
    )

    # Leaves beyond the edge sit on shoots too slender to draw, so they are
    # simply displaced outwards along their own direction. Squaring biases
    # ordinary leaves to stay close to the edge, so only a few overhang fully.
    if draw("stray") < params.stray_rate:
        offset = params.overhang + params.stray_reach * (0.4 + 0.6 * draw("offset"))
    else:
        offset = params.overhang * draw("offset") ** 2
    base = point + Vec.polar(direction, offset)

    # Without cast shadows, depth is conveyed by shade alone: deeper leaves
    # are darker, and the side of the sprig facing the light is lighter.
    depth = draw("depth")
    centre = base + Vec.polar(direction, length / 2)
    lit = (centre - point).dot(TOWARDS_LIGHT) / params.envelope
    shade = 0.25 + 0.45 * depth + 0.2 * lit + params.shade_jitter * (draw("shade") - 0.5)

    leaf = Leaf(
        shape=shape,
        base=base,
        direction=direction,
        length=length,
        shade=min(max(shade, 0.0), 1.0),
    )
    return depth, leaf


def _choose(weighted: tuple[tuple[LeafShape, float], ...], u: float) -> LeafShape:
    """The shape at fraction `u` of the way through the cumulative weights."""
    remaining = u * sum(weight for _, weight in weighted)
    for shape, weight in weighted:
        remaining -= weight
        if remaining < 0:
            return shape
    # Only reachable through rounding when `u` is within an ulp of 1.
    return weighted[-1][0]
