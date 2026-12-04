import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from topiary_logo.geometry import Branch, Vec


def coordinates(*vs: Vec) -> list[float]:
    return [c for v in vs for c in (v.x, v.y)]


def test_straight_branch() -> None:
    branch = Branch((Vec(0, 0), Vec(3, 4), Vec(3, 10)))
    assert branch.length == 11
    assert coordinates(*branch.at(0)) == pytest.approx([0, 0, 0.6, 0.8])
    assert coordinates(*branch.at(8)) == pytest.approx([3, 7, 0, 1])
    assert coordinates(*branch.at(99)) == pytest.approx([3, 10, 0, 1])


@given(st.floats(min_value=0, max_value=1))
def test_points_along_a_branch_lie_on_it(t: float) -> None:
    branch = Branch.from_cubic(Vec(0, 0), Vec(30, -40), Vec(60, 40), Vec(90, 0))
    point, tangent = branch.at(t * branch.length)
    assert branch.distance_to(point) == pytest.approx(0, abs=1e-9)
    assert tangent.length == pytest.approx(1)


def test_degenerate_branches_are_rejected() -> None:
    with pytest.raises(ValueError):
        Branch((Vec(1, 1),))
    with pytest.raises(ValueError):
        Branch((Vec(1, 1), Vec(1, 1)))


def test_rotation_is_clockwise_on_screen() -> None:
    v = Vec(1, 0).rotated(math.pi / 2)
    assert v.x == pytest.approx(0)
    assert v.y == pytest.approx(1)
