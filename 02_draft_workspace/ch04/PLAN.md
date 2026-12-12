<!-- Chunk 1/9: chapter title page only ("# Chapter 4") — no sections to
     visualize. Intentionally comment-only; sections begin in chunk 3. -->


<!-- Chunk 2/9: chapter introduction ("## Systems of ODEs. Phase Plane.
     Qualitative Methods") — prose overview of Secs. 4.0-4.6 (systems as
     models, phase plane method, stability, qualitative nonlinear methods,
     nonhomogeneous systems); no standalone equations to animate.
     Intentionally comment-only. -->


<!-- Chapter 4 plan overview: 8 interactive Plotly visualizations with
     native client-side sliders (method="restyle" on the active traces
     only), covering Secs. 4.0, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6. Sec. 4.0 is
     an explicitly reference-only section, so it receives one foundational
     visualization; Sec. 4.1 receives two (modeling + reduction of an
     n-th order ODE to a system). All equations are quoted from
     01_chapters/ch04.md (OCR-garbled source; formulas restored to clean
     LaTeX exactly as printed in the chapter). -->

## Section 4.0: For Reference: Basics of Matrices and Vectors

Section 4.0 is the chapter's reference toolbox. A linear system
$y_1' = a_{11}y_1 + a_{12}y_2,\; y_2' = a_{21}y_1 + a_{22}y_2$ (Eq. 1) is
exactly the vector equation $y' = Ay$ (Eq. 7); the matrix $A$ is
nonsingular exactly when $\det A = a_{11}a_{22} - a_{12}a_{21} \neq 0$
(Eqs. 9, 10); and the eigenvalue problem $Ax = \lambda x$ (Eq. 12) with
characteristic equation $\lambda^2 - (a_{11} + a_{22})\lambda +
(a_{11}a_{22} - a_{12}a_{21}) = 0$ (Eq. 15) will drive the whole
phase-plane analysis of Sec. 4.3. Seeing the matrix as a geometric action
on the plane makes every later symbol concrete.

### Visualization 1: The 2×2 matrix as a linear map of the plane (Eqs. 7, 9, 10, 15)

**Equation:** $y' = Ay$, $A = \begin{pmatrix} a_{11} & a_{12} \\ a_{21} & a_{22} \end{pmatrix}$, $\det A = a_{11}a_{22} - a_{12}a_{21}$, eigenvalues from $\det(A - \lambda I) = 0$

**Sliders:** a11 (-4.0..4.0), a12 (-4.0..4.0), a21 (-4.0..4.0), a22 (-4.0..4.0); defaults reproduce Example 1's matrix $A = \begin{pmatrix} -4.0 & 4.0 \\ -1.6 & 1.2 \end{pmatrix}$ (step 0.1).

Show a plotly 2D scatter of the image of the unit square's boundary and the
unit circle under the linear map $A$ (the gray ghost is the pre-image), with
the two eigenvector directions of Example 1's matrix marked as dashed rays
when the eigenvalues are real. Dragging the four entries deforms the
parallelogram live while a readout shows $\det A$; the "aha" is that
$|\det A|$ is exactly the area-scaling factor of the square, that sliding
toward $\det A = 0$ collapses the parallelogram onto a line (the singular
case where $A^{-1}$ fails to exist, Eq. 9), and — at Example 1's default —
the parallelogram's edges stay on the fixed dashed eigen-directions
$\lambda_1 = -2.0$ and $\lambda_2 = -0.8$ (Eq. 17), which are precisely the
directions a solution $y = c\,x^{(i)}e^{\lambda_i t}$ can move along.


<!-- Chunk 4/9: Sec. 4.1 — Visualizations 2 and 3. -->

## Section 4.1: Systems of ODEs as Models in Engineering Applications

Systems of ODEs enter engineering in two ways: applications dictate them
directly (Example 1's two circulating tanks, Example 2's two-loop network),
or a single $n$ th-order ODE is *converted* into an equivalent first-order
system via $y_1 = y,\; y_2 = y',\; \ldots$ (Theorem 1, Eqs. 8–10). Example 2
ends with the chapter's key idea introduced informally: plotting the current
pair $[I_1(t), I_2(t)]$ as one curve in the $I_1 I_2$-plane (Fig. 80b) —
the **phase plane** — gives a qualitative overall impression of whole
solution families that separate time curves (Fig. 80a) cannot.

