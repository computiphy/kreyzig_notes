#!/usr/bin/env python3
"""Deterministic builder for ch02_visual.ipynb (kreyszig-visual-lab, Chapter 2).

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
"""# Kreyzig Chapter 2 — Second-Order Linear ODEs: Interactive Visual Lab

A second-order linear ODE $y'' + p(x)\\,y' + q(x)\\,y = r(x)$ has a
two-dimensional solution space: **two** linearly independent solutions form a
basis, and every solution is a combination $y = c_1 y_1 + c_2 y_2$. Chapter 2
builds the whole machinery on that fact — the characteristic-equation
trichotomy (Sec. 2.2), the damped mass–spring and RLC models (Secs. 2.4, 2.8,
2.9), the Wronskian test (Sec. 2.6), undetermined coefficients (Sec. 2.7) and
variation of parameters (Sec. 2.10). Every panel below uses native client-side
Plotly sliders (`restyle` on the active trace only) so dragging a slider
updates instantly in Google Colab with zero Python round-trips.
"""))

# ---------------------------------------------------------------- Vis 1
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 1 — The superposition family of $y'' + y = 0$ (Sec. 2.1, Ex. 4, Fig. 29)

$\\cos x$ and $\\sin x$ are solutions of $y'' + y = 0$, and by the
superposition principle so is every combination $y = c_1 \\cos x +
c_2 \\sin x$. The faint gray curves are a fan of sibling members; the bold
crimson curve is the active member with the Example 4 initial displacement
$c_1 = 3.0$ held fixed, and the dotted blue segment is its tangent at $x = 0$
whose slope is $c_2 = y'(0)$. Drag `c_2` and watch the curve pivot around the
fixed initial point $(0, 3.0)$; at $c_2 = -0.5$ you recover Example 4's IVP
solution $y = 3.0 \\cos x - 0.5 \\sin x$ (Fig. 29), whose tangent meets the
$x$-axis at $x = 3.0/0.5 = 6.0$.

**Slider:** `c_2` (initial slope): $-4.0$ to $4.0$, step $0.1$, default
$-0.5$."""))

CODE1 = IMPORTS + """
x = np.linspace(0.0, 4 * np.pi, 500)
c2_values = np.round(np.arange(-4.0, 4.01, 0.1), 1)
active_idx = int(np.argmin(np.abs(c2_values + 0.5)))

fig = go.Figure()
# Static ghost fan (traces 0..7): siblings spanning the (c1, c2) plane
for cs in ((3.0, -3.0), (3.0, -2.0), (3.0, -1.0), (3.0, 1.0),
           (3.0, 2.0), (3.0, 3.0), (1.0, -0.5), (5.0, -0.5)):
    fig.add_trace(go.Scatter(
        x=x, y=cs[0] * np.cos(x) + cs[1] * np.sin(x), mode="lines",
        line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))
# Active curve (trace 8) + tangent segment at x=0 (trace 9)
fig.add_trace(go.Scatter(
    x=x, y=3.0 * np.cos(x) - 0.5 * np.sin(x), mode="lines",
    line=dict(color="crimson", width=3),
    name="y = 3.0 cos x - 0.5 sin x (Ex. 4 IVP)",
))
fig.add_trace(go.Scatter(
    x=[-1.0, 1.0], y=[3.5, 2.5], mode="lines",
    line=dict(color="royalblue", width=2, dash="dot"),
    showlegend=False, hoverinfo="skip",
))

steps = [
    dict(
        method="restyle",
        args=[
            {"y": [3.0 * np.cos(x) + c * np.sin(x), [3.0 - c, 3.0 + c]],
             "name": [f"y = 3.0 cos x + {c:.1f} sin x", ""]},
            [8, 9],
        ],
        label=f"{c:.1f}",
    )
    for c in c2_values
]

fig.update_layout(
    title="Superposition family of y'' + y = 0: y = 3.0 cos x + c_2 sin x (Ex. 4)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[0, 4 * np.pi], yaxis_range=[-4.5, 4.5],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "c_2 = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 2
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 2 — Characteristic roots and the three solution cases (Sec. 2.2)

For $y'' + ay' + by = 0$ the ansatz $y = e^{\\lambda x}$ gives the
characteristic equation $\\lambda^2 + a\\lambda + b = 0$. With $b = 3$ held
fixed, the left panel shows both roots
$\\lambda_{1,2} = -\\frac{a}{2} \\pm \\sqrt{(a/2)^2 - 3}$ moving in the
complex plane (gray locus = full trajectory for $-8 \\le a \\le 8$; since
$\\lambda_1 \\lambda_2 = b = 3$, the complex pair slides along the circle
$|\\lambda| = \\sqrt{3}$). The right panel draws the matching real basis:
$e^{\\lambda_1 x}, e^{\\lambda_2 x}$ (Case I), $(1+x)e^{-ax/2},\\,
x e^{-ax/2}$ (Case II), $e^{-ax/2}\\cos vx,\\, e^{-ax/2}\\sin vx$
(Case III). Drag `a` through $\\pm 2\\sqrt{3} \\approx \\pm 3.46$ and watch
the two real roots **collide** into a double root, then re-emerge as a
rotating damped-oscillatory pair — the trichotomy that Secs. 2.4, 2.8 and
2.9 apply to springs and circuits.

**Slider:** `a` (coefficient of $y'$): $-4.0$ to $4.0$, step $0.2$ (plus the
exact collision points $\\pm 2\\sqrt{3}$), default $1.0$. The $y$-axis of the
right panel is clipped to $[-4, 4]$ so fast growth never squashes the plot."""))

