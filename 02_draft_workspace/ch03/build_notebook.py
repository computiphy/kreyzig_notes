#!/usr/bin/env python3
"""Deterministic builder for ch03_visual.ipynb (kreyszig-visual-lab, Chapter 3).

Usage: python build_notebook.py [output_path]
Writes the notebook via nbformat; the notebook is always produced by running
this script (provenance: script mtime >= notebook mtime).

All interactivity is native client-side Plotly sliders (method='restyle'
targeting only the active trace indices, static sibling/reference traces added
once) with a top-level fig.show() -- zero ipywidgets, zero iframe
re-creation on Colab.
"""
import nbformat as nbf
import sys

nb = nbf.v4.new_notebook()
cells = []

IMPORTS = (
    "import numpy as np\n"
    "import plotly.graph_objects as go\n"
    "import plotly.io as pio\n"
    "# Native client-side Plotly sliders (method='restyle') with top-level\n"
    "# fig.show() -- zero ipywidgets, zero iframe re-creation on Colab.\n"
    "try:\n"
    "    import google.colab  # noqa: F401  (only present on Colab)\n"
    "except ImportError:\n"
    "    pio.renderers.default = 'plotly_mimetype'\n"
)

# ---------------------------------------------------------------- intro
cells.append(nbf.v4.new_markdown_cell(
"""# Kreyszig Chapter 3 — Higher Order Linear ODEs: Interactive Visual Lab

Chapter 3 extends everything from Chapter 2 from order $n = 2$ to arbitrary
order $n$. An $n$-th-order linear ODE
$y^{(n)} + p_{n-1}(x)y^{(n-1)} + \\cdots + p_1(x)y' + p_0(x)y = r(x)$ has an
$n$-dimensional solution space: the superposition principle (Thm. 1), a basis
$y_1, \\ldots, y_n$ generating the general solution $y = c_1 y_1 + \\cdots +
c_n y_n$ (Eq. 3), the Wronskian determinant as the independence test (Thm. 3,
Eq. 6), and $n$ initial conditions $y(x_0) = K_0, \\ldots, y^{(n-1)}(x_0) =
K_{n-1}$ fixing exactly one IVP solution (Thm. 2, Eq. 5). For constant
coefficients the characteristic equation $\\lambda^n + a_{n-1}\\lambda^{n-1}
+ \\cdots + a_0 = 0$ (Eq. 2) grows a richer root taxonomy — distinct real
roots, multiple real roots with the $x^k e^{\\lambda x}$ ladder (Eq. 7), and
conjugate complex pairs $\\gamma \\pm iv$ with $e^{\\gamma x}\\cos vx,\\,
e^{\\gamma x}\\sin vx$ — and the nonhomogeneous theory splits $y = y_h + y_p$
(Eq. 2) into undetermined coefficients (Modification Rule) and variation of
parameters (Eq. 7), culminating in the fourth-order elastic-beam equation
$EI\\,y^{(iv)} = f(x)$ (Eq. 8). Every panel below uses native client-side
Plotly sliders (`restyle` on the active trace only), so dragging a slider
updates instantly in Google Colab with zero Python round-trips.
"""))

# ---------------------------------------------------------------- Vis 1
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 1 — The fourth-order general-solution fan (Sec. 3.1, Ex. 3 & Ex. 5)

The ODE $y^{(iv)} - 5y'' + 4y = 0$ has characteristic equation
$\\lambda^4 - 5\\lambda^2 + 4 = (\\lambda^2 - 1)(\\lambda^2 - 4) = 0$, roots
$\\lambda = \\pm 1, \\pm 2$, and general solution
$y = c_1 e^{-2x} + c_2 e^{-x} + c_3 e^{x} + c_4 e^{2x}$ (Eq. 3). The faint
gray fan shows sibling members; the four light curves are the basis itself.
Example 5's Wronskian computation gives $W = 72 \\neq 0$ for all $x$ (the
exponential prefactor is $e^{(-2-1+1+2)x} = 1$ and the Vandermonde
determinant of the roots is $72$), certifying a basis (Thm. 3).

