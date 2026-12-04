import itertools
from functools import cache

import pytest

from topiary_logo.geometry import Vec
from topiary_logo.logo import CLEAR, COLUMNS, ROWS, Letter, letters

LETTERS = letters(1, Vec(0, 0))
STEP = 0.05


@cache
def edge(letter: Letter) -> list[Vec]:
    """Points just inside the letter's edge, where its nearest neighbours are."""
    low, high = letter.region.bounds
    columns = int((high.x - low.x) / STEP) + 1
    rows = int((high.y - low.y) / STEP) + 1
    points = (low + Vec(i, j) * STEP for i in range(columns) for j in range(rows))
    return [p for p in points if -STEP <= letter.region.signed_distance(p) <= 0]


def along(letter: Letter) -> list[Vec]:
    points = []
    for path in letter.keep_clear:
        length = path.centre.length
        points += [path.centre.at(length * k / 40)[0] for k in range(41)]
    return points


def test_spells_topiary() -> None:
    assert "".join(letter.name for letter in LETTERS) == "topiary"


def test_letters_fit_the_grid() -> None:
    for letter in LETTERS:
        low, high = letter.region.bounds
        assert low.x >= -1e-9 and low.y >= -1e-9
        assert high.x <= COLUMNS + 1e-9 and high.y <= ROWS + 1e-9


@pytest.mark.parametrize(("a", "b"), list(itertools.combinations(LETTERS, 2)), ids=lambda l: l.name)
def test_letters_are_a_corridor_apart(a: Letter, b: Letter) -> None:
    """Sampling finds the nearest points to within the step's diagonal."""
    nearest = min(b.region.signed_distance(p) for p in edge(a))
    assert nearest >= 1 - STEP * 1.5


@pytest.mark.parametrize("letter", [l for l in LETTERS if l.secret_paths], ids=lambda l: l.name)
def test_secret_paths_run_through_open_space(letter: Letter) -> None:
    assert all(letter.region.signed_distance(p) >= CLEAR / 2 - 1e-9 for p in along(letter))


@pytest.mark.parametrize("letter", [l for l in LETTERS if l.secret_paths], ids=lambda l: l.name)
def test_secret_paths_cut_through_the_hedge(letter: Letter) -> None:
    """Each path crosses where hedge would otherwise be."""
    for path in letter.keep_clear:
        length = path.centre.length
        points = [path.centre.at(length * k / 40)[0] for k in range(41)]
        assert any(letter.hedge.signed_distance(p) < 0 for p in points)
