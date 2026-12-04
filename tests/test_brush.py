import math
from dataclasses import replace

import pytest
from hypothesis import given
from hypothesis import strategies as st

from topiary_logo import stage1
from topiary_logo.brush import BrushParams, brush, constant
from topiary_logo.geometry import Branch, Vec
from topiary_logo.leaves import ELLIPTIC, SHAPES

coordinates = st.floats(min_value=0, max_value=100)
points = st.builds(Vec, coordinates, coordinates)
fractions = st.floats(min_value=0, max_value=0.95)


@st.composite
def branches(draw: st.DrawFn) -> Branch:
    p0, p1, p2, p3 = (draw(points) for _ in range(4))
    if (p3 - p0).length < 10:
        p3 = p0 + Vec(10, 0)
    return Branch.from_cubic(p0, p1, p2, p3)


params = st.builds(
    BrushParams,
    shapes=st.lists(
        st.tuples(st.sampled_from(SHAPES), st.floats(min_value=0.1, max_value=10)),
        min_size=1,
    ).map(tuple),
    leaf_length=st.floats(min_value=1, max_value=30),
    length_jitter=fractions,
    taper=fractions,
    spacing=st.floats(min_value=2, max_value=20),
    angle=st.floats(min_value=0, max_value=math.pi),
    angle_jitter=st.floats(min_value=0, max_value=1),
    overhang=st.floats(min_value=0, max_value=20),
    stray_rate=st.floats(min_value=0, max_value=1),
    stray_reach=st.floats(min_value=0, max_value=20),
    shade_jitter=st.floats(min_value=0, max_value=1),
)


@given(branches(), params, params, st.integers())
def test_leaves_stay_within_the_envelope(
    branch: Branch, left: BrushParams, right: BrushParams, seed: int
) -> None:
    """However bushy, no leaf strays further than the parameters allow.

    This is what will let later stages guarantee clear corridors. The field
    switches parameters part-way across the plane, so the bound must hold for
    whichever parameters applied where each leaf was attached.
    """

    def field(p: Vec) -> BrushParams:
        return left if p.x < 50 else right

    bound = max(left.envelope, right.envelope)
    for leaf in brush(branch, field, seed):
        for corner in leaf.corners():
            assert branch.distance_to(corner) <= bound + 1e-6


@given(branches(), params, st.integers())
def test_brush_is_deterministic(branch: Branch, p: BrushParams, seed: int) -> None:
    assert brush(branch, constant(p), seed) == brush(branch, constant(p), seed)


@given(params, st.floats(min_value=0.1, max_value=100))
def test_scaling_scales_the_envelope(p: BrushParams, leaf_length: float) -> None:
    scaled = p.scaled_to(leaf_length)
    assert scaled.envelope == pytest.approx(p.envelope * leaf_length / p.leaf_length)


def test_seed_affects_the_result() -> None:
    p = constant(stage1.DEFAULT)
    assert brush(stage1.BRANCH, p, 1) != brush(stage1.BRANCH, p, 2)


def test_shades_are_within_range() -> None:
    p = constant(replace(stage1.DEFAULT, shade_jitter=5))
    assert all(0 <= leaf.shade <= 1 for leaf in brush(stage1.BRANCH, p, 1))


def test_contact_sheet_is_reproducible() -> None:
    assert stage1.sheet() == stage1.sheet()


@pytest.mark.parametrize(
    "change",
    [
        {"shapes": ()},
        {"shapes": ((ELLIPTIC, 0),)},
        {"leaf_length": 0},
        {"spacing": -1},
        {"overhang": -1},
        {"taper": 1},
        {"stray_rate": 1.5},
    ],
)
def test_invalid_parameters_are_rejected(change: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(stage1.DEFAULT, **change)