**Sliders:** `c_1` … `c_4` (the four solution-space coordinates), each
$-2$ to $2$, step $0.1$, defaults $(0, 0, 0, 1)$. Native restyle sliders vary
one coefficient at a time with the others held at their defaults — every
slider position is again a genuine solution curve (superposition, Thm. 1),
and by Thm. 5 no singular solutions exist outside the fan."""))

CODE1 = IMPORTS + """
x = np.linspace(-1.0, 1.0, 250)
cs = np.round(np.arange(-2.0, 2.01, 0.1), 1)
E2m, Em, Ep, E2p = np.exp(-2 * x), np.exp(-x), np.exp(x), np.exp(2 * x)

fig = go.Figure()
# Static ghost fan (traces 0-5): sibling members spanning the solution space
for g in ((-1.0, 0.5, 0.5, -0.5), (1.0, 0.5, -0.5, 0.5),
          (-0.5, -0.5, 1.0, 0.5), (0.5, -1.0, 0.5, 1.0),
          (1.0, 1.0, 1.0, 1.0), (-1.0, -1.0, -1.0, -1.0)):
    fig.add_trace(go.Scatter(
        x=x, y=g[0] * E2m + g[1] * Em + g[2] * Ep + g[3] * E2p,
        mode="lines", line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))
# Static basis curves (traces 6-9)
for b, col, nm in ((E2m, "skyblue", "e^{-2x}"), (Em, "mediumseagreen", "e^{-x}"),
                   (Ep, "orange", "e^{x}"), (E2p, "mediumpurple", "e^{2x}")):
    fig.add_trace(go.Scatter(
        x=x, y=b, mode="lines", line=dict(color=col, width=1.5),
        name=nm, opacity=0.75,
    ))
# Active curve (trace 10)
ACTIVE1 = 10
fig.add_trace(go.Scatter(
    x=x, y=E2p, mode="lines", line=dict(color="crimson", width=3),
    name="y = e^{2x}",
))

def vis1_steps(j, defaults):
    out = []
    for c in cs:
        cc = list(defaults)
        cc[j] = float(c)
        y = np.round(cc[0] * E2m + cc[1] * Em + cc[2] * Ep + cc[3] * E2p, 4)
        out.append(dict(
            method="restyle",
            args=[{"y": [y],
                   "name": [f"y = {cc[0]:.1f} e^-2x {cc[1]:+.1f} e^-x "
                            f"{cc[2]:+.1f} e^x {cc[3]:+.1f} e^2x"]},
                  [ACTIVE1]],
            label=f"{c:.1f}",
        ))
    return out

defaults1 = (0.0, 0.0, 0.0, 1.0)
sliders1 = [
    dict(active=int(np.argmin(np.abs(cs - defaults1[j]))),
         currentvalue={"prefix": f"c_{j + 1} = "}, pad={"t": 40 + 55 * j},
         steps=vis1_steps(j, defaults1))
    for j in range(4)
]
fig.update_layout(
    title="Vis 1 — General solution of y'''' - 5y'' + 4y = 0 (Ex. 3); "
          "basis Wronskian W = 72 ≠ 0 (Ex. 5)",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-25, 25]), height=820, margin=dict(b=300),
    sliders=sliders1,
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 2
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 2 — The Wronskian is all-or-nothing (Sec. 3.1, Thm. 3)

Theorem 3: for solutions of a homogeneous linear ODE with continuous
coefficients, the Wronskian $W(y_1, \\ldots, y_n)(x)$ (Eq. 6) is either
identically zero on $I$ or never zero. Two quartets are compared: the Ex. 3
basis $\\{e^{-2x}, e^{-x}, e^{x}, e^{2x}\\}$ with $W(x) = 72$ (crimson), and
the dependent quartet $\\{e^{-2x}, e^{-x}, e^{x}, 2e^{x}\\}$ ($y_4 = 2y_3$)
with $W \\equiv 0$ (gray). Both curves are computed numerically from the
$4 \\times 4$ determinant of the functions and their first three derivatives.
Drag `x_0` to move the probe: one evaluation point with $W \\neq 0$ proves
independence on the whole interval (the logic of Thms. 4–5)."""))

CODE2 = IMPORTS + """
x = np.linspace(-3.0, 3.0, 241)