CODE2A = IMPORTS + """
b = 3.0
a_loc = np.linspace(-8.0, 8.0, 800)
disc = (a_loc / 2) ** 2 - b
re = -a_loc / 2
im_r = np.sqrt(np.clip(disc, 0.0, None))
im_c = np.sqrt(np.clip(-disc, 0.0, None))
rx1 = np.where(disc >= 0, re + im_r, np.nan)
rx2 = np.where(disc >= 0, re - im_r, np.nan)
zeroes = np.where(disc >= 0, 0.0, np.nan)
cx = np.where(disc < 0, re, np.nan)
cy1 = np.where(disc < 0, im_c, np.nan)
cy2 = np.where(disc < 0, -im_c, np.nan)

def basis(a_val, xs):
    d = (a_val / 2) ** 2 - b
    if abs(d) < 1e-9:
        return ([(1.0 + xs) * np.exp(-a_val / 2 * xs),
                 xs * np.exp(-a_val / 2 * xs)],
                "Case II: double root", ["(1+x)e^(-ax/2)", "x e^(-ax/2)"])
    if d > 0:
        r1 = -a_val / 2 + np.sqrt(d)
        r2 = -a_val / 2 - np.sqrt(d)
        return ([np.exp(r1 * xs), np.exp(r2 * xs)], "Case I: distinct real",
                [f"e^({r1:.2f}x)", f"e^({r2:.2f}x)"])
    v = np.sqrt(-d)
    return ([np.exp(-a_val / 2 * xs) * np.cos(v * xs),
             np.exp(-a_val / 2 * xs) * np.sin(v * xs)],
            "Case III: complex pair",
            ["e^(-ax/2) cos vx", "e^(-ax/2) sin vx"])

x = np.linspace(0.0, 4.0, 400)
a_values = sorted(set(np.round(np.arange(-4.0, 4.01, 0.2), 2))
                  | {round(2 * np.sqrt(3), 4), round(-2 * np.sqrt(3), 4)})
active_idx = int(np.argmin(np.abs(np.array(a_values) - 1.0)))
(y1_0, y2_0), lab_0, names_0 = basis(a_values[active_idx], x)
d0 = (a_values[active_idx] / 2) ** 2 - b
r1_0 = -a_values[active_idx] / 2 + np.sqrt(abs(d0))
i1_0 = np.sqrt(abs(-d0)) if d0 < 0 else 0.0
lab_full = lab_0 + (f"  lam = {-a_values[active_idx] / 2:.2f} +/- {i1_0:.2f} i"
                    if d0 < 0 else f"  lam1 = {r1_0:.2f}")

fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=("Characteristic roots in the lambda-plane",
                    "Real basis solutions of y'' + a y' + 3 y = 0"))
# Static root locus (traces 0, 1)
fig.add_trace(go.Scatter(x=np.concatenate([rx1, [np.nan], rx2]),
                         y=np.concatenate([zeroes, [np.nan], zeroes]),
                         mode="lines", line=dict(color="lightgray", width=1),
                         showlegend=False, hoverinfo="skip"),
              row=1, col=1)
fig.add_trace(go.Scatter(x=np.concatenate([cx, [np.nan], cx]),
                         y=np.concatenate([cy1, [np.nan], cy2]),
                         mode="lines", line=dict(color="lightgray", width=1),
                         showlegend=False, hoverinfo="skip"),
              row=1, col=1)
# Active root markers (traces 2, 3)
fig.add_trace(go.Scatter(x=[(-a_values[active_idx] / 2) if d0 < 0 else r1_0],
                         y=[i1_0], mode="markers",
                         marker=dict(color="crimson", size=13),
                         name=lab_full), row=1, col=1)
fig.add_trace(go.Scatter(x=[(-a_values[active_idx] / 2) if d0 < 0
                            else (-a_values[active_idx] / 2 - np.sqrt(d0))],
                         y=[-i1_0 if d0 < 0 else 0.0], mode="markers",
                         marker=dict(color="royalblue", size=13),
                         showlegend=False, hoverinfo="skip"), row=1, col=1)
# Active basis curves (traces 4, 5)
fig.add_trace(go.Scatter(x=x, y=y1_0, mode="lines",
                         line=dict(color="crimson", width=2.5),
                         name=names_0[0]), row=1, col=2)
fig.add_trace(go.Scatter(x=x, y=y2_0, mode="lines",
                         line=dict(color="royalblue", width=2.5),
                         name=names_0[1]), row=1, col=2)
"""

