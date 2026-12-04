"""The sprig agreed in the stage 1 review, from which all foliage is grown.

It is defined at an arbitrary leaf length; use `BrushParams.scaled_to` to
grow it at the size a particular graphic needs.
"""

import math

from topiary_logo.brush import BrushParams
from topiary_logo.leaves import ELLIPTIC, LANCEOLATE, OVATE

MOTIF = BrushParams(
    shapes=((OVATE, 2), (ELLIPTIC, 1), (LANCEOLATE, 1)),
    leaf_length=20,
    length_jitter=0.3,
    taper=0.4,
    spacing=5.5,
    angle=math.radians(55),
    angle_jitter=math.radians(15),
    overhang=2,
    stray_rate=0,
    stray_reach=0,
    shade_jitter=0.15,
)
