#!/usr/bin/env python3
"""Deterministic builder for ch01_visual.ipynb (kreyszig-visual-lab, Chapter 1).

Usage: python build_notebook.py [output_path]
Writes the notebook via nbformat; the notebook is always produced by running
this script (provenance: script mtime >= notebook mtime).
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
    "# fig.show() — zero ipywidgets, zero iframe re-creation on Colab.\n"
    "try:\n"
    "    import google.colab  # noqa: F401  (only present on Colab)\n"
    "except ImportError:\n"
    "    pio.renderers.default = 'plotly_mimetype'\n"
)

# ---------------------------------------------------------------- intro
cells.append(nbf.v4.new_markdown_cell(
"""# Kreyzig Chapter 1 — Introductory ODEs: Interactive Visual Lab

An ordinary differential equation relates a function to its derivatives; a
first-order ODE such as $y' = ky$ or $y' = y + x$ does not pin down a single
solution but a whole **family** of them, and one initial condition selects a
single member of that family. Every panel below uses native client-side Plotly
sliders (`restyle` on the active trace only) so dragging a slider updates
instantly in Google Colab with zero Python round-trips and zero flickering."""))

# ---------------------------------------------------------------- Vis 1
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 1 — Integral curves of $y' = \\cos x$ (Fig. 3)

The antiderivative family $y = \\sin x + c$: every vertical shift of $\\sin x$
solves the same ODE, so a first-order ODE defines a *family* of integral
curves and one initial condition picks one member. Faint gray curves are
siblings $c \\in \\{-3,-2,-1,1,2,3\\}$; the bold red curve is the selected $c$
and the open circle marks $(0, c)$.

**Slider:** `c` — integral constant, $-4.0$ to $4.0$, step $0.1$, default $0.0$."""))

CODE1 = IMPORTS + """
x = np.linspace(-2 * np.pi, 2 * np.pi, 500)
c_values = np.round(np.arange(-4.0, 4.1, 0.1), 1)

fig = go.Figure()
# 1. Add static sibling curves once (traces 0..5)
for cs in (-3, -2, -1, 1, 2, 3):
    fig.add_trace(go.Scatter(
        x=x, y=np.sin(x) + cs, mode="lines",
        line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))

# 2. Add active curve & marker (traces 6 and 7)
fig.add_trace(go.Scatter(
    x=x, y=np.sin(x), mode="lines",
    line=dict(color="crimson", width=3),
    name="y = sin x + 0.0",
))
fig.add_trace(go.Scatter(
    x=[0.0], y=[0.0], mode="markers",
    marker=dict(color="crimson", size=10, symbol="circle-open", line=dict(width=2)),
    showlegend=False, hoverinfo="skip",
))

# 3. Client-side slider steps restyling only traces 6 & 7
steps = [
    dict(
        method="restyle",
        args=[
            {"y": [np.sin(x) + c, [c]], "name": [f"y = sin x + {c:.1f}", ""]},
            [6, 7],
        ],
        label=f"{c:.1f}",
    )
    for c in c_values
]

fig.update_layout(
    title="Integral curves of y' = cos x (family y = sin x + c)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[-2 * np.pi - 0.2, 2 * np.pi + 0.2],
    yaxis_range=[-4.5, 4.5],
    template="plotly_white",
    sliders=[dict(active=40, currentvalue={"prefix": "c = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 2
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 2 — Exponential growth and decay $y' = ky$ (Figs. 4A/4B, 5)

Separating variables, $dy/y = k\\,dt$ gives the family $y = c\\,e^{kt}$: growth
for $k > 0$ (Malthus's law) and decay for $k < 0$. The bold blue curve is
$y = 1.0\\,e^{kt}$ at the selected $k$; faint gray siblings sweep
$c \\in \\{0.25, 0.5, 0.75, 1.5, 2.0, 2.5\\}$ at that $k$. The chapter's decay IVP
$y' = -k_0 y$, $y(0) = 0.5$ uses a **fixed** positive decay rate $k_0 = 0.5$
(dashed green) with an RK4 numerical solution overlaid as markers. The $y$-axis
is clipped to $[-0.5, 6.0]$ so fast growth never squashes the plot.

**Slider:** `k` (growth/decay rate): $-3.0$ to $3.0$, step $0.2$, default $0.2$."""))

