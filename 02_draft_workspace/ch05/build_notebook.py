#!/usr/bin/env python3
"""Deterministic builder for ch05_visual.ipynb (kreyszig-visual-lab, Chapter 5).

Usage: python build_notebook.py [output_path]
Writes the notebook via nbformat; the notebook is always produced by running
this script (provenance: script mtime >= notebook mtime).

All interactivity is native client-side Plotly sliders. Data/shape sliders use
method='restyle' targeting ONLY the active trace indices (static sibling and
reference traces are added once and never re-created). The two axis-window
sliders use method='relayout' (xaxis.range), which is also fully client-side
and recreates nothing. Top-level fig.show() everywhere: zero ipywidgets, zero
iframe re-creation on Colab.

Multi-slider convention (documented in the notebook intro): when a figure has
more than one slider that feeds the same traces, each slider's precomputed
steps recompute those shared traces at that slider's value with every other
slider held at its default -- so every slider is self-consistent for a
one-parameter exploration at a time.
"""
import sys
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

IMPORTS = (
    "import math\n"
    "import numpy as np\n"
    "import plotly.graph_objects as go\n"
    "import plotly.io as pio\n"
    "from scipy.special import gamma, jv, yv\n"
    "# Native client-side Plotly sliders with top-level fig.show() --\n"
    "# zero ipywidgets, zero iframe re-creation on Colab.\n"
    "try:\n"
    "    import google.colab  # noqa: F401  (only present on Colab)\n"
    "except ImportError:\n"
    "    pio.renderers.default = 'plotly_mimetype'\n"
)

INTRO = r"""# Kreyszig Chapter 5 — Series Solutions of ODEs. Special Functions

Interactive companion to `PLAN.md` (Secs. 5.1–5.5). Seven visualizations,
each with native client-side Plotly sliders (`restyle` on the active traces
only; static reference traces added once; the two window sliders use
client-side `relayout`). No ipywidgets, no iframe re-creation — every plot
works offline in the notebook and on Google Colab.

**Slider convention.** Where a figure has several sliders feeding the same
traces (e.g. Vis 2, 4, 7), each slider's steps recompute those shared traces
at that slider's value with the other sliders held at their defaults, so each
slider is a clean one-parameter exploration.

| Vis | Section | Idea |
|---|---|---|
| 1 | 5.1 | Partial sums $s_n$ converging to $\sin x$; the breakaway point is the remainder $R_n$ (Fig. 106) |
| 2 | 5.1 | Radius of convergence: the fence post $\lvert x - x_0\rvert < R$, $R = 1/\rho$ (Eqs. 10–11) |
| 3 | 5.2 | Legendre polynomials: termination, oscillation, $P_n(1)=1$; series vs Bonnet recursion (Fig. 107) |
| 4 | 5.3 | Indicial equation: Case 1 power pairs $\to$ Case 2 logarithm at the discriminant collision |
| 5 | 5.4 | $J_n$ from its series: factorial convergence onto the damped-cosine asymptote (Fig. 110) |
| 6 | 5.4 | $J_\nu$ vs $J_{-\nu}$: why integer order kills the second solution (Eq. 25) |
| 7 | 5.5 | $Y_n$ and the general solution $y = c_1 J_n + c_2 Y_n$ (Fig. 112) |
"""

cells.append(nbf.v4.new_markdown_cell(INTRO))

_imports_src = IMPORTS
cells.append(nbf.v4.new_code_cell(_imports_src))

# ---------------------------------------------------------------- Vis 1
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 1 — Partial sums converging to the sum function (Sec. 5.1, Eqs. 2, 6, 8; Fig. 106)

The power-series ansatz $y = \sum_{m=0}^{\infty} a_m x^m$ (Eq. 2) is only
as good as its convergence. The $n$-th partial sum is
$s_n(x) = \sum_{m=0}^{n} a_m x^m$ (Eq. 6), and Eq. (8) splits the error as
$s(x_1) = s_n(x_1) + R_n(x_1)$. Running example: the sine series

$$\sin x = \sum_{m=0}^{\infty} \frac{(-1)^m}{(2m+1)!}\, x^{2m+1}.$$

**Sliders.** *n_terms* (1–12, default 5) reveals the odd partial sums
$s_1, s_3, \dots, s_{23}$ one at a time — near $x=0$ every curve hugs the
sine, but each successive partial sum breaks away at a larger $|x|$: that
breakaway point of Fig. 106 *is* the growth of the remainder $R_n$.
*x_max* (1–8, default 6) relayouts the window so you can watch $R_n$
explode outside the agreement zone. The aha: a power series is a *local*
agreement machine whose reach $n$ controls, exactly as Eq. (8) says.
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 1 -- partial sums of the sine series vs exact sin x (Sec. 5.1, Fig. 106)
x = np.linspace(0, 25, 700)

fig = go.Figure()
# Static reference: exact sine (added once, never restyled)
fig.add_trace(go.Scatter(x=list(x), y=list(np.sin(x)), mode="lines",
                         line=dict(color="black", width=2.5),
                         name=r"$\sin x$ (exact)"))