def wronskian4(f1, f2, f3, f4):
    \"\"\"Numerical 4x4 Wronskian of four functions on the grid x.\"\"\"
    d1 = [np.gradient(f, x) for f in (f1, f2, f3, f4)]
    d2 = [np.gradient(g, x) for g in d1]
    d3 = [np.gradient(h, x) for h in d2]
    M = np.empty((len(x), 4, 4))
    for r, row in enumerate(((f1, f2, f3, f4), d1, d2, d3)):
        for c in range(4):
            M[:, r, c] = row[c]
    return np.linalg.det(M)

E2m, Em, Ep, E2p = np.exp(-2 * x), np.exp(-x), np.exp(x), np.exp(2 * x)
W_ind = wronskian4(E2m, Em, Ep, E2p)
W_dep = wronskian4(E2m, Em, Ep, 2 * Ep)

fig = go.Figure()
fig.add_trace(go.Scatter(x=x, y=W_ind, mode="lines",
    name="independent basis: W = 72 (Ex. 5)", line=dict(color="crimson", width=3)))
fig.add_trace(go.Scatter(x=x, y=W_dep, mode="lines",
    name="dependent (y4 = 2 y3): W = 0", line=dict(color="gray", width=3, dash="dash")))
i0 = int(np.argmin(np.abs(x - 0.0)))
fig.add_trace(go.Scatter(x=[0.0], y=[W_ind[i0]], mode="markers",
    marker=dict(color="crimson", size=12, symbol="diamond"), name="probe (independent)"))
fig.add_trace(go.Scatter(x=[0.0], y=[W_dep[i0]], mode="markers",
    marker=dict(color="gray", size=12, symbol="diamond"), name="probe (dependent)"))

xs = np.round(np.arange(-3.0, 3.001, 0.05), 2)
steps = []
for xv in xs:
    i = int(np.argmin(np.abs(x - xv)))
    steps.append(dict(method="restyle",
        args=[{"x": [[xv], [xv]], "y": [[W_ind[i]], [W_dep[i]]],
               "name": [f"probe x_0={xv:.2f}: W_ind={W_ind[i]:.2f}",
                        f"probe x_0={xv:.2f}: W_dep={W_dep[i]:.2f}"]},
              [2, 3]],
        label=f"{xv:.2f}"))
