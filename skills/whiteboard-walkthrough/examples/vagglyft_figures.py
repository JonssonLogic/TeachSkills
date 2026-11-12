# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "mechanicskit @ git+https://github.com/cenmir/mechanicskit.git",
#     "ipython",
# ]
# ///
"""Figures for the walkthrough "Jämvikt: vägglyft med block", an invented worked example of the
whiteboard-walkthrough skill, drawn with MechanicsKit from the problem's numbers
(docs/figures.md in github.com/cenmir/MechanicsKit). Copy this file as the template for a new
example: keep _save and the settings above it, replace the rest.

    vagglyft_intro.svg        a pulley cut free: the same force on both sides of the rope
    vagglyft.svg              the problem: beam AB hinged at A, rope from B over pulley C to
                              the winch D, the load at B, the angles and the length
    vagglyft_riktningar.svg   the directions of the rope from the unit circle
    vagglyft_fbd1.svg         body 1, the load, cut free
    vagglyft_fbd2.svg         body 2, the beam, cut free, with its moment point A
    vagglyft_fbd3.svg         body 3, the pulley, cut free
    vagglyft_fbd.svg          all three free body diagrams in one figure, to count the unknowns
    vagglyft_kontroll.svg     the check: R_C balances the sum of the two rope forces

Run from this folder (writes to ./figures):
    uv run vagglyft_figures.py [name ...]
"""
import pathlib
import re
import sys
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.text
import numpy as np
from mechanicskit import sketch as sk
from mechanicskit.sketch_extra import TAN_STOPS, bracket, circled, ground, save_svg, shaded_bar

OUT = pathlib.Path(__file__).resolve().parent / 'figures'
for _stream in (sys.stdout, sys.stderr):           # messages with å, ä, ö and ° read right
    if hasattr(_stream, 'reconfigure'):
        _stream.reconfigure(encoding='utf-8', errors='replace')
# The LaTeX look: plain text in the figures (units, notes) in Computer Modern, like the PDF.
matplotlib.rcParams['font.serif'] = ['cmr10'] + list(matplotlib.rcParams['font.serif'])
matplotlib.rcParams['axes.formatter.use_mathtext'] = True   # else matplotlib warns about cmr10
# cmr10 is TeX's old 128-character font: in plain text only these come out as typed. Anything
# else goes in math, where it renders right: $-5$, $45\degree$, $a < b$, $\mathrm{golvet\ är}$.
PLAIN = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            " .,:;()[]+=/'*%!?&#@-\n")
VEC = r'\boldsymbol'          # vectors as in the teacher's preferences: \boldsymbol or \mathbb
FS, FS_WIDE = 13, 15          # labels in figures shown at up to 70 % width; in wide figures
SCALE = 0.42                  # the canvas's inches per drawing unit, the same in every figure;
                              # matplotlib's margins make a unit print at about 0.33 in (24 pt)


def vec(name, sub=''):
    """A vector's label in the notation of the preferences: vec('T', 'BC')."""
    return f'${VEC}{{{name}}}' + (f'_{{{sub}}}$' if sub else '$')


def text_problems(fig):
    """The figure's labels with characters that cmr10 draws wrongly outside $...$."""
    problems = []
    for t in fig.findobj(matplotlib.text.Text):
        text = t.get_text()
        plain = re.sub(r'(?<!\\)\$.*?(?<!\\)\$', '', text)
        bad = sorted(set(plain) - PLAIN)
        if bad:
            problems.append(f"{text!r} ({' '.join(bad)})")
    return problems