# Active traces 1..12: odd partial sums s_1, s_3, ..., s_23
for k in range(1, 13):
    y = np.zeros_like(x)
    for m in range(k):
        y = y + (-1) ** m * x ** (2 * m + 1) / math.factorial(2 * m + 1)
    fig.add_trace(go.Scatter(x=list(x), y=list(y), mode="lines",
                             line=dict(width=1.6),
                             name=f"$s_{{{2*k-1}}}(x)$",
                             visible=(k <= 5)))

steps_n = []
for k in range(1, 13):
    steps_n.append(dict(
        method="restyle",
        args=[{"visible": [True] * k + [False] * (12 - k)},
              list(range(1, 13))],
        label=f"{k} odd term(s), up to x^{2*k-1}",
    ))

steps_x = []
for xmax in range(1, 9):
    steps_x.append(dict(
        method="relayout",
        args=[{"xaxis.range": [0, xmax], "yaxis.range": [-1.15, 1.15]}],
        label=f"x <= {xmax}",
    ))

fig.update_layout(
    title="Partial sums s_n(x) of the sine series — each extra odd term "
          "pushes the breakaway point outward (Sec. 5.1, Eq. 8)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[0, 6], yaxis_range=[-1.15, 1.15],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    sliders=[
        dict(active=4, currentvalue={"prefix": "n_terms = "},
             pad={"t": 50}, steps=steps_n),
        dict(active=5, currentvalue={"prefix": "x_max = "},
             pad={"t": 95}, steps=steps_x),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 2
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 2 — Convergence interval and radius of convergence (Sec. 5.1, Eqs. 10–11; Example 4)

For $\sum_{m=0}^{\infty} \rho^m (x - x_0)^m$ the ratio test (Eq. 11b) gives

$$R = 1 \Bigg/ \lim_{m\to\infty} \left| \frac{a_{m+1}}{a_m} \right|
= \frac{1}{\rho}, \qquad \text{convergence for } |x - x_0| < R \ \ (10).$$

The shaded band is the convergence interval $[x_0 - R,\, x_0 + R]$ with the
endpoints marked (convergence may fail there). Inside the band the partial
sums collapse onto the geometric sum $1/(1 - \rho(x - x_0))$; outside they
explode. Dragging $\rho$ across $1$ flips $R$ through $1$ and the band
breathes in and out; $\rho \to 2$ shrinks $R$ toward the "useless"
$R = 0$ case of Example 4, while $\rho = 0.1$ gives the $R = \infty$ feel.
The aha: the radius is not bookkeeping — it is the literal fence post beyond
which the series solution of the ODE stops existing.

**Sliders.** *rho* (0.1–2.0, default 0.5), *x0* (−3–3, default 0),
*n_max* (3–40, default 12). Each slider recomputes the shared traces at its
value with the others at their defaults (see intro convention).
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 2 -- radius of convergence fence post for sum rho^m (x-x0)^m (Sec. 5.1)
x = np.linspace(-8, 8, 320)
YMIN, YMAX = -4.0, 6.0

def vis2_traces(x0, rho, nmax):
    # Return (x, y) lists for [band, left endpoint, right endpoint,
    # exact geometric sum, partial sum at nmax].
    R = 1.0 / rho
    bx = [x0 - R, x0 + R, x0 + R, x0 - R, x0 - R]
    by = [YMIN, YMIN, YMAX, YMAX, YMIN]
    u = rho * (x - x0)
    den = 1.0 - u
    exact = np.where(np.abs(den) > 1e-9, 1.0 / den, np.nan)
    exact = np.where(np.abs(exact) > 60, np.nan, exact)
    ps = np.zeros_like(x)
    for m in range(nmax + 1):
        ps = ps + u ** m
    ps = np.where(np.abs(ps) > 60, np.nan, ps)
    return (bx, [x0 - R, x0 - R], [x0 + R, x0 + R],
            list(exact), list(ps))

X0D, RHOD, NMAXD = 0.0, 0.5, 12

fig = go.Figure()
bx, lx, rx, ex, ps = vis2_traces(X0D, RHOD, NMAXD)
fig.add_trace(go.Scatter(x=bx, y=[YMIN, YMIN, YMAX, YMAX, YMIN],
                         fill="toself", fillcolor="rgba(100,140,220,0.25)",
                         line=dict(width=0), hoverinfo="skip", showlegend=True,
                         name="convergence band |x-x0| < R"))
fig.add_trace(go.Scatter(x=lx, y=[YMIN, YMAX], mode="lines",
                         line=dict(color="crimson", width=2, dash="dot"),
                         name="endpoint x0 - R (may fail)", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=rx, y=[YMIN, YMAX], mode="lines",
                         line=dict(color="crimson", width=2, dash="dot"),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=x, y=ex, mode="lines",
                         line=dict(color="black", width=2.5),
                         name="geometric sum 1/(1-rho(x-x0))"))
fig.add_trace(go.Scatter(x=x, y=ps, mode="lines",
                         line=dict(color="crimson", width=2),
                         name="partial sum, n_max terms"))

def vis2_args(x0, rho, nmax):
    bx, lx, rx, ex, ps = vis2_traces(x0, rho, nmax)
    return {"x": [bx, lx, rx, list(x), list(x)],
            "y": [[YMIN, YMIN, YMAX, YMAX, YMIN], [YMIN, YMAX],
                  [YMIN, YMAX], ex, ps]}

steps_rho, steps_x0, steps_n = [], [], []
for rho in [round(0.1 + 0.05 * i, 2) for i in range(39)]:
    steps_rho.append(dict(method="restyle",
                          args=[vis2_args(X0D, rho, NMAXD), [0, 1, 2, 3, 4]],
                          label=f"rho = {rho:.2f}, R = {1/rho:.2f}"))
for x0 in [round(-3 + 0.1 * i, 1) for i in range(61)]:
    steps_x0.append(dict(method="restyle",
                         args=[vis2_args(x0, RHOD, NMAXD), [0, 1, 2, 3, 4]],
                         label=f"x0 = {x0:+.1f}"))
for nmax in range(3, 41):
    steps_n.append(dict(method="restyle",
                        args=[vis2_args(X0D, RHOD, nmax), [0, 1, 2, 3, 4]],
                        label=f"n_max = {nmax}"))

fig.update_layout(
    title="Radius of convergence R = 1/rho (Eq. 11): the fence post beyond "
          "which the series dies (Sec. 5.1)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[-8, 8], yaxis_range=[YMIN, YMAX],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    sliders=[
        dict(active=8, currentvalue={"prefix": "rho = "},
             pad={"t": 50}, steps=steps_rho),
        dict(active=30, currentvalue={"prefix": "x0 = "},
             pad={"t": 95}, steps=steps_x0),
        dict(active=9, currentvalue={"prefix": "n_max = "},
             pad={"t": 140}, steps=steps_n),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 3
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 3 — The Legendre polynomial family: termination, oscillation, normalization (Sec. 5.2, Eqs. 11, 14; Fig. 107)

Legendre's equation $(1 - x^2)y'' - 2xy' + n(n+1)y = 0$ (Eq. 1) has the
polynomial solutions (with normalization $P_n(1) = 1$, Eq. 8)

$$P_n(x) = \sum_{m=0}^{\lfloor n/2 \rfloor} (-1)^m
\frac{(2n - 2m)!}{2^n\, m!\, (n - m)!\, (n - 2m)!}\, x^{n - 2m} \quad (11),$$

propagated by Bonnet's recursion $(n+1)P_{n+1} = (2n+1)xP_n - nP_{n-1}$
(Eq. 14). The plot computes each $P_n$ **two independent ways at once** —
explicit series (11) and Bonnet recursion (14) — so you see two different
constructions land on the identical curve (the dashed navy line lies exactly
on the solid crimson one).

**Sliders.** *n* (0–8, default 3) marches through the family: every curve is
pinned to $P_n(1) = 1$ (fixed anchor dot at the right edge) while the number
of interior zeros grows with $n$ — the oscillation seed of orthogonality.
*x_mark* (−1–1, default 0.5) drags a vertical probe with a live readout of
$P_n$ at that point. (Per the intro convention, each slider recomputes the
shared probe/readout at the other slider's default.)
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 3 -- Legendre polynomials: explicit series (11) vs Bonnet recursion (14)
def P_series(n, x):
    # Explicit series (Eq. 11) with normalization P_n(1) = 1.
    y = np.zeros_like(x)
    for m in range(n // 2 + 1):
        c = ((-1) ** m * math.factorial(2 * n - 2 * m)
             / (2 ** n * math.factorial(m)
                * math.factorial(n - m) * math.factorial(n - 2 * m)))
        y = y + c * x ** (n - 2 * m)
    return y

def P_bonnet(n, x):
    # Bonnet recursion (Eq. 14): P_0 = 1, P_{k+1} = ((2k+1) x P_k - k P_{k-1})/(k+1).
    P0 = np.ones_like(x)
    if n == 0:
        return P0
    P1 = x.copy()
    for k in range(1, n):
        P0, P1 = P1, ((2 * k + 1) * x * P1 - k * P0) / (k + 1)
    return P1

xg = np.linspace(-1, 1, 240)
ND, XMD = 3, 0.5  # defaults: n = 3, x_mark = 0.5

fig = go.Figure()
fig.add_trace(go.Scatter(x=list(xg), y=list(P_series(ND, xg)), mode="lines",
                         line=dict(color="crimson", width=2.5),
                         name="P_n via explicit series (11)"))
fig.add_trace(go.Scatter(x=list(xg), y=list(P_bonnet(ND, xg)), mode="lines",
                         line=dict(color="navy", width=2, dash="dash"),
                         name="P_n via Bonnet recursion (14)"))
# Static anchor: normalization P_n(1) = 1 (Eq. 8) -- same for every n
fig.add_trace(go.Scatter(x=[1.0], y=[1.0], mode="markers",
                         marker=dict(color="black", size=10, symbol="diamond"),
                         name=r"$P_n(1) = 1$ anchor", hoverinfo="skip"))
# Active probe: vertical line (3), dot (4), readout text (5)
fig.add_trace(go.Scatter(x=[XMD, XMD], y=[-1.25, 1.25], mode="lines",
                         line=dict(color="gray", width=1.5, dash="dot"),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[XMD], y=[float(P_series(ND, np.array([XMD]))[0])],
                         mode="markers",
                         marker=dict(color="crimson", size=11),
                         name="probe point", hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[-0.98], y=[1.18], mode="text",
                         text=[f"$P_{{{ND}}}({XMD:.2f}) = "
                               f"{float(P_series(ND, np.array([XMD]))[0]):+.4f}$"],
                         textfont=dict(size=14), showlegend=False,
                         hoverinfo="skip"))

def vis3_probe(n, xm):
    # Probe geometry + readout for targets [3, 4, 5] (line, dot, text).
    val = float(P_series(n, np.array([xm]))[0])
    return ({"x": [[xm, xm], [xm], [-0.98]],
             "y": [[-1.25, 1.25], [val], [1.18]],
             "text": ["", "", [f"$P_{{{n}}}({xm:.2f}) = {val:+.4f}$"]]}), val

steps_n, steps_x = [], []
for n in range(0, 9):
    args_probe, _ = vis3_probe(n, XMD)
    read = args_probe["text"][2]
    args = {"x": [list(xg), list(xg)] + args_probe["x"],
            "y": [list(P_series(n, xg)), list(P_bonnet(n, xg))] + args_probe["y"],
            "text": ["", "", "", "", read]}
    steps_n.append(dict(method="restyle",
                        args=[args, [0, 1, 3, 4, 5]],
                        label=f"n = {n} (degree {n})"))
for i in range(41):
    xm = round(-1 + 0.05 * i, 2)
    args, _ = vis3_probe(ND, xm)
    steps_x.append(dict(method="restyle", args=[args, [3, 4, 5]],
                        label=f"x = {xm:+.2f}"))

fig.update_layout(
    title="Legendre polynomials P_n(x): series (11) and Bonnet recursion (14) "
          "agree exactly; oscillation grows with n (Sec. 5.2)",
    xaxis_title="x", yaxis_title="P_n(x)",
    xaxis_range=[-1.15, 1.15], yaxis_range=[-1.25, 1.25],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    sliders=[
        dict(active=ND, currentvalue={"prefix": "n = "},
             pad={"t": 50}, steps=steps_n),
        dict(active=20, currentvalue={"prefix": "x_mark = "},
             pad={"t": 95}, steps=steps_x),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 4
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 4 — The indicial equation in action: Case 1 → Case 2 transition (Sec. 5.3, Eqs. 4–8; Example 1)

For the Euler–Cauchy equation $x^2 y'' + b_0 x y' + c_0 y = 0$ the lowest
power forces the indicial equation (4)

$$r(r - 1) + b_0 r + c_0 = 0, \qquad
\operatorname{disc} = (b_0 - 1)^2 - 4 c_0 .$$

The roots are the *growth rates* at the singular point $x = 0$, and Theorem
2's case structure happens live: **Case 1** (disc > 0, distinct real roots)
gives the power basis $y_1 = x^{r_1}$, $y_2 = x^{r_2}$ (dashed pair); at the
discriminant collision **Case 2** (double root $r$) the second solution
*must* become the logarithm $y_2 = x^r \ln x$ (solid); disc < 0 gives the
complex-exponent pair $x^{\alpha}\cos(\beta \ln x)$,
$x^{\alpha}\sin(\beta \ln x)$. Drag $c_0$ through the parabola
$c_0 = \tfrac14 (b_0 - 1)^2$ (e.g. the grid points $(b_0, c_0) = (1, 0)$,
$(3, 1)$, $(-1, 1)$) and watch the case structure of Theorem 2 switch in
real time; the discriminant is printed in the readout.

**Sliders.** *b0* (−4–4, default 1), *c0* (−4–4, default 0), each
recomputing the basis at the other's default (intro convention).
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 4 -- indicial equation r(r-1) + b0 r + c0 = 0, basis solutions on (0, 4]
xg = np.linspace(0.05, 4.0, 130)
B0D, C0D = 1.0, 0.0

def vis4_traces(b0, c0):
    # Return dict for restyle of [y1, y2-case1, y2-case2(log), y2-complex,
    # readout] plus visibility list.
    p = b0 - 1.0
    disc = p * p - 4.0 * c0
    if disc > 1e-12:
        rt = math.sqrt(disc)
        r1, r2 = (-p + rt) / 2.0, (-p - rt) / 2.0
        y1 = xg ** r1
        y2 = xg ** r2
        read = (f"disc = {disc:+.2f} > 0: Case 1, r1 = {r1:.2f}, "
                f"r2 = {r2:.2f}")
        vis = [True, True, False, False, True]
    elif disc >= -1e-12:
        r = -p / 2.0
        y1 = xg ** r
        y2 = (xg ** r) * np.log(xg)
        read = f"disc = {disc:+.2f} = 0: Case 2, double root r = {r:.2f}, y2 = x^r ln x"
        vis = [True, False, True, False, True]
    else:
        a, b = -p / 2.0, math.sqrt(-disc) / 2.0
        y1 = (xg ** a) * np.cos(b * np.log(xg))
        y2 = (xg ** a) * np.sin(b * np.log(xg))
        read = (f"disc = {disc:+.2f} < 0: complex exponents "
                f"{a:.2f} +/- {b:.2f}i")
        vis = [True, False, False, True, True]
    clip = lambda v: np.where(np.abs(v) > 40, np.nan, v)
    return ({"x": [list(xg), list(xg), list(xg), list(xg), [-3.9]],
             "y": [list(clip(y1)), list(clip(y2)), list(clip(y2)),
                   list(clip(y2)), [4.15]],
             "text": ["", "", "", "", [read]]},
            vis)

fig = go.Figure()
args0, vis0 = vis4_traces(B0D, C0D)
fig.add_trace(go.Scatter(x=args0["x"][0], y=args0["y"][0], mode="lines",
                         line=dict(color="crimson", width=3),
                         name="y1 (first basis solution)"))
fig.add_trace(go.Scatter(x=args0["x"][1], y=args0["y"][1], mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="y2 = x^r2 (Case 1)", visible=vis0[1]))
fig.add_trace(go.Scatter(x=args0["x"][2], y=args0["y"][2], mode="lines",
                         line=dict(color="royalblue", width=2.5),
                         name="y2 = x^r ln x (Case 2)", visible=vis0[2]))
fig.add_trace(go.Scatter(x=args0["x"][3], y=args0["y"][3], mode="lines",
                         line=dict(color="royalblue", width=2, dash="dash"),
                         name="y2 = x^a sin(b ln x) (complex)",
                         visible=vis0[3]))
fig.add_trace(go.Scatter(x=args0["x"][4], y=args0["y"][4], mode="text",
                         text=args0["text"], textfont=dict(size=14),
                         showlegend=False, hoverinfo="skip"))

steps_b0, steps_c0 = [], []
for b0 in [round(-4 + 0.5 * i, 1) for i in range(17)]:
    args, vis = vis4_traces(b0, C0D)
    steps_b0.append(dict(method="restyle",
                         args=[{**args, "visible": vis}, [0, 1, 2, 3, 4]],
                         label=f"b0 = {b0:+.1f} (c0 = {C0D:+.1f})"))
for c0 in [round(-4 + 0.5 * i, 1) for i in range(17)]:
    args, vis = vis4_traces(B0D, c0)
    steps_c0.append(dict(method="restyle",
                         args=[{**args, "visible": vis}, [0, 1, 2, 3, 4]],
                         label=f"c0 = {c0:+.1f} (b0 = {B0D:+.1f})"))

fig.update_layout(
    title="Indicial equation r(r-1) + b0 r + c0 = 0 (Sec. 5.3, Eq. 4): "
          "growth rates at the singular point x = 0",
    xaxis_title="x", yaxis_title="y(x)",
    xaxis_range=[0, 4], yaxis_range=[-3, 4.5],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    annotations=[dict(x=0.05, y=-2.7, text="singular point x = 0",
                      showarrow=False, font=dict(size=12, color="gray"))],
    sliders=[
        dict(active=10, currentvalue={"prefix": "b0 = "},
             pad={"t": 50}, steps=steps_b0),
        dict(active=8, currentvalue={"prefix": "c0 = "},
             pad={"t": 95}, steps=steps_c0),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 5
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 5 — Bessel functions from their series: factorial convergence and the damped-cosine asymptote (Sec. 5.4, Eqs. 11, 14; Fig. 110)

The defining series of the Bessel function of the first kind is

$$J_n(x) = \sum_{m=0}^{\infty} \frac{(-1)^m\, x^{2m+n}}
{2^{2m+n}\, m!\, (n+m)!} \quad (11),$$

and for large $x$ the equation $y'' \approx 0$ swamps $y'/x$ and
$\nu^2/x^2$, giving the asymptote (Eq. 14)

$$J_\nu(x) \sim \sqrt{\frac{2}{\pi x}}\,
\cos\!\left(x - \frac{\nu\pi}{2} - \frac{\pi}{4}\right).$$

The solid crimson curve is the partial sum of (11) truncated at $M$ terms —
a polynomial of degree $2M + n$; the dashed navy curve is the asymptote
(14); the faint band is the envelope $\pm\sqrt{2/(\pi x)}$. Raising $M$
makes the polynomial snap onto the smooth damped oscillation within a
handful of terms — the factorial in $(n+m)!$ is the convergence engine —
while walking $n$ slides the phase exactly as the $-\tfrac{n\pi}{2}$ term
predicts. The aha: $J_n$ is *not* a sine with a decaying amplitude glued
on; the irregular zero spacing is already encoded in the coefficients, and
the asymptote visibly locks onto the true curve.

**Sliders.** Combined *M, n* (M = 1–30, n = 0–5; default M = 8, n = 0)
restyles the series partial sum and the asymptote together; *x_max*
(2–25, default 15) relayouts the window.
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 5 -- J_n partial sums (Eq. 11) vs asymptote (Eq. 14) with envelope
x = np.linspace(0.5, 25, 220)
MD, ND5 = 8, 0  # defaults

def J_series(n, x, M):
    # Partial sum of the defining series (Eq. 11), M terms.
    y = np.zeros_like(x)
    for m in range(M):
        y = y + ((-1) ** m * x ** (2 * m + n)
                 / (2.0 ** (2 * m + n)
                    * math.factorial(m) * math.factorial(n + m)))
    return y

def J_asym(n, x):
    # Asymptotic form (Eq. 14).
    return np.sqrt(2.0 / (np.pi * x)) * np.cos(x - n * np.pi / 2 - np.pi / 4)

fig = go.Figure()
# Static envelope band (depends only on x -- added once)
env = np.sqrt(2.0 / (np.pi * x))
fig.add_trace(go.Scatter(x=list(x), y=list(env), mode="lines",
                         line=dict(color="gray", width=1),
                         name=r"$+\sqrt{2/(\pi x)}$ envelope",
                         hoverinfo="skip"))
fig.add_trace(go.Scatter(x=list(x), y=list(-env), mode="lines",
                         fill="tonexty", fillcolor="rgba(150,150,150,0.15)",
                         line=dict(color="gray", width=1),
                         name="envelope band", hoverinfo="skip"))
# Active: partial sum (2), asymptote (3)
fig.add_trace(go.Scatter(x=list(x), y=list(J_series(ND5, x, MD)),
                         mode="lines", line=dict(color="crimson", width=2.5),
                         name="partial sum of series (11)"))
fig.add_trace(go.Scatter(x=list(x), y=list(J_asym(ND5, x)), mode="lines",
                         line=dict(color="navy", width=2, dash="dash"),
                         name="asymptote (14)"))

steps_Mn, steps_x = [], []
for n in range(0, 6):
    for M in range(1, 31):
        steps_Mn.append(dict(
            method="restyle",
            args=[{"x": [list(x), list(x)],
                   "y": [list(J_series(n, x, M)), list(J_asym(n, x))]},
                  [2, 3]],
            label=f"M = {M}, n = {n}",
        ))
for i in range(47):
    xmax = round(2 + 0.5 * i, 1)
    steps_x.append(dict(method="relayout",
                        args=[{"xaxis.range": [0.5, xmax],
                               "yaxis.range": [-1.05, 1.05]}],
                        label=f"x <= {xmax:g}"))

fig.update_layout(
    title="J_n(x) from its series (11): factorial convergence onto the "
          "damped-cosine asymptote (14) (Sec. 5.4, Fig. 110)",
    xaxis_title="x", yaxis_title="J_n(x)",
    xaxis_range=[0.5, 15], yaxis_range=[-1.05, 1.05],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    sliders=[
        dict(active=7, currentvalue={"prefix": "M, n = "},
             pad={"t": 50}, steps=steps_Mn),
        dict(active=26, currentvalue={"prefix": "x_max = "},
             pad={"t": 95}, steps=steps_x),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 6
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 6 — $J_\nu$ and $J_{-\nu}$: why integer order kills the second solution (Sec. 5.4, Eqs. 20, 24, 25)

For any $\nu \geq 0$ the gamma-function extension of the series is

$$J_\nu(x) = x^\nu \sum_{m=0}^{\infty}
\frac{(-1)^m x^{2m}}{2^{2m+\nu}\, m!\, \Gamma(\nu + m + 1)} \quad (20),$$

and replacing $\nu \to -\nu$ gives the candidate second solution $J_{-\nu}$
(Eq. 24). For non-integer $\nu$ the two part company visibly — the dashed
one dives like $x^{-\nu}$ near the singular point while the solid one
vanishes like $x^{\nu}$ — a basis $\{J_\nu, J_{-\nu}\}$ of
$y = c_1 J_\nu + c_2 J_{-\nu}$. But at integer order the gamma poles
swallow the first $n$ coefficients of $J_{-\nu}$ and the dashed curve
collapses onto $\pm$ the solid one — exactly Eq. (25),
$J_{-n}(x) = (-1)^n J_n(x)$: linear independence dies, and the stage is set
for the Bessel functions of the second kind $Y_\nu$ of Sec. 5.5. The aha is
the collapse itself — a discrete catastrophe (integer $\nu$) read off a
continuous slider.

**Sliders.** *nu* (0.05–3.05, default 0.5) restyles both series sums;
*x_max* (1–12, default 10) relayouts the window.
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 6 -- J_nu vs J_{-nu} from the gamma-extended series (Eqs. 20, 24, 25)
x = np.linspace(0.08, 12, 280)
NUD = 0.5  # default nu

def Jnu_gamma(nu, x, M=40):
    # J_nu via the gamma-extended series (Eq. 20); nu may be negative.
    # At integer order the gamma poles zero the offending coefficients,
    # reproducing J_{-n} = (-1)^n J_n (Eq. 25) automatically.
    y = np.zeros_like(x)
    with np.errstate(divide="ignore", invalid="ignore"):
        for m in range(M):
            g = gamma(nu + m + 1.0)
            if not np.isfinite(g):
                continue  # 1/Gamma = 0 at gamma poles
            y = y + ((-1) ** m * x ** (2 * m + nu)
                     / (2.0 ** (2 * m + nu)
                        * math.factorial(m) * float(g)))
    return np.where(np.abs(y) > 40, np.nan, y)

fig = go.Figure()
fig.add_trace(go.Scatter(x=list(x), y=list(Jnu_gamma(NUD, x)),
                         mode="lines", line=dict(color="crimson", width=2.5),
                         name=r"$J_\nu(x)$ (solid)"))
fig.add_trace(go.Scatter(x=list(x), y=list(Jnu_gamma(-NUD, x)),
                         mode="lines", line=dict(color="royalblue", width=2,
                                                 dash="dash"),
                         name=r"$J_{-\nu}(x)$ (dashed)"))

steps_nu, steps_x = [], []
for i in range(61):
    nu = round(0.05 + 0.05 * i, 2)
    steps_nu.append(dict(
        method="restyle",
        args=[{"x": [list(x), list(x)],
               "y": [list(Jnu_gamma(nu, x)), list(Jnu_gamma(-nu, x))]},
              [0, 1]],
        label=f"nu = {nu:.2f}" + ("  (integer!)" if abs(nu - round(nu)) < 1e-9
                                  and round(nu) >= 1 else "")))
for i in range(23):
    xmax = round(1 + 0.5 * i, 1)
    steps_x.append(dict(method="relayout",
                        args=[{"xaxis.range": [0, xmax],
                               "yaxis.range": [-6, 6]}],
                        label=f"x <= {xmax:g}"))

fig.update_layout(
    title=r"$J_\nu$ vs $J_{-\nu}$ (Eqs. 20, 24): drag nu across an integer "
          "and watch the second solution collapse (Eq. 25)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[0, 10], yaxis_range=[-6, 6],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    annotations=[dict(x=0.15, y=5.4, text="singular point x = 0",
                      showarrow=False, font=dict(size=12, color="gray"))],
    sliders=[
        dict(active=9, currentvalue={"prefix": "nu = "},
             pad={"t": 50}, steps=steps_nu),
        dict(active=18, currentvalue={"prefix": "x_max = "},
             pad={"t": 95}, steps=steps_x),
    ],
)
fig.show()
"""))

# ---------------------------------------------------------------- Vis 7
cells.append(nbf.v4.new_markdown_cell(
r"""## Vis 7 — The two-dimensional solution space: $J_n$, $Y_n$ and the general solution (Sec. 5.5, Eqs. 6, 7, 9; Fig. 112)

At integer order the indicial roots collide and $J_{-n} = (-1)^n J_n$ (Eq.
25 of Sec. 5.4) destroys the second solution, so Bessel's equation demands
a logarithm. The ansatz $y_2 = J_0 \ln x + \sum A_m x^m$ produces the
harmonic numbers $h_m = 1 + \tfrac12 + \cdots + \tfrac1m$ and, normalized
with $a = 2/\pi$, $b = \gamma - \ln 2$ (Euler's constant), the standard
second kind (Eq. 6)

$$Y_0(x) = \frac{2}{\pi}\left[\left(\ln\frac{x}{2} + \gamma\right) J_0(x)
+ \sum_{m=1}^{\infty} \frac{(-1)^{m+1} h_m}{2^{2m} (m!)^2} x^{2m}\right],$$

unified for all orders by $Y_\nu = \frac{1}{\sin \nu\pi}
\left[J_\nu \cos \nu\pi - J_{-\nu}\right]$ (Eq. 7). The payoff is Theorem
1, Eq. (9): for **every** $\nu$ the general solution of Bessel's equation
is

$$y(x) = c_1 J_\nu(x) + c_2 Y_\nu(x).$$

With $c_2 = 0$ the bold curve is the regular oscillation that any physical
membrane problem must keep at the axis; nudging $c_2$ injects the
logarithmic singularity — the curve plunges like $\tfrac{2}{\pi}\ln x$ near
$x = 0$ — and the slider plane sweeps out the entire two-dimensional
solution space. The aha: $Y_\nu$ is not an exotic appendix but the *only*
way to complete the basis at integer order, and a boundary condition at the
origin is exactly the physical statement "choose $c_2 = 0$".

**Sliders.** *c1* (−2–2, default 1), *c2* (−2–2, default 0) each recompute
the bold combination at the other's default; *n_order* (0–3, default 0)
restyles the faint $J_n$, $Y_n$ reference pair (Fig. 112) and the
combination at $(c_1, c_2) = (1, 0)$.
"""))

cells.append(nbf.v4.new_code_cell(
r"""# Vis 7 -- general solution y = c1 J_n + c2 Y_n (Sec. 5.5, Eq. 9; Fig. 112)
x = np.linspace(0.05, 12, 300)
C1D, C2D, ND7 = 1.0, 0.0, 0

fig = go.Figure()
# Faint reference pair J_n, Y_n (restyled by the n_order slider)
fig.add_trace(go.Scatter(x=list(x), y=list(jv(ND7, x)), mode="lines",
                         line=dict(color="gray", width=1.5),
                         name=r"$J_n$ (reference)"))
fig.add_trace(go.Scatter(x=list(x), y=list(yv(ND7, x)), mode="lines",
                         line=dict(color="gray", width=1.5, dash="dot"),
                         name=r"$Y_n$ (reference)"))
# Bold active combination
fig.add_trace(go.Scatter(x=list(x),
                         y=list(C1D * jv(ND7, x) + C2D * yv(ND7, x)),
                         mode="lines", line=dict(color="crimson", width=3),
                         name=r"$y = c_1 J_n + c_2 Y_n$"))

steps_c1, steps_c2, steps_n = [], [], []
for i in range(41):
    c1 = round(-2 + 0.1 * i, 1)
    steps_c1.append(dict(
        method="restyle",
        args=[{"x": [list(x)],
               "y": [list(c1 * jv(ND7, x) + C2D * yv(ND7, x))]},
              [2]],
        label=f"c1 = {c1:+.1f} (c2 = {C2D:+.1f})"))
for i in range(41):
    c2 = round(-2 + 0.1 * i, 1)
    steps_c2.append(dict(
        method="restyle",
        args=[{"x": [list(x)],
               "y": [list(C1D * jv(ND7, x) + c2 * yv(ND7, x))]},
              [2]],
        label=f"c2 = {c2:+.1f} (c1 = {C1D:+.1f})"))
for n in range(0, 4):
    steps_n.append(dict(
        method="restyle",
        args=[{"x": [list(x)] * 3,
               "y": [list(jv(n, x)), list(yv(n, x)),
                     list(C1D * jv(n, x) + C2D * yv(n, x))]},
              [0, 1, 2]],
        label=f"n = {n}"))

fig.update_layout(
    title="General solution y = c1 J_n + c2 Y_n (Sec. 5.5, Eq. 9): "
          "c2 = 0 is the physical choice at the axis",
    xaxis_title="x", yaxis_title="y(x)",
    xaxis_range=[0, 12], yaxis_range=[-4, 1.6],
    template="plotly_white", height=580,
    legend=dict(x=1.02, y=1.0),
    annotations=[dict(x=0.12, y=-3.6,
                      text=r"$Y_n \sim -\frac{(n-1)!}{\pi}(2/x)^n$ "
                           r"(n>=1), $\frac{2}{\pi}\ln x$ (n=0)",
                      showarrow=False, font=dict(size=12, color="gray"))],
    sliders=[
        dict(active=30, currentvalue={"prefix": "c1 = "},
             pad={"t": 50}, steps=steps_c1),
        dict(active=20, currentvalue={"prefix": "c2 = "},
             pad={"t": 95}, steps=steps_c2),
        dict(active=ND7, currentvalue={"prefix": "n_order = "},
             pad={"t": 140}, steps=steps_n),
    ],
)
fig.show()
"""))

OUTRO = r"""---

## Reading guide

Work through the visualizations in order — they mirror the chapter's logic:
Sec. 5.1 (Vis 1–2) establishes *why* series solutions exist and where they
die; Sec. 5.2 (Vis 3) shows polynomial termination producing the classical
orthogonal family; Sec. 5.3 (Vis 4) widens the ansatz to $x^r \sum a_m x^m$
and exposes the case structure of the indicial equation; Secs. 5.4–5.5
(Vis 5–7) run the same machinery on Bessel's equation, where the failure of
the second power solution at integer order forces the logarithmic Bessel
functions of the second kind $Y_n$ and completes the general solution
$y = c_1 J_n + c_2 Y_n$.

Each plot is a live experiment: change a slider, then ask *which equation
of the chapter predicts this motion?* The answers are Eqs. (8) and (11) of
Sec. 5.1, Eq. (14) of Sec. 5.2, Theorem 2 of Sec. 5.3, and Eqs. (14), (25),
(6)–(9) of Secs. 5.4–5.5.
"""

cells.append(nbf.v4.new_markdown_cell(OUTRO))

# ---------------------------------------------------------------- write
out = sys.argv[1] if len(sys.argv) > 1 else "ch05_visual.ipynb"
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python",
                   "name": "python3"},
    "language_info": {"name": "python"},
}
nbf.write(nb, out)
print(f"wrote {out} with {len(cells)} cells "
      f"({sum(1 for c in cells if c.cell_type == 'markdown')} markdown, "
      f"{sum(1 for c in cells if c.cell_type == 'code')} code)")
