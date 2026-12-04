from hypothesis import given, settings
from hypothesis import strategies as st

from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import Growth, HedgeParams, Underlayer, clothe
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


growths = st.builds(
    Growth,
    tuck=st.floats(-LEAF, LEAF),
    twist=st.floats(0, 1.5),
    wander=st.floats(0, 1),
    shoot_rate=st.floats(0, 1),
    shoot_reach=st.floats(0, 3 * LEAF),
    limit=st.floats(0, 5),
    angle_jitter=st.floats(0, 1),
    length_jitter=st.floats(0, 0.9),
)

hedges = st.builds(
    HedgeParams,
    spacing=st.floats(0.5 * LEAF, 2 * LEAF),
    underlayer=st.none() | st.builds(Underlayer, inset=st.floats(0, 3), shade=st.floats(0, 1)),
    sprig_length=st.floats(0.5 * LEAF, 2 * LEAF),
    edge_spacing=st.floats(0.4 * LEAF, LEAF),
    relief=st.floats(1, 20),
)


@settings(max_examples=40, deadline=None)
@given(regions(), growths, growths, hedges, st.integers())
def test_no_leaf_reaches_beyond_the_limit(
    region: Region, left: Growth, right: Growth, params: HedgeParams, seed: int
) -> None:
    """However unkempt the growth, the space around a hedge stays clear.

    Growth switches part-way across the plane, so the bound must hold
    wherever the hedge changes character.
    """

    def growth(p: Vec) -> Growth:
        return left if p.x < 30 else right

    motif = MOTIF.scaled_to(LEAF)
    bound = max(left.limit, right.limit)
    for leaf in clothe(region, motif, growth, params, seed).leaves:
        for corner in leaf.corners():
            assert region.signed_distance(corner) <= bound + 1e-9
