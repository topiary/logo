# Topiary visual identity

![Topiary, spelt out as a hedge maze seen from above](artwork/topiary-static.svg)

The logo and related artwork for [Topiary](https://github.com/tweag/topiary), the
language-agnostic code formatter, and the code that generates them. Nothing here is
drawn by hand: every leaf is placed by a Python program, so the artwork can be
regenerated, varied and extended.

## Creative direction

### A hedge maze that formats itself

The word "topiary" is laid out as a hedge maze, seen from above. Hedges and the
corridors between them are one grid cell wide, on a grid of 22 by 8 cells, and no two
letters touch. The T is a capital, its bar running over the o and the p.

A gradient of bushiness runs across the maze, from overgrown at the top-left (the T's
bar) to neatly clipped at the bottom-right (where the y's tail turns). This is the
project's central metaphor: badly formatted code is an overgrown hedge, and Topiary
brings it back into shape. The gradient runs corner to corner, and is sharpened so that
most of the logo is clearly one or the other, with a quicker change through the i and
the a.

Overgrown hedges sprawl: their twigs wander and twist, many grow into shoots beyond the
edge, their colour is patchier, and the hedge itself swells. Manicured hedges are
clipped exactly to their nominal edge, so that they are as wide as their corridors.
However overgrown, a hedge never reaches more than 0.45 of a cell into a corridor, so at
least a tenth of every corridor stays clear and the maze stays legible.

### Secret paths

The holed letters, the o, the p and the a, each have secret paths through them: straight
cuts through the hedge, with parallel sides, as if made with shears. A channel along
each is always kept clear of leaves, however overgrown its hedge.

### Adornments

Three adornments tell the code's story across the logo:

- **A nest in the T.** Pale blue, speckled eggs where the T's bar meets its stem: the
  inception of any code project, in the shaggiest part of the hedge.
- **A butterfly on the p.** A cabbage white resting beside the p's secret path: a bug, at
  home in messy code. In the animated logo, it slowly folds its wings and, every 30
  seconds, flies a loop over the neighbouring letters before landing where it started.
- **Blossom on the y.** A handful of cherry blossoms where the hedge is tidiest: features
  blooming in code that is now easy to read. They are guided by an isometric lattice,
  the formatter's consistent layout, but nudged from it so that they look grown rather
  than placed.

### Style

- **Leaves:** ovate, elliptic and lanceolate, in the ratio 2:1:1, each a third of a
  hedge's width long. Smaller leaves looked too busy.
- **Colour:** natural leafy greens for the hedges, pinkish white for the blossom, pale
  blue for the eggs and yellowish white for the butterfly.
- **Light:** everything is lit from the top-left. There are no cast shadows, which made
  the logo too busy; depth comes from shading alone. Leaves deeper in a hedge are
  darker, the side of a hedge facing the light is lighter, and the adornments are shaded
  to match, so that none looks pasted on.
- **Background:** the artwork is designed for white, and its background is transparent.

## Artwork

| File | What it is | Where to use it |
|---|---|---|
| [`artwork/topiary.svg`](artwork/topiary.svg) | The logo, with its butterfly animated | Web pages that put the SVG in the page itself |
| [`artwork/topiary-static.svg`](artwork/topiary-static.svg) | The logo, at rest | Anywhere it is shown as an image, such as a README |
| [`artwork/favicon.svg`](artwork/favicon.svg) | A cube of clipped hedge | Browser tabs |
| [`artwork/touch-icon.svg`](artwork/touch-icon.svg) | The same cube, with a blossom on top | Home-screen icons |
| [`artwork/avatar-ball.svg`](artwork/avatar-ball.svg) | A clipped topiary ball with blossoms | A GitHub team avatar |
| [`artwork/avatar-cube.svg`](artwork/avatar-cube.svg) | A cube of hedge with blossoms | A second, distinct team avatar |

The animated logo is animated with CSS alone, so it works where scripts are not allowed.
Where animation is unavailable, or the viewer prefers reduced motion, the butterfly rests
with its wings open. Shown through an `<img>` tag, as on GitHub, a browser redraws the
whole image on every frame of its animation, every leaf included, and the butterfly
judders; that is what the static version is for.

The favicon is drawn simply, as leaves would be noise at its size: three faces in three
shades, each with a scalloped edge and a texture of small bumps.

The artwork in this repository is SVG. Raster exports are built by the Nix flake (see
below):

| File | What it is |
|---|---|
| `favicon.ico`, `favicon-16.png`, `favicon-32.png`, `favicon-48.png` | The favicon at 16, 32 and 48 pixels; the ICO holds all three |
| `apple-touch-icon.png` | The home-screen icon, at 180 pixels |
| `avatar-ball.png`, `avatar-cube.png` | The avatars, at 512 pixels |
| `topiary.png` | The logo, at rest, 1840 pixels wide, on a transparent background |

## Regenerating the artwork

The generator is written in Python 3.12 or later and has no runtime dependencies. Its
development dependencies, pytest and Hypothesis, are managed by
[uv](https://docs.astral.sh/uv/). With Nix, `nix develop` provides Python and uv;
without it, any Python 3.12 or later and uv will do.

```sh
# Build every file in artwork/
uv run python -m topiary_logo.build

# Run the tests
uv run pytest
```

Output is reproducible: all randomness is seeded, so the same code always produces
byte-identical SVG. To change the artwork, change the code, regenerate, and review the
difference. Growing the full logo takes about 20 seconds.

### With Nix

The flake builds the artwork in the Nix sandbox, along with its raster exports, rendered
with [resvg](https://github.com/linebender/resvg) and, for the ICO, ImageMagick:

```sh
nix build .#svg      # the SVGs, as in artwork/
nix build .#raster   # the PNG and ICO exports
nix build            # both
```

The results are in `result/`. The rasters show the logo's butterfly at rest, as resvg
does not run animation.

### Contact sheets

The artwork was developed in stages, each reviewed as a contact sheet of SVGs comparing
candidates and parameters. The sheets are in [`contact-sheets/`](contact-sheets/), and
each can be regenerated:

```sh
uv run python -m topiary_logo.stage1   # through to stage7
```

1. **Motif:** leaves on a sprig, and the brush that places them.
2. **Paths and solids:** hedges grown along paths and over shapes.
3. **Bushiness:** from manicured to overgrown, uniformly and as gradients.
4. **Basic logo:** the letterforms, at uniform bushiness.
5. **Gradient logo:** the bushiness gradient across the logo.
6. **Adornments:** the nest, the butterfly and the blossom.
7. **Favicon and avatar:** the cube and the ball, at their real sizes.

## How it works

The code keeps computation and drawing apart: everything is first computed as plain
values (leaves, hedges, flight paths) by pure functions, and only then written out as
SVG.

| Module | What it does |
|---|---|
| `geometry` | Points and directions in the plane and in space; branches as polylines |
| `randomness` | Seeded draws, each a pure function of the seed and a key, so changing one leaf never reshuffles another |
| `leaves`, `brush`, `motif` | Leaf shapes; the brush that places leaves along a twig; the agreed sprig |
| `regions` | Shapes measured by signed distance to their edge: strokes, rectangles, ellipses, polygons, and unions and differences of them |
| `hedge` | Clothing a region in sprigs to make a hedge, pruning anything that would reach too far |
| `bushiness` | Fields of bushiness over the plane, and blending manicured growth with overgrown |
| `logo` | The letterforms and their secret paths, as data on the grid |
| `nest`, `butterfly`, `blossom`, `flower` | The adornments; `flower` models a blossom in space |
| `simplified`, `icons` | The favicon's simplified rendering, the cube and the avatars |
| `style`, `palette` | The house style agreed in review, relative to the hedge width, and its colours |
| `artwork` | Growing and adorning the whole logo |
| `svg`, `contact_sheet` | Writing everything out as SVG |
| `build`, `stage1` to `stage7` | Entry points for the artwork and the contact sheets |

The guarantees the design depends on are tested, some with property-based tests over
generated inputs: that no leaf reaches beyond its hedge's limit, whatever the growth;
that no leaf encroaches on a secret path; that letters stay a corridor apart; and that a
manicured hedge's visible edge sits on its nominal edge.

## Licence

The generator is licensed under the [MIT licence](LICENSES/MIT.txt), matching Topiary.
The artwork, in [`artwork/`](artwork/) and [`contact-sheets/`](contact-sheets/), is
licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Neither licence grants the right to
use the Topiary name or logo in a way that suggests endorsement.

Licensing follows the [REUSE](https://reuse.software/) specification: which licence
covers which files is set out in [`REUSE.toml`](REUSE.toml), and `reuse lint` checks
that every file is covered.
