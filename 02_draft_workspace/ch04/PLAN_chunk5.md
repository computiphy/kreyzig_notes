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
