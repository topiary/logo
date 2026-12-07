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

# Cherry blossom: deep pink in bud, opening to pinkish white.
BLOSSOM = Palette((Colour.from_hex("#e27a9a"), Colour.from_hex("#fdf0f4")))
BLOSSOM_EDGE = Colour.from_hex("#d98da6")
BLOSSOM_CENTRE = Colour.from_hex("#cf4f78")
STAMEN = Colour.from_hex("#f2c14e")

# The nest: woven twigs in several browns around a dark cup lined with grass.
TWIGS = Palette(tuple(Colour.from_hex(c) for c in ("#4a3019", "#6b4a2b", "#8f6a40", "#b08a58")))
CUP = Colour.from_hex("#2f1f10")
LINING = Palette((Colour.from_hex("#a08552"), Colour.from_hex("#d2bb84")))

# Pale blue eggs, lit from the top-left like everything else, with speckles.
EGG_HIGHLIGHT = Colour.from_hex("#f1fafc")
EGG = Colour.from_hex("#b5dbe6")
EGG_SHADOW = Colour.from_hex("#7aa9ba")
SPECKLE = Colour.from_hex("#6d97a8")
"""Muted, close to the shell's own shadow, so the eggs stay soft."""
CUP_WALL = Colour.from_hex("#5a3d21")
BLOSSOM_BASE = Colour.from_hex("#c2456e")
BLOSSOM_CENTRE_LIGHT = Colour.from_hex("#ee86a8")

# A cabbage white: creamy at the wing bases, paling to yellowish white, with
# faint grey tips to its forewings and a slim dark body.
WING_BASE = Colour.from_hex("#e8ddb0")
WING = Colour.from_hex("#f7f1d6")
WING_EDGE = Colour.from_hex("#fffdf2")
WING_LINE = Colour.from_hex("#d6cb9c")
WING_TIP = Colour.from_hex("#8f8b80")
BODY = Colour.from_hex("#45433d")