def _save(fig, name):
    """Write the figure as SVG to OUT, after checking its text. A character that cmr10 draws
    wrongly in plain text, or a glyph matplotlib reports missing, stops the script. The SVG
    records the label size (the largest text), which walkthrough.py check compares between the
    figures as they print."""
    problems = text_problems(fig)
    if problems:
        sys.exit(f'{name}: cmr10 draws these wrongly; put them in math ($...$): '
                 + '; '.join(problems))
    sizes = [t.get_fontsize() for t in fig.findobj(matplotlib.text.Text)
             if t.get_visible() and t.get_text().strip()]
    OUT.mkdir(exist_ok=True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        save_svg(fig, OUT / name)
    plt.close(fig)
    for w in caught:
        if 'missing from font' in str(w.message):
            sys.exit(f'{name}: {w.message}')
        warnings.showwarning(w.message, w.category, w.filename, w.lineno)
    if sizes:
        svg = OUT / name
        head, _, rest = svg.read_text(encoding='utf-8').partition('\n')
        svg.write_text(f'{head}\n<!-- labels: {max(sizes):g} pt -->\n{rest}', encoding='utf-8')


def _canvas(xlim, ylim):
    """A canvas at the common scale, so that labels and arrows match between figures."""
    fig, ax = sk.canvas(((xlim[1] - xlim[0])*SCALE, (ylim[1] - ylim[0])*SCALE))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    return fig, ax


# The problem in drawing units: 1 unit = 0.25 m. The pulley is drawn larger than to scale so
# that its forces read; the rope from B leaves at 45 degrees whatever the pulley's size.
L = 8.0                                    # the beam AB, 2,0 m
TH_B, TH_D = 45.0, 60.0                    # the rope above the beam at B; to the winch, below
R = 1.4                                    # the pulley's radius
RF = 2.0                                   # ... in the free body diagrams, not to scale: room
                                           # for the axle's two reactions and their labels
A = np.array([0.6, 0.0])                   # the hinge, on a lug 0.15 m out from the wall
B = A + (L, 0.0)
M = (A + B)/2                              # the beam's centre of gravity
U_BC = sk.polar(180 - TH_B)                # from B along the rope towards the pulley
U_CD = sk.polar(180 + TH_D)                # from the pulley along the rope to the winch
N_B = sk.polar(90 - TH_B)                  # from the axle to where the rope from B touches
N_D = sk.polar(90 + TH_D)                  # ... and to where it leaves towards D
C_X = 3.5                                  # the axle, on a bracket 0.875 m out from the wall
_t = (C_X - B[0] + R*N_B[0])/U_BC[0]
C = B + _t*U_BC - R*N_B                    # so that the rope from B touches the pulley
P_B, P_D = C + R*N_B, C + R*N_D            # where the rope touches the pulley
FACE = 1.0                                 # the winch's face, 0.25 m out from the wall
D = P_D + (FACE - P_D[0])/U_CD[0]*U_CD     # where the rope meets the winch
BOX = B + (0.0, -2.4)                      # the load's centre
BOX_W, BOX_H = 1.6, 1.1
LF = 1.3                                   # one length for the forces
LR = 1.1                                   # the axle's reactions, inside the pulley
K = 0.13                                   # arrows from a pin start at its edge
STUB = 0.8                                 # the piece of a cut rope left on a body
UP, DOWN, RIGHT, LEFT = (0, 1), (0, -1), (1, 0), (-1, 0)
RED = dict(color=sk.LOAD, fontsize=FS)
ROPE = dict(color='black', lw=1.7, zorder=3.5, solid_capstyle='round', solid_joinstyle='round')


def _rope(ax, *parts):
    """A rope through the given points and arcs (from sk.arc), drawn as one line."""
    pts = np.vstack([np.atleast_2d(np.asarray(p, float)) for p in parts])
    ax.plot(pts[:, 0], pts[:, 1], **ROPE)


def _wheel(ax, c, r=R):
    sk.ellipse(ax, c, 2*r, 2*r, facecolor=sk.STEEL, edgecolor=sk.STEEL_EDGE, zorder=3)
    sk.pin(ax, c, r=0.11, zorder=5)


def _load(ax, c, text='150 kg'):
    sk.box(ax, c, BOX_W, BOX_H, centred=True, zorder=3)
    sk.label(ax, c, text, fontsize=FS - 1, halo=False)


def _beam(ax, s=(0, 0)):
    s = np.asarray(s, float)
    shaded_bar(ax, A + s, B + s, 0.36, stops=TAN_STOPS, zorder=2.2)
    for p in (A, B):
        sk.pin(ax, p + s, r=0.09, zorder=5)


def _xy(ax, origin, length=0.8, fs=FS):
    origin = np.asarray(origin, float)
    sk.axes(ax, origin, length, labels=('', ''))
    sk.label(ax, origin + (length + 0.3, 0), '$x$', fontsize=fs)
    sk.label(ax, origin + (0, length + 0.3), '$y$', fontsize=fs)


def _note(ax, xy, text, fs=FS):
    sk.label(ax, xy, text, color=sk.GREY, fontsize=fs - 3)


def intro():
    fig, ax = _canvas((-3.6, 4.1), (-3.0, 2.7))
    c = np.zeros(2)
    p1, p2 = c + RF*sk.polar(180), c + RF*sk.polar(30)   # the rope leaves the pulley here
    u2 = sk.polar(-60)
    _wheel(ax, c, RF)
    _rope(ax, p1 + STUB*np.array(DOWN), sk.arc(c, RF, 180, 30, n=40), p2 + STUB*u2)
    sk.force(ax, p1 + STUB*np.array(DOWN), DOWN, LF)
    sk.label(ax, p1 + (-0.45, -STUB - LF + 0.25), '$T_1$', **RED)
    sk.force(ax, p2 + STUB*u2, u2, LF)
    sk.label(ax, p2 + (STUB + LF)*u2 + (0.45, 0.1), '$T_2$', **RED)
    for p, off in ((p1, (0.0, 0.3)), (p2, (0.05, 0.4))):    # the lever arms, both r
        ax.plot(*zip(c, p), color='black', lw=1.0, ls=(0, (3, 2)), zorder=4)
        sk.label(ax, (c + p)/2 + off, '$r$', fontsize=FS)
    u_r = sk.polar(105)                         # the axle's force: through the centre, no moment
    sk.force(ax, c + K*u_r, u_r, 1.0)
    sk.label(ax, c + 1.1*u_r + (-0.5, 0.05), vec('R', 'C'), **RED)
    sk.rotation(ax, c, 0.42, a0=200, a1=330)
    sk.label(ax, c + (0.0, -0.9), '$M_C$', color=sk.GREEN, fontsize=FS)
    _save(fig, 'vagglyft_intro.svg')


def setup():
    fig, ax = _canvas((-0.6, 10.3), (-3.5, 5.6))
    ground(ax, [(0.0, 5.4), (0.0, -3.3)], depth=0.35)        # the wall, solid on the left
    bracket(ax, 0.0, A + (0.3, 0), base_half=0.42, tip_half=0.24)
    bracket(ax, 0.0, C, base_half=0.26, tip_half=0.14)
    sk.box(ax, (0.0, D[1] - 0.4), FACE, 0.8, facecolor=sk.STEEL, edgecolor=sk.STEEL_EDGE)
    _note(ax, (FACE/2 + 0.15, D[1] + 0.65), 'vinsch')
    _beam(ax)
    _wheel(ax, C)
    _rope(ax, B, P_B, sk.arc(C, R, 90 - TH_B, 90 + TH_D, n=40), D)
    _rope(ax, B, BOX + (0, BOX_H/2))
    _load(ax, BOX)
    sk.angle(ax, B, 1.5, 180 - TH_B, 180, r'$45\degree$', text_r=2.05, fontsize=FS - 1)
    sk.guide(ax, D, D + (1.3, 0))
    sk.angle(ax, D, 0.9, 0, TH_D, r'$60\degree$', text_r=1.35, fontsize=FS - 1)
    sk.dimension(ax, A, B, -0.75, '2,0 m', bg=None, fontsize=FS - 1, text_offset=-0.35)
    sk.label(ax, M + (0, 0.55), '20 kg', fontsize=FS - 1)
    for p, off, t in ((A, (0.2, 0.6), 'A'), (B, (0.45, 0.45), 'B'), (C, (1.3, -1.25), 'C'),
                      (D, (0.45, -0.25), 'D')):
        sk.label(ax, p + off, f'${t}$', fontsize=FS)
    circled(ax, BOX + (1.35, 0.0), '1', fontsize=FS - 1)
    circled(ax, M + (-1.7, 0.6), '2', fontsize=FS - 1)
    circled(ax, C + (-1.3, 1.6), '3', fontsize=FS - 1)
    _save(fig, 'vagglyft.svg')


def riktningar():
    fig, ax = _canvas((-0.6, 10.3), (-1.5, 6.1))
    ghost = dict(color='0.62', lw=1.3, zorder=1.5, solid_capstyle='round')
    ax.plot(*zip(A, B), **ghost)
    ax.plot(*zip(B, P_B), **ghost)
    ax.plot(*zip(P_D, D), **ghost)
    ax.plot(*sk.arc(C, R, 90 - TH_B, 90 + TH_D).T, **ghost)
    sk.unit_vectors(ax, B, [(U_BC, rf'${VEC}{{e}}_{{BC}}$', (-0.25, -0.5))], length=1.8,
                    fontsize=FS)
    sk.guide(ax, B, B + (1.6, 0))
    sk.angle(ax, B, 0.75, 0, 180 - TH_B, r'$180\degree - 45\degree$', text_r=1.55, fontsize=FS - 1)
    sk.unit_vectors(ax, C, [(U_CD, rf'${VEC}{{e}}_{{CD}}$', (-0.65, -0.1))], length=1.8,
                    fontsize=FS)
    sk.guide(ax, C, C + (1.6, 0))
    sk.angle(ax, C, 0.7, 0, 180 + TH_D, r'$180\degree + 60\degree$', text_r=2.0, fontsize=FS - 1)
    for p, off, t in ((B, (0.4, -0.4), 'B'), (C, (0.35, 0.35), 'C'), (D, (-0.35, 0.3), 'D'),
                      (A, (0.0, -0.45), 'A')):
        sk.label(ax, p + off, f'${t}$', fontsize=FS)
    _xy(ax, (8.4, 3.6))
    _save(fig, 'vagglyft_riktningar.svg')


def _forces_load(ax, s=(0, 0), fs=FS):
    """Body 1: the rope from B holds the load up with S; its weight pulls it down."""
    s = np.asarray(s, float)
    top = BOX + s + (0, BOX_H/2)
    _rope(ax, top, top + (0, STUB))
    _load(ax, BOX + s)
    sk.force(ax, top + (0, STUB), UP, LF)
    sk.label(ax, top + (0.45, STUB + LF - 0.25), '$S$', color=sk.LOAD, fontsize=fs)
    sk.force(ax, BOX + s + (0, -BOX_H/2), DOWN, LF)
    sk.label(ax, BOX + s + (-0.6, -BOX_H/2 - LF + 0.2), '$mg$', color=sk.LOAD, fontsize=fs)


def _forces_beam(ax, s=(0, 0), fs=FS):
    """Body 2: the hinge's components in the positive directions (A is cut for the first
    time), the rope's pull along it, the load's -S (cut a second time) and the weight."""
    s = np.asarray(s, float)
    a, b, m = A + s, B + s, M + s
    _beam(ax, s)
    sk.cog(ax, m, 0.16)
    sk.force(ax, a - (K, 0), RIGHT, LF, head=True)
    sk.label(ax, a + (-K - LF + 0.15, 0.35), '$R_{Ax}$', color=sk.LOAD, fontsize=fs)
    sk.force(ax, a - (0, K), UP, LF, head=True)
    sk.label(ax, a + (0.6, -K - LF + 0.25), '$R_{Ay}$', color=sk.LOAD, fontsize=fs)
    sk.force(ax, b + K*U_BC, U_BC, 1.6)
    sk.label(ax, b + (K + 1.6)*U_BC + (0.55, 0.15), vec('T', 'BC'), color=sk.LOAD, fontsize=fs)
    sk.force(ax, b - (0, K), DOWN, LF)
    sk.label(ax, b + (-0.45, -K - LF + 0.25), '$S$', color=sk.LOAD, fontsize=fs)
    sk.force(ax, m - (0, 0.18), DOWN, LF)
    sk.label(ax, m + (0.65, -0.18 - LF + 0.25), '$m_b g$', color=sk.LOAD, fontsize=fs)
    sk.angle(ax, b, 1.0, 180 - TH_B, 180, r'$45\degree$', text_r=1.45, fontsize=fs - 1)
    for p, off, t in ((a, (-0.15, 0.55), 'A'), (b, (0.45, 0.35), 'B'), (m, (-0.45, 0.45), 'M')):
        sk.label(ax, p + off, f'${t}$', fontsize=fs)


def _forces_pulley(ax, s=(0, 0), fs=FS, angles=True, name=True):
    """Body 3: both rope pieces pull with T (the same rope over a pulley that turns freely),
    the axle's components in the positive directions. The pulley has the radius RF."""
    s = np.asarray(s, float)
    c = C + s
    pb, pd = c + RF*N_B, c + RF*N_D
    u_cb = -U_BC
    _wheel(ax, c, RF)
    _rope(ax, pb + STUB*u_cb, pb, sk.arc(c, RF, 90 - TH_B, 90 + TH_D, n=40), pd, pd + STUB*U_CD)
    sk.force(ax, pb + STUB*u_cb, u_cb, LF)
    sk.label(ax, pb + (STUB + LF)*u_cb + (0.25, -0.45), vec('T', 'CB'), color=sk.LOAD, fontsize=fs)
    sk.force(ax, pd + STUB*U_CD, U_CD, LF)
    sk.label(ax, pd + (STUB + LF)*U_CD + (-0.6, -0.15), vec('T', 'CD'), color=sk.LOAD, fontsize=fs)
    sk.force(ax, c + (K, 0), RIGHT, LR)
    sk.label(ax, c + (0.75, -0.45), '$R_{Cx}$', color=sk.LOAD, fontsize=fs)
    sk.force(ax, c + (0, K), UP, LR)
    sk.label(ax, c + (-0.65, 0.75), '$R_{Cy}$', color=sk.LOAD, fontsize=fs)
    if name:
        sk.label(ax, c + (-0.45, -0.5), '$C$', fontsize=fs)
    if angles:
        q1, q2 = pb + STUB*u_cb, pd + STUB*U_CD
        sk.guide(ax, q1, q1 + (1.4, 0))
        sk.angle(ax, q1, 0.85, 360 - TH_B, 360, r'$45\degree$', text_r=1.3, fontsize=fs - 1)
        sk.guide(ax, q2, q2 + (-1.4, 0))
        sk.angle(ax, q2, 0.85, 180, 180 + TH_D, r'$60\degree$', text_r=1.3, fontsize=fs - 1)


def fbd1():
    fig, ax = _canvas((B[0] - 1.9, B[0] + 2.2), (BOX[1] - 2.3, BOX[1] + 2.9))
    _forces_load(ax)
    circled(ax, BOX + (-1.3, 0.9), '1', fontsize=FS - 1)
    _xy(ax, BOX + (1.0, -1.9))
    _save(fig, 'vagglyft_fbd1.svg')


def fbd2():
    fig, ax = _canvas((-1.6, 10.9), (-2.6, 2.7))
    _forces_beam(ax)
    circled(ax, M + (-2.0, 0.75), '2', fontsize=FS - 1)
    _xy(ax, (9.3, -2.3))
    _save(fig, 'vagglyft_fbd2.svg')


def fbd3():
    fig, ax = _canvas((C[0] - 4.1, C[0] + 4.2), (C[1] - 3.5, C[1] + 2.7))
    _forces_pulley(ax)
    circled(ax, C + (2.4, 1.9), '3', fontsize=FS - 1)
    _xy(ax, C + (2.6, -3.0))
    _save(fig, 'vagglyft_fbd3.svg')


def fbd():
    s1, s2, s3 = (-B[0] + 1.2, 1.5), (4.0, 0.0), (13.9, -1.0)
    fig, ax = _canvas((-0.9, 21.6), (-3.3, 4.6))
    _forces_load(ax, s1, fs=FS_WIDE)
    _forces_beam(ax, s2, fs=FS_WIDE)
    _forces_pulley(ax, s3, fs=FS_WIDE, angles=False, name=False)
    circled(ax, BOX + s1 + (-1.25, 0.95), '1', fontsize=FS - 1)
    circled(ax, M + s2 + (-2.0, 0.8), '2', fontsize=FS - 1)
    circled(ax, C + s3 + (2.4, 1.9), '3', fontsize=FS - 1)
    _save(fig, 'vagglyft_fbd.svg')


def kontroll():
    fig, ax = _canvas((C[0] - 3.4, C[0] + 3.7), (C[1] - 3.3, C[1] + 3.1))
    d = sk.polar(270 + (TH_D - TH_B)/2)           # halfway between the two rope pieces
    _wheel(ax, C)
    u_cb = -U_BC
    _rope(ax, P_B + STUB*u_cb, P_B, sk.arc(C, R, 90 - TH_B, 90 + TH_D, n=40), P_D,
          P_D + STUB*U_CD)
    for p, u, sub, off in ((P_B, u_cb, 'CB', (0.3, -0.4)), (P_D, U_CD, 'CD', (-0.55, -0.2))):
        sk.force(ax, p + STUB*u, u, LF)
        sk.label(ax, p + (STUB + LF)*u + off, vec('T', sub), color=sk.LOAD, fontsize=FS)
    sk.guide(ax, C - 2.6*d, C + 2.9*d)
    sk.force(ax, C + K*d, d, 1.9, color=sk.BLUE)               # the sum of the rope forces
    sk.label(ax, C + 2.0*d + (1.75, -0.15), rf'${VEC}{{T}}_{{CB}} + {VEC}{{T}}_{{CD}}$',
             color=sk.BLUE, fontsize=FS)
    sk.force(ax, C - K*d, -d, 1.9)                             # R_C, as solved
    sk.label(ax, C - 2.1*d + (0.55, 0.0), vec('R', 'C'), **RED)
    _save(fig, 'vagglyft_kontroll.svg')


FIGURES = {'intro': intro, 'setup': setup, 'riktningar': riktningar, 'fbd1': fbd1,
           'fbd2': fbd2, 'fbd3': fbd3, 'fbd': fbd, 'kontroll': kontroll}

if __name__ == '__main__':
    for name in sys.argv[1:] or FIGURES:
        FIGURES[name]()
