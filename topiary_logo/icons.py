"""Square icons: the favicon and the avatar.

The favicon is a cube of clipped hedge seen from a corner, so that its
outline is a hexagon: a classic topiary form, distinct at any size, in the
manner of many developer tools' icons. It is drawn simply, on a 32-unit
square, since leaves would be noise at favicon sizes; its faces take three
shades, lit from the top-left, so that it reads as solid.

There are two avatars, distinct in shape so that different teams' are easy
to tell apart: a clipped topiary ball, and the same cube as the favicon.
Both are large enough for the full leaf rendering. Their blossoms are
modelled in space, so that they have depth rather than looking pasted on.
"""

import math
from dataclasses import dataclass, replace
from enum import Enum

from topiary_logo import randomness, style
from topiary_logo.bushiness import blend
from topiary_logo.flower import Bloom, bloom, from_above, isometric
from topiary_logo.geometry import Vec, Vec3
from topiary_logo.hedge import Fill, Hedge, clothe
from topiary_logo.leaves import Leaf
from topiary_logo.regions import Ellipse, Polygon, Rectangle
from topiary_logo.simplified import Bump, scallops, texture

LIGHT = Vec3(0.2, 0.6, 1.0).normalised()
"""Towards the light, for a cube seen from its nearest top corner: above
all, then more to the left than the right, lighting its top face most and
its right face least."""

FAVICON = 32
"""The favicon's side, in its own units."""


class Detail(Enum):
    """How much a cube shows, for the size at which it is seen."""

    PLAIN = "plain"
    TEXTURED = "textured"
    FLOWERING = "flowering"


@dataclass(frozen=True)
class Face:
    region: Polygon
    shade: float
    scallops: tuple[Bump, ...]
    texture: tuple[Bump, ...]


@dataclass(frozen=True)
class Cube:
    faces: tuple[Face, ...]
    """In drawing order: each face's scallops overlap the faces drawn before it."""
    blossom: Bloom | None
    """On the top face, opening upwards."""


CENTRE = Vec(FAVICON / 2, FAVICON / 2)
RADIUS = 14.3
"""From the cube's centre to each corner of its hexagon, leaving room for scallops."""
BUMP = 1.8


def cube(detail: Detail, seed: int) -> Cube:
    """A cube of hedge: right face darkest, left face mid, top face lightest."""
    across = RADIUS * math.cos(math.radians(30))
    top = CENTRE - Vec(0, RADIUS)
    bottom = CENTRE + Vec(0, RADIUS)
    upper_left, upper_right = CENTRE + Vec(-across, -RADIUS / 2), CENTRE + Vec(across, -RADIUS / 2)
    lower_left, lower_right = CENTRE + Vec(-across, RADIUS / 2), CENTRE + Vec(across, RADIUS / 2)
    sides = (
        ("right", Polygon((CENTRE, upper_right, lower_right, bottom)), 0.26),
        ("left", Polygon((upper_left, CENTRE, bottom, lower_left)), 0.44),
        ("top", Polygon((top, upper_right, CENTRE, upper_left)), 0.66),
    )
    faces = tuple(
        Face(
            region,
            shade,
            scallops(region, BUMP, shade, randomness.derive(seed, name)),
            texture(region, 3.2, 1.1, shade, randomness.derive(seed, name))
            if detail is not Detail.PLAIN
            else (),
        )
        for name, region, shade in sides
    )
    blossom = None
    if detail is Detail.FLOWERING:
        side = RADIUS
        blossom = bloom(
            Vec3(side / 2, side / 2, side),
            Vec3(0, 0, 1),
            3.6,
            1.0,
            2 * math.pi * randomness.unit(seed, "cube"),
            isometric(CENTRE, LIGHT),
        )
    return Cube(faces, blossom)


@dataclass(frozen=True)
class CubeFace:
    core: Polygon
    """The face's part of the cube's dense core, drawn beneath all the
    leaves: it fills right up to the seams between faces, but stops short of
    the cube's outline, where the leafy fringe hides its edge."""
    core_shade: float
    underlayer: Fill | None
    """Grown flat, and laid onto the face by `matrix`."""
    matrix: tuple[float, float, float, float, float, float]
    """Laying the flat square onto its face, as an SVG transform matrix."""
    leaves: tuple[Leaf, ...]
    """Already laid onto the face, and in drawing order."""


@dataclass(frozen=True)
class CubeAvatar:
    faces: tuple[CubeFace, ...]
    """In drawing order: the top face's fringe overlaps the sides."""
    blooms: tuple[Bloom, ...]


