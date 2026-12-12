#!/usr/bin/env python3
"""Deterministic builder for ch04_visual.ipynb (kreyszig-visual-lab, Chapter 4).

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
    "from plotly.subplots import make_subplots\n"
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
"""# Kreyszig Chapter 4 — Systems of ODEs, Phase Plane, Qualitative Methods: Interactive Visual Lab

Chapter 4 lifts the single-ODE machinery of Chapters 2–3 into **systems**.
Applications dictate systems directly (two circulating mixing tanks, a
two-loop circuit — Sec. 4.1), or an $n$ th-order ODE is *converted* into a
first-order system via $y_1 = y,\\; y_2 = y',\\, \\ldots$ (Theorem 1). The
ansatz $\\mathbf{y} = \\mathbf{x}\\,e^{\\lambda t}$ turns
$\\mathbf{y}' = A\\mathbf{y}$ into the eigenvalue problem
$A\\mathbf{x} = \\lambda\\mathbf{x}$ (Sec. 4.3), and Poincaré's **phase plane
method** reads the qualitative fate of every solution — nodes, saddles,
centers, spirals, stability — off the portrait *without solving anything*
(Secs. 4.3–4.4). Section 4.5 linearizes nonlinear systems near critical
points (the pendulum, Lotka–Volterra), and Sec. 4.6 solves
$\\mathbf{y}' = A\\mathbf{y} + \\mathbf{g}$ as $\\mathbf{y} =
\\mathbf{y}^{(h)} + \\mathbf{y}^{(p)}$. Every panel below uses native
client-side Plotly sliders (`restyle` on the active trace only) so dragging
updates instantly in Google Colab with zero Python round-trips.
"""))

# ---------------------------------------------------------------- Vis 1
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 1 — The $2\\times2$ matrix as a linear map of the plane (Sec. 4.0, Eqs. 7, 9, 10, 15)

The linear system $\\mathbf{y}' = A\\mathbf{y}$ (Eq. 7) makes $A$ a geometric
*action* on the plane: the gray ghost is the pre-image (unit square and unit
circle), the crimson figure is its image under $A$. The dashed blue rays are
the **eigendirections** (present when the eigenvalues are real) — precisely
the directions in which a solution $\\mathbf{y} = c\\,\\mathbf{x}^{(i)}
e^{\\lambda_i t}$ can travel (Eq. 17). Drag the slider and watch
$\\det A = a_{11}a_{22} - a_{12}a_{21}$ in the readout: $|\\det A|$ is exactly
the **area-scaling factor** of the square, and sliding toward $\\det A = 0$
collapses the parallelogram onto a line — the singular case where $A^{-1}$
fails to exist (Eq. 9). The slider walks a path through the matrix entries:
an $a_{11}$ sweep, then an $a_{22}$ sweep (the other entries held at
Example 1's values), then special matrices (identity, dilation, shear,
swap, 45° rotation, a singular matrix), ending back home at Example 1's
$A = \\begin{pmatrix} -4.0 & 4.0 \\\\ -1.6 & 1.2 \\end{pmatrix}$, whose
eigendirections carry $\\lambda_1 = -2.0$ and $\\lambda_2 = -0.8$.

**Slider:** matrix path — $a_{11}$ and $a_{22}$ sweeps ($-4.0$ to $4.0$,
step $1.0$) plus 7 special matrices; default = Example 1's matrix."""))

