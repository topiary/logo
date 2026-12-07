import math

import pytest

from topiary_logo import icons
from topiary_logo.flower import bloom, from_above, isometric
from topiary_logo.geometry import Vec, Vec3

ORIGIN = Vec(100, 100)
SIDE = 50
ISOMETRIC = isometric(ORIGIN, icons.LIGHT)


def close(a: Vec, b: Vec) -> bool:
    return (a - b).length < 1e-9


def test_isometric_cube_corners_form_a_regular_hexagon() -> None:
    corners = [
        Vec3(0, 0, SIDE),
        Vec3(SIDE, 0, SIDE),
        Vec3(SIDE, 0, 0),
        Vec3(SIDE, SIDE, 0),
        Vec3(0, SIDE, 0),
        Vec3(0, SIDE, SIDE),
    ]
    for corner in corners:
        assert (ISOMETRIC.project(corner) - ORIGIN).length == pytest.approx(SIDE)
    # The nearest top corner lands in the middle of the hexagon.
    assert close(ISOMETRIC.project(Vec3(SIDE, SIDE, SIDE)), ORIGIN)


def test_from_above_ignores_height() -> None:
    view = from_above(Vec3(0, 0, 1))
    assert close(view.project(Vec3(3, 4, 99)), Vec(3, 4))


def test_a_blossom_has_five_petals_and_stamens_only_when_open() -> None:
    open_ = bloom(Vec3(0, 0, 0), Vec3(0, 0, 1), 10, 1.0, 0.0, ISOMETRIC)
    bud = bloom(Vec3(0, 0, 0), Vec3(0, 0, 1), 10, 0.2, 0.0, ISOMETRIC)
    assert len(open_.petals) == len(bud.petals) == 5
    assert open_.stamens and not bud.stamens


def test_petals_facing_the_light_are_brighter() -> None:
    """A blossom facing straight at the light is lit more evenly and more
    brightly than one facing away from it."""
    towards = bloom(Vec3(0, 0, 0), icons.LIGHT, 10, 1.0, 0.0, ISOMETRIC)
    away = bloom(Vec3(0, 0, 0), Vec3(1, 0, 0), 10, 1.0, 0.0, ISOMETRIC)
    mean = lambda b: sum(p.brightness for p in b.petals) / len(b.petals)  # noqa: E731
    assert mean(towards) > mean(away)


def test_petals_are_drawn_back_to_front() -> None:
    """On the cube's top face, the petal nearest the viewer is drawn last."""
    b = bloom(Vec3(SIDE / 2, SIDE / 2, SIDE), Vec3(0, 0, 1), 10, 1.0, math.pi / 7, ISOMETRIC)
    lowest = max(b.petals, key=lambda p: p.tip.y)
    assert b.petals[-1] == lowest