CODE2B = """
steps = []
for a_val in a_values:
    (yb1, yb2), lab, names = basis(a_val, x)
    d = (a_val / 2) ** 2 - b
    rp = -a_val / 2 + np.sqrt(abs(d))
    ip = np.sqrt(abs(-d)) if d < 0 else 0.0
    lf = lab + (f"  lam = {-a_val / 2:.2f} +/- {ip:.2f} i" if d < 0
                else f"  lam1 = {rp:.2f}")
    steps.append(dict(
        method="restyle",
        args=[{"x": [[(-a_val / 2) if d < 0 else rp],
                     [(-a_val / 2) if d < 0
                      else (-a_val / 2 - np.sqrt(d))], x, x],
               "y": [[ip], [-ip if d < 0 else 0.0], yb1, yb2],
               "name": [lf, "", names[0], names[1]]},
              [2, 3, 4, 5]],
        label=f"{a_val:.2f}"))

fig.update_layout(
    title="Characteristic roots of lam^2 + a lam + 3 = 0 and the real basis",
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "a = "},
                  pad={"t": 50}, steps=steps)],
)
fig.update_xaxes(range=[-4.6, 4.6], title_text="Re lam", row=1, col=1)
fig.update_yaxes(range=[-3.0, 3.0], title_text="Im lam", row=1, col=1)
fig.update_xaxes(range=[0, 4], title_text="x", row=1, col=2)
fig.update_yaxes(range=[-4.0, 4.0], title_text="y", row=1, col=2)
fig.show()
"""
CODE2 = CODE2A + CODE2B

# ---------------------------------------------------------------- Vis 3
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 3 — Sweeping the damping through all three regimes (Sec. 2.4, Ex. 2, Figs. 37–40)

