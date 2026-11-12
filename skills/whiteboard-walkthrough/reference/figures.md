# Figures

Every figure is redrawn with [MechanicsKit](https://github.com/cenmir/MechanicsKit) from the
problem's numbers, never traced from the photo: the picture then is the problem the equations
describe, and it can be regenerated when a number or the notation changes. MechanicsKit has its
own figure-redraw method, `docs/figures.md` in its repository
(<https://github.com/cenmir/MechanicsKit/blob/HEAD/docs/figures.md>): read it before the first
figure of a session. It is not installed with the package; offline, `uv` keeps a copy in its cache
(`uv cache dir`, then `git-v1/checkouts/<hash>/<revision>/docs/figures.md`; each revision's
`pyproject.toml` names its version: take the one the script uses). This file adds what the walkthroughs need on top of it.

## Setup

MechanicsKit is not on PyPI. The figure script declares it (PEP 723), so `uv` installs it from
GitHub into the script's own environment:

```
uv run <example>_figures.py [name ...]
```

The template `examples/vagglyft_figures.py` has the block; version 0.28.0 imports IPython
without declaring it, hence `ipython` in the list. Copy the template into the example's folder,
rename it after the example, keep everything above "The problem in drawing units", and replace
the rest. It writes the SVGs to `figures/` next to itself.

## The method

1. **List the figures**, one per idea: the problem; the introductory example if there was one;
   directions from the unit circle; each free body diagram on its own; the overview of all
   bodies; a geometry triangle or a vector sum if the board had one; the checks the teacher drew
   (a direction check); for strength of materials the beam with its supports and loads, the
   section, the stress distribution.
2. **Parameters at the top**, in drawing units with the scale in a comment, and every point
   computed from them (a tangent point from the rope's angle, a winch from the rope's line). A
   part drawn larger than to scale for clarity says so in a comment.
3. **One function per figure**, with shared helpers for the bodies (`_forces_beam(ax, s)`), so
   that a free body diagram and the overview draw the same thing.
4. **Render and look**: `walkthrough.py preview figures/<f>.svg --photo <the photo>` puts the
   figure beside the photo (rendered with Typst, as in the PDF). Check MechanicsKit's list
   ("Checking a render") and the teacher's board: the same information, in the house style.
5. **Fix and repeat**, all problems of a round in one batch. Two to five rounds is normal.

## The LaTeX look in figures

The template sets the figure text to Computer Modern, like the PDF: importing MechanicsKit sets
the mathematics to Computer Modern, and these lines the plain text (units, notes, numbers):

```python
matplotlib.rcParams['font.serif'] = ['cmr10'] + list(matplotlib.rcParams['font.serif'])
matplotlib.rcParams['axes.formatter.use_mathtext'] = True   # else matplotlib warns about cmr10
```

Matplotlib's `cmr10` is TeX's original font in its old 128-character layout, so in **plain
figure text** only letters a–z and A–Z, digits, space and `. , : ; ( ) [ ] + = / ' * % ! ? & # @ -`
come out as typed. Tested with MechanicsKit 0.28.0:

| Typed in plain text | Comes out as |
|---|---|
| å, ä, ö; a Unicode minus `−`; `·` | a box, with a warning ("Glyph … missing from font(s) cmr10") |
| `<` `>` `"` `_` `{` `}` `\|` `~` `^` `\` | other glyphs (¡ ¿ ” ˙ – ˝ — ˜ ˆ “), without a warning |
| `°` | the ligature "fl", without a warning |

Put everything else in math, where it renders right: a negative number `$-5$`, a relation
`$a < b$`, a Swedish word `$\mathrm{golvet\ är}$` (mathtext takes å, ä and ö from STIX, which
matches well). **An angle is `$45\degree$`** (or `$45^{\circ}$`): `$45^\circ$` without braces
gets a gap between the number and the ring in mathtext.

The template's `_save` checks every text object before it writes the SVG: a character outside
that list in plain text, or a "Glyph … missing" warning, stops the script with the label named.
The figures reach the PDF as SVG with their text as outlines, so the PDF's font report cannot
see them: this check is the only one. For the same reason `_save` writes the label size (the
figure's largest text) into the SVG as a comment, `<!-- labels: 13 pt -->`, for `check`'s
comparison of the printed sizes. A figure script made from an older template lacks it: copy the
template's `_save` into it.

## Recipes

These are defaults. Where the teacher's board drew a figure differently (a unit circle at the
origin, forces drawn from the centre), draw it as the board did: the walkthrough must look like
the board, and the photo is the authority for what was on it.

| Figure | Recipe |
|---|---|
| A common scale | One `SCALE` for every figure of an example, so labels and arrows match; one label size `FS` (13 for figures shown at up to 70 % width, 15 for wide multi-panel figures). The labels print at `FS` only when the figure prints at its natural size, so judge the printed size, not `FS`: include figures without `width=` (a width that enlarges one figure by 17 % makes its labels look larger than the next figure's), and in a two-column `layout` give the figure a column at least as wide as its natural width (the text width is 16.6 cm), or put it above the text. `check` computes each figure's printed label size (the size `_save` records in the SVG, times the figure's scale on the page) and warns about a figure more than 10 % from the others, or below 10 pt, with the cause: a `width=` that enlarges it, a column that shrinks it, or another `FS`. Matplotlib's margins make the SVG about 0.78 of `canvas × SCALE`: a drawing unit prints at about 0.33 in (24 pt), and a 13 pt label is about 0.55 units tall. To see labels at their printed size: `render --pages N --page-dpi 200`. |
| Vector labels | Through the template's `vec('T', 'BC')`, which follows `VEC` (`\boldsymbol` or `\mathbb`, as in the preferences): `$\boldsymbol{T}_{BC}$`. An arrow along an axis is labelled with its component (`$R_{Ax}$`), an arrow at an angle with its vector. |
| Free body diagrams | Unknown components in the positive axis directions where a joint is cut first, opposite where it is cut again; arrows start or end at the pin's edge; labels in the arrow's colour; a small axis triad; the body number circled in green. One diagram per body, and the same drawing code for the overview. |
| A load hanging from a point | A short rope from the pin to a box (`sk.box`) with its mass written on it; cut free, a stub of rope with the force arrow continuing it. |
| A hinge on a wall | The wall with `ground(ax, [(x, top), (x, bottom)])` (solid on the left when walked top to bottom), a lug with `bracket(ax, x, pin + (0.3, 0))`, the pin on top. |
| Pulleys and ropes | A wheel is `sk.ellipse` in `sk.STEEL` with `sk.pin` at the axle; a rope is one polyline through its straight pieces and `sk.arc` points around the wheel. Compute where a rope at a given angle touches the wheel from the angle (the tangent point is the radius rotated 90° from the rope's direction); `sketch_extra.circle_tangents` gives the tangents from a point. Draw the pulley large enough for two reactions and their labels inside it: the template's free body diagrams use `RF`, larger than to scale, and say so. Put the axle's labels beside the middle of their arrows, well clear of where the rope wraps the wheel: at print size a label near the rope reads as lying on it. A pulley cut free shows the axle's force too, even where it drops out of the moment equation. |
| A direction check | The two rope forces, their resultant in blue along the dashed bisector, the reaction in red opposite. |
| Directions from the unit circle | The structure as thin grey ghost lines, the unit vectors in black (`sk.unit_vectors`), the angle from the positive x axis with `sk.angle` and a guide line along the axis, labelled the way the board writes it (`$180\degree - 45\degree$`). |
| Bodies apart, moment points | The structure exploded sideways at one scale; a moment point marked with a green `sk.rotation` arc and an `M_A` label, as the `(M_A)` of its equation. Leave it out of a free body diagram where it crowds the reactions. |
| Legs standing on a floor | A bar cut level with the floor: the outline from two floor corners and an arc at the top, filled with `sketch_extra.shade(..., TAN_STOPS, normal)`; a shaded bar with round ends sinks into the floor. |
| Strength of materials (not yet tried here) | MechanicsKit's book covers it: supports (`support_pin`, `support_roller`), distributed loads (`line_load`), stresses on a cut face (`face_stress`), shafts (`stepped_shaft`), dimensions (`sk.dimension`). |

## Pitfalls

- `sk.dimension(..., text_offset=d)` places the value `d` from the **dimension line**, not from
  the measured edge.
- An arc drawn with `sk.arc(centre, ...)` and then shifted again lands twice as far away.
- A label on top of a rope or an arrow: move it first; the white outline is the safety net.
- A rope that must pass a bracket can cross it in front: the bracket holds the axle from behind.
- A two-panel figure split into two files when the document places the panels in different
  sections.
- A label in the problem figure next to a body tag or an angle: check the crowded corners at
  full size (`preview --height 900`).