CODE1 = IMPORTS + """
# Pre-images: unit square boundary + unit circle (static ghosts)
theta = np.linspace(0.0, 2.0 * np.pi, 121)
circ_x, circ_y = np.cos(theta), np.sin(theta)
sq_x = np.array([-1.0, 1.0, 1.0, -1.0, -1.0])
sq_y = np.array([-1.0, -1.0, 1.0, 1.0, -1.0])

A_ex1 = (-4.0, 4.0, -1.6, 1.2)

def img(A, xs, ys):
    a11, a12, a21, a22 = A
    return a11 * xs + a12 * ys, a21 * xs + a22 * ys

def eig(A):
    a11, a12, a21, a22 = A
    p = a11 + a22
    q = a11 * a22 - a12 * a21
    disc = p * p - 4.0 * q
    if disc >= 0.0:
        r = np.sqrt(disc)
        return q, disc, (p + r) / 2.0, (p - r) / 2.0, True
    return q, disc, p / 2.0, np.sqrt(-disc) / 2.0, False

def ray(A, lam):
    # Eigenvector direction for real lam: (a11 - lam) x1 + a12 x2 = 0
    a11, a12, a21, a22 = A
    v1, v2 = a12, lam - a11
    if abs(v1) + abs(v2) < 1e-9:
        v1, v2 = lam - a22, a21
    n = np.hypot(v1, v2)
    if n < 1e-9:
        return [], []          # every direction is an eigendirection (e.g. -2 I)
    R = 3.4
    return [-R * v1 / n, R * v1 / n], [-R * v2 / n, R * v2 / n]

def readout(A):
    q, disc, lam1, lam2, real = eig(A)
    if real:
        lt = f"lambda_1 = {lam1:.2f},  lambda_2 = {lam2:.2f}"
    else:
        lt = f"lambda = {lam1:.2f} +/- {lam2:.2f} i"
    return f"det A = {q:.2f}   area scale = {abs(q):.2f}   |   {lt}"

path = [A_ex1]
path += [(round(float(a), 1), 4.0, -1.6, 1.2)
         for a in np.arange(-3.0, 4.01, 1.0)]      # a11 sweep (Ex. 1 held)
path += [(-4.0, 4.0, -1.6, round(float(a), 1))
         for a in np.arange(-4.0, 4.01, 1.0)]      # a22 sweep
path += [(1.0, 0.0, 0.0, 1.0),                     # identity
         (2.0, 0.0, 0.0, 2.0),                     # dilation
         (1.0, 1.0, 0.0, 1.0),                     # shear
         (0.0, 1.0, 1.0, 0.0),                     # swap / reflection
         (0.707, -0.707, 0.707, 0.707),            # 45-degree rotation
         (1.0, 2.0, 2.0, 4.0),                     # singular: det = 0
         A_ex1]                                    # home

fig = go.Figure()
# Static: axes + pre-image ghosts
fig.add_trace(go.Scatter(x=[-3.6, 3.6], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[-3.6, 3.6], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=list(sq_x), y=list(sq_y), mode="lines",
                         line=dict(color="lightgray", width=1),
                         name="pre-image: unit square", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=list(circ_x), y=list(circ_y), mode="lines",
                         line=dict(color="lightgray", width=1, dash="dot"),
                         name="pre-image: unit circle", hoverinfo="skip"))
# Active: image of square (0), image of circle (1), eigen rays (2, 3), readout (4)
ix, iy = img(A_ex1, sq_x, sq_y)
fig.add_trace(go.Scatter(x=ix, y=iy, mode="lines",
                         line=dict(color="crimson", width=3),
                         name="image of unit square under A"))
ix, iy = img(A_ex1, circ_x, circ_y)
fig.add_trace(go.Scatter(x=ix, y=iy, mode="lines",
                         line=dict(color="crimson", width=2),
                         name="image of unit circle under A"))
r1x, r1y = ray(A_ex1, eig(A_ex1)[2])
r2x, r2y = ray(A_ex1, eig(A_ex1)[3])
fig.add_trace(go.Scatter(x=r1x, y=r1y, mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="eigendirection lambda_1", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=r2x, y=r2y, mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="eigendirection lambda_2", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[-3.4], y=[3.3], mode="text",
                         text=[readout(A_ex1)],
                         textfont=dict(size=14), showlegend=False,
                         hoverinfo="skip"))

steps = []
for A in path:
    sx, sy = img(A, sq_x, sq_y)
    cx, cy = img(A, circ_x, circ_y)
    r1x, r1y = ray(A, eig(A)[2])
    r2x, r2y = ray(A, eig(A)[3])
    steps.append(dict(
        method="restyle",
        args=[{"x": [sx, cx, r1x, r2x, [-3.4]],
               "y": [sy, cy, r1y, r2y, [3.3]],
               "text": [[readout(A)], "", "", "", ""]},
              [4, 5, 6, 7, 8]],
        label=f"[{A[0]:.1f} {A[1]:.1f}; {A[2]:.1f} {A[3]:.1f}]",
    ))

fig.update_layout(
    title="The 2x2 matrix A as a linear map of the plane (Sec. 4.0)",
    xaxis_title="image coordinates", yaxis_title="",
    xaxis_range=[-3.6, 3.6], yaxis_range=[-3.6, 3.6],
    yaxis_scaleanchor="x",
    template="plotly_white",
    legend=dict(x=1.02, y=1.0),
    sliders=[dict(active=0, currentvalue={"prefix": "A = "},
                  pad={"t": 60}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 2
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 2 — Two-tank mixing: fertilizer equalizing toward the mean (Sec. 4.1, Ex. 1, Fig. 78)

Tanks $T_1$ and $T_2$ each hold 100 gal; circulating at rate $Q$ gal/min
with $y_1(0) = 0$ gives the system
$y_1' = -\\frac{Q}{100}y_1 + \\frac{Q}{100}y_2$,
$y_2' = \\frac{Q}{100}y_1 - \\frac{Q}{100}y_2$. The total $y_1 + y_2$ is
**conserved**, so both tanks converge to the common mean
$(y_1(0) + y_2(0))/2$ along the $\\lambda_1 = 0$ eigenvector $[1, 1]^T$ with
decay rate $2Q/100$. At the book's default $Q = 2$, $y_2(0) = 150$ lb the
gray ghost curves reproduce Fig. 78 exactly ($y_1 = 75 - 75e^{-0.04t}$,
$y_2 = 75 + 75e^{-0.04t}$), and $T_1$ reaches 50 lb at
$t = \\ln 3 / 0.04 \\approx 27.5$ min (Step 4). The slider walks a grid of
$(Q,\\, y_2(0))$ pairs: dragging `Q` speeds up or slows the exponential
approach without changing the limit; moving `y_2(0)` moves the common
equilibrium. The curves are mirror-symmetric about the dashed limit line —
circulation only *redistributes* fertilizer.

**Slider:** grid of $Q \\in \\{0.5, \\ldots, 4.0\\}$ gal/min (step 0.5) ×
$y_2(0) \\in \\{50, \\ldots, 300\\}$ lb (step 50); default $Q = 2.0$,
$y_2(0) = 150$."""))

CODE2 = IMPORTS + """
t = np.linspace(0.0, 150.0, 401)

def tank(Q, y20):
    r = 2.0 * Q / 100.0        # decay rate of the difference mode
    m = y20 / 2.0              # common limit = conserved mean
    y1 = m * (1.0 - np.exp(-r * t))
    y2 = m * (1.0 + np.exp(-r * t))
    return y1, y2, m, r

def tank_text(Q, y20):
    m = y20 / 2.0
    r = 2.0 * Q / 100.0
    return (f"Q = {Q:.1f} gal/min,  y_2(0) = {y20:.0f} lb  ->  "
            f"both tanks -> {m:.0f} lb;  half-time = {np.log(2.0) / r:.1f} min")

Qs = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
y20s = [50.0, 100.0, 150.0, 200.0, 250.0, 300.0]
grid = [(Q, y20) for Q in Qs for y20 in y20s]
active_idx = grid.index((2.0, 150.0))

fig = go.Figure()
# Static ghost: the book's default configuration (Fig. 78)
y1g, y2g, mg, rg = tank(2.0, 150.0)
fig.add_trace(go.Scatter(x=t, y=y1g, mode="lines",
                         line=dict(color="lightgray", width=1),
                         name="ghost: Q=2.0, y_2(0)=150 (Fig. 78)",
                         hoverinfo="skip"))
fig.add_trace(go.Scatter(x=t, y=y2g, mode="lines",
                         line=dict(color="lightgray", width=1, dash="dot"),
                         showlegend=False, hoverinfo="skip"))
# Active: y1 (0), y2 (1), limit line (2), readout (3)
y1a, y2a, ma, ra = tank(2.0, 150.0)
fig.add_trace(go.Scatter(x=t, y=y1a, mode="lines",
                         line=dict(color="crimson", width=3),
                         name="y_1(t): fertilizer in T_1"))
fig.add_trace(go.Scatter(x=t, y=y2a, mode="lines",
                         line=dict(color="royalblue", width=3),
                         name="y_2(t): fertilizer in T_2"))
fig.add_trace(go.Scatter(x=[0.0, 150.0], y=[ma, ma], mode="lines",
                         line=dict(color="gray", width=2, dash="dash"),
                         name="common limit (y_1 + y_2 conserved)"))
fig.add_trace(go.Scatter(x=[2.0], y=[300.0], mode="text",
                         text=[tank_text(2.0, 150.0)],
                         textfont=dict(size=13), showlegend=False,
                         hoverinfo="skip"))

steps = []
for Q, y20 in grid:
    y1, y2, m, r = tank(Q, y20)
    steps.append(dict(
        method="restyle",
        args=[{"y": [y1, y2, [m, m], [300.0]],
               "text": [[tank_text(Q, y20)], "", "", ""]},
              [2, 3, 4, 5]],
        label=f"Q={Q:.1f}, y2_0={y20:.0f}",
    ))

fig.update_layout(
    title="Two-tank mixing: y_1' = -(Q/100) y_1 + (Q/100) y_2,  y_2' = (Q/100)(y_1 - y_2)",
    xaxis_title="t (min)", yaxis_title="fertilizer (lb)",
    xaxis_range=[0, 150], yaxis_range=[0, 330],
    template="plotly_white",
    legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.7)"),
    sliders=[dict(active=active_idx, currentvalue={"prefix": "Q, y_2(0) = "},
                  pad={"t": 60}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 3
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 3 — Reducing the mass–spring ODE to a system (Sec. 4.1, Thm. 1, Ex. 3)

Theorem 1 converts $m y'' + c y' + k y = 0$ into the first-order system
$y_1' = y_2$, $y_2' = -\\frac{k}{m}y_1 - \\frac{c}{m}y_2$. With $m = 1$ and
Example 3's $c = 2$, $k = 0.75$ (eigenvalues $\\lambda_1 = -0.5$,
$\\lambda_2 = -1.5$), the left panel shows the time curves $y(t)$ and
$y'(t)$; the right panel traces the single trajectory $[y(t), y'(t)]$ in the
phase plane — the chapter's key idea introduced informally (Fig. 80b). The
slider walks a path through the three damping regimes at $k = 0.75$
($c = 0$ closes the orbit into an energy-conserving ellipse, underdamped
$c^2 < 4mk$ spirals in, critical $c = \\sqrt{3}$, overdamped enters the
origin along an eigenvector) plus stiffness variations at $c = 2$. Sweeping
one second-order ODE *is* a flow in the plane — exactly what Sec. 4.3
develops systematically.

**Slider:** path through $(c, k)$: $c$-sweep at $k = 0.75$ (incl.
$c = 0$ and critical $c = \\sqrt{3} \\approx 1.73$), then $k$-sweep at
$c = 2.0$; default Example 3 $(c, k) = (2.0, 0.75)$."""))