CODE2 = IMPORTS + """
t = np.linspace(0.0, 6.0, 300)
k0 = 0.5
h = 0.05
n = int(6.0 / h)
tn = np.arange(n + 1) * h
yn = np.empty(n + 1)
yn[0] = 0.5
for i in range(n):
    y_i = yn[i]
    k1 = -k0 * y_i
    k2 = -k0 * (y_i + 0.5 * h * k1)
    k3 = -k0 * (y_i + 0.5 * h * k2)
    k4 = -k0 * (y_i + h * k3)
    yn[i + 1] = y_i + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

c_siblings = (0.25, 0.5, 0.75, 1.5, 2.0, 2.5)
k_values = np.round(np.arange(-3.0, 3.1, 0.2), 1)
active_idx = int(np.argmin(np.abs(k_values - 0.2)))
k_init = k_values[active_idx]

fig = go.Figure()
# Static reference curves (traces 0 and 1)
fig.add_trace(go.Scatter(
    x=t, y=0.5 * np.exp(-k0 * t), mode="lines",
    line=dict(color="green", width=2, dash="dash"),
    name="IVP y = 0.5 e^(-0.5 t), fixed k0 = 0.5",
))
fig.add_trace(go.Scatter(
    x=tn[::10], y=yn[::10], mode="markers",
    marker=dict(color="seagreen", size=6),
    name="RK4 numerical (h = 0.05)",
))

# Dynamic sibling + primary curves (traces 2..8)
for cs in c_siblings:
    fig.add_trace(go.Scatter(
        x=t, y=cs * np.exp(k_init * t), mode="lines",
        line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))
fig.add_trace(go.Scatter(
    x=t, y=1.0 * np.exp(k_init * t), mode="lines",
    line=dict(color="royalblue", width=3),
    name=f"y = 1.0 e^({k_init:.1f} t)",
))

steps = []
for k in k_values:
    ys = [cs * np.exp(k * t) for cs in c_siblings] + [1.0 * np.exp(k * t)]
    names = [""] * len(c_siblings) + [f"y = 1.0 e^({k:.1f} t)"]
    steps.append(dict(
        method="restyle",
        args=[{"y": ys, "name": names}, [2, 3, 4, 5, 6, 7, 8]],
        label=f"{k:.1f}",
    ))

fig.update_layout(
    title="y' = ky: family y = c e^(kt) and the decay IVP",
    xaxis_title="t", yaxis_title="y",
    xaxis_range=[0, 6], yaxis_range=[-0.5, 6.0],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "k = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 3
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 3 — Direction field and Euler polygon for $y' = y + x$ (Fig. 7, Table 1.1)

The chapter's Euler-method example, Eq. (2): $y' = y + x$. The gray segments
form the direction field; the blue polygon is the Euler approximation
$y_{n+1} = y_n + h\\,f(x_n, y_n)$ from $y(0) = 0$ on $0 \\le x \\le 1$; the
dashed red curve is the exact solution $y = e^x - x - 1$. With $h = 0.2$ the
Euler value at $x = 1$ has error $\\approx 0.230$ (Table 1.1) — slide `h`
smaller to watch the polygon hug the exact curve.

**Slider:** `h` (step size): $0.5, 0.25, 0.2, 0.1, 0.05, 0.02$, default $0.2$."""))

