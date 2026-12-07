"""The butterfly: a bug, at home in messy code.

A cabbage white rests on the downward curve of the p's bowl, beside its
secret path, slowly folding and opening its wings. Once in a while it takes
off, flies a loop over the neighbouring letters and lands where it started.

Everything here is computed as values: the flight as a closed curve, and its
timing as keyframes. Serialising them as CSS animation is the SVG module's
concern. With no animation at all, the butterfly simply rests, wings open.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from topiary_logo.geometry import Vec


@dataclass(frozen=True, kw_only=True)
class FlightParams:
    cycle: float
    """Seconds for the whole cycle of resting and flying."""
    take_off: float
    """When in the cycle the butterfly takes off, as a fraction of it."""
    landing: float
    """When in the cycle it lands back where it started."""
    folds: int
    """How many times it slowly folds its wings while resting."""
    fold_time: float
    """Seconds for each slow fold."""
    flap_time: float
    """Seconds for each wingbeat in flight."""
    folded: float
    """How far the wings close when folded, as a fraction of their span."""

    def __post_init__(self) -> None:
        if not 0 < self.take_off < self.landing <= 1:
            raise ValueError("The butterfly must take off before it lands")
        if self.folds * self.fold_time > self.take_off * self.cycle:
            raise ValueError("Its folds must fit while it rests")
        if not 0 < self.folded <= 1:
            raise ValueError("Folded wings must keep some span")


@dataclass(frozen=True)
class Pose:
    """Where the butterfly is relative to its resting place, and which way it faces."""

    at: float
    """When in the cycle, as a fraction of it."""
    offset: Vec
    heading: float
    """Radians, with 0 facing the positive x-axis."""


@dataclass(frozen=True)
class Wings:
    at: float
    span: float
    """1 when fully open."""


def loop(rest: Vec, waypoints: Sequence[Vec], samples: int = 24) -> list[Vec]:
    """A smooth closed curve from the resting place through each waypoint and back.

    A closed Catmull-Rom spline has the same tangent where it starts and
    ends, so the butterfly takes off and lands facing the same way.
    """
    points = [rest, *waypoints]
    n = len(points)
    curve = []
    for k in range(n):
        p0, p1, p2, p3 = (points[(k + d) % n] for d in (-1, 0, 1, 2))
        for s in range(samples):
            t = s / samples
            curve.append(
                (
                    p1 * 2
                    + (p2 - p0) * t
                    + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * (t * t)
                    + (p1 * 3 - p0 - p2 * 3 + p3) * (t * t * t)
                )
                * 0.5
            )
    curve.append(rest)
    return curve


def poses(curve: Sequence[Vec], params: FlightParams, steps: int = 60) -> list[Pose]:
    """Keyframes for the whole cycle: at rest, then along the curve, then at rest.

    The flight eases away and in again, so the butterfly lifts off gently
    and settles as it lands.
    """
    rest = curve[0]
    lengths = [0.0]
    for a, b in zip(curve, curve[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    total = lengths[-1]

    def point(distance: float) -> tuple[Vec, Vec]:
        k = next(i for i in range(1, len(lengths)) if lengths[i] >= distance or i == len(lengths) - 1)
        a, b = curve[k - 1], curve[k]
        span = lengths[k] - lengths[k - 1]
        t = (distance - lengths[k - 1]) / span if span else 0.0
        return a + (b - a) * t, b - a

    # The chord through the resting place, from just before landing to just
    # after take-off, best matches the curve's tangent there.
    heading_at_rest = (curve[1] - curve[-2]).angle
    span = params.landing - params.take_off
    frames = [Pose(0.0, Vec(0, 0), heading_at_rest)]
    for k in range(steps + 1):
        u = k / steps
        eased = u * u * (3 - 2 * u)
        position, direction = point(eased * total)
        # Taking off and landing, it faces exactly as it does at rest.
        heading = heading_at_rest if k in (0, steps) else direction.angle
        frames.append(Pose(params.take_off + span * u, position - rest, heading))
    frames.append(Pose(1.0, Vec(0, 0), heading_at_rest))
    return _unwound(frames)


def _unwound(frames: list[Pose]) -> list[Pose]:
    """Headings adjusted by whole turns, so the butterfly never spins the long way round."""
    unwound = [frames[0]]
    for frame in frames[1:]:
        previous = unwound[-1].heading
        heading = frame.heading
        while heading - previous > math.pi:
            heading -= 2 * math.pi
        while heading - previous < -math.pi:
            heading += 2 * math.pi
        unwound.append(Pose(frame.at, frame.offset, heading))
    return unwound


def wingbeats(params: FlightParams) -> list[Wings]:
    """Keyframes for the wings: slow folds spread through the rest, rapid
    beats in flight, and open again on landing."""
    frames = [Wings(0.0, 1.0)]
    rest_gap = (params.take_off * params.cycle - params.folds * params.fold_time) / (params.folds + 1)
    t = 0.0
    for _ in range(params.folds):
        t += rest_gap
        frames += [
            Wings(t / params.cycle, 1.0),
            Wings((t + params.fold_time / 2) / params.cycle, params.folded),
            Wings((t + params.fold_time) / params.cycle, 1.0),
        ]
        t += params.fold_time
    start, end = params.take_off * params.cycle, params.landing * params.cycle
    frames.append(Wings(params.take_off, 1.0))
    # Whole beats only, each stretched slightly to fill the flight exactly.
    beats = max(1, round((end - start) / params.flap_time))
    length = (end - start) / beats
    for k in range(beats):
        beat = start + length * k
        frames += [
            Wings((beat + length / 2) / params.cycle, params.folded),
            Wings((beat + length) / params.cycle, 1.0),
        ]
    frames.append(Wings(1.0, 1.0))
    return frames


@dataclass(frozen=True)
class Flight:
    """The butterfly, ready to draw: where it rests, its size, and its keyframes."""

    rest: Vec
    wingspan: float
    poses: tuple[Pose, ...]
    wings: tuple[Wings, ...]
    cycle: float


def fly(rest: Vec, waypoints: Sequence[Vec], wingspan: float, params: FlightParams) -> Flight:
    """A butterfly resting at `rest` and flying through `waypoints`, in absolute units."""
    return Flight(
        rest,
        wingspan,
        tuple(poses(loop(rest, waypoints), params)),
        tuple(wingbeats(params)),
        params.cycle,
    )
