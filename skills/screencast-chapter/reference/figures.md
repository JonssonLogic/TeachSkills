# Figures from a screen recording

A screenshot of a whole 1080p screen shrinks to a third of its size in a text column: the dialog
becomes unreadable and the model a small shape among toolbars. So every figure is a composite of
crops, each scaled up to the same height.

## The standard composite

| Panel | What | Crop |
|---|---|---|
| left | the dialog, PropertyManager or settings panel | tight around the fields that matter, with the dialog's title; leave out empty space below |
| right | the model in the graphics area | around the part and the symbols the step adds (arrows, fixtures, highlighted faces) |

`composite` scales both to 900 px high, places them 16 px apart on white, and shrinks the result
to at most 1800 px wide. A spec entry is a list of panels, each a time and a box
`[left, top, right, bottom]` in pixels of the full frame:

```json
"Hook_fixture": [["03:38", [0, 190, 235, 660]], ["03:38", [420, 180, 1200, 1040]]]
```

The panels may come from different times: the dialog when its values are final, the model when
the symbols are drawn.

## Variants

- **Result plots:** the model on the left, the legend (colour bar) cropped separately on the
  right at the same height, so its numbers can be read.
- **Graphs and small boxes** (convergence graphs, a slicer's "Sliced info", a mass readout): crop
  each on its own; two crops side by side when they belong together.
- **One panel** when the step has no dialog (a view rotated to show a result).
- **Another program** (slicer, CAD export): the same rules, its settings panel on the left.

## Finding the boxes

1. Pick the moment on the contact sheets, then `screencast.py frame DIR MM:SS` for the full frame,
   and a few seconds later if the dialog still shows defaults.
2. Read the frame and estimate the box; SolidWorks-like layouts keep the PropertyManager at the
   left edge below the ribbon (about `x 0–240`, `y 190–900` at 1920×1080).
3. Run `composite`, read the output, adjust. Typical fixes: a box cutting through a field's
   value, white space from a dialog shorter than estimated, a box that misses an arrow tip.

## What to leave out

The ribbon, the feature tree (unless the step is in it), the Windows taskbar, the mouse pointer
when it hides a value, other windows, notifications, and any personal information on screen
(names, mail, other files).

## Naming

`<prefix>_<step>.png` in the project's figure folder, the prefix one per chapter (from the
preferences, or a short form of the chapter's name): `Hook_loads.png`, `Hook_mesh.png`. Keep the
spec beside the work files, not in the project, unless the preferences say otherwise.

## Captions

Say what to look at, with the values: "The second force on the inclined faces, $2000$ N per
item, along an edge parallel to the pull." Not "Screenshot of the dialog".
