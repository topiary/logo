import pytest

from topiary_logo import icons


@pytest.mark.parametrize("detail", list(icons.Detail))
def test_the_cube_fits_its_square(detail: icons.Detail) -> None:
    cube = icons.cube(detail, 1)
    for face in cube.faces:
        for b in face.scallops + face.texture:
            assert b.radius <= b.centre.x <= icons.FAVICON - b.radius
            assert b.radius <= b.centre.y <= icons.FAVICON - b.radius


@pytest.mark.parametrize("detail", list(icons.Detail))
def test_scallops_reach_only_slightly_beyond_each_face(detail: icons.Detail) -> None:
    for face in icons.cube(detail, 1).faces:
        for b in face.scallops:
            assert face.region.signed_distance(b.centre) + b.radius <= 0.7 * icons.BUMP + 1e-9


def test_texture_stays_within_each_face() -> None:
    for face in icons.cube(icons.Detail.TEXTURED, 1).faces:
        assert face.texture
        for b in face.texture:
            assert face.region.signed_distance(b.centre) <= -b.radius


def test_only_a_flowering_cube_has_a_blossom() -> None:
    assert icons.cube(icons.Detail.FLOWERING, 1).blossom is not None
    assert icons.cube(icons.Detail.TEXTURED, 1).blossom is None


def test_the_top_face_is_lightest_and_the_right_darkest() -> None:
    right, left, top = (face.shade for face in icons.cube(icons.Detail.PLAIN, 1).faces)
    assert right < left < top


def test_the_cube_avatars_core_stops_short_of_its_outline() -> None:
    """So the leafy fringe hides its edge, while it still fills the seams."""
    size = 160
    cube = icons.avatar_cube(40, size, 1)
    centre = (size / 2, size / 2)
    side = 0.4 * size
    for face in cube.faces:
        for corner in face.core.points:
            assert ((corner.x - centre[0]) ** 2 + (corner.y - centre[1]) ** 2) ** 0.5 < side
    shades = [face.core_shade for face in cube.faces]
    assert shades == sorted(shades), "right face darkest, top face lightest and drawn last"