Newton's second law with Hooke's law and a dashpot gives
$my'' + cy' + ky = 0$; the chapter's Example 2 system ($m = 10$, $k = 90$,
$y(0) = 0.16$, $y'(0) = 0$) is held fixed while `c` sweeps $0$ to $120$. The
regime is selected by $c^2$ vs. $4mk = 3600$: **overdamped** (two negative
real roots, e.g. $c = 100$ gives $y = -0.02e^{-9t} + 0.18e^{-t}$),
**critically damped** at $c = 60$ (double root $-3$,
$y = (0.16 + 0.48t)e^{-3t}$, dashed crimson), and **underdamped** (complex
roots $-\\alpha \\pm i\\nu^*$, e.g. $c = 10$ gives $-0.5 \\pm 2.96i$). The
legend reports the current roots live. The "aha": critical damping is exactly
the value of $c$ where the curve stops crossing zero — the boundary between
"thick honey" and "bouncy spring" motion.

**Slider:** `c` (damping constant): $0$ to $120$, step $1$, default $10$."""))

CODE3 = IMPORTS + """
m, k = 10.0, 90.0
t = np.linspace(0.0, 8.0, 600)
c_values = list(range(0, 121, 1))
active_idx = c_values.index(10)

def soln(c):
    disc = c * c - 4 * m * k
    if disc > 1e-9:
        r1 = (-c + np.sqrt(disc)) / (2 * m)
        r2 = (-c - np.sqrt(disc)) / (2 * m)
        A = -0.16 * r2 / (r1 - r2)
        B = 0.16 * r1 / (r1 - r2)
        return (A * np.exp(r1 * t) + B * np.exp(r2 * t),
                f"c = {c}: overdamped, roots {r1:.2f}, {r2:.2f}")
    if abs(disc) <= 1e-9:
        return ((0.16 + 0.48 * t) * np.exp(-3.0 * t),
                f"c = {c}: CRITICAL damping, double root -3.00")
    alpha = c / (2 * m)
    beta = np.sqrt(k / m - alpha ** 2)
    return (np.exp(-alpha * t) * (0.16 * np.cos(beta * t)
                                  + 0.16 * alpha / beta * np.sin(beta * t)),
            f"c = {c}: underdamped, roots {-alpha:.2f} +/- {beta:.2f} i")

y0, name0 = soln(10)
fig = go.Figure()
# Static critical-damping reference (trace 0)
fig.add_trace(go.Scatter(
    x=t, y=(0.16 + 0.48 * t) * np.exp(-3.0 * t), mode="lines",
    line=dict(color="crimson", width=2, dash="dash"),
    name="Ex. 2 critical damping c=60: (0.16+0.48t)e^(-3t)",
))
# Active trajectory (trace 1)
fig.add_trace(go.Scatter(x=t, y=y0, mode="lines",
                         line=dict(color="royalblue", width=3),
                         name=name0))

steps = [
    dict(
        method="restyle",
        args=[{"y": [soln(c)[0]], "name": [soln(c)[1]]}, [1]],
        label=f"{c}",
    )
    for c in c_values
]

fig.update_layout(
    title="Damped mass-spring 10 y'' + c y' + 90 y = 0, y(0)=0.16 (Ex. 2)",
    xaxis_title="t", yaxis_title="y",
    xaxis_range=[0, 8], yaxis_range=[-0.2, 0.25],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "c = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 4
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 4 — The Wronskian of the sinusoidal basis (Sec. 2.6, Ex. 1, Thm. 2)

$y_1 = \\cos \\nu x$ and $y_2 = \\sin \\nu x$ solve $y'' + \\nu^2 y = 0$ with
Wronskian $W = y_1 y_2' - y_2 y_1' = \\nu \\cos^2 \\nu x + \\nu \\sin^2
\\nu x = \\nu$ — a horizontal trace (black) whose height is $\\nu$ for every
$x$: Abel's formula $W = c\\exp(-\\int p\\,dt)$ with $p \\equiv 0$ made
visible. Drag `nu` and both curves oscillate faster while $W$ stays perfectly
constant in $x$; Theorem 2's test — $W \\neq 0$ at one point certifies
independence everywhere — is read off at a glance. At $\\nu = 0$ the pair
collapses onto $y_2 \\equiv 0$ with $W = 0$: exactly the dependent case the
theorem excludes.

**Slider:** `nu` (frequency): $0$ to $4.0$, step $0.05$, default $1.0$."""))

CODE4 = IMPORTS + """
x = np.linspace(0.0, 4 * np.pi, 600)
nu_values = np.round(np.arange(0.0, 4.01, 0.05), 2)
active_idx = int(np.argmin(np.abs(nu_values - 1.0)))

fig = go.Figure()
# Active curves (traces 0, 1) + Wronskian level (trace 2)
fig.add_trace(go.Scatter(x=x, y=np.cos(x), mode="lines",
                         line=dict(color="royalblue", width=2.5),
                         name="y1 = cos(1.00 x)"))
fig.add_trace(go.Scatter(x=x, y=np.sin(x), mode="lines",
                         line=dict(color="green", width=2.5),
                         name="y2 = sin(1.00 x)"))
fig.add_trace(go.Scatter(x=[0.0, 4 * np.pi], y=[1.0, 1.0], mode="lines",
                         line=dict(color="black", width=2, dash="dash"),
                         name="W = 1.00 (constant in x)"))

steps = [
    dict(
        method="restyle",
        args=[{"y": [np.cos(n * x), np.sin(n * x), [n, n]],
               "name": [f"y1 = cos({n:.2f} x)", f"y2 = sin({n:.2f} x)",
                        f"W = {n:.2f} (constant in x)"]},
              [0, 1, 2]],
        label=f"{n:.2f}",
    )
    for n in nu_values
]

fig.update_layout(
    title="Wronskian of the basis cos(nx), sin(nx) of y'' + n^2 y = 0",
    xaxis_title="x", yaxis_title="y, W",
    xaxis_range=[0, 4 * np.pi], yaxis_range=[-1.6, 4.4],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "nu = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 5
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 5 — A parabola backbone and the oscillation about it (Sec. 2.7, Ex. 1, Fig. 50)

The guess $y_p = K_2 x^2 + K_1 x + K_0$ for $y'' + y = 0.001x^2$ yields
$y_p = 0.001x^2 - 0.002$ (crimson dashed), and Example 1's IVP
$y(0) = 0$, $y'(0) = 1.5$ gives $y = 0.002\\cos x + 1.5\\sin x +
0.001x^2 - 0.002$ (green dashed, $0 \\le x \\le 40$). The bold blue curve is
$0.002\\cos x + B\\sin x + y_p$: the cosine amplitude $A = 0.002$ is held
fixed — Fig. 50 notes it is smaller by a factor of about $1/1000$, i.e.
invisible — while `B` (the initial slope) rides on the growing parabola. The
"aha" is the structural theorem $y = y_h + y_p$ made visible: $y_p$ carries
the response to the forcing, $y_h$ carries the initial conditions, and
neither part knows about the other's job.

**Slider:** `B` (sin coefficient / initial slope): $-3.0$ to $3.0$, step
$0.05$, default $1.5$."""))

CODE5 = IMPORTS + """
x = np.linspace(0.0, 40.0, 800)
B_values = np.round(np.arange(-3.0, 3.01, 0.05), 2)
active_idx = int(np.argmin(np.abs(B_values - 1.5)))
yp = 0.001 * x ** 2 - 0.002

fig = go.Figure()
# Static references (traces 0, 1)
fig.add_trace(go.Scatter(x=x, y=yp, mode="lines",
                         line=dict(color="crimson", width=2, dash="dash"),
                         name="y_p = 0.001 x^2 - 0.002 (parabola backbone)"))
fig.add_trace(go.Scatter(
    x=x, y=0.002 * np.cos(x) + 1.5 * np.sin(x) + yp, mode="lines",
    line=dict(color="green", width=2, dash="dash"),
    name="Ex. 1 IVP: 0.002 cos x + 1.5 sin x + y_p"))
# Active curve (trace 2)
fig.add_trace(go.Scatter(x=x, y=0.002 * np.cos(x) + 1.5 * np.sin(x) + yp,
                         mode="lines", line=dict(color="royalblue", width=3),
                         name="y = 0.002 cos x + 1.50 sin x + y_p"))

steps = [
    dict(
        method="restyle",
        args=[{"y": [0.002 * np.cos(x) + B * np.sin(x) + yp],
               "name": [f"y = 0.002 cos x + {B:.2f} sin x + y_p"]}, [2]],
        label=f"{B:.2f}",
    )
    for B in B_values
]

fig.update_layout(
    title="y = y_h + y_p for y'' + y = 0.001 x^2 (Ex. 1, Fig. 50)",
    xaxis_title="x", yaxis_title="y",
    xaxis_range=[0, 40], yaxis_range=[-5.0, 5.0],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "B = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 6
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 6 — Beats, resonance, and the practical-resonance peak (Sec. 2.8, Figs. 56, 57)

With $m = 1$, $k = 1$ (so $\\omega_0 = 1$), $F_0 = 1$ as in Fig. 57: the
**left panel** plots the undamped response with zero initial conditions,
$y = \\frac{F_0}{m(\\omega_0^2 - \\omega^2)}(\\cos \\omega t - \\cos
\\omega_0 t)$ (eq. (12)) — sweeping `omega` toward $\\omega_0 = 1$ shows slow
**beats**, the beat envelope blowing up as $\\omega \\to \\omega_0$, and the
linearly growing resonance curve $\\frac{F_0}{2m\\omega_0}t\\sin \\omega_0 t$
(eq. (11)) exactly at $\\omega = \\omega_0$. The **right panel** plots the
damped steady-state amplitude $C^*(\\omega)$ (eq. (14)): the gray family shows
$c \\in \\{0.1, 0.5, 1, 2\\}$, the bold crimson curve the active $c = 0.4$
with its practical resonance peak $\\omega_{\\max} =
\\sqrt{\\omega_0^2 - c^2/(2m^2)} \\approx 0.96$, $C^*(\\omega_{\\max}) =
\\frac{2mF_0}{c\\sqrt{4m^2\\omega_0^2 - c^2}} \\approx 2.55$ marked, and the
dashed cursor tracks the current $\\omega$. The "aha": damping converts the
infinite resonance of the left panel into a finite, tunable maximum — the
difference between a wine glass shattering and a car dashboard surviving.

**Slider:** `omega` (drive frequency): $0.2$ to $2.0$, step $0.02$, default
$0.9$; damping $c = 0.4$ held fixed (gray family for comparison)."""))

CODE6A = IMPORTS + """
m, k, F0, w0 = 1.0, 1.0, 1.0, 1.0
c_act = 0.4
t = np.linspace(0.0, 60.0, 900)
w_grid = np.linspace(0.2, 2.0, 400)
omega_values = np.round(np.arange(0.2, 2.001, 0.02), 2)
active_idx = int(np.argmin(np.abs(omega_values - 0.9)))

def response(w):
    if abs(w - w0) < 1e-9:
        return 0.5 * t * np.sin(w0 * t)          # eq. (11) resonance
    return (np.cos(w * t) - np.cos(w0 * t)) / (m * (w0 ** 2 - w ** 2))

def Cstar(w, c):
    return F0 / np.sqrt(m ** 2 * (w0 ** 2 - w ** 2) ** 2 + w ** 2 * c ** 2)

w_max = np.sqrt(w0 ** 2 - c_act ** 2 / (2 * m ** 2))
C_max = Cstar(w_max, c_act)

fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=("Undamped response y(t): beats & resonance",
                    "Steady-state amplitude C*(omega), c = 0.4"))
# Left active curve (trace 0)
fig.add_trace(go.Scatter(x=t, y=response(0.9), mode="lines",
                         line=dict(color="royalblue", width=2),
                         name="y(t), omega = 0.90"), row=1, col=1)
# Right static gray family (traces 1..4) + active c=0.4 (trace 5)
for cc in (0.1, 0.5, 1.0, 2.0):
    fig.add_trace(go.Scatter(x=w_grid, y=Cstar(w_grid, cc), mode="lines",
                             line=dict(color="lightgray", width=1),
                             showlegend=False, hoverinfo="skip"),
                  row=1, col=2)
fig.add_trace(go.Scatter(x=w_grid, y=Cstar(w_grid, c_act), mode="lines",
                         line=dict(color="crimson", width=3),
                         name="C*(omega), c = 0.4"), row=1, col=2)
fig.add_trace(go.Scatter(x=[w_max], y=[C_max], mode="markers",
                         marker=dict(color="black", size=10),
                         name=f"peak: w_max = {w_max:.2f}, C* = {C_max:.2f}"),
              row=1, col=2)
# Right active cursor (trace 6)
fig.add_trace(go.Scatter(x=[0.9, 0.9], y=[0.0, 5.4], mode="lines",
                         line=dict(color="royalblue", width=1.5, dash="dot"),
                         showlegend=False, hoverinfo="skip"), row=1, col=2)
"""

CODE6B = """
steps = [
    dict(
        method="restyle",
        args=[{"x": [t, [w, w]],
               "y": [response(w), [0.0, 5.4]],
               "name": [f"y(t), omega = {w:.2f}", ""]},
              [0, 6]],
        label=f"{w:.2f}",
    )
    for w in omega_values
]

fig.update_layout(
    title="Forced oscillations: my'' + cy' + ky = cos(omega t), m = k = F0 = 1",
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "omega = "},
                  pad={"t": 50}, steps=steps)],
)
fig.update_xaxes(range=[0, 60], title_text="t", row=1, col=1)
fig.update_yaxes(range=[-8.0, 8.0], title_text="y", row=1, col=1)
fig.update_xaxes(range=[0.2, 2.0], title_text="omega", row=1, col=2)
fig.update_yaxes(range=[0.0, 5.5], title_text="C*(omega)", row=1, col=2)
fig.show()
"""
CODE6 = CODE6A + CODE6B

# ---------------------------------------------------------------- Vis 7
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 7 — Impedance and series resonance (Sec. 2.9, Ex. 1)

Kirchhoff's voltage law for the series RLC circuit of Example 1 ($L = 0.1$ H,
$C = 10^{-2}$ F, $E_0 = 110$ V) gives $LI'' + RI' + \\frac{1}{C}I =
E_0\\omega\\cos\\omega t$ — the Sec. 2.8 structure with
$L \\leftrightarrow m$, $R \\leftrightarrow c$, $1/C \\leftrightarrow k$. The
steady-state amplitude is $I_0(\\omega) = E_0/\\sqrt{R^2 + S(\\omega)^2}$
with reactance $S = \\omega L - 1/(\\omega C)$: the bold crimson curve is
Example 1's resistance $R = 11$, the gray family shows $R \\in \\{3, 5, 20,
30\\}$ — lowering $R$ sharpens and raises the peak, since the impedance can
never drop below $R$. The dashed vertical line marks the series-resonance
frequency $\\omega = 1/\\sqrt{LC} \\approx 31.6$ rad/s where $S$ vanishes and
$I_0$ reaches $E_0/R = 10$ A; the cursor tracks `omega`, which at Example 1's
operating point ($R = 11$, $\\omega = 377$) gives $I_0 \\approx 2.82$ A with
$a \\approx -2.71$, $b \\approx 0.796$ — the chapter's rounded coefficients.
The "aha": the circuit is a mechanical resonator — the current peaks exactly
when the two reactances cancel, and the resistor alone decides how high the
peak can get.

**Slider:** `omega` (drive frequency, rad/s): $10$ to $400$, step $1$,
default $377$; resistance $R = 11$ held fixed (gray family for comparison)."""))

