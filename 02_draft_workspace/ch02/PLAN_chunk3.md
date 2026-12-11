<!-- Chunk 4/12: Sec. 2.2 — Visualization 2. -->

## Section 2.2: Homogeneous Linear ODEs with Constant Coefficients

For $y'' + a y' + b y = 0$ the ansatz $y = e^{\lambda x}$ turns the ODE into
the **characteristic equation** $\lambda^2 + a\lambda + b = 0$. Its two roots
split the solution space into three cases — distinct real roots (Case I), a
double root $\lambda = -a/2$ with basis $e^{-ax/2},\, x e^{-ax/2}$ giving
$y = (c_1 + c_2 x)e^{-ax/2}$ (Case II), and complex conjugate roots
$-\frac{a}{2} \pm i v$ with $v^2 = b - \frac{a^2}{4}$ and real basis
$e^{-ax/2}\cos vx,\; e^{-ax/2}\sin vx$ (Case III). Every later section
(2.4, 2.8, 2.9) is this trichotomy applied to a physical model.

### Visualization 2: The characteristic roots and the three solution cases (b = 3 fixed)

With $b = 3$ held fixed, sweep $a$ and watch the two roots
$\lambda_{1,2} = -\frac{a}{2} \pm \sqrt{\left(\frac{a}{2}\right)^2 - 3}$
move through the complex plane (left panel): for $|a| > 2\sqrt{3}$ they are
distinct real points on the real axis; they **collide** at the double root
$\lambda = -a/2$ exactly at $a = \pm 2\sqrt{3} \approx \pm 3.46$; for
$|a| < 2\sqrt{3}$ they emerge as a complex-conjugate pair sliding along the
circle $|\lambda| = \sqrt{3}$ (the faint gray locus shows the whole
trajectory — the circle plus the real-axis branches $\lambda,\, 3/\lambda$,
since $\lambda_1 \lambda_2 = b$). A right panel simultaneously draws the
corresponding real basis ($e^{\lambda_1 x}, e^{\lambda_2 x}$ /
$(1+x)e^{-ax/2}, xe^{-ax/2}$ / $e^{-ax/2}\cos vx, e^{-ax/2}\sin vx$).
Dragging `a` through $\pm 2\sqrt{3}$ is the "aha": two real solutions merge
into a double root and re-emerge as a rotating (damped-oscillatory) pair —
exactly the transition from nonoscillatory to oscillatory motion that Secs.
2.4 and 2.8 apply to springs and circuits.

**Equation:** $y'' + ay' + by = 0$; characteristic equation $\lambda^2 + a\lambda + b = 0$, roots $\lambda_{1,2} = -\frac{a}{2} \pm \sqrt{\left(\frac{a}{2}\right)^2 - b}$; Case II $y = (c_1 + c_2 x)e^{-ax/2}$; Case III $y = e^{-ax/2}(A\cos vx + B\sin vx)$ with $v^2 = b - \frac{a^2}{4}$

**Sliders:** a (coefficient of y'): range -4 to 4, step 0.1, default 1.0. The coefficient b = 3 is held fixed; the faint gray locus in the root plane shows the full trajectory of the roots for b = 3.