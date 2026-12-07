"""Serialising to SVG.

Everything here returns strings; writing them anywhere is the caller's
concern. Numbers are formatted to a fixed precision so that the same inputs
always yield byte-identical output.
"""

import hashlib
import math
from collections.abc import Iterable, Sequence
from xml.sax.saxutils import escape, quoteattr

from topiary_logo.artwork import Logo
from topiary_logo.butterfly import Flight
from topiary_logo.geometry import Branch, Vec
from topiary_logo.hedge import Hedge
from topiary_logo.flower import Bloom, Petal
from topiary_logo.icons import Cube, CubeAvatar
from topiary_logo.leaves import Leaf, LeafShape
from topiary_logo.nest import Egg, Nest, Twig
from topiary_logo.palette import (
    BLOSSOM,
    BLOSSOM_BASE,
    BLOSSOM_CENTRE,
    BLOSSOM_CENTRE_LIGHT,
    BLOSSOM_EDGE,
    BODY,
    CUP,
    CUP_WALL,
    EGG,
    EGG_HIGHLIGHT,
    EGG_SHADOW,
    LINING,
    SPECKLE,
    STAMEN,
    STEM,
    TWIGS,
    WING,
    WING_BASE,
    WING_EDGE,
    WING_LINE,
    WING_TIP,
    Palette,
)
from topiary_logo.regions import Difference, Ellipse, Polygon, Rectangle, Region, Stroke, Union
from topiary_logo.simplified import Bump


def leaf_id(shape: LeafShape) -> str:
    return f"leaf-{shape.name}"


def leaf_defs(shapes: Iterable[LeafShape]) -> str:
    """Each shape defined once, for leaves to reference.

    A plain group rather than a <symbol>, as a <symbol> clips to its own
    viewport and leaf outlines extend into negative y. The outline carries no
    fill, so it inherits each referencing leaf's own.
    """
    return "".join(
        f'<g id="{leaf_id(shape)}">'
        f'<path d="{shape.outline}"/>'
        '<path d="M0.08,0 L0.86,0" fill="none" stroke="#1a330b" '
        'stroke-opacity="0.3" stroke-width="0.04" stroke-linecap="round"/>'
        "</g>"
        for shape in shapes
    )


def leaves(placed: Sequence[Leaf], palette: Palette) -> str:
    return "".join(
        f'<use href="#{leaf_id(leaf.shape)}" fill="{palette.colour(leaf.shade).hex}" '
        f'transform="translate({leaf.base.x:.2f} {leaf.base.y:.2f}) '
        f'rotate({math.degrees(leaf.direction):.1f}) scale({leaf.length:.2f})"/>'
        for leaf in placed
    )


def region(r: Region, fill: str) -> str:
    match r:
        case Stroke(centre, half_width):
            points = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in centre.points)
            return (
                f'<polyline points="{points}" fill="none" stroke="{fill}" '
                f'stroke-width="{2 * half_width:.2f}" stroke-linecap="round" '
                'stroke-linejoin="round"/>'
            )
        case Rectangle(corner, size, rounding):
            return (
                f'<rect x="{corner.x:.2f}" y="{corner.y:.2f}" '
                f'width="{size.x:.2f}" height="{size.y:.2f}" rx="{rounding:.2f}" fill="{fill}"/>'
            )
        case Ellipse(centre, radii):
            return (
                f'<ellipse cx="{centre.x:.2f}" cy="{centre.y:.2f}" '
                f'rx="{radii.x:.2f}" ry="{radii.y:.2f}" fill="{fill}"/>'
            )
        case Polygon(points):
            outline = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in points)
            return f'<polygon points="{outline}" fill="{fill}"/>'
        case Union(parts):
            return "".join(region(part, fill) for part in parts)
        case Difference(base, cut):
            # Identified by content, so the same cut always gets the same id
            # and output stays reproducible.
            mask = "cut-" + hashlib.blake2b(repr(r).encode(), digest_size=6).hexdigest()
            low, high = base.bounds
            size = high - low
            return (
                f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="{low.x:.2f}" '
                f'y="{low.y:.2f}" width="{size.x:.2f}" height="{size.y:.2f}">'
                f'<rect x="{low.x:.2f}" y="{low.y:.2f}" width="{size.x:.2f}" '
                f'height="{size.y:.2f}" fill="#fff"/>{region(cut, "#000")}</mask>'
                f'<g mask="url(#{mask})">{region(base, fill)}</g>'
            )


def hedge(h: Hedge, palette: Palette) -> str:
    under = h.underlayer
    fill = region(under.region, palette.colour(under.shade).hex) if under else ""
    return fill + leaves(h.leaves, palette)


