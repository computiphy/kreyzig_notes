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
