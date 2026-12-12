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