def adornment_defs() -> str:
    """Gradients giving the adornments depth, lit from the top-left, and the
    butterfly's shapes.

    Eggs and blossom centres are domes, lit at their top-left; the nest's
    cup is a hollow, so its far, bottom-right wall catches the light.
    """
    return (
        '<radialGradient id="blossom-centre" fx="0.35" fy="0.35">'
        f'<stop offset="0" stop-color="{BLOSSOM_CENTRE_LIGHT.hex}"/>'
        f'<stop offset="1" stop-color="{BLOSSOM_CENTRE.hex}"/></radialGradient>'
        '<radialGradient id="egg-shade" cx="0.42" cy="0.4" r="0.62" fx="0.3" fy="0.28">'
        f'<stop offset="0" stop-color="{EGG_HIGHLIGHT.hex}"/>'
        f'<stop offset="0.45" stop-color="{EGG.hex}"/>'
        f'<stop offset="1" stop-color="{EGG_SHADOW.hex}"/></radialGradient>'
        '<radialGradient id="nest-cup" cx="0.5" cy="0.5" r="0.5" fx="0.42" fy="0.42">'
        f'<stop offset="0.35" stop-color="{CUP.hex}"/>'
        f'<stop offset="1" stop-color="{CUP_WALL.hex}"/></radialGradient>'
        '<radialGradient id="wing-shade" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="0.5">'
        f'<stop offset="0" stop-color="{WING_BASE.hex}"/>'
        f'<stop offset="0.45" stop-color="{WING.hex}"/>'
        f'<stop offset="1" stop-color="{WING_EDGE.hex}"/></radialGradient>'
        + _butterfly_defs()
    )


# A cabbage white from above, in a frame of its own: facing along the
# x-axis, with a wingspan of 1. These are its left (upper) wings; the right
# are their mirror image.
FOREWING = (
    "M0.04,-0.03 C0.1,-0.14 0.16,-0.36 0.12,-0.47 C0.02,-0.52 -0.12,-0.46 -0.14,-0.38 "
    "C-0.15,-0.24 -0.08,-0.1 -0.02,-0.03 Z"
)
WING_TIP_PATCH = "M0.13,-0.44 C0.14,-0.48 0.06,-0.52 -0.01,-0.5 C0.05,-0.47 0.1,-0.44 0.13,-0.44 Z"
HINDWING = (
    "M-0.02,-0.03 C-0.06,-0.12 -0.1,-0.26 -0.2,-0.33 C-0.3,-0.36 -0.36,-0.26 -0.34,-0.16 "
    "C-0.31,-0.08 -0.18,-0.03 -0.04,-0.02 Z"
)


def _butterfly_defs() -> str:
    edge = f'stroke="{WING_LINE.hex}" stroke-width="0.012"'
    wing = (
        f'<path d="{HINDWING}" fill="url(#wing-shade)" {edge}/>'
        f'<path d="{FOREWING}" fill="url(#wing-shade)" {edge}/>'
        f'<path d="{WING_TIP_PATCH}" fill="{WING_TIP.hex}" opacity="0.5"/>'
    )
    antenna = "M0.16,-0.015 Q0.25,-0.05 0.32,-0.1"
    body = (
        f'<g fill="{BODY.hex}">'
        '<ellipse cx="-0.06" rx="0.16" ry="0.032"/><ellipse cx="0.07" rx="0.07" ry="0.042"/>'
        '<circle cx="0.15" r="0.035"/>'
        '<circle cx="0.32" cy="-0.1" r="0.013"/><circle cx="0.32" cy="0.1" r="0.013"/></g>'
        f'<g fill="none" stroke="{BODY.hex}" stroke-width="0.012" stroke-linecap="round">'
        f'<path d="{antenna}"/><path d="{antenna}" transform="scale(1 -1)"/></g>'
    )
    return (
        f'<g id="butterfly-wing">{wing}</g>'
        f'<g id="butterfly-body">{body}</g>'
    )


def nest(n: Nest) -> str:
    """The cup, its rim of twigs woven over it, its lining, then the eggs."""
    cup = (
        f'<circle cx="{n.centre.x:.2f}" cy="{n.centre.y:.2f}" r="{n.cup * 1.1:.2f}" '
        'fill="url(#nest-cup)"/>'
    )
    twigs = "".join(_twig(t, TWIGS) for t in n.twigs)
    lining = "".join(_twig(t, LINING) for t in n.lining)
    eggs = "".join(_egg(e) for e in n.eggs)
    return cup + twigs + lining + eggs


