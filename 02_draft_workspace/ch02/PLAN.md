<!-- Chunk 1/12: chapter title page only ("# Chapter 2") — no sections to
     visualize. Intentionally comment-only; sections begin in chunk 2. -->

<!-- Chunk 2/12: chapter introduction ("## Second-Order Linear ODEs") —
     prose overview preceding Sec. 2.1; no standalone visualizations.
     Intentionally comment-only. -->

<!-- Chapter 2 plan overview: 8 interactive Plotly visualizations with native
     client-side sliders (method="restyle" on the active traces only),
     covering Secs. 2.1, 2.2, 2.4, 2.6, 2.7, 2.8, 2.9, 2.10. Secs. 2.3
     (optional, operator algebra) and 2.5 (Euler–Cauchy, a logarithmic
     re-coordinatization of Sec. 2.2) are intentionally comment-only — see
     their chunks. All equations are quoted from 01_chapters/ch02.md
     (OCR-garbled source; formulas restored to clean LaTeX exactly as
     printed in the chapter). -->

## Section 2.1: Homogeneous Linear ODEs of Second Order

A second-order linear ODE in standard form, $y'' + p(x)\,y' + q(x)\,y = r(x)$,
is **homogeneous** when $r \equiv 0$. The superposition principle is the
engine of the whole chapter: any linear combination $c_1 y_1 + c_2 y_2$ of two
solutions is again a solution, and if $y_1, y_2$ are *not proportional*
(linearly independent) they form a **basis** whose combinations
$y = c_1 y_1 + c_2 y_2$ can satisfy any two initial conditions — the
**general solution**.

### Visualization 1: The superposition family of y'' + y = 0 and the IVP of Example 4 (Fig. 29)

Show the two-parameter family $y = c_1 \cos x + c_2 \sin x$ — the general
solution of $y'' + y = 0$ with basis $\cos x$, $\sin x$ — as a faint gray fan
of curves spanning the $(c_1, c_2)$ plane, with the active curve
$y = 3.0 \cos x + c_2 \sin x$ (Example 4's initial displacement
$c_1 = 3.0$ held fixed) drawn bold, plus a tangent segment at $x = 0$ whose
slope is $c_2$. Dragging `c2` — the initial slope $y'(0) = c_2$ — pivots the
active curve around the fixed initial point $(0, 3.0)$; the default
$c_2 = -0.5$ reproduces Example 4's IVP solution
$y = 3.0 \cos x - 0.5 \sin x$ (Fig. 29), whose tangent meets the $x$-axis at
$x = 3.0/0.5 = 6.0$. The "aha" is the chapter's Observation after Example 4:
proportional basis choices ($y_2 = k\,y_1$) collapse the two-parameter fan to
a single constant $C$ — the geometric reason a basis must consist of
independent solutions.

**Equation:** $y'' + y = 0$; general solution $y = c_1 \cos x + c_2 \sin x$; Ex. 4 IVP $y(0) = 3.0,\; y'(0) = -0.5 \;\Rightarrow\; y = 3.0\cos x - 0.5\sin x$ (Fig. 29)

**Sliders:** c_2 (initial slope / sin coefficient): range -4 to 4, step 0.1, default -0.5. The c_1 = 3.0 amplitude is held fixed (Example 4); static ghost traces show the two-parameter fan.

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

<!-- Chunk 5/12: Sec. 2.3 "Differential Operators" is marked _Optional_ in
     the chapter and is pure operator algebra: the D-calculus (D = d/dx,
     L = D^2 + aD + b) and its translation rules. Its notation is
     OCR-garbled in 01_chapters/ch02.md (D^2 appears as broken <sup>
     markup), and it introduces no new visual phenomenon: the operator
     picture — D acting on e^{λx} producing the characteristic polynomial —
     is already the engine of Visualization 2. Intentionally comment-only;
     the algebra is covered in the theory note. -->

<!-- Chunk 6/12: Sec. 2.4 — Visualization 3. -->

## Section 2.4: Modeling of Free Oscillations of a Mass–Spring System

Newton's second law with Hooke's law $F_1 = -ky$ and a dashpot force
$F_2 = -cy'$ gives the damped mass–spring ODE $my'' + cy' + ky = 0$. Its
characteristic equation $\lambda^2 + \frac{c}{m}\lambda + \frac{k}{m} = 0$
has roots $\lambda_{1,2} = -\alpha \pm \beta$ with $\alpha = \frac{c}{2m}$,
and the size of the discriminant $c^2 - 4mk$ selects the regime:
**overdamped** ($c^2 > 4mk$, two negative real roots, no oscillation),
**critically damped** ($c^2 = 4mk$, double root $-\alpha$, the fastest
nonoscillatory return to equilibrium), and **underdamped**
($c^2 < 4mk$, complex roots $-\alpha \pm i\nu^*$, damped oscillation).