### Visualization 2: Two-tank mixing — fertilizer equalizing toward the mean (Ex. 1, Fig. 78)

**Equation:** $y_1' = -\frac{Q}{100}\,y_1 + \frac{Q}{100}\,y_2,\quad y_2' = \frac{Q}{100}\,y_1 - \frac{Q}{100}\,y_2$; Ex. 1 solution $y_1 = 75 - 75\,e^{-0.04t}$, $y_2 = 75 + 75\,e^{-0.04t}$ (Fig. 78)

**Sliders:** y2_0 (initial fertilizer in $T_2$, lb): range 0 to 300, step 5, default 150; Q (circulation rate, gal/min): range 0.5 to 4.0, step 0.1, default 2.0. Tank volume fixed at 100 gal, $y_1(0) = 0$.

Plotly 2D time series of $y_1(t)$ (rising) and $y_2(t)$ (falling) plus a dashed
horizontal line at the common limit $(y_1(0)+y_2(0))/2$. With the default
$Q = 2$ the decay rate is $2Q/100 = 0.04$ and the curves reproduce Fig. 78
exactly, meeting the $y_1 = 50$ lb "half of $T_2$" mark at
$t = \ln 3 / 0.04 \approx 27.5$ min (Step 4). Dragging `Q` speeds up or
slows the exponential approach without changing the limit; dragging `y2_0`
moves both tanks' common equilibrium. The "aha" is conservation: the total
$y_1 + y_2$ is constant (the curves are mirror-symmetric about the dashed
line), so circulation only redistributes fertilizer — the $\lambda_1 = 0$
eigenvector $[1, 1]^T$ is the conserved mean.

### Visualization 3: Reducing the mass–spring ODE to a system and watching the trajectory (Thm. 1, Ex. 3)

**Equation:** $m y'' + c y' + k y = 0 \;\Rightarrow\; y_1' = y_2,\;\; y_2' = -\frac{k}{m}\,y_1 - \frac{c}{m}\,y_2$ (Ex. 3 with $m = 1$, $c = 2$, $k = 0.75$: $\lambda_1 = -0.5$, $\lambda_2 = -1.5$)

**Sliders:** c (damping): range 0 to 4, step 0.1, default 2.0; k (spring constant): range 0 to 4, step 0.1, default 0.75. Mass fixed at $m = 1$; initial conditions $y(0) = 1$, $y'(0) = 0$.

Two side-by-side plotly panels sharing the sliders, mirroring Fig. 80a/b:
the left panel shows the time curves $y_1(t) = y(t)$ and $y_2(t) = y'(t)$;
the right panel shows the single trajectory $[y_1(t), y_2(t)]$ traced in the
$(y_1, y_2)$ phase plane with an arrowhead marking increasing $t$. Sweeping
`c` through the chapter's three regimes (overdamped $c^2 > 4mk$, critical
$c^2 = 4mk$, underdamped $c^2 < 4mk$) changes the left curves from two
decaying exponentials to a ringing oscillation — and the right trajectory
from a path that enters the origin along an eigenvector to a spiral, while
`c = 0` closes the orbit into an ellipse (energy conservation). The "aha"
is the conversion theorem made visible: one second-order ODE *is* a flow in
the plane, which is exactly what Sec. 4.3 develops systematically.


<!-- Chunk 5/9: Sec. 4.2 — Visualization 4. Sec. 4.2 is the chapter's
     theory section (existence/uniqueness Thms. 1-2, superposition Thm. 3,
     basis/general solution Eqs. 5-8); the existence theorems are
     hypotheses-without-formulas and stay comment-only, while the
     Wronskian/basis content gets one visualization built on Ex. 1 of
     Sec. 4.1, whose solutions are known in closed form. -->

## Section 4.2: Basic Theory of Systems of ODEs. Wronskian