def _twig(t: Twig, palette: Palette) -> str:
    points = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in t.points)
    return (
        f'<polyline points="{points}" fill="none" stroke="{palette.colour(t.shade).hex}" '
        f'stroke-width="{t.width:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _egg(e: Egg) -> str:
    """An egg, its speckles turning with it, but lit from the top-left
    however it lies.

    The shell is drawn as two elliptical arcs in the page's own coordinates,
    rather than as an ellipse in a turned frame, so its shading gradient,
    which spans its bounding box, does not turn with it.
    """
    rx, ry = e.radii.x, e.radii.y
    angle = math.degrees(e.rotation)
    a = e.centre + Vec.polar(e.rotation, rx)
    z = e.centre - Vec.polar(e.rotation, rx)
    arc = f"A{rx:.2f} {ry:.2f} {angle:.1f} 1 0"
    shell = (
        f'<path d="M{a.x:.2f},{a.y:.2f} {arc} {z.x:.2f},{z.y:.2f} {arc} {a.x:.2f},{a.y:.2f}Z" '
        f'fill="url(#egg-shade)" stroke="{EGG_SHADOW.hex}" stroke-width="{0.06 * ry:.2f}"/>'
    )
    speckles = "".join(
        f'<circle cx="{p.x * rx:.2f}" cy="{p.y * ry:.2f}" r="{r * 2 * rx:.2f}"/>'
        for p, r in e.speckles
    )
    return shell + (
        f'<g transform="translate({e.centre.x:.2f} {e.centre.y:.2f}) rotate({angle:.1f})" '
        f'fill="{SPECKLE.hex}" opacity="0.85">{speckles}</g>'
    )


def logo(art: Logo, palette: Palette, animated: bool = True) -> str:
    return (
        "".join(hedge(h, palette) for h in art.hedges)
        + nest(art.nest)
        + leaves(art.over_nest, palette)
        + "".join(bloom(b) for b in art.blossoms)
        + butterfly(art.butterfly, animated)
    )


def butterfly(f: Flight, animated: bool = True) -> str:
    """The butterfly at rest, wings open, animated with CSS where allowed.

    Its resting pose is in the elements' own transforms, so it shows
    wherever animation is unavailable or reduced motion is preferred, and
    is all there is when not `animated`. CSS
    transforms on SVG elements turn and scale about the local origin, here
    the butterfly's resting place and the middle of its body.
    """
    rest_heading = math.degrees(f.poses[0].heading)
    flight = "".join(
        f"{100 * p.at:.2f}% {{transform: translate({p.offset.x:.2f}px, {p.offset.y:.2f}px) "
        f"rotate({math.degrees(p.heading):.1f}deg)}}"
        for p in f.poses
    )
    wings = "".join(f"{100 * w.at:.2f}% {{transform: scaleY({w.span:.2f})}}" for w in f.wings)
    style = (
        "<style>"
        f"@keyframes butterfly-flight {{{flight}}}"
        f"@keyframes butterfly-wings {{{wings}}}"
        ".butterfly-flight, .butterfly-wings {transform-origin: 0 0}"
        f".butterfly-flight {{animation: butterfly-flight {f.cycle:g}s linear infinite}}"
        f".butterfly-wings {{animation: butterfly-wings {f.cycle:g}s ease-in-out infinite}}"
        "@media (prefers-reduced-motion: reduce) {"
        ".butterfly-flight, .butterfly-wings {animation: none}}"
        "</style>"
    )
    return (
        (style if animated else "")
        + f'<g transform="translate({f.rest.x:.2f} {f.rest.y:.2f})">'
        + f'<g class="butterfly-flight" transform="rotate({rest_heading:.1f})">'
        + f'<g transform="scale({f.wingspan:.2f})">'
        + '<g class="butterfly-wings">'
        + '<use href="#butterfly-wing"/><use href="#butterfly-wing" transform="scale(1 -1)"/>'
        + "</g>"
        + '<use href="#butterfly-body"/>'
        + "</g></g></g>"
    )


def cube(c: Cube, palette: Palette) -> str:
    """Each face in turn: its flat green, its texture, then its scalloped edge;
    and a blossom lying on the top face."""
    faces = "".join(
        region(face.region, palette.colour(face.shade).hex)
        + _bumps(face.texture, palette)
        + _bumps(face.scallops, palette)
        for face in c.faces
    )
    return faces + (bloom(c.blossom) if c.blossom else "")


def cube_avatar(a: CubeAvatar, palette: Palette) -> str:
    """The cube's dense core, then each face grown flat and laid onto the
    cube, then its blossoms."""
    core = "".join(region(face.core, palette.colour(face.core_shade).hex) for face in a.faces)
    faces = ""
    for face in a.faces:
        if face.underlayer:
            fill = palette.colour(face.underlayer.shade).hex
            faces += (
                f'<g transform="matrix({" ".join(f"{m:.4f}" for m in face.matrix)})">'
                f"{region(face.underlayer.region, fill)}</g>"
            )
        faces += leaves(face.leaves, palette)
    return core + faces + "".join(bloom(b) for b in a.blooms)


def bloom(b: Bloom) -> str:
    """A blossom modelled in space: where it sits darkened a little, its petals
    from the back forwards, then its centre and rising stamens."""
    centroid = sum(b.contact, Vec(0, 0)) * (1 / len(b.contact))
    contact = "".join(
        f'<polygon points="{_points([centroid + (p - centroid) * k for p in b.contact])}" '
        'fill="#1a330b" opacity="0.12"/>'
        for k in (1.0, 0.7)
    )
    petals = "".join(_petal(p, b.openness) for p in b.petals)
    centre = f'<polygon points="{_points(b.centre)}" fill="url(#blossom-centre)"/>'
    stamens = ""
    if b.stamens:
        width = 0.15 * (b.contact[0] - centroid).length / 6
        stamens = "".join(
            f'<line x1="{a.x:.2f}" y1="{a.y:.2f}" x2="{z.x:.2f}" y2="{z.y:.2f}" '
            f'stroke="{BLOSSOM_EDGE.hex}" stroke-width="{width:.2f}" stroke-linecap="round"/>'
            f'<circle cx="{z.x:.2f}" cy="{z.y:.2f}" r="{1.6 * width:.2f}" fill="{STAMEN.hex}"/>'
            for a, z in b.stamens
        )
    return contact + petals + centre + stamens


def _petal(p: Petal, openness: float) -> str:
    """Paler where it faces the light, and deeper pink towards its base."""
    fill = BLOSSOM.colour(openness * (0.65 + 0.35 * p.brightness)).hex
    glow = "petal-" + hashlib.blake2b(repr(p.outline).encode(), digest_size=6).hexdigest()
    width = 0.04 * (p.tip - p.base).length
    return (
        f'<linearGradient id="{glow}" gradientUnits="userSpaceOnUse" x1="{p.base.x:.2f}" '
        f'y1="{p.base.y:.2f}" x2="{p.tip.x:.2f}" y2="{p.tip.y:.2f}">'
        f'<stop offset="0" stop-color="{BLOSSOM_BASE.hex}" stop-opacity="0.6"/>'
        f'<stop offset="0.55" stop-color="{BLOSSOM_BASE.hex}" stop-opacity="0"/></linearGradient>'
        f'<path d="{_smooth(p.outline)}" fill="{fill}" stroke="{BLOSSOM_EDGE.hex}" '
        f'stroke-width="{width:.2f}"/>'
        f'<path d="{_smooth(p.outline)}" fill="url(#{glow})"/>'
    )


def _points(points: Sequence[Vec]) -> str:
    return " ".join(f"{p.x:.2f},{p.y:.2f}" for p in points)


def _smooth(points: Sequence[Vec]) -> str:
    """A closed path through `points`, smoothed as a Catmull-Rom spline."""
    n = len(points)
    path = f"M{points[0].x:.2f},{points[0].y:.2f}"
    for k in range(n):
        p0, p1, p2, p3 = (points[(k + d) % n] for d in (-1, 0, 1, 2))
        c1 = p1 + (p2 - p0) * (1 / 6)
        c2 = p2 - (p3 - p1) * (1 / 6)
        path += f" C{c1.x:.2f},{c1.y:.2f} {c2.x:.2f},{c2.y:.2f} {p2.x:.2f},{p2.y:.2f}"
    return path + "Z"


def _bumps(bumps: Sequence[Bump], palette: Palette) -> str:
    return "".join(
        f'<circle cx="{b.centre.x:.2f}" cy="{b.centre.y:.2f}" r="{b.radius:.2f}" '
        f'fill="{palette.colour(b.shade).hex}"/>'
        for b in bumps
    )


def stem(branch: Branch, width: float = 1.2) -> str:
    points = " ".join(f"{p.x:.2f},{p.y:.2f}" for p in branch.points)
    return (
        f'<polyline points="{points}" fill="none" stroke="{STEM.hex}" '
        f'stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def text(x: float, y: float, content: str, size: float = 11, anchor: str = "middle") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size:g}" '
        f'fill="#444" text-anchor="{anchor}">{escape(content)}</text>'
    )


def document(width: float, height: float, title: str, defs: str, body: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width:g}" height="{height:g}" viewBox="0 0 {width:g} {height:g}" '
        f'role="img" aria-label={quoteattr(title)}>'
        f"<title>{escape(title)}</title>"
        f"<defs>{defs}</defs>"
        f"{body}"
        "</svg>\n"
    )
