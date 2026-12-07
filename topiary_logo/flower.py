"""A cherry blossom modelled in space, so that it has depth wherever it is drawn.

A flat disc of petals reads as a sticker. Instead, each petal is a small
curved surface, cupping up towards its tip (steeply in bud, gently when
open), shaded by how it faces the light. Petals are drawn from the back
forwards, stamens rise from the centre, and a faint darkening where the
flower sits on the leaves settles it into them: contact, rather than a
cast shadow.

The flower is projected by whatever view it appears in: isometrically on
the faces of a cube of hedge, or from above on a ball.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

from topiary_logo.geometry import Vec, Vec3


@dataclass(frozen=True)
class View:
    """How space is drawn: where a point lands, and how near the viewer it is."""

    project: Callable[[Vec3], Vec]
    depth: Callable[[Vec3], float]
    """Greater is nearer the viewer."""
    light: Vec3
    """The direction towards the light, of unit length."""


def isometric(origin: Vec, light: Vec3) -> View:
    """x runs down to the right, y down to the left and z straight up, as on
    a cube seen from its nearest top corner."""
    across, down = math.cos(math.radians(30)), math.sin(math.radians(30))

    def project(p: Vec3) -> Vec:
        return origin + Vec((p.x - p.y) * across, (p.x + p.y) * down - p.z)

    return View(project, lambda p: p.x + p.y + p.z, light)


ABOVE = Vec3(-1, -1, 1.5).normalised()
"""Towards the light, seen from above: high, and to the top-left, as for the
hedges."""


def from_above(light: Vec3 = ABOVE) -> View:
    """x right, y down and z towards the viewer, as on the logo."""
    return View(lambda p: Vec(p.x, p.y), lambda p: p.z, light)


@dataclass(frozen=True)
class Petal:
    outline: tuple[Vec, ...]
    base: Vec
    tip: Vec
    brightness: float
    """From 0, facing away from the light, to 1, facing it."""


@dataclass(frozen=True)
class Bloom:
    contact: tuple[Vec, ...]
    """Where the flower sits on the leaves, slightly darkened."""
    petals: tuple[Petal, ...]
    """Back to front."""
    centre: tuple[Vec, ...]
    stamens: tuple[tuple[Vec, Vec], ...]
    openness: float


# Half a petal's outline, from its base to its notched tip, as (along, across)
# fractions of its length and width; the other half is its mirror image.
HALF_PETAL = ((0, 0), (0.15, 0.2), (0.35, 0.34), (0.6, 0.4), (0.82, 0.36), (0.95, 0.22), (1, 0.1))
NOTCH = (0.88, 0.0)


def bloom(
    centre: Vec3,
    facing: Vec3,
    radius: float,
    openness: float,
    turn: float,
    view: View,
) -> Bloom:
    """A blossom at `centre`, facing out along `facing`, turned by `turn` about it."""
    axis = facing.normalised()
    helper = Vec3(0, 0, 1) if abs(axis.z) < 0.9 else Vec3(1, 0, 0)
    first = axis.cross(helper).normalised()
    second = axis.cross(first)

    def around(angle: float) -> Vec3:
        return first * math.cos(angle) + second * math.sin(angle)

    length = radius * (0.45 + 0.55 * openness)
    width = radius * (0.55 + 0.45 * openness)
    tilt = 0.15 + 0.9 * (1 - openness)
    bow = 0.25

    def lift(u: float) -> float:
        return radius * (tilt * u + bow * u * u)

    petals = []
    for k in range(5):
        direction = around(turn + 2 * math.pi * k / 5)
        sideways = axis.cross(direction)

        def at(u: float, w: float) -> Vec3:
            return centre + direction * (u * length) + sideways * (w * width) + axis * lift(u)

        outline = [at(u, w) for u, w in HALF_PETAL] + [at(*NOTCH)]
        outline += [at(u, -w) for u, w in reversed(HALF_PETAL[1:])]
        # The surface's normal partway along, facing out of the flower.
        along = direction * length + axis * (radius * (tilt + 2 * bow * 0.6))
        normal = along.cross(sideways).normalised()
        if normal.dot(axis) < 0:
            normal = normal * -1
        brightness = max(0.0, normal.dot(view.light))
        middle = at(0.5, 0)
        petals.append(
            (
                view.depth(middle),
                Petal(
                    tuple(view.project(p) for p in outline),
                    view.project(at(0, 0)),
                    view.project(at(1, 0)),
                    brightness,
                ),
            )
        )
    petals.sort(key=lambda pair: pair[0])

    rim = 0.2 * radius * openness
    disc = tuple(view.project(centre + axis * (0.05 * radius) + around(a) * rim) for a in _turns(16))
    stamens: tuple[tuple[Vec, Vec], ...] = ()
    if openness > 0.5:
        rise = 0.3 * radius * openness
        stamens = tuple(
            (
                view.project(centre + around(a) * (0.08 * radius) + axis * (0.05 * radius)),
                view.project(centre + around(a) * (0.3 * radius) + axis * rise),
            )
            for a in _turns(10, offset=turn)
        )
    spread = 1.05 * radius * (0.6 + 0.4 * openness)
    contact = tuple(view.project(centre + around(a) * spread) for a in _turns(24))
    return Bloom(contact, tuple(p for _, p in petals), disc, stamens, openness)


def _turns(n: int, offset: float = 0.0) -> list[float]:
    return [offset + 2 * math.pi * k / n for k in range(n)]
