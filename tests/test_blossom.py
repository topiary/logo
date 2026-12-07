import itertools
from dataclasses import replace

import pytest
from hypothesis import given
from hypothesis import strategies as st

from topiary_logo import style
from topiary_logo.blossom import bloom, lattice, openness
from topiary_logo.geometry import Vec
from topiary_logo.logo import CLEAR, letters

LETTERS = letters(1, Vec(0, 0))
PARAMS = style.blossom()
BLOSSOMS = bloom(LETTERS, style.TIDIEST, PARAMS, 1, Vec(0, 0), 1)


def test_neighbouring_sites_form_equilateral_triangles() -> None:
    sites = dict(lattice(PARAMS))
    a, b, c = sites[(0, 0)], sites[(1, 0)], sites[(0, 1)]
    assert (b - a).length == pytest.approx((c - a).length)
    assert (b - a).length == pytest.approx((c - b).length)


def test_a_handful_bloom_near_the_tidiest_corner() -> None:
    assert 8 <= len(BLOSSOMS) <= 12
    for b in BLOSSOMS:
        assert (b.centre - style.TIDIEST).length <= PARAMS.reach + PARAMS.position_jitter


def test_blossoms_overhang_their_hedge_only_slightly() -> None:
    for b in BLOSSOMS:
        nearest = min(letter.region.signed_distance(b.centre) for letter in LETTERS)
        assert nearest + b.radius <= PARAMS.overhang + 1e-9


def test_blossoms_keep_off_secret_paths() -> None:
    for b, letter in itertools.product(BLOSSOMS, LETTERS):
        for path in letter.keep_clear:
            assert path.centre.distance_to(b.centre) >= CLEAR / 2 + b.radius - 1e-9


def test_blossoms_never_overlap() -> None:
    for a, b in itertools.combinations(BLOSSOMS, 2):
        assert (a.centre - b.centre).length >= a.radius + b.radius


def test_jitter_that_could_overlap_blossoms_is_rejected() -> None:
    with pytest.raises(ValueError):
        replace(PARAMS, position_jitter=0.2)


@given(st.floats(0, 5), st.floats(0, 5))
def test_blossoms_open_further_nearer_the_corner(a: float, b: float) -> None:
    nearer, further = sorted((a, b))
    assert openness(nearer, PARAMS) >= openness(further, PARAMS)


def test_blossoms_bud_and_open_at_their_distances() -> None:
    assert openness(PARAMS.reach, PARAMS) == 0
    assert openness(PARAMS.full_bloom, PARAMS) == 1
