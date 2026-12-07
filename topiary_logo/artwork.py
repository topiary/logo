"""Growing the logo: its letters clothed in hedge at a given bushiness."""

from collections.abc import Sequence

from topiary_logo import randomness, style
from topiary_logo.bushiness import Bushiness, growth_field
from topiary_logo.hedge import Growth, Hedge, clothe
from topiary_logo.logo import Letter


def grow(
    letters: Sequence[Letter],
    bushiness: Bushiness,
    unit: float,
    seed: int,
    overgrown: Growth | None = None,
) -> tuple[Hedge, ...]:
    """Each letter as a hedge, seeded by name so each letter's look is independent of the others.

    The overgrown profile may be overridden, to compare candidates in review.
    """
    growth = growth_field(
        bushiness, style.manicured(unit), overgrown or style.overgrown(unit)
    )
    return tuple(
        clothe(
            letter.region,
            style.motif(unit),
            growth,
            style.hedge(unit),
            randomness.derive(seed, letter.name),
            letter.keep_clear,
        )
        for letter in letters
    )