CODE3 = IMPORTS + """
def rk4_ms(c, k, T=20.0, n=600):
    dt = T / n
    y1v = np.empty(n + 1)
    y2v = np.empty(n + 1)
    y1, y2 = 1.0, 0.0
    def f(a1, a2):
        return a2, -k * a1 - c * a2
    for i in range(n + 1):
        y1v[i], y2v[i] = y1, y2
        k1a, k1b = f(y1, y2)
        k2a, k2b = f(y1 + 0.5 * dt * k1a, y2 + 0.5 * dt * k1b)
        k3a, k3b = f(y1 + 0.5 * dt * k2a, y2 + 0.5 * dt * k2b)
        k4a, k4b = f(y1 + dt * k3a, y2 + dt * k3b)
        y1 += dt / 6.0 * (k1a + 2.0 * k2a + 2.0 * k3a + k4a)
        y2 += dt / 6.0 * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
    return y1v, y2v

def regime(c, k):
    if abs(c) < 1e-9:
        return "undamped: closed orbit"
    d = c * c - 4.0 * k
    if d < -1e-9:
        return "underdamped: spiral"
    if abs(d) <= 1e-9:
        return "critically damped"
    return "overdamped: node"

path = [(2.0, 0.75)]
path += [(c, 0.75) for c in (0.0, 0.5, 1.0, 1.5, float(np.sqrt(3.0)),
                             2.5, 3.0, 4.0)]
path += [(2.0, kk) for kk in (0.25, 0.5, 1.5, 3.0, 4.0)]
path += [(2.0, 0.75)]

t = np.linspace(0.0, 20.0, 601)
fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.10,
                    subplot_titles=("Time curves  y(t),  y'(t)",
                                    "Phase trajectory  [y(t), y'(t)]"))
# Static ghosts + axes (traces 0-3)
y1g, y2g = rk4_ms(2.0, 0.75)
fig.add_trace(go.Scatter(x=t, y=y1g, mode="lines",
                         line=dict(color="lightgray", width=1),
                         name="ghost: Ex. 3 (c=2, k=0.75)",
                         hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scatter(x=y1g, y=y2g, mode="lines",
                         line=dict(color="lightgray", width=1),
                         showlegend=False, hoverinfo="skip"), row=1, col=2)
fig.add_trace(go.Scatter(x=[0.0, 20.0], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scatter(x=[0.0], y=[0.0], mode="markers",
                         marker=dict(color="gray", size=8),
                         showlegend=False, hoverinfo="skip"), row=1, col=2)
# Active: y1 (4), y2 (5), trajectory (6), midpoint marker (7)
y1a, y2a = rk4_ms(2.0, 0.75)
fig.add_trace(go.Scatter(x=t, y=y1a, mode="lines",
                         line=dict(color="crimson", width=3),
                         name="y_1 = y (displacement)"), row=1, col=1)
fig.add_trace(go.Scatter(x=t, y=y2a, mode="lines",
                         line=dict(color="royalblue", width=3),
                         name="y_2 = y' (velocity)"), row=1, col=1)
mid = 300
fig.add_trace(go.Scatter(x=y1a, y=y2a, mode="lines",
                         line=dict(color="crimson", width=3),
                         name="trajectory (arrow = increasing t)"),
              row=1, col=2)
fig.add_trace(go.Scatter(x=[y1a[mid]], y=[y2a[mid]], mode="markers",
                         marker=dict(color="crimson", size=10),
                         showlegend=False, hoverinfo="skip"), row=1, col=2)

steps = []
for c, k in path:
    y1, y2 = rk4_ms(c, k)
    mid = len(y1) // 2
    steps.append(dict(
        method="restyle",
        args=[{"x": [t, t, y1, [y1[mid]]],
               "y": [y1, y2, y2, [y2[mid]]]},
              [4, 5, 6, 7]],
        label=f"c={c:.2f}, k={k:.2f} ({regime(c, k)})",
    ))

fig.update_xaxes(range=[0, 20], title_text="t", row=1, col=1)
fig.update_yaxes(range=[-2.4, 2.4], title_text="y_1, y_2", row=1, col=1)
fig.update_xaxes(range=[-1.3, 1.3], title_text="y_1", row=1, col=2)
fig.update_yaxes(range=[-2.4, 2.4], title_text="y_2", row=1, col=2)
fig.update_layout(
    title="m y'' + c y' + k y = 0 as a first-order system (m = 1, y(0)=1, y'(0)=0)",
    template="plotly_white",
    legend=dict(x=0.01, y=-0.15, orientation="h"),
    sliders=[dict(active=0, currentvalue={"prefix": "c, k = "},
                  pad={"t": 70}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 4
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 4 — The Wronskian of a basis: nowhere zero or identically zero (Sec. 4.2, Eqs. 5–8)

For the two-tank system (Ex. 1 of Sec. 4.1, $Q = 2$) two solutions form a
basis: $\\mathbf{y}^{(1)} = [1, 1]^T$ (the $\\lambda_1 = 0$ eigenvector —
since the whole diagonal line consists of critical points, this solution
simply *stays put*) and
$\\mathbf{y}^{(2)} = [-1, 1]^T e^{-0.04t}$. Their Wronskian
$W = \\det Y = 2\\,e^{-0.04t} \\neq 0$ certifies independence (Eq. 7), and
$\\mathbf{y} = Y\\mathbf{c}$ (Eq. 8) solves any IVP. The slider applies the
superposition principle (Thm. 3) live: the blended second solution
$(1-d)\\,\\mathbf{y}^{(2)} + d\\,\\mathbf{y}^{(1)}$ is *still* a genuine
solution, sliding from $[\\,2d-1,\\; 1\\,]^T$ toward the diagonal. But watch
the right panel: $W_d(t) = 2(1-d)e^{-0.04t}$ shrinks uniformly toward the
zero line — and exactly at $d = 1$ the pair collapses onto repeated
solutions and $W \\equiv 0$ for *all* $t$. For this one-parameter family
$W$ is either never zero ($d < 1$) or identically zero ($d = 1$): it can
never vanish at isolated instants. That dichotomy is the chapter's point,
mirroring Secs. 2.6 and 3.1.

**Slider:** $d$ (superposition blend): $0$ to $1$, step $0.02$; default
$d = 0$ (the book's basis)."""))