CODE7 = IMPORTS + """
L, Ccap, E0 = 0.1, 0.01, 110.0
R_act = 11.0
w_grid = np.linspace(10.0, 400.0, 400)
w_values = list(range(10, 401, 1))
active_idx = w_values.index(377)
w_res = 1.0 / np.sqrt(L * Ccap)

def S_of(w):
    return w * L - 1.0 / (w * Ccap)

def I0_of(w, R):
    return E0 / np.sqrt(R ** 2 + S_of(w) ** 2)

fig = go.Figure()
# Static gray family (traces 0..3) + active R=11 curve (trace 4)
for Rs in (3.0, 5.0, 20.0, 30.0):
    fig.add_trace(go.Scatter(x=w_grid, y=I0_of(w_grid, Rs), mode="lines",
                             line=dict(color="lightgray", width=1),
                             showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=w_grid, y=I0_of(w_grid, R_act), mode="lines",
                         line=dict(color="crimson", width=3),
                         name="I0(omega), R = 11 (Ex. 1)"))
# Static resonance line (trace 5)
fig.add_trace(go.Scatter(x=[w_res, w_res], y=[0.0, 12.0], mode="lines",
                         line=dict(color="green", width=2, dash="dash"),
                         name=f"series resonance w = 1/sqrt(LC) = {w_res:.1f}"))
# Active cursor (trace 6) + readout marker (trace 7)
fig.add_trace(go.Scatter(x=[377.0, 377.0], y=[0.0, 12.0], mode="lines",
                         line=dict(color="royalblue", width=1.5, dash="dot"),
                         showlegend=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=[377.0], y=[I0_of(377.0, R_act)], mode="markers",
                         marker=dict(color="royalblue", size=11),
                         name=f"I0(377) = {I0_of(377.0, R_act):.2f} A"))

steps = [
    dict(
        method="restyle",
        args=[{"x": [[w, w], [w]], "y": [[0.0, 12.0], [I0_of(w, R_act)]],
               "name": [f"I0({w}) = {I0_of(w, R_act):.2f} A", ""]},
              [6, 7]],
        label=f"{w}",
    )
    for w in w_values
]

fig.update_layout(
    title="RLC steady-state amplitude E0/sqrt(R^2 + S^2), S = wL - 1/(wC)",
    xaxis_title="omega (rad/s)", yaxis_title="I0 (A)",
    xaxis_range=[10, 400], yaxis_range=[0.0, 12.0],
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "omega = "},
                  pad={"t": 50}, steps=steps)],
)
fig.show()
"""

