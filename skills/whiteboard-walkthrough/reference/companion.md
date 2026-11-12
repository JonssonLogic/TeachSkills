# The board-to-code companion

Students who follow the board can still find it hard to write the same calculation as code. The
companion takes the notebook from the coding video, cell by cell, and puts each line of code
beside the line on the board it comes from. `examples/vagglyft_python.qmd` is an invented one,
built from `examples/vagglyft_notebook.py`: copy its structure.

Make one when the example was programmed in its own video, and the preferences say
`companion: always`, or `ask` and the teacher agrees. Run `look --companion` on it: its header
has rules the walkthrough does not need (smaller code, full-size math in table cells, equations
kept with their code).

## The file

| What | Rule |
|---|---|
| Title | "Från tavlan till Python: <the example>" (or the course language's words) |
| Subtitle | "Så blir tavlan kod i Marimo · räkneövning <date>" (or "i Jupyter") |
| PDF | the title with `:` as ` - `, in the example's folder |
| Front matter | `walkthrough: {kind: companion, video: <the coding video>, notebook: <path>}`; `check` compares the code with the notebook |
| The notebook | stays where the teacher keeps it: `notebook:` is its path relative to the `.qmd` (e.g. `../../vagglyft_notebook.py`). Never copy it into the example's folder; a copy drifts. |
| Linked | next to the notebook on the schedule page (`companion_column`), `publish --companion` |

## The parts

| Part | Content |
|---|---|
| Introduction | What the document is, the walkthrough and the video (linked), the notebook's name and where the students find it (look in the schedule page's code column; if you cannot see it, leave it out and ask), and how to read the tables: the board left, the code right, one vector per row. |
| Rules table `{.no-video}` | Board notation to code, three columns ("På tavlan", "I Python", "Regeln"): a vector to a doubled letter (`rr_AB`), an index to an underscore (`R_Ax`), a column vector to `sp.Matrix([...])`, degrees to radians (`sp.rad`), decimal comma to point, the cross product to `.cross`, a reused force's minus sign, `sp.Eq(left, right)`. Only the rules the example uses. |
| The cells | In the order of the coding video, each section with its video link: the cell's opening comment, why each construct is used, the tips from the video. |
| Vectors and quantities | Two-column tables, "På tavlan" / "I Marimo" (or "I Jupyter"), **one row per vector or quantity: one vector, one line of code**, the code centred on its vector. Never several vectors on one line separated by commas. |
| Equations | The board's equation in display math, then its line of code in a code block, **on one line across the full width**, exactly as in the notebook. The header keeps the two on the same page. Never broken over several lines. |
| A displayed value | At least one equation as the notebook displays it, and what the extra rows are (a vector equation is three equations; in 2D the force equations' z-row and the moment equations' x- and y-rows are 0 = 0). |
| Solving and checking | The solve call, the real output (from Step 3), and the teacher's checks as code, in a three-column table ("På tavlan", "I Marimo", "Marimo visar"). |
| Boxes | `callout-warning` "Vanliga fel": a decimal comma, degrees instead of radians, a forgotten minus, `*` instead of `.cross`, one variable defined in two cells. `callout-tip` "Att ta med sig": the order of the cells, which follows the board, and a habit that saves time (run the cells as you go). |

## The code

- The code is the notebook's code, **character for character**: copy it from the notebook file,
  not from the transcript. `check` reports any line that is not in the notebook.
- One line of code per table row. A line wider than the page (about 99 characters at the
  companion's 9 pt) may be broken inside its parentheses, with a sentence saying the notebook has
  it on one line. Equations are never broken: the code font is small enough that the longest
  usually fits.
- Show the real outputs (Step 3), never a typed guess, in the text form `walkthrough.py
  outputs` prints (a dictionary such as `sol` as `key: value` lines in a `text` block). Where a
  float shows its last digit (`98.10000000000001`), say why.
- Two-column table widths 38 : 62: the separator row `|:` + 37 dashes + `|:` + 61 dashes + `|`
  (`reference/typst.md`, Table column widths). The three-column rules table 24 : 30 : 46, so
  that the rule rarely wraps; the checks table 25 : 35 : 40.

## The hand-over

As for a walkthrough (`reference/walkthrough.md`), with two differences:
- **Additions** are what the coding video does not say, the prescribed parts included: list the
  rules table once, as a whole, and the "Vanliga fel" items the teacher did not mention.
- **Reconstructions** rarely apply: the code comes from the notebook.

When the companion comes after a walkthrough the teacher has approved, leave the walkthrough as
it is; offer a sentence pointing to the companion at its next re-render.

## Marimo and Jupyter

| | Marimo | Jupyter |
|---|---|---|
| A new cell | `Ctrl+Shift+P` below, `Ctrl+Shift+O` above | `B` below, `A` above (command mode) |
| What a cell shows | its last expression | its last expression |
| A variable | defined in one cell only; Marimo refuses a second definition | may be redefined; the order of running decides |
| The order | Marimo runs cells by their dependencies, so the order on the page can follow the board freely | cells run top to bottom as the student runs them; keep the board's order and say "kör cellerna uppifrån" |
| The file | a `.py` file; `check` reads the cell bodies | an `.ipynb`; `check` reads the code cells |
| Recompute (Step 3), a copy in a scratch folder | `marimo export ipynb <copy.py> --include-outputs`, then `walkthrough.py outputs` (Marimo stores outputs as HTML) | `jupyter nbconvert --to notebook --execute <copy.ipynb>`, then `walkthrough.py outputs` |

Mention the one-definition rule only for Marimo, and the run order only for Jupyter. Other
languages (MATLAB live scripts) are not covered yet: if the teacher's notebook is one, say so
and ask before writing a companion.
