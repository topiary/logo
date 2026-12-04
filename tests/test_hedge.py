from dataclasses import replace

from hypothesis import given, settings
from hypothesis import strategies as st

from topiary_logo.brush import constant
from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import HedgeParams, Underlayer, clothe
from topiary_logo.motif import MOTIF
from topiary_logo.regions import Ellipse, Rectangle, Region, Stroke

LEAF = 6.0

coordinates = st.floats(min_value=0, max_value=60)
points = st.builds(Vec, coordinates, coordinates)


@st.composite
def regions(draw: st.DrawFn) -> Region:
    kind = draw(st.sampled_from(["stroke", "rectangle", "ellipse"]))
    corner = draw(points)
    size = Vec(draw(st.floats(10, 50)), draw(st.floats(10, 50)))
    if kind == "rectangle":
        return Rectangle(corner, size)
    if kind == "ellipse":
        return Ellipse(corner, size * 0.5)
    end = draw(points)
    if (end - corner).length < 1:
        end = corner + Vec(1, 0)
    return Stroke(Branch((corner, end)), draw(st.floats(4, 12)))


underlayers = st.none() | st.builds(Underlayer, inset=st.floats(0, 3), shade=st.floats(0, 1))


@settings(max_examples=40, deadline=None)
@given(
    regions(),
    st.floats(0.5 * LEAF, 2 * LEAF),
    underlayers,
    st.floats(0, 10),
    st.floats(0, 1),
    st.floats(0, 10),
    st.floats(0, 5),
    st.integers(),
)
def test_no_leaf_reaches_beyond_the_limit(
    region: Region,
    spacing: float,
    underlayer: Underlayer | None,
    overhang: float,
    stray_rate: float,
    stray_reach: float,
    limit: float,
    seed: int,
) -> None:
    """However unkempt the sprigs, the space around a hedge stays clear."""
    motif = MOTIF.scaled_to(LEAF)
    field = constant(
        replace(motif, overhang=overhang, stray_rate=stray_rate, stray_reach=stray_reach)
    )
    params = HedgeParams(
        spacing=spacing,
        underlayer=underlayer,
        sprig_length=1.4 * LEAF,
        edge_spacing=0.6 * LEAF,
        tuck=0.75 * LEAF,
        relief=10,
        limit=limit,
    )
    for leaf in clothe(region, field, params, seed).leaves:
        for corner in leaf.corners():
            assert region.signed_distance(corner) <= limit + 1e-9