CODE4 = IMPORTS + """
t = np.linspace(0.0, 100.0, 401)
d_values = np.round(np.arange(0.0, 1.001, 0.02), 2)

def wron(d):
    e = np.exp(-0.04 * t)
    W = 2.0 * (1.0 - d) * e
    return W

fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.12,
                    subplot_titles=("Phase plane: y_1 = y_2 plane of Sec. 4.1 Ex. 1",
                                    "Wronskian W(t) = det Y(t)"))
# Static (left): diagonal eigenspace, y^(1) point, ghost d=0 segment
fig.add_trace(go.Scatter(x=[-1.6, 1.6], y=[-1.6, 1.6], mode="lines",
                         line=dict(color="gray", width=1, dash="dash"),
                         name="y_1 = y_2 line (lambda_1 = 0 eigenspace)",
                         hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scatter(x=[1.0], y=[1.0], mode="markers",
                         marker=dict(color="green", size=12,
                                     symbol="circle-open", line=dict(width=2)),
                         name="y^(1) = [1, 1]^T stays put"), row=1, col=1)
fig.add_trace(go.Scatter(x=[-1.0, 0.0], y=[1.0, 0.0], mode="lines",
                         line=dict(color="lightgray", width=2),
                         name="ghost: y^(2) at d = 0", hoverinfo="skip"),
              row=1, col=1)
# Active (left): blended segment (3), midpoint marker (4)
fig.add_trace(go.Scatter(x=[-1.0, 0.0], y=[1.0, 0.0], mode="lines",
                         line=dict(color="crimson", width=3),
                         name="y^(2)_d: blended solution (Thm. 3)"),
              row=1, col=1)
fig.add_trace(go.Scatter(x=[-0.4], y=[0.4], mode="markers",
                         marker=dict(color="crimson", size=10),
                         showlegend=False, hoverinfo="skip"), row=1, col=1)
# Static (right): ghost W at d=0, zero line
fig.add_trace(go.Scatter(x=t, y=2.0 * np.exp(-0.04 * t), mode="lines",
                         line=dict(color="lightgray", width=1),
                         name="ghost: W at d = 0", hoverinfo="skip"),
              row=1, col=2)
fig.add_trace(go.Scatter(x=[0.0, 100.0], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1, dash="dash"),
                         name="W = 0", hoverinfo="skip"), row=1, col=2)
# Active (right): W curve (7)
fig.add_trace(go.Scatter(x=t, y=wron(0.0), mode="lines",
                         line=dict(color="crimson", width=3),
                         name="W_d(t) = 2(1-d) e^{-0.04t}"), row=1, col=2)

steps = []
for d in d_values:
    W = wron(float(d))
    xm = (2.0 * d - 1.0) + 0.6 * (d - (2.0 * d - 1.0))
    ym = 1.0 + 0.6 * (d - 1.0)
    tag = "basis (W != 0)" if d < 0.999 else "DEPENDENT (W == 0)"
    steps.append(dict(
        method="restyle",
        args=[{"x": [[2.0 * d - 1.0, d], [xm], t],
               "y": [[1.0, d], [ym], W]},
              [3, 4, 7]],
        label=f"d = {d:.2f}  ({tag})",
    ))

fig.update_xaxes(range=[-1.7, 1.7], title_text="y_1", row=1, col=1)
fig.update_yaxes(range=[-1.7, 1.7], title_text="y_2", row=1, col=1,
                 scaleanchor="x")
fig.update_xaxes(range=[0, 100], title_text="t (min)", row=1, col=2)
fig.update_yaxes(range=[0, 2.2], title_text="W", row=1, col=2)
fig.update_layout(
    title="Wronskian dichotomy: W is either nowhere zero or identically zero",
    template="plotly_white",
    legend=dict(x=0.01, y=-0.15, orientation="h"),
    sliders=[dict(active=0, currentvalue={"prefix": "d = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 5
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 5 — The phase portrait machine: five critical point types from one slider (Sec. 4.3, Eqs. 1, 5, 9; Figs. 82–86)

For $\\mathbf{y}' = A\\mathbf{y}$ the ansatz $\\mathbf{y} =
\\mathbf{x}\\,e^{\\lambda t}$ (Eq. 2) reduces everything to the eigenvalue
problem $A\\mathbf{x} = \\lambda\\mathbf{x}$ (Eq. 3), so the general solution
is $\\mathbf{y} = c_1\\mathbf{x}^{(1)}e^{\\lambda_1 t} +
c_2\\mathbf{x}^{(2)}e^{\\lambda_2 t}$ (Eq. 5). Poincaré's phase plane method
go further: instead of solving, graph the whole family as one curve per
initial condition — a **trajectory** — and read the **critical point** at
the origin off the portrait, since $dy_2/dy_1$ (Eq. 9) is undefined exactly
at $\\mathbf{0}$. The panel integrates a fan of 12 trajectories (RK4,
dashed rays = eigendirections when the eigenvalues are real) and the slider
walks the chapter's gallery: Example 1's improper node (Fig. 82, default),
proper nodes, Example 3's saddle with its hyperbola-like bypasses (Fig. 84),
Example 4's ellipses around a center (Fig. 85), Example 5's spiral
$r = ce^{-t}$ (Fig. 86), unstable spirals, and home again. The chapter's
thesis made visible: the qualitative fate of every solution — stability,
oscillation, bypass — is legible *without solving the system*.

**Slider:** path through 15 matrices (Example 1/3/4/5 matrices plus
intermediate morphs); each label shows the matrix entries."""))