Every linear system $\mathbf{y}' = A\mathbf{y} + \mathbf{g}$ (Eq. 3) obeys
the superposition principle (Thm. 3): linear combinations of solutions are
solutions, so the general solution $\mathbf{y} = c_1\mathbf{y}^{(1)} + \cdots
+ c_n\mathbf{y}^{(n)}$ (Eq. 5) spans an $n$-dimensional solution space —
but only if the $n$ solutions form a **basis**, i.e. are linearly
independent. Independence is tested by the **Wronskian** $W = \det Y$ of
the fundamental matrix $Y = [\mathbf{y}^{(1)} \cdots \mathbf{y}^{(n)}]$
(Eqs. 6–7), and the chapter's key dichotomy is that $W$ is *either
identically zero or nowhere zero* on the interval — mirroring Secs. 2.6
and 3.1. Existence/uniqueness (Thms. 1–2) is hypothesis-only theory and
stays comment-only here.

### Visualization 4: The Wronskian of a basis — nowhere zero or identically zero (Eqs. 5–8, Thm. 3)

**Equation:** $W(\mathbf{y}^{(1)}, \mathbf{y}^{(2)}) = \det Y = \begin{vmatrix} y^{(1)}_1 & y^{(2)}_1 \\ y^{(1)}_2 & y^{(2)}_2 \end{vmatrix}$ for the two-tank basis $\mathbf{y}^{(1)} = \begin{pmatrix} 1 \\ 1 \end{pmatrix}$, $\mathbf{y}^{(2)} = \begin{pmatrix} -1 \\ 1 \end{pmatrix} e^{-0.04t}$ (Ex. 1 of Sec. 4.1: $W = 2\,e^{-0.04t} \neq 0$)

**Sliders:** d (superposition blend, $\mathbf{y}^{(2)} \leftarrow (1-d)\,\mathbf{y}^{(2)} + d\,\mathbf{y}^{(1)}$): range 0 to 1, step 0.01, default 0. Time window fixed at $t \in [0, 100]$ min.

Two synced plotly panels. Left: the $(y_1, y_2)$ phase plane showing the two
solution vectors as trajectories with time arrows — $\mathbf{y}^{(1)}$ is
the constant diagonal direction (the $\lambda_1 = 0$ eigenvector) and the
blended second solution — still a genuine solution by Thm. 3 — decays from
its initial point $[\,2d-1,\; 1\,]^T$ toward the diagonal as $t$ grows,
with the approach angle set by `d`. Right: $W(t) =
2(1-d)\,e^{-0.04t}$ as a time series. Dragging `d` applies Thm. 3 live —
the blended curve is still a genuine solution — and $W$ shrinks uniformly
toward the zero line; exactly at `d = 1` the pair collapses onto repeated
solutions and $W \equiv 0$ for *all* $t$. The "aha" is the dichotomy made
tactile: for this one-parameter family $W$ is either never zero ($d < 1$)
or identically zero ($d = 1$) — it can never vanish at isolated instants,
which is why $W \neq 0$ at a single $t_1$ certifies a basis (Eq. 7's test,
and $\mathbf{y} = Y\mathbf{c}$, Eq. 8, then solves any IVP).


<!-- Chunk 6/9: Sec. 4.3 — Visualization 5. Example 6 (degenerate node,
     Eq. 14, defective double root with the t·e^{λt} solution) stays
     comment-only: its special solution branch is an edge case that the
     slider classifier's label logic cannot name robustly, though the
     numerical portrait itself passes through it at the eigenvalue
     collision boundary. -->

## Section 4.3: Constant-Coefficient Systems. Phase Plane Method

For $\mathbf{y}' = A\mathbf{y}$ (Eq. 1) the ansatz $\mathbf{y} =
\mathbf{x}\,e^{\lambda t}$ (Eq. 2) reduces everything to the eigenvalue
problem $A\mathbf{x} = \lambda\mathbf{x}$ (Eq. 3), so the general solution
is $\mathbf{y} = c_1\mathbf{x}^{(1)}e^{\lambda_1 t} +
c_2\mathbf{x}^{(2)}e^{\lambda_2 t}$ (Eq. 5, Thm. 1). Poincaré's phase plane
method goes further: instead of solving, graph the whole family of
solutions as one curve per initial condition — a **trajectory** in the
$y_1y_2$-plane — and read the **critical point** at the origin off the
portrait, since $\frac{dy_2}{dy_1} =
\frac{a_{21}y_1 + a_{22}y_2}{a_{11}y_1 + a_{12}y_2}$ (Eq. 9) is undefined
exactly at $\mathbf{0}$. The chapter's five types — improper node (Ex. 1,
Fig. 82), proper node (Ex. 2, Fig. 83), saddle (Ex. 3, Fig. 84), center
(Ex. 4, Fig. 85), spiral point (Ex. 5, Fig. 86) — are all decided by the
eigenvalues of $A$.

