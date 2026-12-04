import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from topiary_logo.geometry import Branch, Vec
from topiary_logo.regions import Difference, Ellipse, Rectangle, Stroke, Union, outward

RECTANGLE = Rectangle(Vec(0, 0), Vec(40, 20))
ELLIPSE = Ellipse(Vec(0, 0), Vec(30, 10))
STROKE = Stroke(Branch((Vec(0, 0), Vec(100, 0))), 10)


@pytest.mark.parametrize(
    ("point", "expected"),
    [
        (Vec(20, 10), -10),
        (Vec(20, 0), 0),
        (Vec(50, 10), 10),
        (Vec(43, 24), 5),
    ],
)
def test_rectangle_distance(point: Vec, expected: float) -> None:
    assert RECTANGLE.signed_distance(point) == pytest.approx(expected)


def test_ellipse_distance() -> None:
    assert ELLIPSE.signed_distance(Vec(0, 0)) < 0
    assert ELLIPSE.signed_distance(Vec(35, 0)) == pytest.approx(5, abs=0.01)
    assert ELLIPSE.signed_distance(Vec(0, -14)) == pytest.approx(4, abs=0.01)


def test_stroke_distance_has_rounded_ends() -> None:
    assert STROKE.signed_distance(Vec(50, 4)) == pytest.approx(-6)
    assert STROKE.signed_distance(Vec(103, 4)) == pytest.approx(-5)
    assert STROKE.signed_distance(Vec(-6, 8)) == pytest.approx(0)


def test_union_takes_the_nearer_edge() -> None:
    union = Union((RECTANGLE, STROKE))
    assert union.signed_distance(Vec(50, 0)) == pytest.approx(-10)
    assert union.signed_distance(Vec(20, 10)) == pytest.approx(-10)


def test_difference_cuts_a_path_through() -> None:
    cut = Difference(STROKE, Stroke(Branch((Vec(50, -20), Vec(50, 20))), 3))
    assert cut.signed_distance(Vec(50, 0)) == pytest.approx(3)
    assert cut.signed_distance(Vec(40, 0)) == pytest.approx(-7)


def test_outward_points_away_from_the_nearest_edge() -> None:
    direction = outward(RECTANGLE, Vec(38, 10))
    assert direction is not None
    assert (direction.x, direction.y) == pytest.approx((1, 0))


def test_outward_is_undefined_on_the_medial_axis() -> None:
    assert outward(STROKE, Vec(50, 0)) is None


@given(
    st.floats(min_value=-100, max_value=100),
    st.floats(min_value=-100, max_value=100),
    st.floats(min_value=0.1, max_value=10),
    st.floats(min_value=0, max_value=2 * math.pi),
)
def test_distances_change_no_faster_than_the_point_moves(
    x: float, y: float, step: float, angle: float
) -> None:
    """Clearance relies on this: a leaf within d of a point inside the edge
    cannot be more than d beyond it."""
    p = Vec(x, y)
    q = p + Vec.polar(angle, step)
    cut = Difference(STROKE, Stroke(Branch((Vec(50, -20), Vec(50, 20))), 3))
    for region in (RECTANGLE, ELLIPSE, STROKE, Union((RECTANGLE, STROKE)), cut):
        change = abs(region.signed_distance(q) - region.signed_distance(p))
        assert change <= step + 1e-9