CODE5 = IMPORTS + """
def fan(A, dt=0.01, n=900, m=12, R=2.0):
    a11, a12, a21, a22 = A
    def f(b1, b2):
        return a11 * b1 + a12 * b2, a21 * b1 + a22 * b2
    xs, ys = [], []
    for j in range(m):
        th = 2.0 * np.pi * j / m
        y1, y2 = R * np.cos(th), R * np.sin(th)
        lx, ly = [y1], [y2]
        for _ in range(n):
            k1a, k1b = f(y1, y2)
            k2a, k2b = f(y1 + 0.5 * dt * k1a, y2 + 0.5 * dt * k1b)
            k3a, k3b = f(y1 + 0.5 * dt * k2a, y2 + 0.5 * dt * k2b)
            k4a, k4b = f(y1 + dt * k3a, y2 + dt * k3b)
            y1 += dt / 6.0 * (k1a + 2.0 * k2a + 2.0 * k3a + k4a)
            y2 += dt / 6.0 * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
            lx.append(y1)
            ly.append(y2)
            if abs(y1) > 6.0 or abs(y2) > 6.0:
                break
        xs.extend(lx[::3] + [np.nan])
        ys.extend(ly[::3] + [np.nan])
    return np.array(xs), np.array(ys)

def eigvals(A):
    a11, a12, a21, a22 = A
    p = a11 + a22
    q = a11 * a22 - a12 * a21
    return p, q, p * p - 4.0 * q

def classify(A):
    p, q, disc = eigvals(A)
    if q < -1e-9:
        return "saddle point (unstable)"
    if disc < -1e-9:
        if p < -1e-9:
            return "spiral point (stable)"
        if p > 1e-9:
            return "spiral point (unstable)"
        return "center (stable)"
    if abs(disc) <= 1e-9:
        return "degenerate (double root)"
    if p < 0:
        return "node (stable, attractive)"
    if p > 0:
        return "node (unstable)"
    return "node (borderline)"

def rays(A):
    a11, a12, a21, a22 = A
    p, q, disc = eigvals(A)
    xs, ys = [], []
    if disc >= 0.0:
        r = np.sqrt(disc)
        for lam in ((p + r) / 2.0, (p - r) / 2.0):
            v1, v2 = a12, lam - a11
            if abs(v1) + abs(v2) < 1e-9:
                v1, v2 = lam - a22, a21
            nn = np.hypot(v1, v2)
            if nn < 1e-9:
                continue      # every direction is an eigendirection
            Rr = 3.5
            xs += [-Rr * v1 / nn, Rr * v1 / nn, np.nan]
            ys += [-Rr * v2 / nn, Rr * v2 / nn, np.nan]
    return np.array(xs), np.array(ys)

def readout(A):
    a11, a12, a21, a22 = A
    p, q, disc = eigvals(A)
    if disc >= 0.0:
        r = np.sqrt(disc)
        lt = f"lambda = {(p + r) / 2.0:.2f}, {(p - r) / 2.0:.2f}"
    else:
        lt = f"lambda = {p / 2.0:.2f} +/- {np.sqrt(-disc) / 2.0:.2f} i"
    return (f"A = [{a11:.1f} {a12:.1f}; {a21:.1f} {a22:.1f}]   {lt}"
            f"   ->   {classify(A)}")

A_home = (-3.0, 1.0, 1.0, -3.0)          # Ex. 1, Eq. (8), Fig. 82: lambda -2, -4
mats = [
    A_home,
    (-4.0, 0.0, 0.0, -2.0),              # asymmetric stable improper node
    (-2.0, 0.0, 0.0, -2.0),              # proper node -2I
    (-1.0, 0.0, 0.0, -2.0),
    (1.0, 0.0, 0.0, 1.0),                # proper node I (Ex. 2 kind)
    (0.5, 0.0, 0.0, -1.0),
    (1.0, 0.0, 0.0, -1.0),               # Ex. 3 saddle
    (0.5, 1.0, 1.0, 0.5),
    (0.0, 1.0, -1.0, 0.0),               # center
    (0.0, 1.0, -4.0, 0.0),               # Ex. 4 center
    (-0.25, 1.0, -4.0, -0.25),
    (-1.0, 1.0, -1.0, -1.0),             # Ex. 5 spiral
    (-0.5, 2.0, -2.0, -0.5),
    (0.5, 1.0, -1.0, 0.5),               # unstable spiral
    A_home,
]

fig = go.Figure()
fig.add_trace(go.Scatter(x=[-3.8, 3.8], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[-3.8, 3.8], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
gx, gy = fan(A_home)
fig.add_trace(go.Scatter(x=gx, y=gy, mode="lines",
                         line=dict(color="lightgray", width=1),
                         name="ghost: Ex. 1 portrait (Fig. 82)",
                         hoverinfo="skip"))
fig.add_trace(go.Scatter(x=gx, y=gy, mode="lines",
                         line=dict(color="crimson", width=2),
                         name="trajectory fan (12 seeds, r = 2)"))
rx, ry = rays(A_home)
fig.add_trace(go.Scatter(x=rx, y=ry, mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="eigendirections (real lambda)",
                         hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[-3.6], y=[3.5], mode="text",
                         text=[readout(A_home)],
                         textfont=dict(size=13), showlegend=False,
                         hoverinfo="skip"))

steps = []
for A in mats:
    fx2, fy2 = fan(A)
    rx2, ry2 = rays(A)
    steps.append(dict(
        method="restyle",
        args=[{"x": [fx2, rx2, [-3.6]],
               "y": [fy2, ry2, [3.5]],
               "text": [[readout(A)], "", ""]},
              [3, 4, 5]],
        label=f"[{A[0]:.1f} {A[1]:.1f}; {A[2]:.1f} {A[3]:.1f}]",
    ))

fig.update_layout(
    title="Phase portrait machine: y' = Ay — five critical point types (Sec. 4.3)",
    xaxis_title="y_1", yaxis_title="y_2",
    xaxis_range=[-3.8, 3.8], yaxis_range=[-3.8, 3.8],
    yaxis_scaleanchor="x",
    template="plotly_white",
    legend=dict(x=1.02, y=1.0),
    sliders=[dict(active=0, currentvalue={"prefix": "A = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 6
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 6 — The stability chart as an instrument (Sec. 4.4, Eqs. 4, 5, 7; Tables 4.1–4.2; Fig. 92)

Writing the characteristic equation $\\lambda^2 - p\\lambda + q = 0$ (Eq. 4)
with $p = a_{11} + a_{22}$ (the trace), $q = \\det A$, and discriminant
$\\Delta = p^2 - 4q$ (Eq. 5) turns Sec. 4.3's gallery into short algebra:
since $p = \\lambda_1 + \\lambda_2$, $q = \\lambda_1\\lambda_2$,
$\\Delta = (\\lambda_1 - \\lambda_2)^2$ (Eq. 7), Tables 4.1–4.2 turn any
$(p, q)$ into type *and* stability without computing eigenvalues —
$q < 0$ is a saddle (unstable), $p < 0,\\, q > 0$ is stable and attractive,
$p = 0,\\, q > 0$ is a stable center, and the parabola $\\Delta = 0$
separates nodes ($\\Delta > 0$) from spirals ($\\Delta < 0$). The panel
reproduces Fig. 92 with ghost markers for Sec. 4.3's five examples; the
slider walks a path — default Example 1 at $(-6, 8)$, an $p$-sweep at
$q = 8$ through the center axis (Probs. 15–17's "perturbation of a
center"), a $q$-descent at $p = -2$ crossing the parabola into the saddle
region, then a tour of the example points. The "aha" is compression: every
phase portrait of Vis 5 collapses to five points and one parabola.

**Slider:** path through $(p, q)$ pairs, $-8$ to $8$; default $(-6, 8)$ =
Example 1 (node, stable and attractive)."""))

