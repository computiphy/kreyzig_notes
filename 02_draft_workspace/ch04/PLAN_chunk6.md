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
