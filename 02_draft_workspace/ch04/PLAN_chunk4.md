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