fig.update_layout(
    title="Vis 2 — W(y1,...,y4)(x): Ex. 3 basis (W = 72, Ex. 5) vs. dependent quartet (W = 0)",
    xaxis_title="x", yaxis_title="W(x)", template="plotly_white",
    yaxis=dict(range=[-5, 80]), height=620, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(xs - 0.0))),
        currentvalue={"prefix": "x_0 = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- Vis 3
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 3 — Third-order Euler–Cauchy IVP: three conditions, one curve (Sec. 3.1, Ex. 4)

Example 4 solves $x^3 y''' - 3x^2 y'' + 6xy' - 6y = 0$ ($x > 0$) via the
ansatz $y = x^m$, giving $m^3 - 6m^2 + 11m - 6 = (m-1)(m-2)(m-3) = 0$,
basis $x, x^2, x^3$, and general solution $y = c_1 x + c_2 x^2 + c_3 x^3$.
The default sliders $(c_1, c_2, c_3) = (2, 1, -1)$ reproduce the book's IVP
answer $y = 2x + x^2 - x^3$, selected by $y(1) = 2$, $y'(1) = 1$,
$y''(1) = -4$ (Thm. 2, Eq. 5 with $n = 3$): the static markers at $x_0 = 1$
ride on the curve — value and tangent slope. Uniqueness made geometric: $n$
initial data at $x_0$ pin down exactly one member of the $n$-parameter
family. The general solution stays valid across $x = 0$ even though the
standard form (divide by $x^3$) has discontinuous coefficients there."""))

CODE3 = IMPORTS + """
x = np.linspace(0.15, 2.0, 241)
B1, B2, B3 = x, x ** 2, x ** 3

fig = go.Figure()
for g in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1), (-1, 1, 0), (1, -1, -1)):
    fig.add_trace(go.Scatter(x=x, y=g[0] * B1 + g[1] * B2 + g[2] * B3,
        mode="lines", line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip"))
for b, col, nm in ((B1, "skyblue", "x"), (B2, "mediumseagreen", "x^2"),
                   (B3, "orange", "x^3")):
    fig.add_trace(go.Scatter(x=x, y=b, mode="lines", line=dict(color=col, width=1.5),
        name=nm + " (basis)", opacity=0.75))
ACTIVE3 = 9
fig.add_trace(go.Scatter(x=x, y=2 * B1 + B2 - B3, mode="lines",
    line=dict(color="crimson", width=3), name="y = 2x + x^2 - x^3 (Ex. 4 IVP)"))
fig.add_trace(go.Scatter(x=[1.0], y=[2.0], mode="markers",
    marker=dict(color="black", size=11), name="IVP point (1, 2)"))
fig.add_trace(go.Scatter(x=[1.0, 1.4], y=[2.0, 2.4], mode="lines",
    line=dict(color="black", width=1.5, dash="dot"),
    name="y'(1) = 1 (tangent)", hoverinfo="skip"))

cs3 = np.round(np.arange(-3.0, 3.01, 0.1), 1)
def vis3_steps(j, defaults):
    out = []
    for c in cs3:
        cc = list(defaults)
        cc[j] = float(c)
        y = np.round(cc[0] * B1 + cc[1] * B2 + cc[2] * B3, 4)
        out.append(dict(method="restyle",
            args=[{"y": [y],
                   "name": [f"y = {cc[0]:.1f} x {cc[1]:+.1f} x^2 {cc[2]:+.1f} x^3"]},
                  [ACTIVE3]],
            label=f"{c:.1f}"))
    return out

defaults3 = (2.0, 1.0, -1.0)
sliders3 = [dict(active=int(np.argmin(np.abs(cs3 - defaults3[j]))),
    currentvalue={"prefix": f"c_{j + 1} = "}, pad={"t": 40 + 55 * j},
    steps=vis3_steps(j, defaults3)) for j in range(3)]
fig.update_layout(
    title="Vis 3 — Euler–Cauchy x^3 y''' - 3x^2 y'' + 6xy' - 6y = 0 (Ex. 4); "
          "IVP y(1)=2, y'(1)=1, y''(1)=-4",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-14, 18]), height=820, margin=dict(b=240),
    sliders=sliders3)
fig.show()
"""

# ---------------------------------------------------------------- Vis 4
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 4 — Multiple roots and the λ-differentiation trick (Sec. 3.2, Ex. 3, Eqs. 9–10)

Example 3: $y^{(v)} - 3y^{(iv)} + 3y''' - y'' = 0$ has characteristic
polynomial $\\lambda^5 - 3\\lambda^4 + 3\\lambda^3 - \\lambda^2 =
\\lambda^2(\\lambda - 1)^3$ — a double root at $0$ and a **triple** root at
$1$ — with basis $1,\\ x,\\ e^x,\\ xe^x,\\ x^2 e^x$ (Eq. 7) and general
solution $y = c_1 + c_2 x + (c_3 + c_4 x + c_5 x^2)e^x$ (Eq. 8). The active
trace is $e^{\\lambda x}$ with $\\lambda$ a slider: as $\\lambda \\to 1$ it
hugs $e^x$, and the book's key idea says the $\\lambda$-derivatives
$\\partial_\\lambda^k e^{\\lambda x}\\big|_{\\lambda=1} = x^k e^x$ remain
solutions precisely because $(\\lambda - 1)^3$ and its first two
$\\lambda$-derivatives vanish there (Eqs. 9–10). A root of multiplicity $m$
is the limit of $m$ coinciding roots; differentiating the exponential family
with respect to $\\lambda$ manufactures the $x$-powers that restore linear
independence (the Vandermonde $V \\to 0$ as roots collide)."""))

