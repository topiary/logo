"""Mapping leaf shades to colours."""

from dataclasses import dataclass
from typing import NamedTuple


class Colour(NamedTuple):
    r: int
    g: int
    b: int

    @staticmethod
    def from_hex(code: str) -> "Colour":
        return Colour(*(int(code[i : i + 2], 16) for i in (1, 3, 5)))

    @property
    def hex(self) -> str:
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"


@dataclass(frozen=True)
class Palette:
    """Evenly spaced colour stops from darkest to lightest."""

    stops: tuple[Colour, ...]

    def __post_init__(self) -> None:
        if len(self.stops) < 2:
            raise ValueError("A palette needs at least two stops")

    def colour(self, shade: float) -> Colour:
        position = min(max(shade, 0.0), 1.0) * (len(self.stops) - 1)
        i = min(int(position), len(self.stops) - 2)
        t = position - i
        a, b = self.stops[i], self.stops[i + 1]
        return Colour(*(round(x + (y - x) * t) for x, y in zip(a, b)))


# Drawn from the greens of the original logos.
LEAFY = Palette(
    tuple(Colour.from_hex(c) for c in ("#2c5214", "#457d22", "#62a336", "#86c04c", "#b0d872"))
)

STEM = Colour.from_hex("#5a4426")