CODE6 = IMPORTS + """
def verdict(p, q):
    disc = p * p - 4.0 * q
    if q < -1e-9:
        return "saddle point", "unstable"
    if disc < -1e-9:
        if p < -1e-9:
            return "spiral point", "stable and attractive"
        if p > 1e-9:
            return "spiral point", "unstable"
        return "center", "stable (Lyapunov)"
    if abs(disc) <= 1e-9:
        return "degenerate node (double root)", "stable if p < 0, else unstable"
    if p < 0:
        return "node", "stable and attractive"
    if p > 0:
        return "node", "unstable"
    return "node", "borderline"

def chart_text(p, q):
    disc = p * p - 4.0 * q
    typ, stab = verdict(p, q)
    return (f"p = {p:.1f},  q = {q:.1f},  Delta = p^2 - 4q = {disc:.1f}"
            f"  ->  {typ}:  {stab}")

pp = np.linspace(-8.5, 8.5, 300)
pq_path = [(-6.0, 8.0)]
pq_path += [(pv, 8.0) for pv in (-8.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0)]
pq_path += [(-2.0, qv) for qv in (6.0, 4.0, 2.0, 1.0, 0.0, -1.0, -2.0)]
pq_path += [(2.0, 1.0), (0.0, -1.0), (0.0, 4.0), (-2.0, 2.0), (-6.0, 8.0)]

fig = go.Figure()
# Static: Delta = 0 parabola, axes, ghost markers + labels, region annotations
fig.add_trace(go.Scatter(x=pp, y=pp * pp / 4.0, mode="lines",
                         line=dict(color="darkorange", width=3),
                         name="Delta = 0 (node/spiral boundary)"))
fig.add_trace(go.Scatter(x=[-8.5, 8.5], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[-8.5, 8.5], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
ghosts = [(-6.0, 8.0, "Ex. 1 improper node", "circle"),
          (2.0, 1.0, "double root (2, 1)", "square"),
          (0.0, -1.0, "Ex. 3 saddle", "x"),
          (0.0, 4.0, "Ex. 4 center", "diamond"),
          (-2.0, 2.0, "Ex. 5 spiral", "triangle-up")]
fig.add_trace(go.Scatter(x=[g[0] for g in ghosts], y=[g[1] for g in ghosts],
                         mode="markers",
                         marker=dict(color="slategray", size=12,
                                     symbol=[g[3] for g in ghosts]),
                         name="Sec. 4.3 examples"))
fig.add_trace(go.Scatter(x=[g[0] for g in ghosts], y=[g[1] for g in ghosts],
                         mode="text", text=[g[2] for g in ghosts],
                         textposition="top center",
                         textfont=dict(size=11, color="slategray"),
                         showlegend=False, hoverinfo="skip"))
for txt, ax_, ay_ in [("SADDLE (unstable)", 0.0, -5.5),
                      ("stable node", -7.0, 2.0),
                      ("stable spiral", -2.5, 6.0),
                      ("unstable node", 7.0, 2.0),
                      ("unstable spiral", 2.5, 6.0),
                      ("center (p = 0, q > 0)", 1.1, 7.9)]:
    fig.add_annotation(x=ax_, y=ay_, text=txt, showarrow=False,
                       font=dict(size=12, color="dimgray"))
# Active: live marker (5), readout (6)
fig.add_trace(go.Scatter(x=[-6.0], y=[8.0], mode="markers",
                         marker=dict(color="crimson", size=16,
                                     symbol="circle",
                                     line=dict(width=2, color="black")),
                         name="current (p, q)"))
fig.add_trace(go.Scatter(x=[-8.3], y=[-7.9], mode="text",
                         text=[chart_text(-6.0, 8.0)],
                         textfont=dict(size=13), showlegend=False,
                         hoverinfo="skip"))

steps = []
for p, q in pq_path:
    steps.append(dict(
        method="restyle",
        args=[{"x": [[p], [-8.3]],
               "y": [[q], [-7.9]],
               "text": [[chart_text(p, q)], ""]},
              [5, 6]],
        label=f"p={p:.1f}, q={q:.1f}",
    ))

fig.update_layout(
    title="Stability chart (Fig. 92): type and stability from (p, q) alone",
    xaxis_title="p = trace = lambda_1 + lambda_2",
    yaxis_title="q = det = lambda_1 * lambda_2",
    xaxis_range=[-8.8, 8.8], yaxis_range=[-8.8, 8.8],
    yaxis_scaleanchor="x",
    template="plotly_white",
    legend=dict(x=1.02, y=1.0),
    sliders=[dict(active=0, currentvalue={"prefix": "p, q = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 7
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 7 — The pendulum phase portrait: centers, saddles, separatrices, damping (Sec. 4.5, Eqs. 4, 5, 9; Figs. 93–94)

For the autonomous nonlinear system $\\mathbf{y}' = \\mathbf{f}(\\mathbf{y})$
(Eq. 1) there is generally no solution formula — so the chapter linearizes
near each critical point, and Thm. 1 says the kind and stability match the
linearized system whenever $\\det A \\neq 0$. The pendulum
$\\ddot{u} + c\\dot{u} + k\\sin u = 0$ is the proving ground: with $k = 1$,
$y_1' = y_2$, $y_2' = -\\sin y_1 - c\\,y_2$ has **centers** at $(2n\\pi, 0)$
and **saddles** at $((2n+1)\\pi, 0)$ (Fig. 93b). At the default $c = 0$ the
portrait reproduces Fig. 93b exactly: inside the dashed separatrix (the
energy level $C = k$ of Eq. 9, $\\frac{1}{2}y_2^2 - \\cos y_1 = C$) lie
closed orbits — oscillations; outside lie the wavy whirling trajectories
(pendulum runs over the top); on it lie the trajectories connecting saddle
points. Dragging `c` above zero applies Example 2 live: every closed orbit
unwinds into a spiral converging to its center (energy leaking away — the
spirals visibly cross the level curves), and the saddles *stay* saddles
because their linearization has $q = -k < 0$ regardless of $c$.

**Slider:** $c$ (damping): $0$ to $1.5$, step $0.05$; default $c = 0$."""))