# ---------------------------------------------------------------- Vis 8
cells.append(nbf.v4.new_markdown_cell(
"""## Vis 8 — Watching the two integrals accumulate into $y_p$ (Sec. 2.10, Ex. 1, Fig. 70)

Lagrange's method keeps the homogeneous basis $y_1 = \\cos x$,
$y_2 = \\sin x$ of $y'' + y = \\sec x$ but lets the constants vary:
$y_p = -y_1\\int\\frac{y_2 r}{W}\\,dx + y_2\\int\\frac{y_1 r}{W}\\,dx$ with
$W = 1$, so the integrands are $-\\tan x$ and $1$ and the formula assembles
$y_p = \\cos x\\,\\ln|\\cos x| + x\\sin x$. Drag `x_end` (the upper limit of
integration, constants of integration zero as in the chapter): the **left
panel** shows the accumulated areas themselves, $u_1 = \\ln|\\cos x|$ (blue)
and $u_2 = x$ (green); the **right panel** builds $y_p$ (crimson) from its
dominant term $x\\sin x$ (blue) and its small correction
$\\cos x\\,\\ln|\\cos x|$ (gray), with the forcing $\\sec x$ faded in the
background. The "aha": $y_p$ stays perfectly finite as $x \\to \\pi/2$ even
though $\\sec x$ diverges — because $y_p$ is built from *areas* under the
forcing, not from its pointwise values.

**Slider:** `x_end` (upper integration limit): $0.1$ to $1.4$, step $0.01$,
default $0.9$."""))

