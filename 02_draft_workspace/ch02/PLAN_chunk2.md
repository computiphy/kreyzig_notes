<!-- Chapter 2 plan overview: 8 interactive Plotly visualizations with native
     client-side sliders (method="restyle" on the active traces only),
     covering Secs. 2.1, 2.2, 2.4, 2.6, 2.7, 2.8, 2.9, 2.10. Secs. 2.3
     (optional, operator algebra) and 2.5 (Euler–Cauchy, a logarithmic
     re-coordinatization of Sec. 2.2) are intentionally comment-only — see
     their chunks. All equations are quoted from 01_chapters/ch02.md
     (OCR-garbled source; formulas restored to clean LaTeX exactly as
     printed in the chapter). -->

## Section 2.1: Homogeneous Linear ODEs of Second Order

A second-order linear ODE in standard form, $y'' + p(x)\,y' + q(x)\,y = r(x)$,
is **homogeneous** when $r \equiv 0$. The superposition principle is the
engine of the whole chapter: any linear combination $c_1 y_1 + c_2 y_2$ of two
solutions is again a solution, and if $y_1, y_2$ are *not proportional*
(linearly independent) they form a **basis** whose combinations
$y = c_1 y_1 + c_2 y_2$ can satisfy any two initial conditions — the
**general solution**.

### Visualization 1: The superposition family of y'' + y = 0 and the IVP of Example 4 (Fig. 29)

Show the two-parameter family $y = c_1 \cos x + c_2 \sin x$ — the general
solution of $y'' + y = 0$ with basis $\cos x$, $\sin x$ — as a faint gray fan
of curves spanning the $(c_1, c_2)$ plane, with the active curve
$y = 3.0 \cos x + c_2 \sin x$ (Example 4's initial displacement
$c_1 = 3.0$ held fixed) drawn bold, plus a tangent segment at $x = 0$ whose
slope is $c_2$. Dragging `c2` — the initial slope $y'(0) = c_2$ — pivots the
active curve around the fixed initial point $(0, 3.0)$; the default
$c_2 = -0.5$ reproduces Example 4's IVP solution
$y = 3.0 \cos x - 0.5 \sin x$ (Fig. 29), whose tangent meets the $x$-axis at
$x = 3.0/0.5 = 6.0$. The "aha" is the chapter's Observation after Example 4:
proportional basis choices ($y_2 = k\,y_1$) collapse the two-parameter fan to
a single constant $C$ — the geometric reason a basis must consist of
independent solutions.

**Equation:** $y'' + y = 0$; general solution $y = c_1 \cos x + c_2 \sin x$; Ex. 4 IVP $y(0) = 3.0,\; y'(0) = -0.5 \;\Rightarrow\; y = 3.0\cos x - 0.5\sin x$ (Fig. 29)

**Sliders:** c_2 (initial slope / sin coefficient): range -4 to 4, step 0.1, default -0.5. The c_1 = 3.0 amplitude is held fixed (Example 4); static ghost traces show the two-parameter fan.