### Visualization 3: Sweeping the damping constant through all three regimes (Ex. 2, Figs. 37–40)

With the chapter's Example 2 system ($m = 10$, $k = 90$, initial
displacement $y(0) = 0.16$, $y'(0) = 0$) held fixed, sweep the damping
constant $c$ from $0$ to $120$ and watch the solution $y(t)$ morph
continuously through the three regimes, with the current roots
$\lambda_{1,2}$ and the regime label ($c^2$ vs. $4mk = 3600$) annotated
live. At $c = 100$ the curve is the chapter's overdamped
$y = -0.02e^{-9t} + 0.18e^{-t}$; at $c = 60$ (critical) it becomes
$(0.16 + 0.48t)e^{-3t}$, the fastest monotone decay; at $c = 10$ it is the
underdamped oscillation with roots $-0.5 \pm 2.96i$. The "aha" is the
borderline: critical damping is exactly the value of $c$ at which the curve
stops crossing zero — the boundary between "thick honey" and "bouncy
spring" motion that engineers tune suspensions and door closers to.

**Equation:** $my'' + cy' + ky = 0$; roots $\lambda_{1,2} = -\alpha \pm \beta$ with $\alpha = \frac{c}{2m}$; Case I $y = c_1 e^{-(\alpha+\beta)t} + c_2 e^{-(\alpha-\beta)t}$; Case II $y = (c_1 + c_2 t)e^{-\alpha t}$; Case III roots $-\alpha \pm i\nu^*$ (Ex. 2: $m = 10$, $k = 90$, $y(0) = 0.16$)

**Sliders:** c (damping constant): range 0 to 120, step 1, default 10. A static sibling trace overlays the Ex. 2 critical-damping solution $(0.16 + 0.48t)e^{-3t}$ for reference; the regime label and root values update with the slider.