CODE8A = IMPORTS + """
xe_values = np.round(np.arange(0.1, 1.401, 0.01), 2)
active_idx = int(np.argmin(np.abs(xe_values - 0.9)))

fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=("Accumulated u1 = int -tan x dx, u2 = int dx",
                    "y_p(x) = cos x ln|cos x| + x sin x"))
# Static faint forcing (trace 0, right panel)
xs_sec = np.linspace(0.02, 1.55, 400)
fig.add_trace(go.Scatter(x=xs_sec, y=1.0 / np.cos(xs_sec), mode="lines",
                         line=dict(color="lightgray", width=1.5),
                         name="sec x (forcing, diverges at pi/2)"),
              row=1, col=2)
"""

CODE8B = """
def parts(xe):
    xs = np.linspace(0.02, xe, 200)
    u1 = np.log(np.abs(np.cos(xs)))
    u2 = xs
    corr = np.cos(xs) * u1
    dom = xs * np.sin(xs)
    return xs, u1, u2, corr, dom

xs, u1, u2, corr, dom = parts(xe_values[active_idx])
# Active traces 1..7
fig.add_trace(go.Scatter(x=xs, y=u1, mode="lines",
                         line=dict(color="royalblue", width=2.5),
                         name="u1 = ln|cos x|"), row=1, col=1)
fig.add_trace(go.Scatter(x=xs, y=u2, mode="lines",
                         line=dict(color="green", width=2.5),
                         name="u2 = x"), row=1, col=1)
fig.add_trace(go.Scatter(x=[xs[-1]], y=[u1[-1]], mode="markers",
                         marker=dict(color="royalblue", size=10),
                         showlegend=False, hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scatter(x=[xs[-1]], y=[u2[-1]], mode="markers",
                         marker=dict(color="green", size=10),
                         showlegend=False, hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scatter(x=xs, y=u1 + dom, mode="lines",
                         line=dict(color="crimson", width=3),
                         name="y_p = u1 cos x + u2 sin x"), row=1, col=2)
fig.add_trace(go.Scatter(x=xs, y=dom, mode="lines",
                         line=dict(color="royalblue", width=1.5),
                         name="x sin x (dominant)"), row=1, col=2)
fig.add_trace(go.Scatter(x=xs, y=corr, mode="lines",
                         line=dict(color="gray", width=1.5, dash="dot"),
                         name="cos x ln|cos x| (small)"), row=1, col=2)

steps = []
for xe in xe_values:
    xs, u1, u2, corr, dom = parts(xe)
    steps.append(dict(
        method="restyle",
        args=[{"x": [xs, xs, [xs[-1]], [xs[-1]], xs, xs, xs],
               "y": [u1, u2, [u1[-1]], [u2[-1]], u1 + dom, dom, corr]},
              [1, 2, 3, 4, 5, 6, 7]],
        label=f"{xe:.2f}"))

fig.update_layout(
    title="Variation of parameters for y'' + y = sec x (Ex. 1, Fig. 70)",
    template="plotly_white",
    sliders=[dict(active=active_idx, currentvalue={"prefix": "x_end = "},
                  pad={"t": 50}, steps=steps)],
)
fig.update_xaxes(range=[0.0, 1.55], title_text="x", row=1, col=1)
fig.update_yaxes(range=[-2.5, 2.0], title_text="u", row=1, col=1)
fig.update_xaxes(range=[0.0, 1.55], title_text="x", row=1, col=2)
fig.update_yaxes(range=[-2.0, 2.5], title_text="y", row=1, col=2)
fig.show()
"""
CODE8 = CODE8A + CODE8B

