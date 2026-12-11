<!-- Chunk 8/12: Sec. 2.6 — Visualization 4. -->

## Section 2.6: Existence and Uniqueness of Solutions. Wronskian

Two solutions of $y'' + p(x)y' + q(x)y = 0$ form a basis exactly when they
are linearly independent, and Theorem 2 makes independence detectable by a
single determinant: the **Wronskian** $W(y_1, y_2) = y_1 y_2' - y_2 y_1'$.
If $W = 0$ at one point of the interval the solutions are proportional
(dependent) everywhere; if $W \neq 0$ at one point — and then at every point,
by Abel's formula $W = c\exp\left(-\int_{x_0}^{x} p(t)\,dt\right)$ — they are
independent on the whole interval.

### Visualization 4: The Wronskian of the sinusoidal basis (Ex. 1, Thm. 2)

Take the basis $y_1 = \cos \nu x$, $y_2 = \sin \nu x$ of $y'' + \nu^2 y = 0$
and plot both solution curves together with their Wronskian
$W = y_1 y_2' - y_2 y_1' = \nu\cos^2 \nu x + \nu\sin^2 \nu x = \nu$ as a
horizontal trace, while a slider varies the frequency $\nu$. Raising $\nu$
makes both curves oscillate faster and raises the Wronskian level — yet $W$
stays perfectly constant in $x$, the concrete face of Abel's formula with
$p \equiv 0$. The "aha" is Theorem 2 made visible: $W \equiv \nu \neq 0$
everywhere certifies independence for *all* $x$ at a glance, and dragging
$\nu$ to $0$ collapses the pair onto $y_2 \equiv 0$ with $W = 0$ — exactly
the dependent case the theorem excludes (the chapter's own closing remark).

**Equation:** $W(y_1, y_2) = y_1 y_2' - y_2 y_1'$; Ex. 1: $y_1 = \cos \nu x$, $y_2 = \sin \nu x$ solve $y'' + \nu^2 y = 0$ with $W = \nu$; Abel's formula $W = c\exp\left(-\int_{x_0}^{x} p(t)\,dt\right)$

**Sliders:** nu (frequency): range 0 to 4, step 0.05, default 1.0.