<!-- Chunk 7/12: Sec. 2.5 "Euler–Cauchy Equations" — intentionally
     comment-only. The section solves x^2 y'' + a x y' + b y = 0 with the
     ansatz y = x^m, giving m^2 + (a-1)m + b = 0 and, for a double root,
     the correction x^m ln x. This is the constant-coefficient trichotomy of
     Visualization 2 in logarithmic coordinates: the substitution x = e^t
     maps the equation onto Sec. 2.2, so the power-law family x^m re-shows
     the same root geometry on a log axis and would duplicate Vis. 2 rather
     than add a new phenomenon. Kept out to respect the 3–8 visualizations
     per chapter guideline; the algebra and the double-root example
     (x^2 y'' + 5xy' + 9y = 0, double root m = 3) are covered in the
     theory note. -->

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

<!-- Chunk 9/12: Sec. 2.7 — Visualization 5. -->

## Section 2.7: Nonhomogeneous ODEs

For $y'' + p(x)y' + q(x)y = r(x)$ the general solution splits as
$y = y_h + y_p$: the homogeneous basis plus **any** particular solution.
When $r(x)$ is a polynomial, exponential, or sine/cosine (or a sum or
product of these), the method of **undetermined coefficients** guesses a
form for $y_p$ with unknown coefficients (Table 2.1), substitutes, and
matches coefficients — with the Modification Rule (multiply the duplicated
term by $x$, or by $x^2$ for a double root) whenever the guess happens to
solve the homogeneous ODE.

### Visualization 5: A parabola particular solution and the oscillation about it (Ex. 1, Fig. 50)

Solve Example 1's IVP $y'' + y = 0.001x^2$, $y(0) = 0$, $y'(0) = 1.5$: the
guess $y_p = K_2 x^2 + K_1 x + K_0$ yields $y_p = 0.001x^2 - 0.002$, and the
IVP solution is $y = 0.002\cos x + 1.5\sin x + 0.001x^2 - 0.002$. Plot the
parabola $y_p$ (the backbone, crimson dashed) as a static trace, the
homogeneous part $0.002\cos x + B\sin x$ under the `B` slider (the cosine
amplitude $A = 0.002$ is held fixed — Fig. 50 notes it is smaller by a
factor of about $1/1000$, i.e. invisible), their sum in bold blue, and the
chapter's IVP solution as a fixed green dashed reference. Over the long
window $0 \le x \le 40$ of Fig. 50 the sine rides on the growing parabola:
the "aha" is the structural theorem $y = y_h + y_p$ made visible — $y_p$
carries the response to the forcing, $y_h$ carries the initial conditions,
and neither part knows about the other's job.

**Equation:** $y'' + y = 0.001x^2$; $y_p = 0.001x^2 - 0.002$; Ex. 1 IVP solution $y = 0.002\cos x + 1.5\sin x + 0.001x^2 - 0.002$ (Fig. 50)

**Sliders:** B (sin coefficient / initial slope): range -3 to 3, step 0.05, default 1.5. The cos coefficient A = 0.002 is held fixed (Example 1); y_p and the Ex. 1 IVP solution are static reference traces.

<!-- Chunk 10/12: Sec. 2.8 — Visualization 6. -->

## Section 2.8: Modeling: Forced Oscillations. Resonance

Adding a harmonic drive $F_0 \cos \omega t$ to the mass–spring system gives
$my'' + cy' + ky = F_0 \cos \omega t$ with natural frequency
$\omega_0^2 = k/m$. The steady state is $y_p = a\cos \omega t + b\sin \omega
t$ with $a, b$ from the chapter's system (5); its amplitude
$C^*(\omega) = \sqrt{a^2 + b^2}$ peaks at the **practical resonance**
frequency $\omega_{\max} = \sqrt{\omega_0^2 - \frac{c^2}{2m^2}}$ whenever
$c^2 < 2mk$. With no damping the response exhibits **beats** when $\omega$
is close to $\omega_0$ and true resonance — amplitude growing linearly in
$t$ — exactly at $\omega = \omega_0$.

### Visualization 6: Beats, resonance, and the practical-resonance peak (Figs. 56, 57)

Two linked panels with $m = 1$, $k = 1$ (so $\omega_0 = 1$), $F_0 = 1$ as in
Fig. 57. The left panel plots the undamped response
$y(t) = \frac{F_0}{m(\omega_0^2 - \omega^2)}(\cos \omega t - \cos \omega_0 t)$
(zero initial conditions, eq. (12)): sweeping the drive frequency `omega`
toward $\omega_0 = 1$ shows slow **beats** when $\omega$ is close to
$\omega_0$, the beat envelope blowing up as $\omega \to \omega_0$, and the
linearly growing resonance curve $\frac{F_0}{2m\omega_0}t\sin \omega_0 t$
(eq. (11)) exactly at $\omega = \omega_0$. The right panel plots the damped
steady-state amplitude $C^*(\omega)$: a faint gray family shows
$c \in \{0.1, 0.5, 1, 2\}$ — increasing damping flattens and shifts the
peak — while the bold crimson curve is the active damping $c = 0.4$, with
its practical resonance peak $\omega_{\max} = \sqrt{\omega_0^2 -
\frac{c^2}{2m^2}} \approx 0.96$ and height
$C^*(\omega_{\max}) = \frac{2mF_0}{c\sqrt{4m^2\omega_0^2 - c^2}} \approx 2.55$
marked, and a vertical cursor tracking the current $\omega$. The "aha" is
that damping converts the infinite resonance of the undamped left panel
into a finite, tunable maximum on the right: the difference between a wine
glass shattering and a car dashboard surviving.

**Equation:** $my'' + cy' + ky = F_0 \cos \omega t$; $y_p = a\cos \omega t + b\sin \omega t$ with $a = \frac{F_0 m(\omega_0^2 - \omega^2)}{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}$, $b = \frac{F_0 \omega c}{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}$ (5); beats $y = \frac{F_0}{m(\omega_0^2 - \omega^2)}(\cos \omega t - \cos \omega_0 t)$ (12); resonance $y_p = \frac{F_0}{2m\omega_0}t\sin \omega_0 t$ (11); $C^*(\omega) = \frac{F_0}{\sqrt{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}}$ (14); $\omega_{\max} = \sqrt{\omega_0^2 - \frac{c^2}{2m^2}}$ (15*)

**Sliders:** omega (drive frequency): range 0.2 to 2.0, step 0.01, default 0.9. The damping c = 0.4 is held fixed for the active curve; the gray family in the right panel shows c ∈ {0.1, 0.5, 1, 2} for comparison.

<!-- Chunk 11/12: Sec. 2.9 — Visualization 7. -->

## Section 2.9: Modeling: Electric Circuits

Kirchhoff's voltage law for a series RLC circuit driven by an EMF
$E(t) = E_0 \sin \omega t$ gives $LI'' + RI' + \frac{1}{C}I = E_0\omega\cos
\omega t$ — the same constant-coefficient structure as Sec. 2.8 with
$L \leftrightarrow m$, $R \leftrightarrow c$, $1/C \leftrightarrow k$. The
steady-state current $I_p = a\cos \omega t + b\sin \omega t$ has
coefficients governed by the **reactance** $S = \omega L - \frac{1}{\omega
C}$: $a = \frac{-E_0 S}{R^2 + S^2}$, $b = \frac{E_0 R}{R^2 + S^2}$ (4), i.e.
$I_p = I_0 \sin(\omega t - \delta)$ with amplitude
$I_0 = \frac{E_0}{\sqrt{R^2 + S^2}}$, where $\sqrt{R^2 + S^2}$ is the
**impedance** (the "apparent resistance" $E_0/I_0$).

### Visualization 7: Impedance and series resonance in the Example 1 circuit (Ex. 1)

Fix the chapter's Example 1 circuit ($L = 0.1$ H, $C = 10^{-2}$ F,
$E_0 = 110$ V, 60 Hz source) and plot the steady-state current amplitude
$I_0(\omega) = E_0/\sqrt{R^2 + S(\omega)^2}$ over the frequency range. The
active bold crimson curve is Example 1's resistance $R = 11$; a faint gray
family shows $R \in \{3, 5, 20, 30\}$ — lowering $R$ sharpens and raises the
peak, since the impedance can never drop below $R$. A dashed vertical line
marks the series-resonance frequency $\omega = 1/\sqrt{LC} \approx 31.6$
rad/s where the reactance $S = \omega L - 1/(\omega C)$ vanishes and the
amplitude reaches its maximum $E_0/R = 10$ A; a vertical cursor tracks the
current `omega`, which at Example 1's operating point ($R = 11$,
$\omega = 377$) gives $I_0 \approx 2.82$ A with $a \approx -2.71$,
$b \approx 0.796$ — the chapter's rounded coefficients. The "aha": the
circuit is a mechanical resonator — the current peaks exactly when the two
reactances cancel, and the resistor alone decides how high the peak can
get.