CODE4 = IMPORTS + """
x = np.linspace(-1.0, 1.5, 241)
basis = [(np.ones_like(x), "1"), (x, "x"), (np.exp(x), "e^x"),
         (x * np.exp(x), "x e^x"), (x ** 2 * np.exp(x), "x^2 e^x")]
cols = ["goldenrod", "mediumseagreen", "orange", "orchid", "mediumpurple"]

fig = go.Figure()
for (b, nm), col in zip(basis, cols):
    fig.add_trace(go.Scatter(x=x, y=b, mode="lines",
        line=dict(color=col, width=1.5), name=nm + " (basis)", opacity=0.8))
ACTIVE4 = 5
fig.add_trace(go.Scatter(x=x, y=np.exp(x), mode="lines",
    line=dict(color="crimson", width=3), name="e^{lambda x} (active)"))

lams = np.round(np.arange(0.2, 1.801, 0.02), 2)
steps = []
for l in lams:
    tag = "TRIPLE ROOT lambda = 1" if abs(l - 1.0) < 1e-9 else "root family"
    steps.append(dict(method="restyle",
        args=[{"y": [np.round(np.exp(l * x), 4)],
               "name": [f"e^({l:.2f} x) — {tag}"]},
              [ACTIVE4]],
        label=f"{l:.2f}"))
fig.update_layout(
    title="Vis 4 — y^(5) - 3y^(4) + 3y''' - y'' = 0 (Ex. 3): "
          "lambda^2 (lambda - 1)^3 = 0",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-6, 16]), height=760, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(lams - 1.0))),
        currentvalue={"prefix": "lambda = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- Vis 5
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 5 — Simple complex roots: oscillation about an exponential (Sec. 3.2, Ex. 2, Fig. 73)

Example 2: the IVP $y''' - y'' + 100y' - 100y = 0$, $y(0) = 4$, $y'(0) = 11$,
$y''(0) = -299$ has characteristic equation
$\\lambda^3 - \\lambda^2 + 100\\lambda - 100 = (\\lambda - 1)(\\lambda^2 + 100) = 0$
— roots $1, \\pm 10i$ — and answer $y = e^x + 3\\cos 10x + \\sin 10x$
(Fig. 73). The active curve keeps the book's constants $c_1 = 1$, $A = 3$,
$B = 1$ and lets a slider sweep the root's imaginary part $v$ (oscillation
frequency): $y = e^x + 3\\cos vx + \\sin vx$. The real part $\\gamma = 1$ of
the complex pair sets the exponential growth envelope; $\\pm iv$ sets the
rotation frequency — complex roots are spirals in solution space. Static
traces: the centerline $e^x$ (dashed) and the default's envelope
$\\pm\\sqrt{10}\\,e^x$."""))