CODE7 = IMPORTS + """
def rk4_pend(c, y0, dt=0.012, n=2100):
    y1, y2 = y0
    lx, ly = [y1], [y2]
    def f(b1, b2):
        return b2, -np.sin(b1) - c * b2
    for _ in range(n):
        k1a, k1b = f(y1, y2)
        k2a, k2b = f(y1 + 0.5 * dt * k1a, y2 + 0.5 * dt * k1b)
        k3a, k3b = f(y1 + 0.5 * dt * k2a, y2 + 0.5 * dt * k2b)
        k4a, k4b = f(y1 + dt * k3a, y2 + dt * k3b)
        y1 += dt / 6.0 * (k1a + 2.0 * k2a + 2.0 * k3a + k4a)
        y2 += dt / 6.0 * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
        lx.append(y1)
        ly.append(y2)
        if abs(y1) > 7.2 or abs(y2) > 4.8:
            break
    return np.array(lx), np.array(ly)

seeds = []
for s1 in (-5.8, -4.2, -2.6, -1.0, 0.6, 2.2, 3.8, 5.4):
    for s2 in (-2.5, 0.0, 2.5):
        seeds.append((s1, s2))

def pend_fan(c):
    xs, ys, mx, my = [], [], [], []
    for y0 in seeds:
        lx, ly = rk4_pend(c, y0)
        sub = 8
        xs.extend(lx[::sub].tolist() + [np.nan])
        ys.extend(ly[::sub].tolist() + [np.nan])
        mid = len(lx) // 2
        mx.append(float(lx[mid]))
        my.append(float(ly[mid]))
    return np.array(xs), np.array(ys), mx, my

# Separatrix of the undamped system: C = 1  ->  y2 = +/- sqrt(2 (1 + cos y1))
sep = np.linspace(-6.9, 6.9, 500)
sep_y = np.sqrt(np.clip(2.0 * (1.0 + np.cos(sep)), 0.0, None))

fig = go.Figure()
fig.add_trace(go.Scatter(x=[-7.0, 7.0], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[-4.5, 4.5], mode="lines",
                         line=dict(color="gray", width=1),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(
    x=np.concatenate([sep, [np.nan], -sep]),
    y=np.concatenate([sep_y, [np.nan], -sep_y]),
    mode="lines", line=dict(color="dimgray", width=2, dash="dash"),
    name="separatrix C = k (exact only at c = 0)"))
fig.add_trace(go.Scatter(
    x=[0.0, -2.0 * np.pi, 2.0 * np.pi], y=[0.0, 0.0, 0.0], mode="markers",
    marker=dict(color="green", size=11, symbol="circle-open",
                line=dict(width=2)),
    name="centers (2n pi, 0)"))
fig.add_trace(go.Scatter(
    x=[-np.pi, np.pi], y=[0.0, 0.0], mode="markers",
    marker=dict(color="red", size=12, symbol="x"),
    name="saddles ((2n+1) pi, 0)"))
fx, fy, mx, my = pend_fan(0.0)
fig.add_trace(go.Scatter(x=fx, y=fy, mode="lines",
                         line=dict(color="crimson", width=2),
                         name="trajectories (24 seeds)"))
fig.add_trace(go.Scatter(x=mx, y=my, mode="markers",
                         marker=dict(color="crimson", size=8),
                         name="midpoint = direction of increasing t",
                         showlegend=False, hoverinfo="skip"))

c_values = np.round(np.arange(0.0, 1.501, 0.05), 2)
steps = []
for c in c_values:
    fx2, fy2, mx2, my2 = pend_fan(float(c))
    tag = " (undamped)" if c < 1e-9 else ""
    steps.append(dict(
        method="restyle",
        args=[{"x": [fx2, mx2], "y": [fy2, my2]}, [5, 6]],
        label=f"c = {c:.2f}{tag}",
    ))

fig.update_layout(
    title="Pendulum phase plane: u'' + c u' + sin u = 0 (k = 1)",
    xaxis_title="u (angle)", yaxis_title="u' = y_2",
    xaxis_range=[-7.0, 7.0], yaxis_range=[-4.5, 4.5],
    template="plotly_white",
    legend=dict(x=1.02, y=1.0),
    sliders=[dict(active=0, currentvalue={"prefix": "c = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 8
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 8 — Lotka–Volterra: the ecological center and its closed cycles (Sec. 4.5, Ex. 3, Eq. 7, Fig. 95)

The predator–prey model $y_1' = a y_1 - b\\,y_1 y_2$,
$y_2' = k\\,y_1 y_2 - l\\,y_2$ (rabbits $y_1$, foxes $y_2$) has critical
points $(0, 0)$ — a **saddle** with eigenvalues $\\lambda_1 = a > 0$,
$\\lambda_2 = -l < 0$ — and $(l/k,\\, a/b)$ — a **center** with eigenvalues
$\\pm i\\sqrt{al}$. With the chapter's lynx–hare parameters
$a = 2$, $b = k = l = 1$ the center sits at $(1, 2)$, and the slider
resizes the active closed orbit about it. Small orbits approach the faint
linearized ellipse (dashed blue); large orbits stretch into the nonlinear
ovals that brush the axes — near-extinction excursions the linearization
cannot show. The axes themselves are separatrices: no orbit ever crosses
them. The counterclockwise narrative of the chapter: rabbits peak at the
right vertex, foxes a quarter cycle later at the top vertex, rabbits crash
at the left vertex, foxes decline at the bottom — each population's peak is
*caused* by the other's trough. The conserved quantity
$V = k y_1 - l\\ln y_1 + b y_2 - a\\ln y_2$ (with $k = l = b = 1$:
$y_1 - \\ln y_1 + y_2 - \\ln y_2$) labels each orbit.

**Slider:** $r_0$ (initial displacement from the equilibrium): $0.1$ to
$2.0$, step $0.05$; default $r_0 = 0.5$."""))