**Equation:** $LI'' + RI' + \frac{1}{C}I = E_0\omega\cos \omega t$; reactance $S = \omega L - \frac{1}{\omega C}$; $a = \frac{-E_0 S}{R^2 + S^2}$, $b = \frac{E_0 R}{R^2 + S^2}$ (4); $I_0 = \frac{E_0}{\sqrt{R^2 + S^2}}$ (5); impedance $\sqrt{R^2 + S^2}$

**Sliders:** omega (drive frequency, rad/s): range 10 to 400, step 1, default 377. The resistance R = 11 (Example 1) is held fixed for the active curve; the gray family shows R ∈ {3, 5, 20, 30} for comparison.

<!-- Chunk 12/12: Sec. 2.10 — Visualization 8. -->

## Section 2.10: Solution by Variation of Parameters

Lagrange's method generalizes undetermined coefficients to any continuous
$r(x)$: keep the homogeneous basis $y_1, y_2$ but let the constants
"vary", and solve $y_p = -y_1\displaystyle\int\frac{y_2\, r}{W}\,dx +
y_2\int\frac{y_1\, r}{W}\,dx$ with the Wronskian $W$ from Sec. 2.6. The ODE
must first be written in standard form (coefficient 1 on $y''$).

### Visualization 8: Watching the two integrals accumulate into y_p (Ex. 1, Fig. 70)

Use Example 1's problem $y'' + y = \sec x$ on $(-\pi/2, \pi/2)$ with basis
$y_1 = \cos x$, $y_2 = \sin x$ and $W = 1$, so the integrands are
$-y_2 r/W = -\tan x$ and $y_1 r/W = 1$, and formula (2) assembles
$y_p = \cos x\,\ln|\cos x| + x\sin x$. A slider moves the upper limit of
integration (constants of integration chosen zero, as in the chapter): the
left panel shows the two integrands with their accumulated areas shaded —
the shaded areas *are* $u_1 = \ln|\cos x|$ and $u_2 = x$ — and the right
panel draws $y_p(x)$ up to the current limit, with its dominant term
$x\sin x$ and its small correction $\cos x\,\ln|\cos x|$ shown separately
(Fig. 70 notes $x\sin x$ essentially determines the shape; recall the same
$x\sin x$ from Sec. 2.8 resonance). The "aha": $y_p$ stays perfectly finite
as $x \to \pi/2$ even though the forcing $\sec x$ (faded in the background)
diverges — because the particular solution is built from *areas* under the
forcing, not from its pointwise values.

**Equation:** $y'' + y = \sec x$; $y_p = -y_1\int\frac{y_2 r}{W}\,dx + y_2\int\frac{y_1 r}{W}\,dx$ (2) with $W = y_1 y_2' - y_2 y_1'$ (4); Ex. 1: $y_1 = \cos x$, $y_2 = \sin x$, $W = 1$, $y_p = \cos x\ln|\cos x| + x\sin x$ (Fig. 70)

**Sliders:** x_end (upper integration limit): range 0.1 to 1.4, step 0.01, default 0.9.