CODE5 = IMPORTS + """
x = np.linspace(0.0, 1.2, 241)
center = np.exp(x)
env = np.sqrt(10.0) * center

fig = go.Figure()
fig.add_trace(go.Scatter(x=x, y=center, mode="lines",
    line=dict(color="black", width=2, dash="dash"),
    name="centerline e^x (root lambda = 1)"))
fig.add_trace(go.Scatter(x=x, y=env, mode="lines", line=dict(color="gray", width=1),
    name="+sqrt(10) e^x (default envelope)"))
fig.add_trace(go.Scatter(x=x, y=-env, mode="lines", line=dict(color="gray", width=1),
    showlegend=False, hoverinfo="skip"))
ACTIVE5 = 3
fig.add_trace(go.Scatter(x=x, y=center + 3 * np.cos(10 * x) + np.sin(10 * x),
    mode="lines", line=dict(color="crimson", width=3),
    name="y = e^x + 3 cos(10x) + sin(10x) (Ex. 2)"))

vs = np.round(np.arange(2.0, 20.01, 0.5), 1)
steps = [dict(method="restyle",
    args=[{"y": [np.round(center + 3 * np.cos(v * x) + np.sin(v * x), 4)],
           "name": [f"y = e^x + 3 cos({v:.1f}x) + sin({v:.1f}x)"]},
          [ACTIVE5]],
    label=f"{v:.1f}") for v in vs]
fig.update_layout(
    title="Vis 5 — y''' - y'' + 100y' - 100y = 0 (Ex. 2): roots 1, +/-10i; "
          "sweep the root's imaginary part v",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-12, 12]), height=700, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(vs - 10.0))),
        currentvalue={"prefix": "v = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- Vis 6
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 6 — The Modification Rule: resonance forces $x^3$ (Sec. 3.3, Ex. 1, Fig. 74)

Example 1: the IVP $y''' + 3y'' + 3y' + y = 30e^{-x}$, $y(0) = 3$,
$y'(0) = -3$, $y''(0) = -47$ has characteristic equation
$(\\lambda + 1)^3 = 0$ — a **triple** root — so
$y_h = (c_1 + c_2 x + c_3 x^2)e^{-x}$. The naive trial $Ce^{-x}$ fails
($-C + 3C - 3C + C = 0 \\neq 30$), and so do $Cxe^{-x}$ and $Cx^2e^{-x}$:
the Modification Rule climbs to $y_p = Cx^3 e^{-x}$ with $C = 5$. The active
curve is $y = (3 + c_3 x^2)e^{-x} + 5x^3 e^{-x}$ ($c_1 = 3$, $c_2 = 0$ fixed
by the IVP); the default $c_3 = -25$ reproduces the printed answer
$y = (3 - 25x^2)e^{-x} + 5x^3 e^{-x}$. Static dashed trace: the particular
solution $y_p$. When the forcing exponent resonates with a root of
multiplicity $m$, $y_p$ is forced up by $x^m$ — here three homogeneous
solutions stand in the way, so $y_p$ carries $x^3$."""))

CODE6 = IMPORTS + """
x = np.linspace(0.0, 8.0, 241)
Em = np.exp(-x)
yp = 5 * x ** 3 * Em

fig = go.Figure()
fig.add_trace(go.Scatter(x=x, y=yp, mode="lines",
    line=dict(color="mediumpurple", width=2, dash="dash"),
    name="y_p = 5 x^3 e^{-x} (Modification Rule, k = 3)"))
fig.add_trace(go.Scatter(x=x, y=(3 - 25 * x ** 2) * Em, mode="lines",
    line=dict(color="lightgray", width=1), showlegend=False, hoverinfo="skip"))
ACTIVE6 = 2
fig.add_trace(go.Scatter(x=x, y=(3 - 25 * x ** 2) * Em + yp, mode="lines",
    line=dict(color="crimson", width=3),
    name="y = (3 - 25x^2) e^{-x} + 5x^3 e^{-x} (Ex. 1)"))

c3s = np.round(np.arange(-30.0, 5.01, 0.5), 1)
steps = [dict(method="restyle",
    args=[{"y": [np.round((3 + c * x ** 2) * Em + yp, 4)],
           "name": [f"y = (3 {c:+.1f} x^2) e^-x + 5x^3 e^-x"]},
          [ACTIVE6]],
    label=f"{c:.1f}") for c in c3s]
fig.update_layout(
    title="Vis 6 — y''' + 3y'' + 3y' + y = 30 e^{-x} (Ex. 1): triple root "
          "lambda = -1 forces y_p = 5 x^3 e^{-x}",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-11, 6]), height=700, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(c3s - (-25.0)))),
        currentvalue={"prefix": "c_3 = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- Vis 7
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 7 — Variation of parameters: $y_p$ from Wronskian ratios (Sec. 3.3, Ex. 2, Fig. 75)

Example 2 solves the nonhomogeneous Euler–Cauchy equation
$x^3 y''' - 3x^2 y'' + 6xy' - 6y = x^4 \\ln x$ ($x > 0$). Standard form gives
$r(x) = x \\ln x$; the basis $x, x^2, x^3$ has Wronskian $W = 2x^3$ and
column-replaced determinants $W_1 = x^4$, $W_2 = -2x^3$, $W_3 = x^2$, so the
quotients in Eq. (7) are $W_1/W = x/2$, $W_2/W = -1$, $W_3/W = 1/(2x)$, and
integration yields $y_p = \\frac{1}{6}x^4\\left(\\ln x - \\frac{11}{6}\\right)$
— flat at $x \\to 0^+$ (since $x^4 \\ln x \\to 0$), a minimum at
$x = e^{19/12} \\approx 4.85$, then rapid $x^4$ growth. The active trace is
$\\alpha \\cdot y_p$: by linearity, scaling the load scales $y_p$ exactly.
Undetermined coefficients could never have produced the $\\ln x$ term."""))

