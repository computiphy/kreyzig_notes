<!-- Chapter 3 plan overview: 8 interactive Plotly visualizations with native
     client-side sliders (method="restyle" on the active traces only),
     covering Secs. 3.1, 3.2, 3.3 and the elastic-beam application. All
     equations are quoted from 01_chapters/ch03.md (OCR-garbled source;
     formulas restored to clean LaTeX exactly as printed in the chapter —
     e.g. the Sec. 3.1 Ex. 4 Euler–Cauchy ODE is reconstructed from the
     chapter's own characteristic polynomial m^3 - 6m^2 + 11m - 6 = 0 with
     roots 1, 2, 3, which uniquely forces x^3 y''' - 3x^2 y'' + 6xy' - 6y = 0;
     likewise Sec. 3.2 Ex. 2 from its roots 1, ±10i and Sec. 3.3 Ex. 1 from
     its printed derivatives of y_p = C x^3 e^{-x}). -->

## Section 3.1: Homogeneous Linear ODEs

An $n$-th-order linear ODE in standard form,
$y^{(n)} + p_{n-1}(x)\,y^{(n-1)} + \cdots + p_1(x)\,y' + p_0(x)\,y = r(x)$,
is **homogeneous** when $r \equiv 0$. Everything from Chapter 2 extends: the
superposition principle (Theorem 1), an $n$-dimensional solution space whose
**basis** $y_1, \ldots, y_n$ generates the general solution
$y = c_1 y_1 + \cdots + c_n y_n$ (Eq. 3), the Wronskian test for linear
independence (Theorem 3, Eq. 6), and unique solvability of the IVP with $n$
initial conditions $y(x_0) = K_0, \ldots, y^{(n-1)}(x_0) = K_{n-1}$ (Eq. 5,
Theorem 2). The "aha" of the whole chapter: order $n$ $\Leftrightarrow$ $n$
arbitrary constants $\Leftrightarrow$ $n$ initial conditions fix exactly one
solution.

### Visualization 1: The fourth-order general-solution fan (Ex. 3, Wronskian of Ex. 5)

Show the general solution of Example 3's fourth-order ODE
$y^{(iv)} - 5y'' + 4y = 0$ — characteristic equation
$\lambda^4 - 5\lambda^2 + 4 = (\lambda^2 - 1)(\lambda^2 - 4) = 0$ with roots
$\lambda = \pm 1, \pm 2$ — as a two-parameter-visible fan: faint gray sibling
curves span the solution space, while four sliders $c_1, \ldots, c_4$ steer
the bold active curve
$y = c_1 e^{-2x} + c_2 e^{-x} + c_3 e^{x} + c_4 e^{2x}$ (Eq. 3 with the
basis of Ex. 3). A static annotation reports the Wronskian computed in
Example 5, $W = 72 \neq 0$ for all $x$ (the exponentials sum to
$e^{(-2-1+1+2)x} = 1$, and the Vandermonde determinant of the roots is $72$),
certifying the four curves as a basis (Theorem 3). Dragging each $c_j$
reshapes the active curve while the gray fan stays put: superposition made
visible — every combination is again a solution, and no singular solutions
exist (Theorem 5).

**Equation:** $y^{(iv)} - 5y'' + 4y = 0$; general solution $y = c_1 e^{-2x} + c_2 e^{-x} + c_3 e^{x} + c_4 e^{2x}$; basis Wronskian $W = 72 \neq 0$ (Ex. 3, Ex. 5)

**Sliders:** c_1 (coefficient of e^{-2x}): range -2 to 2, step 0.1, default 0. c_2 (coefficient of e^{-x}): range -2 to 2, step 0.1, default 0. c_3 (coefficient of e^{x}): range -2 to 2, step 0.1, default 0. c_4 (coefficient of e^{2x}): range -2 to 2, step 0.1, default 1.0. Static ghost traces show the sibling fan; the four basis curves themselves are drawn once in light colors.

### Visualization 2: The Wronskian is all-or-nothing (Theorem 3)

Theorem 3 says the Wronskian of solutions of a homogeneous linear ODE with
continuous coefficients is either identically zero or never zero. Plot
$W(x)$ for two quartets of functions on $x \in [-3, 3]$: the Ex. 3 basis
$\{e^{-2x}, e^{-x}, e^{x}, e^{2x}\}$ with $W(x) = 72$ (crimson horizontal
line) versus the linearly dependent quartet
$\{e^{-2x}, e^{-x}, e^{x}, 2e^{x}\}$ (the fourth function is $2\times$ the
third, Ex. 1-style dependence) with $W(x) \equiv 0$ (gray line on the axis).
A vertical probe at $x_0$ (slider) reads both values at the probe point. The
"aha": there is no middle ground — one zero of $W$ kills it everywhere, so a
single evaluation point $x_1$ with $W(x_1) \neq 0$ proves independence on
the whole interval (the logic behind Theorems 4–5 and the existence of a
general solution).

**Equation:** $W(y_1, \ldots, y_n)(x) = \det\left[y_i^{(j-1)}(x)\right]_{i,j=1}^{n}$ (Eq. 6); for the Ex. 3 basis $W(x) = 72$; for $\{e^{-2x}, e^{-x}, e^{x}, 2e^{x}\}$, $W \equiv 0$

**Sliders:** x_0 (probe location): range -3 to 3, step 0.05, default 0.0. Moves a vertical probe line and markers on the two W curves; both curves themselves are static.

### Visualization 3: Third-order Euler–Cauchy IVP — three initial conditions, one curve (Ex. 4)

Example 4 solves $x^3 y''' - 3x^2 y'' + 6xy' - 6y = 0$ on $x > 0$ via the
ansatz $y = x^m$, giving $m^3 - 6m^2 + 11m - 6 = (m-1)(m-2)(m-3) = 0$,
basis $x, x^2, x^3$, general solution $y = c_1 x + c_2 x^2 + c_3 x^3$.
Sliders $c_1, c_2, c_3$ steer the active curve over a faint fan of siblings;
the default $(2, 1, -1)$ reproduces the book's IVP solution
$y = 2x + x^2 - x^3$ selected by $y(1) = 2,\ y'(1) = 1,\ y''(1) = -4$
(Eq. 5 with $n = 3$). Static markers at $x_0 = 1$ show the three initial
data riding on the curve (value, slope, curvature). The "aha" is Theorem 2's
uniqueness made geometric: $n$ initial conditions at $x_0$ pin down exactly
one member of the $n$-parameter family — here the curve pivots through
$(1, 2)$ with the prescribed slope and concavity. Note also that the general
solution stays valid across $x = 0$ even though the standard form (divide by
$x^3$) has discontinuous coefficients there.

**Equation:** $x^3 y''' - 3x^2 y'' + 6xy' - 6y = 0$; indicial equation $m^3 - 6m^2 + 11m - 6 = 0$, roots $m = 1, 2, 3$; IVP $y(1) = 2,\ y'(1) = 1,\ y''(1) = -4 \;\Rightarrow\; y = 2x + x^2 - x^3$

**Sliders:** c_1 (coefficient of x): range -3 to 3, step 0.1, default 2. c_2 (coefficient of x^2): range -3 to 3, step 0.1, default 1. c_3 (coefficient of x^3): range -3 to 3, step 0.1, default -1. Static ghost traces show the sibling fan; static markers at x = 1 show the IVP data for the default curve.

## Section 3.2: Homogeneous Linear ODEs with Constant Coefficients

For $y^{(n)} + a_{n-1}y^{(n-1)} + \cdots + a_1 y' + a_0 y = 0$ (Eq. 1) the
ansatz $y = e^{\lambda x}$ yields the characteristic equation
$\lambda^n + a_{n-1}\lambda^{n-1} + \cdots + a_1 \lambda + a_0 = 0$ (Eq. 2).
Distinct roots give the basis $e^{\lambda_1 x}, \ldots, e^{\lambda_n x}$
(Eqs. 3–4, Ex. 1: $y''' - 2y'' - y' + 2y = 0$ with roots $-1, 1, 2$), and
their Wronskian factors as $E \cdot (-1)^{n(n-1)/2} V$ with $V$ the
Vandermonde product (Eqs. 5–6) — nonzero iff all roots are different
(Theorems 1–2). New for $n \geq 3$ are multiple roots: a root $\lambda_1$ of
order $m$ contributes $e^{\lambda x}, x e^{\lambda x}, \ldots, x^{m-1}
e^{\lambda x}$ (Eq. 7), manufactured by differentiating $L[e^{\lambda x}] =
(\lambda - \lambda_1)^m h(\lambda) e^{\lambda x}$ with respect to $\lambda$
(the book's "key idea", Eqs. 9–10); complex roots come in conjugate pairs
$\gamma \pm iv$ giving $e^{\gamma x}\cos vx,\ e^{\gamma x}\sin vx$ (and $x
\times$ these for multiple complex roots, Eq. 11).

### Visualization 4: Multiple roots and the lambda-differentiation trick (Ex. 3, Eqs. 9–10)

Example 3's ODE $y^{(v)} - 3y^{(iv)} + 3y''' - y'' = 0$ has characteristic
polynomial $\lambda^5 - 3\lambda^4 + 3\lambda^3 - \lambda^2 =
\lambda^2(\lambda - 1)^3$: a double root at $0$ and a **triple** root at
$1$, with answer $y = c_1 + c_2 x + (c_3 + c_4 x + c_5 x^2)e^{x}$ (Eq. 8).
The active trace is the family $e^{\lambda x}$ with $\lambda$ a slider
($0.2$ to $1.8$, default $1.0$); the static traces are the five basis
members $1,\ x,\ e^{x},\ x e^{x},\ x^2 e^{x}$ (Eqs. 7–8). As $\lambda$
approaches the triple root $1$, $e^{\lambda x}$ hugs $e^{x}$ — and the book's
trick says the $\lambda$-derivatives
$\partial_\lambda^k e^{\lambda x}\big|_{\lambda=1} = x^k e^{x}$ remain
solutions precisely because $(\lambda - 1)^3$ and its first two
$\lambda$-derivatives vanish there (Eqs. 9–10). The "aha": a root of
multiplicity $m$ is the limit of $m$ coinciding roots, and differentiating
the exponential family with respect to the root manufactures the $x$-powers
that restore linear independence (the Vandermonde $V \to 0$ as roots
collide).

**Equation:** $y^{(v)} - 3y^{(iv)} + 3y''' - y'' = 0$; characteristic polynomial $\lambda^2(\lambda - 1)^3 = 0$; basis $1,\ x,\ e^{x},\ x e^{x},\ x^2 e^{x}$; general solution $y = c_1 + c_2 x + (c_3 + c_4 x + c_5 x^2)e^{x}$

**Sliders:** lambda (exponent of the active family e^{lambda x}): range 0.2 to 1.8, step 0.02, default 1.0. All five basis curves are static reference traces; the active curve morphs toward e^x as lambda approaches the triple root 1.

### Visualization 5: Simple complex roots — oscillation about an exponential (Ex. 2, Fig. 73)

Example 2 solves the IVP $y''' - y'' + 100y' - 100y = 0$,
$y(0) = 4,\ y'(0) = 11,\ y''(0) = -299$: characteristic equation
$\lambda^3 - \lambda^2 + 100\lambda - 100 = (\lambda - 1)(\lambda^2 + 100) =
0$ with roots $1, \pm 10i$, general solution
$y = c_1 e^{x} + A\cos 10x + B\sin 10x$, and IVP answer
$y = e^{x} + 3\cos 10x + \sin 10x$ (Fig. 73: oscillation about the dashed
$e^{x}$). The panel plots the active curve with the book's constants
($c_1 = 1$, $A = 3$, $B = 1$) held fixed while a slider sweeps the root
imaginary part $v$ (oscillation frequency, $2$ to $20$, default $10$):
$y = e^{x} + 3\cos vx + \sin vx$. Static traces: the centerline $e^{x}$
(dashed) and the constant-amplitude envelope $\pm\sqrt{10}\,e^{x}$ of the
default. The "aha": the real part $\gamma = 1$ of the complex pair sets the
exponential growth envelope while the imaginary part $\pm iv$ sets the
rotation frequency — complex roots are spirals in solution space, and
raising $v$ winds more oscillations under the same envelope.

**Equation:** $y''' - y'' + 100y' - 100y = 0$; roots $\lambda = 1, \pm 10i$; general solution $y = c_1 e^{x} + A\cos 10x + B\sin 10x$; Ex. 2 IVP answer $y = e^{x} + 3\cos 10x + \sin 10x$ (Fig. 73)

**Sliders:** v (root imaginary part / oscillation frequency): range 2 to 20, step 0.5, default 10. The coefficients c_1 = 1, A = 3, B = 1 are held fixed at the Example 2 IVP values; static dashed traces show e^x and the ±sqrt(10) e^x envelope.

## Section 3.3: Nonhomogeneous Linear ODEs

The general solution of $y^{(n)} + a_{n-1}y^{(n-1)} + \cdots + a_0 y = r(x)$
is $y = y_h + y_p$ (Eq. 2): the homogeneous general solution plus any one
particular solution. Two constructive methods extend from Sec. 2.7/2.10:
**undetermined coefficients** with the Modification Rule (multiply a trial
term that solves the homogeneous equation by $x^k$, $k$ minimal) and
**variation of parameters** (Eq. 7):
$y_p = \sum_{k=1}^{n} y_k(x) \int \frac{W_k(x)}{W(x)}\, r(x)\, dx$, where
$W_k$ replaces the $k$-th Wronskian column by $(0, \ldots, 0, 1)^T$. The
chapter's showcase application is the fourth-order elastic-beam equation
$EI\,y^{(iv)} = f(x)$ (Eq. 8).

### Visualization 6: The Modification Rule — resonance forces x^3 (Ex. 1, Fig. 74)

Example 1 solves the IVP $y''' + 3y'' + 3y' + y = 30e^{-x}$,
$y(0) = 3,\ y'(0) = -3,\ y''(0) = -47$. The characteristic equation
$\lambda^3 + 3\lambda^2 + 3\lambda + 1 = (\lambda + 1)^3 = 0$ has the
**triple** root $\lambda = -1$, so $y_h = (c_1 + c_2 x + c_3 x^2)e^{-x}$;
the naive trial $y_p = Ce^{-x}$ fails ($-C + 3C - 3C + C = 0 \neq 30$), and
so do $Cxe^{-x}$ and $Cx^2e^{-x}$ — the Modification Rule climbs to
$y_p = Cx^3 e^{-x}$ with $C = 5$. The active curve is the general solution
$y = (3 + c_3 x^2)e^{-x} + 5x^3 e^{-x}$ (with $c_1 = 3$, $c_2 = 0$ fixed by
the IVP) driven by a slider on $c_3$ ($-30$ to $5$, step $0.5$, default
$-25$); the static dashed trace is the book's $y_p = 5x^3 e^{-x}$ (Fig. 74).
The default reproduces the printed answer
$y = (3 - 25x^2)e^{-x} + 5x^3 e^{-x}$, which starts at $(0, 3)$ with
negative slope and decays to zero. The "aha": when the forcing exponent
resonates with a root of multiplicity $m$, the particular solution is forced
up by $x^m$ — here three homogeneous solutions stand in the way, so $y_p$
carries $x^3$; sliding $c_3$ shows the IVP solution sitting inside the
$y_h$-ribbon plus the one fixed $y_p$.

**Equation:** $y''' + 3y'' + 3y' + y = 30e^{-x}$; $(\lambda + 1)^3 = 0$; $y_p = 5x^3 e^{-x}$ (Modification Rule, $k = 3$); IVP answer $y = (3 - 25x^2)e^{-x} + 5x^3 e^{-x}$

**Sliders:** c_3 (coefficient of x^2 e^{-x} in y_h): range -30 to 5, step 0.5, default -25. Coefficients c_1 = 3, c_2 = 0 are held fixed at the Example 1 IVP values; static dashed trace shows y_p = 5x^3 e^{-x} (Fig. 74).

### Visualization 7: Variation of parameters — building y_p from the Wronskian (Ex. 2, Fig. 75)

Example 2 solves the nonhomogeneous Euler–Cauchy equation
$x^3 y''' - 3x^2 y'' + 6xy' - 6y = x^4 \ln x$ ($x > 0$). Standard form gives
$r(x) = x\ln x$; the basis $x, x^2, x^3$ has Wronskian $W = 2x^3$ and
column-replaced determinants $W_1 = x^4$, $W_2 = -2x^3$, $W_3 = x^2$, so the
quotients in Eq. (7) are $W_1/W = x/2$, $W_2/W = -1$, $W_3/W = 1/(2x)$ and
integration yields $y_p = \frac{1}{6}x^4\left(\ln x - \frac{11}{6}\right)$
(Fig. 75: flat at $x \to 0^+$ since $x^4 \ln x \to 0$, a minimum at
$x = e^{19/12} \approx 4.85$, then rapid $x^4$ growth). The active trace is
$\alpha \cdot y_p$ with a slider on the forcing strength $\alpha$ ($-2$ to
$2$, step $0.05$, default $1$); static traces show the homogeneous basis
$x, x^2, x^3$ (faint) and the $\alpha = 1$ particular solution. The "aha":
variation of parameters assembles $y_p$ from the basis functions weighted by
Wronskian ratios — and by linearity, scaling the load scales $y_p$ exactly;
undetermined coefficients could never have produced the $\ln x$ term.

**Equation:** $x^3 y''' - 3x^2 y'' + 6xy' - 6y = x^4 \ln x$; $W = 2x^3$, $W_1 = x^4$, $W_2 = -2x^3$, $W_3 = x^2$; $y_p = \sum_k y_k \int (W_k/W)\, r\, dx = \frac{1}{6}x^4(\ln x - \frac{11}{6})$

**Sliders:** alpha (forcing strength scaling r(x) = alpha * x ln x): range -2 to 2, step 0.05, default 1. Static faint traces show the basis x, x^2, x^3 and the alpha = 1 particular solution; the active curve is alpha * y_p on x in (0, 8].

### Visualization 8: Elastic beams — the fourth-order ODE of structural bending (Ex. 3, Eqs. 8–9, Figs. 76–77)

Elasticity theory gives $M(x) = EI\,y''(x)$ and $M''(x) = f(x)$, hence the
beam equation $EI\,y^{(iv)} = f(x)$ (Eq. 8). For a simply supported beam
(Fig. 77A: $y = y'' = 0$ at $x = 0$ and $x = L$) under uniform load
$f(x) = f_0$, Eq. (9) with $k = f_0/EI$ integrates four times to
$y = \frac{f_0}{24EI}\left(x^4 - 2Lx^3 + L^3 x\right)$, symmetric about
$x = L/2$ with maximum deflection
$\frac{5 f_0 L^4}{16 \cdot 24 EI} = \frac{5 f_0 L^4}{384\,EI}$ at midspan.
With $f_0/EI = 1$ fixed, a slider on the span $L$ ($1$ to $4$, step $0.05$,
default $2$) reshapes the deflection curve on $[0, L]$; a static marker
tracks the midspan deflection. The "aha": the boundary conditions — two at
each end — pick exactly one member of the four-constant family (Theorem 2
again), and the $L^4$ scaling means doubling the span sags the beam $16\times$
under the same load: why bridges are stiffer than girders.

**Equation:** $EI\,y^{(iv)} = f(x)$ (Eq. 8); uniform load $y^{(iv)} = k$, $k = f_0/EI$ (Eq. 9); simply supported answer $y = \frac{f_0}{24EI}(x^4 - 2Lx^3 + L^3 x)$; max deflection $\frac{5 f_0 L^4}{384\,EI}$ at $x = L/2$

**Sliders:** L (beam span): range 1 to 4, step 0.05, default 2. The load f_0 and rigidity EI are held fixed (f_0/EI = 1); the curve is plotted on [0, L] with supports marked at x = 0 and x = L and a marker at the midspan maximum.