### Visualization 5: The phase portrait machine — five critical point types from four sliders (Eqs. 1, 5, 9; Figs. 82–86)

**Equation:** $\mathbf{y}' = A\mathbf{y}$, $A = \begin{pmatrix} a_{11} & a_{12} \\ a_{21} & a_{22} \end{pmatrix}$; general solution $\mathbf{y} = c_1\mathbf{x}^{(1)}e^{\lambda_1 t} + c_2\mathbf{x}^{(2)}e^{\lambda_2 t}$; trajectory slope $\frac{dy_2}{dy_1} = \frac{a_{21}y_1 + a_{22}y_2}{a_{11}y_1 + a_{12}y_2}$

**Sliders:** a11 (-3.0..3.0), a12 (-3.0..3.0), a21 (-3.0..3.0), a22 (-3.0..3.0); step 0.1; defaults $(-3.0, 1.0, 1.0, -3.0)$ = Example 1's matrix (Fig. 82, improper node, $\lambda_1 = -2$, $\lambda_2 = -4$).

One plotly 2D panel: a fan of ~12 trajectories integrated numerically from
initial points on a circle of radius 2 (RK4, arrows marking increasing $t$),
the eigenvector directions drawn as dashed rays when the eigenvalues are
real, and a text readout of $\lambda_1$, $\lambda_2$ plus the current
classification. Sliding the four entries walks the portrait continuously
through the chapter's gallery: the default reproduces Example 1's improper
node; pushing toward $A = I$ (Ex. 2) opens every direction into a proper
node; crossing $\det A < 0$ (e.g. Ex. 3's $\mathrm{diag}(1, -1)$) flips the
fan into a saddle with its hyperbola-like bypasses ($y_1y_2 = \text{const}$);
making the trace vanish while $\det A > 0$ (e.g. Ex. 4's
$\begin{pmatrix} 0 & 1 \\ -4 & 0 \end{pmatrix}$) closes the orbits into
Ex. 4's ellipses around a center; and breaking the trace-$=0$ balance by
shifting both diagonal entries negative while the discriminant
$(a_{11}-a_{22})^2 + 4\,a_{12}a_{21}$ stays negative
(e.g. Ex. 5's $\begin{pmatrix} -1 & 1 \\ -1 & -1 \end{pmatrix}$,
$r = ce^{-t}$) winds them into a spiral. The "aha" is the chapter's thesis:
the qualitative fate of every solution — stability, oscillation, bypass —
is legible in the portrait *without solving the system*, decided entirely
by where $(a_{11}, a_{12}, a_{21}, a_{22})$ sits relative to the five
examples.


<!-- Chunk 7/9: Sec. 4.4 — Visualization 6. Example 2's mass–spring
     damping regimes (center / spiral / critical / over-damped via
     p = -c/m, q = k/m) reuse Visualization 3's physics and add no new
     equation, so they stay comment-only here. -->

## Section 4.4: Criteria for Critical Points. Stability

The classification of Sec. 4.3 becomes a short algebra course once the
characteristic equation $\lambda^2 - p\lambda + q = 0$ (Eq. 4) is written
with $p = a_{11} + a_{22}$ (the trace), $q = \det A$, and discriminant
$\Delta = p^2 - 4q$ (Eq. 5). Because $p = \lambda_1 + \lambda_2$,
$q = \lambda_1\lambda_2$, $\Delta = (\lambda_1 - \lambda_2)^2$ (Eq. 7),
Tables 4.1–4.2 turn $(p, q)$ into type *and* stability without ever
computing eigenvalues: $q < 0$ is a saddle (unstable), $p < 0,\, q > 0$
stable and attractive, $p = 0,\, q > 0$ a stable center, and the parabola
$\Delta = 0$ separates nodes ($\Delta > 0$) from spirals ($\Delta < 0$).
Fig. 92's stability chart is the chapter's summary object — and the natural
place to park every phase portrait of Sec. 4.3.

### Visualization 6: The stability chart as an instrument (Eqs. 4, 5, 7; Tables 4.1–4.2; Fig. 92)

**Equation:** $\lambda^2 - p\lambda + q = 0$, $p = a_{11} + a_{22}$, $q = \det A = a_{11}a_{22} - a_{12}a_{21}$, $\Delta = p^2 - 4q$; $p = \lambda_1 + \lambda_2$, $q = \lambda_1\lambda_2$, $\Delta = (\lambda_1 - \lambda_2)^2$

**Sliders:** p (-8.0..8.0), q (-8.0..8.0); step 0.1; defaults $(-6.0, 8.0)$ = Sec. 4.3 Example 1's matrix (Fig. 82: $p = -6$, $q = 8$, $\Delta = 4$).

One plotly 2D panel reproducing Fig. 92: the $(p, q)$-plane with the
parabola $q = p^2/4$ ($\Delta = 0$) drawn as the node/spiral boundary,
regions tinted by Tables 4.1–4.2 (saddle for $q < 0$, stable-and-attractive
node/spiral for $p < 0$, unstable for $p > 0$ or $q < 0$, center on the
positive $q$-axis), plus fixed ghost markers for Sec. 4.3's five examples —
improper node $(-6, 8)$, proper node $(2, 1)$, saddle $(0, -1)$, center
$(0, 4)$, spiral $(-2, 2)$. Dragging the two sliders moves a live marker
whose readout prints $\Delta$, the Table 4.1 type, and the Table 4.2
stability verdict. The "aha" is compression: the entire gallery of phase
portraits from Visualization 5 collapses to five points and one parabola,
and the chapter's worked application (Ex. 1: $p = -6$, $q = 8$,
$\Delta = 4$ → node, stable and attractive) is the default position —
sliding `p` through 0 at fixed `q = 8` literally walks the marker from the
stable node, across the center axis, into the unstable node, mirroring
Probs. 15–17's "perturbation of a center."