def avatar_cube(unit: float, size: float, seed: int) -> CubeAvatar:
    """A clipped cube of hedge, seen from its nearest top corner, with a few blossoms.

    Each face is grown flat, as a square of hedge clipped but not quite
    manicured, then laid onto the cube isometrically. The leafy fringe
    beyond each square forms the cube's outline, and spills over the seams
    between faces, so that it is organic rather than severe. Side faces are
    darker, as they face the light less.
    """
    side = 0.4 * size
    centre = Vec(size / 2, size / 2)
    across, down = math.cos(math.radians(30)), math.sin(math.radians(30))
    top = centre - Vec(0, side)
    upper_left = centre + Vec(-across * side, -down * side)
    upper_right = centre + Vec(across * side, -down * side)
    lower_left = centre + Vec(-across * side, down * side)
    lower_right = centre + Vec(across * side, down * side)
    bottom = centre + Vec(0, side)
    growth = blend(style.manicured(unit), style.overgrown(unit), 0.35)
    # Edge twigs closer together than on the logo's hedges: a cube's outline
    # is all edge, and a sparse stretch shows as a chunk missing from it.
    params = replace(style.hedge(unit), edge_spacing=0.3 * style.leaf_length(unit))
    # The core is drawn in towards the cube's centre, leaving its seams,
    # which run from the centre, where they are.
    inset = 1 - 0.6 * style.leaf_length(unit) / side

    def core(*corners: Vec) -> Polygon:
        return Polygon(tuple(centre + (c - centre) * inset for c in corners))

    faces = []
    square = Rectangle(Vec(0, 0), Vec(side, side))
    for name, matrix, shading, outline in (
        (
            "right",
            (across, -down, 0.0, 1.0, centre.x, centre.y),
            -0.22,
            core(centre, upper_right, lower_right, bottom),
        ),
        (
            "left",
            (across, down, 0.0, 1.0, upper_left.x, upper_left.y),
            -0.1,
            core(upper_left, centre, bottom, lower_left),
        ),
        (
            "top",
            (across, down, -across, down, top.x, top.y),
            0.04,
            core(top, upper_right, centre, upper_left),
        ),
    ):
        flat = clothe(
            square,
            style.motif(unit),
            lambda _: growth,
            params,
            randomness.derive(seed, name),
        )
        laid = tuple(
            replace(_laid(leaf, matrix), shade=min(max(leaf.shade + shading, 0.0), 1.0))
            for leaf in flat.leaves
        )
        faces.append(CubeFace(outline, 0.12 + shading, flat.underlayer, matrix, laid))

    view = isometric(centre, LIGHT)
    radius = 0.24 * unit
    # Each flower sits a little proud of its face and opens out of it.
    spots = (
        (Vec3(0.3, 0.35, 1.0), Vec3(0, 0, 1), 1.0),
        (Vec3(0.72, 0.6, 1.0), Vec3(0, 0, 1), 0.8),
        (Vec3(0.55, 1.0, 0.45), Vec3(0, 1, 0), 1.0),
        (Vec3(1.0, 0.35, 0.6), Vec3(1, 0, 0), 0.7),
    )
    blooms = tuple(
        bloom(
            at * side + facing * (0.25 * radius),
            facing,
            radius,
            openness,
            2 * math.pi * randomness.unit(seed, "avatar-cube", k),
            view,
        )
        for k, (at, facing, openness) in enumerate(spots)
    )
    return CubeAvatar(tuple(faces), blooms)


def _laid(leaf: Leaf, matrix: tuple[float, float, float, float, float, float]) -> Leaf:
    """A leaf moved onto a cube's face by where it grows and which way it
    points, but keeping its shape, foreshortened only partly.

    Squashed wholly into the face's plane, every leaf foreshortens alike and
    the face reads as a flat, printed surface; real leaves on a hedge tilt
    every which way.
    """
    a, b, c, d, e, f = matrix

    def linear(v: Vec) -> Vec:
        return Vec(a * v.x + c * v.y, b * v.x + d * v.y)

    along = linear(Vec.polar(leaf.direction))
    return replace(
        leaf,
        base=linear(leaf.base) + Vec(e, f),
        direction=along.angle,
        length=leaf.length * (0.5 + 0.5 * along.length),
    )


def avatar_ball(unit: float, size: float, seed: int) -> tuple[Hedge, tuple[Bloom, ...]]:
    """A fully manicured topiary ball filling most of a square of side
    `size`, with a few blossoms: the topiary itself, tidied.

    Seen from above, each blossom opens out of the ball's curved surface,
    so those nearer its edge tilt away from the viewer.
    """
    centre = Vec(size / 2, size / 2)
    ball_radius = 0.39 * size
    ball = Ellipse(centre, Vec(ball_radius, ball_radius))
    manicured = style.manicured(unit)
    hedge = clothe(ball, style.motif(unit), lambda _: manicured, style.hedge(unit), seed)
    view = from_above()
    spots = (Vec(-0.14, -0.12), Vec(0.12, -0.03), Vec(-0.04, 0.15), Vec(0.2, 0.17))
    blooms = []
    for k, offset in enumerate(spots):
        at = offset * size
        height = math.sqrt(ball_radius**2 - at.dot(at))
        facing = Vec3(at.x, at.y, height).normalised()
        surface = Vec3(centre.x + at.x, centre.y + at.y, height)
        blooms.append(
            bloom(
                surface + facing * (0.06 * unit),
                facing,
                0.24 * unit,
                1.0 if k % 2 == 0 else 0.75,
                2 * math.pi * randomness.unit(seed, "avatar", k),
                view,
            )
        )
    return hedge, tuple(blooms)