CODE3 = IMPORTS + """
gx = np.linspace(-0.25, 1.25, 15)
gy = np.linspace(-0.5, 2.75, 15)
X, Y = np.meshgrid(gx, gy)
F = Y + X
L = np.sqrt(1.0 + F ** 2)
dx = 0.10 / L
dy = F * 0.10 / L
seg_x, seg_y = [], []
for i in range(X.shape[0]):
    for j in range(X.shape[1]):
        seg_x += [X[i, j] - dx[i, j], X[i, j] + dx[i, j], None]
        seg_y += [Y[i, j] - dy[i, j], Y[i, j] + dy[i, j], None]

xex = np.linspace(0.0, 1.0, 200)
y_exact_end = np.exp(1.0) - 2.0

def euler_poly(h):
    n = int(round(1.0 / h))
    xe, ye = [0.0], [0.0]
    for _ in range(n):
        xe.append(xe[-1] + h)
        ye.append(ye[-1] + h * (ye[-1] + xe[-2]))
    return xe, ye, abs(ye[-1] - y_exact_end)

h_values = [0.5, 0.25, 0.2, 0.1, 0.05, 0.02]
active_idx = h_values.index(0.2)
xe0, ye0, err0 = euler_poly(0.2)

fig = go.Figure()
# Static direction field + exact curve (traces 0 and 1)
fig.add_trace(go.Scatter(
    x=seg_x, y=seg_y, mode="lines",
    line=dict(color="lightgray", width=1.5),
    showlegend=False, hoverinfo="skip",
))
fig.add_trace(go.Scatter(
    x=xex, y=np.exp(xex) - xex - 1.0, mode="lines",
    line=dict(color="crimson", width=2, dash="dash"),
    name="exact y = e^x - x - 1",
))
# Active Euler polygon (trace 2)
fig.add_trace(go.Scatter(
    x=xe0, y=ye0, mode="lines+markers",
    line=dict(color="royalblue", width=2),
    marker=dict(color="royalblue", size=6),
    name=f"Euler (h=0.20, err={err0:.3f})",
))

steps = []
for h in h_values:
    xe, ye, err = euler_poly(h)
    steps.append(dict(
        method="restyle",
        args=[{"x": [xe], "y": [ye], "name": [f"Euler (h={h:.2f}, err={err:.3f})"]}, [2]],
        label=f"{h:.2f}",
    ))

fig.update_layout(
    title="y' = y + x: direction field and Euler polygon",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[-0.3, 1.3], yaxis_range=[-0.6, 2.6],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "h = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 4
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 4 — Mixing tank (Fig. 11)

Brine with $50$ g/L enters a $100\\ \\mathrm{m}^3$ tank at $1\\ \\mathrm{m}^3$/min
while the mixture leaves at the same rate, so the salt mass $y(t)$ satisfies
$y' = 50 - 0.01 y = -0.01 (y - 5000)$ with $y(0) = y_0$, solved by
$y(t) = 5000 - (5000 - y_0)\\,e^{-0.01 t}$ (Eqs. (4)–(5)). Every trajectory
approaches the saturation value $5000$ g (dashed green line).

**Slider:** `y0` (initial grams of salt): $0$ to $2000$, step $100$, default $100$."""))

CODE4 = IMPORTS + """
t = np.linspace(0.0, 1000.0, 300)
y0_values = list(range(0, 2001, 100))
active_idx = y0_values.index(100)

fig = go.Figure()
# Static saturation line (trace 0)
fig.add_trace(go.Scatter(
    x=[0.0, 1000.0], y=[5000.0, 5000.0], mode="lines",
    line=dict(color="green", width=2, dash="dash"),
    name="saturation 5000 g",
))
# Active trajectory (trace 1)
fig.add_trace(go.Scatter(
    x=t, y=5000.0 - (5000.0 - 100) * np.exp(-0.01 * t), mode="lines",
    line=dict(color="royalblue", width=3),
    name="y(0) = 100 g",
))

steps = [
    dict(
        method="restyle",
        args=[{"y": [5000.0 - (5000.0 - y0) * np.exp(-0.01 * t)],
               "name": [f"y(0) = {y0} g"]}, [1]],
        label=f"{y0}",
    )
    for y0 in y0_values
]

fig.update_layout(
    title="Mixing tank: y' = 50 - 0.01 y (approach to 5000 g)",
    xaxis_title="t (min)", yaxis_title="y (g)",
    xaxis_range=[0, 1000], yaxis_range=[0, 5600],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "y0 = ", "suffix": " g"},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 5
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 5 — Level sets of the potential $u = \\cos y \\cosh x + x$ (Fig. 17, Ex. 2)

The exact ODE $(\\cos y \\cosh x + 1)\\,dx - \\sin y \\cosh x\\,dy = 0$ has
potential $u(x, y) = \\cos y \\cosh x + x$; its solution curves are the level
sets $u = c$. The faint gray curves are a spread of levels; the bold crimson
`Contour` trace highlights the selected level $u = c$, and the open circle
marks the IVP point $(1, 2)$ where $c = \\cos 2 \\cosh 1 + 1 \\approx 0.358$.

**Slider:** `c` (potential level): includes exact $0.358$ default."""))

