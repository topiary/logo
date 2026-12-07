import math
from dataclasses import replace
from itertools import pairwise

import pytest

from topiary_logo import style
from topiary_logo.butterfly import loop, poses, wingbeats
from topiary_logo.geometry import Vec
from topiary_logo.logo import COLUMNS, ROWS, letters

PARAMS = style.flight()
CURVE = loop(style.BUTTERFLY_REST, list(style.BUTTERFLY_WAYPOINTS))
POSES = poses(CURVE, PARAMS)
WINGS = wingbeats(PARAMS)


def test_it_rests_on_the_p() -> None:
    p = next(letter for letter in letters(1, Vec(0, 0)) if letter.name == "p")
    assert p.region.signed_distance(style.BUTTERFLY_REST) <= -0.25


def test_it_lands_where_it_took_off() -> None:
    assert POSES[0].offset == POSES[-1].offset == Vec(0, 0)
    assert CURVE[0] == CURVE[-1] == style.BUTTERFLY_REST


def test_it_lands_facing_the_way_it_took_off() -> None:
    """The loop's tangent is continuous through the resting place, so
    there is no snap as the cycle repeats. Having flown once round, it has
    turned a whole circle, which looks the same."""
    fine = loop(style.BUTTERFLY_REST, list(style.BUTTERFLY_WAYPOINTS), samples=1000)
    leaving = (fine[1] - fine[0]).angle
    arriving = (fine[-1] - fine[-2]).angle
    assert math.remainder(leaving - arriving, 2 * math.pi) == pytest.approx(0, abs=0.01)
    turned = POSES[-1].heading - POSES[0].heading
    assert math.remainder(turned, 2 * math.pi) == pytest.approx(0, abs=1e-9)


def test_it_never_spins_the_long_way_round() -> None:
    for a, b in pairwise(POSES):
        assert abs(b.heading - a.heading) <= math.pi


def test_its_flight_stays_within_the_logo() -> None:
    half = style.WINGSPAN / 2
    for pose in POSES:
        at = style.BUTTERFLY_REST + pose.offset
        assert half <= at.x <= COLUMNS - half
        assert half <= at.y <= ROWS - half


def test_keyframes_run_through_the_cycle_in_order() -> None:
    for frames in (POSES, WINGS):
        times = [frame.at for frame in frames]
        assert times[0] == 0 and times[-1] == 1
        assert all(a <= b for a, b in pairwise(times))


def test_it_rests_until_take_off() -> None:
    assert all(p.offset == Vec(0, 0) for p in POSES if p.at <= PARAMS.take_off)


def test_its_wings_open_and_fold_within_their_span() -> None:
    assert all(PARAMS.folded <= w.span <= 1 for w in WINGS)
    assert WINGS[0].span == WINGS[-1].span == 1


def test_folds_that_cannot_fit_its_rest_are_rejected() -> None:
    with pytest.raises(ValueError):
        replace(PARAMS, folds=100)
