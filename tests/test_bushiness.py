from hypothesis import given
from hypothesis import strategies as st

from topiary_logo import style
from topiary_logo.bushiness import blend, gradient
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