CODE7 = IMPORTS + """
x = np.linspace(0.05, 7.0, 241)
yp = (x ** 4 / 6.0) * (np.log(x) - 11.0 / 6.0)

fig = go.Figure()
for b, col, nm in ((x, "skyblue", "x (basis)"), (x ** 2, "mediumseagreen", "x^2 (basis)"),
                   (x ** 3, "orange", "x^3 (basis)")):
    fig.add_trace(go.Scatter(x=x, y=b, mode="lines", line=dict(color=col, width=1),
        name=nm, opacity=0.5))
fig.add_trace(go.Scatter(x=x, y=yp, mode="lines",
    line=dict(color="gray", width=1.5, dash="dash"), name="y_p (alpha = 1)"))
ACTIVE7 = 4
fig.add_trace(go.Scatter(x=x, y=yp, mode="lines",
    line=dict(color="crimson", width=3), name="alpha * y_p (active)"))

alphas = np.round(np.arange(-2.0, 2.001, 0.05), 2)
steps = [dict(method="restyle",
    args=[{"y": [np.round(a * yp, 4)], "name": [f"alpha = {a:.2f}"]},
          [ACTIVE7]],
    label=f"{a:.2f}") for a in alphas]
fig.update_layout(
    title="Vis 7 — x^3 y''' - 3x^2 y'' + 6xy' - 6y = x^4 ln x (Ex. 2): "
          "y_p = (1/6) x^4 (ln x - 11/6)",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    yaxis=dict(range=[-80, 160]), height=700, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(alphas - 1.0))),
        currentvalue={"prefix": "alpha = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- Vis 8
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 8 — Elastic beams: the fourth-order ODE of structural bending (Sec. 3.3, Ex. 3, Eqs. 8–9, Figs. 76–77)

Elasticity theory gives $M(x) = EI\\,y''(x)$ and $M''(x) = f(x)$, hence the
beam equation $EI\\,y^{(iv)} = f(x)$ (Eq. 8). For a simply supported beam
(Fig. 77A: $y = y'' = 0$ at $x = 0$ and $x = L$) under uniform load
$f(x) = f_0$, Eq. (9) with $k = f_0/EI$ integrates four times to
$y = \\frac{f_0}{24EI}\\left(x^4 - 2Lx^3 + L^3 x\\right)$ — symmetric about
$x = L/2$, maximum deflection $\\frac{5 f_0 L^4}{384\\,EI}$ at midspan. With
$f_0/EI = 1$ fixed, the slider sweeps the span $L$: doubling the span sags
the beam $16\\times$ under the same load — why bridges are stiffer than
girders. The four boundary conditions (two per end) pick exactly one member
of the four-constant family (Thm. 2 again)."""))