CODE8 = IMPORTS + """
A_C, B_C, K_C, L_C = 2.0, 1.0, 1.0, 1.0      # a, b, k, l
y1e, y2e = L_C / K_C, A_C / B_C              # equilibrium (1, 2)
W_FREQ = np.sqrt(A_C * L_C)                  # sqrt(al) = sqrt(2)
AMP2 = (K_C / (B_C * L_C)) * W_FREQ          # linearized y_2 amplitude factor

def rk4_lv(r0, dt=0.005, n=2600):
    y1, y2 = y1e + r0, y2e
    lx, ly = [y1], [y2]
    def f(b1, b2):
        return b1 * (A_C - B_C * b2), b2 * (K_C * b1 - L_C)
    for _ in range(n):
        k1a, k1b = f(y1, y2)
        k2a, k2b = f(y1 + 0.5 * dt * k1a, y2 + 0.5 * dt * k1b)
        k3a, k3b = f(y1 + 0.5 * dt * k2a, y2 + 0.5 * dt * k2b)
        k4a, k4b = f(y1 + dt * k3a, y2 + dt * k3b)
        y1 += dt / 6.0 * (k1a + 2.0 * k2a + 2.0 * k3a + k4a)
        y2 += dt / 6.0 * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
        lx.append(y1)
        ly.append(y2)
        if y1 < 1e-3 or y2 < 1e-3 or y1 > 12.0 or y2 > 12.0:
            break
    return np.array(lx), np.array(ly)

def lin_ellipse(r0, n=121):
    tt = np.linspace(0.0, 2.0 * np.pi, n)
    return (y1e + r0 * np.cos(W_FREQ * tt),
            y2e + AMP2 * r0 * np.sin(W_FREQ * tt))

def lv_text(r0):
    V = (y1e + r0) - np.log(y1e + r0) + y2e - np.log(y2e)
    return (f"r_0 = {r0:.2f}:  closed orbit,  "
            f"V = y_1 - ln y_1 + y_2 - ln y_2 = {V:.3f} (constant)")

r0_values = np.round(np.arange(0.1, 2.001, 0.05), 2)
active_idx = int(np.argmin(np.abs(r0_values - 0.5)))

fig = go.Figure()
# Static: extinction axes (separatrices), equilibrium + label
fig.add_trace(go.Scatter(x=[0.0, 0.0], y=[0.0, 5.0], mode="lines",
                         line=dict(color="gray", width=1, dash="dot"),
                         name="y_1 = 0 axis (separatrix)", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.0, 5.0], y=[0.0, 0.0], mode="lines",
                         line=dict(color="gray", width=1, dash="dot"),
                         name="y_2 = 0 axis (separatrix)", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[y1e], y=[y2e], mode="markers",
                         marker=dict(color="green", size=12,
                                     symbol="circle-open",
                                     line=dict(width=2)),
                         name="center (l/k, a/b) = (1, 2)"))
fig.add_trace(go.Scatter(x=[1.15], y=[2.25], mode="text",
                         text=["center (1, 2)"],
                         textfont=dict(size=12, color="green"),
                         showlegend=False, hoverinfo="skip"))
# Active: nonlinear orbit (4), linearized ellipse (5), midpoint (6), readout (7)
ox, oy = rk4_lv(0.5)
fig.add_trace(go.Scatter(x=ox[::4], y=oy[::4], mode="lines",
                         line=dict(color="crimson", width=3),
                         name="nonlinear closed orbit (RK4)"))
ex, ey = lin_ellipse(0.5)
fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="linearized ellipse (same r_0)"))
mid = len(ox) // 2
fig.add_trace(go.Scatter(x=[ox[mid]], y=[oy[mid]], mode="markers",
                         marker=dict(color="crimson", size=9),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[0.15], y=[4.7], mode="text",
                         text=[lv_text(0.5)],
                         textfont=dict(size=13), showlegend=False,
                         hoverinfo="skip"))

steps = []
for r0 in r0_values:
    ox2, oy2 = rk4_lv(float(r0))
    ox2, oy2 = ox2[::4], oy2[::4]
    ex2, ey2 = lin_ellipse(float(r0))
    mid = len(ox2) // 2
    steps.append(dict(
        method="restyle",
        args=[{"x": [ox2, ex2, [ox2[mid]], [0.15]],
               "y": [oy2, ey2, [oy2[mid]], [4.7]],
               "text": [[lv_text(float(r0))], "", "", ""]},
              [4, 5, 6, 7]],
        label=f"r_0 = {r0:.2f}",
    ))

fig.update_layout(
    title="Lotka-Volterra: y_1' = y_1(2 - y_2),  y_2' = y_2(y_1 - 1)",
    xaxis_title="y_1 (rabbits / hares)", yaxis_title="y_2 (foxes / lynx)",
    xaxis_range=[0, 5], yaxis_range=[0, 5],
    template="plotly_white",
    legend=dict(x=1.02, y=1.0),
    sliders=[dict(active=active_idx, currentvalue={"prefix": "r_0 = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- closing
cells.append(nbf.v4.new_markdown_cell(
"""## Where to go next

Each panel isolates one idea from Chapter 4: the matrix as a geometric map
and its determinant (Vis 1), application-dictated systems and the
$\\mathbf{y} = y_h + y_p$ decomposition in disguise (Vis 2), the
conversion theorem that turns one second-order ODE into a planar flow
(Vis 3), the Wronskian's nowhere-zero-or-identically-zero dichotomy (Vis
4), the five critical point types of Sec. 4.3 (Vis 5), the
trace–determinant stability chart that compresses them all (Vis 6),
linearization of the nonlinear pendulum with its separatrices (Vis 7), and
the Lotka–Volterra center whose closed cycles *are* the ecosystem rhythm
(Vis 8). Section 4.0 is reference material (Vis 1 makes it concrete) and
Sec. 4.6 is deliberately comment-only: its solution structure reuses Vis
2–3's machinery and its worked example's forcing decays without steady
state. Suggested exercises: verify Example 1's eigenvalues $-2.0$, $-0.8$
by hand against Vis 1's readout; reproduce Vis 2's $t \\approx 27.5$ min
crossing from the closed form; check Vis 5's saddle at
$\\begin{pmatrix} 1 & 0 \\\\ 0 & -1 \\end{pmatrix}$ against the
$y_1 y_2 = \\text{const}$ hyperbolas; and confirm Vis 6's verdict at the
five ghost markers against Tables 4.1–4.2.

Open this notebook in Google Colab via the badge in the theory note
`theory_notes/ch04.md` (or `colab_sandbox/ch04_sandbox.ipynb`): everything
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

out = sys.argv[1] if len(sys.argv) > 1 else "ch04_visual.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
