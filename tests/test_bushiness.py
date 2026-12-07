import pytest
from hypothesis import given
from hypothesis import strategies as st

from topiary_logo import style
from topiary_logo.bushiness import blend, corner_to_corner, gradient, sharpened
from topiary_logo.geometry import Vec

MANICURED = style.manicured(40)
OVERGROWN = style.overgrown(40)


def test_blend_reaches_each_profile_at_its_extreme() -> None:
    assert blend(MANICURED, OVERGROWN, 0) == MANICURED
    assert blend(MANICURED, OVERGROWN, 1) == OVERGROWN
    assert blend(MANICURED, OVERGROWN, 7) == OVERGROWN


@given(st.floats(0, 1))
def test_blended_limit_never_exceeds_the_overgrown_limit(b: float) -> None:
    """So the overgrown profile alone determines corridor clearance."""
    assert blend(MANICURED, OVERGROWN, b).limit <= OVERGROWN.limit


def test_gradient_falls_from_overgrown_to_manicured() -> None:
    field = gradient(Vec(0, 0), Vec(100, 100))
    assert field(Vec(0, 0)) == 1
    assert field(Vec(100, 100)) == 0
    assert field(Vec(100, 0)) == 0.5
    assert field(Vec(-50, -50)) == 1
    assert field(Vec(200, 200)) == 0


def test_corner_to_corner_leaves_the_other_corners_half_bushy() -> None:
    field = corner_to_corner(Vec(0, 0), Vec(22, 8))
    assert field(Vec(0, 0)) == 1
    assert field(Vec(22, 8)) == 0
    assert field(Vec(0, 8)) == pytest.approx(0.5)
    assert field(Vec(22, 0)) == pytest.approx(0.5)


@given(st.floats(0, 1), st.floats(1, 10))
def test_sharpening_pushes_towards_the_nearer_extreme(b: float, steepness: float) -> None:
    s = sharpened(b, steepness)
    assert 0 <= s <= 1
    assert s <= b + 1e-12 if b <= 0.5 else s >= b - 1e-12


@given(st.floats(0, 1), st.floats(0, 1), st.floats(1, 10))
def test_sharpening_preserves_order(a: float, b: float, steepness: float) -> None:
    if a <= b:
        assert sharpened(a, steepness) <= sharpened(b, steepness)


def test_sharpening_fixes_the_extremes_and_middle() -> None:
    for b in (0, 0.5, 1):
        assert sharpened(b, 3) == pytest.approx(b)