CODE5 = IMPORTS + """
x = np.linspace(0.0, 3.0, 220)
y = np.linspace(0.0, 2.5, 180)
X, Y = np.meshgrid(x, y)
U = np.cos(Y) * np.cosh(X) + X

c_values = [0.0, 0.1, 0.2, 0.3, 0.358, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0]
active_idx = c_values.index(0.358)

fig = go.Figure()
# Static background contours + IVP point (traces 0 and 1)
fig.add_trace(go.Contour(
    x=x, y=y, z=U,
    contours=dict(start=-4.0, end=12.0, size=1.0, coloring="lines"),
    colorscale=[[0.0, "#d9d9d9"], [1.0, "#a6a6a6"]],
    showscale=False, showlegend=False,
    line=dict(width=1), hoverinfo="skip",
))
fig.add_trace(go.Scatter(
    x=[1.0], y=[2.0], mode="markers",
    marker=dict(color="black", size=10, symbol="circle-open", line=dict(width=2)),
    showlegend=False, hoverinfo="skip",
))
# Active contour (trace 2)
fig.add_trace(go.Contour(
    x=x, y=y, z=U,
    contours=dict(start=0.358, end=0.358, size=1.0, coloring="lines"),
    showscale=False, showlegend=False,
    line=dict(color="crimson", width=4), hoverinfo="skip",
))

steps = [
    dict(
        method="restyle",
        args=[{"contours.start": [c], "contours.end": [c]}, [2]],
        label=f"{c:.3f}",
    )
    for c in c_values
]

fig.update_layout(
    title="Level sets of u = cos(y) cosh(x) + x (IVP at (1, 2), c ~ 0.358)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[0, 3], yaxis_range=[0, 2.5],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "c = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 6
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 6 — Logistic growth $y' = Ay - By^2$ (Fig. 21)

With $A = 4$, $B = 1$ the logistic equation $y' = 4y - y^2$ has the exact
solution $y = \\left(c_1 e^{-A t} + B/A\\right)^{-1}$ with $c_1 = 1/y_0 - B/A$.
The carrying capacity $A/B = 4$ is a **stable** equilibrium (green dashed
line) and $y = 0$ is **unstable** (gray dashed line): solutions with
$y_0 < 4$ rise in an S-curve toward $4$, solutions with $y_0 > 4$ decline
toward $4$. Faint gray siblings sweep $y_0$, and the $y$-axis is pinned to
$[0, 8]$ to match Kreyzig Fig. 21.

**Slider:** `y0` (initial population): $0.2$ to $8.0$, step $0.2$, default $1.0$."""))

CODE6 = IMPORTS + """
t = np.linspace(0.0, 4.0, 250)
def logistic(y0v):
    c1 = 1.0 / y0v - 0.25
    return 1.0 / (c1 * np.exp(-4.0 * t) + 0.25)

siblings = (0.4, 2.0, 3.0, 5.0, 7.0)
y0_values = np.round(np.arange(0.2, 8.1, 0.2), 1)
active_idx = int(np.argmin(np.abs(y0_values - 1.0)))

fig = go.Figure()
# Static sibling curves (traces 0..4) + equilibria (traces 5, 6)
for ys in siblings:
    fig.add_trace(go.Scatter(
        x=t, y=logistic(ys), mode="lines",
        line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))
fig.add_trace(go.Scatter(
    x=[0.0, 4.0], y=[4.0, 4.0], mode="lines",
    line=dict(color="green", width=2, dash="dash"),
    name="carrying capacity A/B = 4 (stable)",
))
fig.add_trace(go.Scatter(
    x=[0.0, 4.0], y=[0.0, 0.0], mode="lines",
    line=dict(color="gray", width=2, dash="dash"),
    name="y = 0 (unstable)",
))
# Active logistic curve (trace 7)
fig.add_trace(go.Scatter(
    x=t, y=logistic(1.0), mode="lines",
    line=dict(color="royalblue", width=3),
    name="y(0) = 1.0",
))

steps = [
    dict(
        method="restyle",
        args=[{"y": [logistic(y0)], "name": [f"y(0) = {y0:.1f}"]}, [7]],
        label=f"{y0:.1f}",
    )
    for y0 in y0_values
]

fig.update_layout(
    title="Logistic model y' = 4y - y^2 (Fig. 21)",
    xaxis_title="t", yaxis_title="y",
    xaxis_range=[0, 4], yaxis_range=[0, 8],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "y0 = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 7
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 7 — Orthogonal trajectories of confocal conics (Fig. 24)

The ellipse family $\\tfrac{1}{2}x^2 + y^2 = c$ satisfies $y' = -x/(2y)$;
orthogonality requires $y'_{\\perp} = 2y/x$, whose integral curves are the
parabolas $y = \\pm k x^2$ (Eq. (3)). Faint gray ellipses show the whole
family, the bold blue ellipse is the selected parameter $c$, and the crimson
parabolas ($k = 0.5$) are the orthogonal trajectory pair. Every intersection
is a right angle.

**Slider:** `c` (ellipse parameter): $0.5$ to $8.0$, step $0.5$, default $2.0$."""))