CODE8 = IMPORTS + """
def beam(L):
    xs = np.linspace(0.0, L, 241)
    return xs, (xs ** 4 - 2 * L * xs ** 3 + L ** 3 * xs) / 24.0

fig = go.Figure()
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[0.0, -0.5], mode="lines",
    line=dict(color="black", width=3), name="supports (y = y'' = 0)",
    hoverinfo="skip"))
xs0, ys0 = beam(2.0)
ACTIVE8 = 1
fig.add_trace(go.Scatter(x=xs0, y=ys0, mode="lines", line=dict(color="crimson", width=3),
    name="y = (x^4 - 2 L x^3 + L^3 x) / 24  (f0/EI = 1)"))
fig.add_trace(go.Scatter(x=[2.0, 2.0], y=[0.0, -0.5], mode="lines",
    line=dict(color="black", width=2), showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[1.0], y=[5 * 2 ** 4 / 384.0], mode="markers",
    marker=dict(color="mediumpurple", size=13, symbol="diamond"),
    name="midspan max = 5 L^4 / 384"))

Ls = np.round(np.arange(1.0, 4.001, 0.05), 2)
steps = []
for L in Ls:
    xs, ys = beam(L)
    steps.append(dict(method="restyle",
        args=[{"x": [xs, [0.0, L], [L / 2]],
               "y": [ys, [0.0, -0.5], [5 * L ** 4 / 384.0]],
               "name": [f"L = {L:.2f}:  max = 5 L^4 / 384 = {5 * L ** 4 / 384:.3f}",
                        "right support",
                        f"midspan max = {5 * L ** 4 / 384:.3f}"]},
              [1, 2, 3]],
        label=f"{L:.2f}"))
fig.update_layout(
    title="Vis 8 — simply supported beam, uniform load: EI y'''' = f0 (Ex. 3); "
          "y = (x^4 - 2Lx^3 + L^3 x) / 24",
    xaxis_title="x (beam span)", yaxis_title="deflection y (downward positive)",
    template="plotly_white", yaxis=dict(range=[-0.6, 3.6]),
    height=700, margin=dict(b=120),
    sliders=[dict(active=int(np.argmin(np.abs(Ls - 2.0))),
        currentvalue={"prefix": "L = "}, pad={"t": 60}, steps=steps)])
fig.show()
"""

# ---------------------------------------------------------------- outro
cells.append(nbf.v4.new_markdown_cell(
"""## Where to go next

Each panel isolates one idea from Chapter 3: the fourth-order
solution-space fan and its Wronskian (Vis 1–2), the geometry of $n$ initial
conditions on an Euler–Cauchy IVP (Vis 3), multiple roots and the
$\\lambda$-differentiation trick (Vis 4), complex roots as spirals (Vis 5),
the Modification Rule under resonant forcing (Vis 6), variation of
parameters (Vis 7), and the fourth-order elastic-beam equation (Vis 8).
Suggested exercises: verify Ex. 5's $W = 72$ by hand from the Vandermonde
product of the roots $\\pm 1, \\pm 2$ against Vis 1's basis; substitute
$x^k e^x$ into Vis 4's ODE to confirm Ex. 3's basis; differentiate
Vis 6's $y_p = 5x^3 e^{-x}$ to check $y_p''' + 3y_p'' + 3y_p' + y_p =
30e^{-x}$; and reproduce Vis 8's midspan deflection
$\\frac{5 f_0 L^4}{384\\,EI}$ by integrating Eq. (9) four times.

Open this notebook in Google Colab via the badge in the theory note
`theory_notes/ch03.md` (or `colab_sandbox/ch03_sandbox.ipynb`): everything
runs client-side, zero local compute."""))

# ---------------------------------------------------------------- assemble
nb.cells = [
    cells[0],                                        # intro markdown
    cells[1], nbf.v4.new_code_cell(CODE1),           # Vis 1
    cells[2], nbf.v4.new_code_cell(CODE2),           # Vis 2
    cells[3], nbf.v4.new_code_cell(CODE3),           # Vis 3
    cells[4], nbf.v4.new_code_cell(CODE4),           # Vis 4
    cells[5], nbf.v4.new_code_cell(CODE5),           # Vis 5
    cells[6], nbf.v4.new_code_cell(CODE6),           # Vis 6
    cells[7], nbf.v4.new_code_cell(CODE7),           # Vis 7
    cells[8], nbf.v4.new_code_cell(CODE8),           # Vis 8
    cells[9],                                        # closing markdown
]
nb.metadata.kernelspec = {"name": "python3", "display_name": "Python 3",
                          "language": "python"}
nb.metadata.language_info = {"name": "python"}

out = sys.argv[1] if len(sys.argv) > 1 else "ch03_visual.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")