<!-- Chunk 8/9: Sec. 4.5 — Visualizations 7 and 8. Example 4's energy
     integral (Eq. 9) is folded into Visualization 7's narrative rather
     than given its own panel. Example 5 (van der Pol, Eq. 10, limit
     cycle, Figs. 96–97) stays comment-only: limit cycles need isocline
     + long-time numerical integration and preview Chap. 21 numerics;
     the chapter itself treats it as an outlook. -->

## Section 4.5: Qualitative Methods for Nonlinear Systems

For an autonomous nonlinear system $\mathbf{y}' = \mathbf{f}(\mathbf{y})$
(Eq. 1) there is generally no solution formula — so the chapter linearizes
near each critical point, $\mathbf{y}' = A\mathbf{y} + \mathbf{h}(\mathbf{y})$
(Eq. 2), and Thm. 1 says the kind and stability of the critical point match
the linearized system $\mathbf{y}' = A\mathbf{y}$ (Eq. 3) whenever
$\det A \neq 0$. The pendulum (Exs. 1–2, Eqs. 4–5) is the chapter's proving
ground: $\ddot{u} + k\sin u = 0$ becomes
$y_1' = y_2,\; y_2' = -k\sin y_1$ with centers at $(2n\pi, 0)$ and saddles
at $((2n+1)\pi, 0)$ (Fig. 93b), and adding damping $c\dot{u}$ (Eq. 5) winds
those centers into stable spirals (Fig. 94) while the saddles stay saddles.
The Lotka–Volterra model (Ex. 3, Eq. 7) shows the same machinery producing
ecosystem cycles: a saddle at the origin and a center at $(l/k,\, a/b)$
whose closed trajectories are the predator–prey population cycles of Fig.
95 (lynx–hare, ~10-year cycle).

### Visualization 7: The pendulum phase portrait — centers, saddles, separatrices, and damping (Eqs. 4, 5, 9; Figs. 93–94)

**Equation:** $\ddot{u} + c\dot{u} + k\sin u = 0 \;\Rightarrow\; y_1' = y_2,\quad y_2' = -k\sin y_1 - c\,y_2$; energy integral $\frac{1}{2}y_2^2 - k\cos y_1 = C$ (Eq. 9, $c = 0$)