# ---------------------------------------------------------------- closing
cells.append(nbf.v4.new_markdown_cell(
"""## Where to go next

Each panel isolates one idea from Chapter 2: the superposition family and the
geometry of initial conditions (Vis 1), the characteristic-equation
trichotomy (Vis 2), the three damping regimes (Vis 3), the Wronskian
independence test (Vis 4), the $y = y_h + y_p$ split (Vis 5), beats and
resonance (Vis 6), circuit impedance (Vis 7), and variation of parameters
(Vis 8). Section 2.3 (Differential Operators, marked *Optional*) and Section
2.5 (Euler–Cauchy equations) are deliberately comment-only: the former is
pure operator algebra already embodied in Vis 2, the latter is the same root
trichotomy in logarithmic coordinates. Suggested exercises: verify the
Example 2 roots for $c = 100$ and $c = 10$ by hand against Vis 3's legend,
reproduce Example 1's $a \\approx -2.71$, $b \\approx 0.796$ from Vis 7's
formula (4), and differentiate Vis 8's $y_p$ to confirm $y_p'' + y_p =
\\sec x$.

Open this notebook in Google Colab via the badge in the theory note
`theory_notes/ch02.md` (or `colab_sandbox/ch02_sandbox.ipynb`): everything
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

out = sys.argv[1] if len(sys.argv) > 1 else "ch02_visual.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
