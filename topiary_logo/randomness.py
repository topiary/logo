"""Stateless, seeded randomness.

Each draw is a pure function of the seed and a key naming what the draw is
for, rather than the next value from a shared generator. Changing how many
draws one leaf makes therefore cannot perturb any other leaf, which keeps
contact sheets comparable as parameters are tweaked.
"""

import hashlib

type Key = int | str


def unit(seed: int, *key: Key) -> float:
    """A uniformly distributed value in [0, 1)."""
    digest = hashlib.blake2b(repr((seed, *key)).encode(), digest_size=8).digest()
    return int.from_bytes(digest) / 2**64


def derive(seed: int, *key: Key) -> int:
    """A fresh seed, for handing a component its own independent draws."""
    return int(unit(seed, *key) * 2**53)


def between(seed: int, low: float, high: float, *key: Key) -> float:
    return low + (high - low) * unit(seed, *key)