**Sliders:** c (damping coefficient): range 0 to 1.5, step 0.05, default 0; k fixed at 1 ($k = g/L$). Phase-plane window $y_1 \in [-2\pi, 2\pi]$, $y_2 \in [-4, 4]$.

One plotly 2D panel: a family of trajectories (RK4, arrows for increasing
$t$) seeded on a grid of initial points, with critical points marked —
centers at $(0, 0)$ and $(\pm 2\pi, 0)$, saddles at $(\pm\pi, 0)$ — and the
$C = k$ separatrix through the saddles drawn as the dashed boundary of
Fig. 93b. At the default $c = 0$ the portrait reproduces Fig. 93b exactly:
inside the separatrix, ellipse-like closed orbits (oscillations, each lying
on one energy level $C < k$ of Eq. 9); outside it, wavy whirling trajectories
($C > k$, the pendulum runs over the top); on it, the two trajectories that
connect saddle points and separate the two motions. Dragging `c` above zero
applies Ex. 2 live: every closed orbit unwinds into a spiral converging to
its center (energy leaking away — the spirals visibly cross Eq. 9's level
curves), the wavy orbits damp onto $(\pm 2\pi, 0)$, and the saddle separatrices
destroy — while the saddles themselves remain saddles, because their
linearization has $q = -k < 0$ regardless of `c`. The "aha" is the chapter's
physical claim made visible: damping is energy loss, and the phase plane
shows it as closed curves turning into spirals without any solution formula.

### Visualization 8: Lotka–Volterra — the ecological center and its closed cycles (Ex. 3, Eq. 7, Fig. 95)

**Equation:** $y_1' = a y_1 - b\,y_1 y_2,\quad y_2' = k\,y_1 y_2 - l\,y_2$; critical points $(0, 0)$ (saddle, eigenvalues $\lambda_1 = a > 0$, $\lambda_2 = -l < 0$) and $(l/k,\, a/b)$ (center, eigenvalues $\pm i\sqrt{al}$); linearized ellipses $\frac{ka}{b}\tilde{y}_1^2 + \frac{bl}{k}\tilde{y}_2^2 = \text{const}$ (Fig. 95)

**Sliders:** r0 (initial displacement from the equilibrium $(l/k, a/b)$): range 0.1 to 2.0, step 0.05, default 0.5; fixed parameters $a = 2$, $b = 1$, $k = 1$, $l = 1$ (equilibrium at $(1, 2)$).

One plotly 2D panel in the positive quadrant $y_1, y_2 \in [0, 5]$: the
equilibrium point marked, the saddle's separatrices along the axes drawn
faintly, and a family of nonlinear closed trajectories (RK4, arrows for
increasing $t$) around $(1, 2)$ — the true closed orbits that the chapter
notes are *not* ellipses, unlike the linearized Fig. 95 family (the builder
may overlay one faint linearized ellipse at the same starting radius for
comparison). Dragging `r0` resizes the active cycle: small orbits approach
the linearized ellipses, large orbits stretch into the nonlinear ovals that
brush the axes (near-extinction excursions). A text readout walks the
chapter's counterclockwise narrative — rabbits peak at the right vertex,
foxes a quarter cycle later at the top vertex, rabbits crash at the left
vertex, foxes decline at the bottom. The "aha" is that a center in the
$(p, q)$ chart of Visualization 6 is not an abstraction: here it is a
self-sustaining 1:1 rhythm in which each population's peak is caused by the
other's trough.


<!-- Chunk 9/9: Sec. 4.6 — intentionally comment-only. Its solution
     structure (y = y^(h) + y^(p), Eq. 2; undetermined coefficients via
     the annihilator approach) is a direct extension of Secs. 4.2-4.3 and
     the chapter's worked example reuses Example 1's matrix from Sec. 4.3
     with a *decaying* forcing term (no steady state to display), so a
     panel would add algebra but no new geometry. The visually rich
     nonhomogeneous case — constant E(t) driving the two-loop circuit to
     a nonzero steady state, Fig. 80b — is already motivated in the
     Sec. 4.1 chunk narrative, and Visualization 3's trajectory panel
     demonstrates the same y^(h) + y^(p) decomposition numerically. -->