CODE7 = IMPORTS + """
th = np.linspace(0.0, 2 * np.pi, 300)
x = np.linspace(-6.0, 6.0, 300)
c_siblings = (0.5, 1.0, 2.0, 4.0, 6.0, 8.0)
c_values = np.round(np.arange(0.5, 8.1, 0.5), 1)
active_idx = int(np.argmin(np.abs(c_values - 2.0)))

fig = go.Figure()
# Static ellipse family (traces 0..5) + orthogonal parabolas (traces 6, 7)
for cc in c_siblings:
    fig.add_trace(go.Scatter(
        x=np.sqrt(2 * cc) * np.cos(th), y=np.sqrt(cc) * np.sin(th),
        mode="lines", line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))
fig.add_trace(go.Scatter(
    x=x, y=0.5 * x ** 2, mode="lines",
    line=dict(color="crimson", width=2),
    name="y = 0.5 x^2",
))
fig.add_trace(go.Scatter(
    x=x, y=-0.5 * x ** 2, mode="lines",
    line=dict(color="crimson", width=2, dash="dash"),
    name="y = -0.5 x^2",
))
# Active ellipse (trace 8)
fig.add_trace(go.Scatter(
    x=np.sqrt(4.0) * np.cos(th), y=np.sqrt(2.0) * np.sin(th),
    mode="lines", line=dict(color="royalblue", width=3),
    name="x^2/2 + y^2 = 2.0",
))

steps = [
    dict(
        method="restyle",
        args=[
            {"x": [np.sqrt(2 * c) * np.cos(th)],
             "y": [np.sqrt(c) * np.sin(th)],
             "name": [f"x^2/2 + y^2 = {c:.1f}"]},
            [8],
        ],
        label=f"{c:.1f}",
    )
    for c in c_values
]

fig.update_layout(
    title="Orthogonal trajectories of x^2/2 + y^2 = c (Fig. 24)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[-6, 6], yaxis_range=[-4, 4],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "c = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- closing
cells.append(nbf.v4.new_markdown_cell(
"""## Where to go next

Each panel above isolates one idea from Chapter 1: families versus individual
solutions (Vis 1–2), geometry and numerics (Vis 3), modeling (Vis 4), exact
equations and potentials (Vis 5), population dynamics (Vis 6), and orthogonal
families (Vis 7). Section 1.7 (existence and uniqueness) is deliberately
comment-only here: the printed Example 2 solution branch is OCR-garbled in
the source and cannot be verified. Suggested exercises: reproduce Table 1.1
by hand with Vis 3, verify the separation-of-variables solution in Vis 2
against the RK4 markers, and confirm orthogonality in Vis 7 by measuring the
angle between an ellipse and a parabola at an intersection point."""))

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
    cells[8],                                        # closing markdown
]
nb.metadata.kernelspec = {"name": "python3", "display_name": "Python 3",
                          "language": "python"}
nb.metadata.language_info = {"name": "python"}

out = sys.argv[1] if len(sys.argv) > 1 else "ch01_visual.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
