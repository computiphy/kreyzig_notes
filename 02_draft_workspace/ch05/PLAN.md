<!-- Chunk 1/7: chapter title page only ("# Chapter 5") — no sections to
     visualize. Intentionally comment-only; the chapter introduction follows
     in chunk 2 and visualizable sections begin in chunk 3. -->

<!-- Chunk 2/7: chapter introduction ("## Series Solutions of ODEs.
     Special Functions") — prose overview motivating variable-coefficient
     ODEs (Legendre's, Bessel's, hypergeometric equations), the two standard
     solution methods (power series method; Frobenius method with
     x^r / ln x factors), and the notion of special (higher) functions.
     No standalone equations to animate; the power-series form
     a_0 + a_1 x + a_2 x^2 + ... is introduced concretely in Sec. 5.1.
     Intentionally comment-only. -->

<!-- Chapter 5 plan overview: 7 interactive Plotly visualizations with
     native client-side sliders (method="restyle" on the active traces
     only), covering Secs. 5.1-5.5: (1-2) power series method — partial-sum
     convergence and the radius of convergence; (3) Legendre polynomials
     via the three-term recurrence; (4) Frobenius method — the x^r factor
     at a regular singular point; (5-6) Bessel functions J_n — series
     partial sums and zero/oscillation structure; (7) Bessel Y_n and the
     general solution c1*J_n + c2*Y_n. All equations are quoted from
     01_chapters/ch05.md (OCR-garbled source; formulas restored to clean
     LaTeX exactly as printed in the chapter, verified against the PDF
     text/vector layer where the OCR was ambiguous, e.g. Eqs. (11), (12)).
     Visualization numbering is monotonic across chunks: 5.1 -> Vis 1-2,
     5.2 -> Vis 3, 5.3 -> Vis 4, 5.4 -> Vis 5-6, 5.5 -> Vis 7. -->

## Section 5.1: Power Series Method

Variable-coefficient ODEs such as Legendre's or Bessel's equation have no
closed-form elementary solutions, so we represent the unknown as a power
series $y = \sum_{m=0}^{\infty} a_m x^m$ (Eq. 2), differentiate termwise
(Eq. 3: $y' = \sum_{m=1}^{\infty} m a_m x^{m-1}$; Eq. 5:
$y'' = \sum_{m=2}^{\infty} m(m-1) a_m x^{m-2}$), substitute into
$y'' + p(x)y' + q(x)y = 0$ (Eq. 4) and equate the coefficient of each power
of $x$ to zero, producing a recursion for the $a_m$. Example 2 shows the
mechanism on $y' - y = 0$: the recursion $a_{m+1} = a_m/(m+1)$ rebuilds
$y = a_0 e^x$. Example 3 runs the same machine on the Legendre equation
$(1 - x^2)y'' - 2xy' + 2y = 0$ with recursion
$a_{m+2} = \frac{m-1}{m+1}a_m$, yielding the two solutions $y_1 = x =
P_1(x)$ and $y_2 = 1 - x^2 - \frac{1}{3}x^4 - \frac{1}{5}x^6 - \cdots$.
The whole method only makes sense if the series converges, which is what
the partial sums $s_n$ (Eq. 6), the remainder split $s(x_1) = s_n(x_1) +
R_n(x_1)$ (Eq. 8), and the radius of convergence $R$ (Eqs. 10, 11)
quantify.

### Visualization 1: Partial sums converging to the sum function (Eqs. 2, 6, 8; Fig. 106)

**Equation:** $s_n(x) = \sum_{m=0}^{n} a_m x^m$, $s(x_1) = s_n(x_1) + R_n(x_1)$, with $\sin x = \sum_{m=0}^{\infty} \frac{(-1)^m}{(2m+1)!} x^{2m+1}$ as the running example

**Sliders:** n_terms (1..12, odd, default 5), x_max (1..8, default 6)

A single Plotly 2D line plot overlays the exact $\sin x$ (static trace)
with the odd partial sums $s_1, s_3, \dots, s_{2n-1}$ (restyle traces).
Moving the n_terms slider adds one more odd term at a time: near $x = 0$
every curve hugs the sine, but each successive partial sum "breaks away"
at a larger $|x|$ — the breakaway point of Fig. 106 made interactive. The
x_max slider stretches the window so the viewer sees the remainder
$R_n$ grow outside the agreement zone: the aha is that a power series is a
*local* agreement machine whose reach $n$ controls, exactly as Eq. (8)
says the error is the remainder.

### Visualization 2: Convergence interval and radius of convergence (Eqs. 10, 11; Example 4)

**Equation:** $|x - x_0| < R$, $R = 1 \Big/ \lim_{m \to \infty} \left| \frac{a_{m+1}}{a_m} \right|$, for the series $\sum_{m=0}^{\infty} \rho^m (x - x_0)^m$

**Sliders:** x0 (-3..3, step 0.1, default 0), rho (0.1..2.0, step 0.05, default 0.5), n_max (3..40, default 12)

The panel draws the shaded convergence interval $[x_0 - R,\, x_0 + R]$
with $R = 1/\rho$ straight from the ratio test (Eq. 11b) and marks the
endpoints where convergence may fail. A family of partial-sum curves
$\sum_{m=0}^{n_{max}} \rho^m (x-x_0)^m$ is plotted over a wide window:
inside the band the curves collapse onto the geometric sum $1/(1 -
\rho(x-x_0))$, outside they explode. Dragging rho across 1 flips $R$
through 1 and the band breathes in and out; pushing rho toward 2 shrinks
$R$ toward the "useless" $R = 0$ case of Example 4, while rho near 0.1
gives the $R = \infty$ feel. The aha: the radius is not a bookkeeping
detail — it is the literal fence post beyond which the solution of the
ODE stops existing as a series.

## Section 5.2: Legendre's Equation. Legendre Polynomials P_n(x)

Legendre's equation $(1 - x^2)y'' - 2xy' + n(n+1)y = 0$ (Eq. 1) is the
canonical ODE of every spherically symmetric problem, and the integer
parameter $n$ turns it into a family of equations. Substituting the power
series (2) produces the recursion formula (4)
$a_{s+2} = \frac{(n-s)(n+s-1)}{(s+2)(s+1)}a_s$, whose two independent
branches are the even series (6) and odd series (7). The decisive moment
is polynomial termination: when $n$ is a nonnegative integer the right
side of (4) vanishes at $s = n$, the series cuts off, and with the
normalization (8) $a_n = \frac{(2n)!}{2^n (n!)^2}$ (which forces
$P_n(1) = 1$) the branches become the Legendre polynomials (11),
e.g. $P_2 = \frac{1}{2}(3x^2 - 1)$, $P_3 = \frac{1}{2}(5x^3 - 3x)$,
orthogonal on $-1 \leq x \leq 1$. The same family is generated by
$G(u, x) = (1 - 2xu + u^2)^{-1/2}$ (Eq. 12), by Rodrigues' formula
(13), and propagated by Bonnet's recursion (14).

### Visualization 3: The Legendre polynomial family — termination, oscillation, normalization (Eqs. 11, 14; Fig. 107)

**Equation:** $P_n(x) = \sum_{m=0}^{M} (-1)^m \frac{(2n - 2m)!}{2^n\, m!\, (n - m)!\, (n - 2m)!}\, x^{n - 2m}$, checked live against Bonnet's recursion $(n+1)P_{n+1}(x) = (2n+1)xP_n(x) - nP_{n-1}(x)$

**Sliders:** n (0..8, step 1, default 3), x_mark (-1..1, step 0.05, default 0.5)

A 2D Plotly plot draws $P_n(x)$ on $[-1, 1]$ computed two independent
ways at once — the explicit series (11) and Bonnet's recursion (14) — so
the viewer sees two different constructions land on the identical curve:
the recursion is the engine, the series is the formula. The n slider
marches through the family and the aha is twofold: every curve is pinned
to $P_n(1) = 1$ (the normalization (8), visible as a fixed anchor dot at
the right edge), while the number of interior zeros grows with $n$ —
the polynomial oscillates faster exactly as many times as its degree,
which is the seed of orthogonality and of Fourier–Legendre series. The
x_mark slider drags a vertical probe line with a readout of $P_n(x)$,
letting the reader feel the $\pm$ swings near the endpoints and the
flattening of $P_0 \equiv 1$.

## Section 5.3: Extended Power Series Method: Frobenius Method

Bessel's and the hypergeometric equations have coefficients that are not
analytic at $x = 0$, so the plain power series (2) is too narrow. The
Frobenius ansatz (1)-(2) widens it to
$y(x) = x^r \sum_{m=0}^{\infty} a_m x^m = x^r(a_0 + a_1 x + a_2 x^2 +
\cdots)$ with $a_0 \neq 0$ and $r$ any real or complex number, for the
ODE $y'' + \frac{b(x)}{x}y' + \frac{c(x)}{x^2}y = 0$. Inserting (2),
(2*) and the series for $b, c$ produces (3), and the lowest power
$x^r$ forces the indicial equation (4)
$r(r - 1) + b_0 r + c_0 = 0$. Its roots dictate the shape of a basis of
solutions (Theorem 2): Case 1, distinct roots not differing by an
integer, gives $y_1 = x^{r_1}(\dots)$, $y_2 = x^{r_2}(\dots)$ (Eqs.
5-6); Case 2, a double root, *must* introduce a logarithm,
$y_2 = y_1 \ln x + x^r(A_1 x + \dots)$ (Eqs. 7-8); Case 3, roots
differing by an integer, may or may not (Eqs. 9-10). Example 1 shows the
whole mechanism on the Euler–Cauchy equation
$x^2 y'' + b_0 x y' + c_0 y = 0$, whose auxiliary equation *is* the
indicial equation; Example 2 ($x(x-1)y'' + (3x-1)y' + y = 0$, indicial
$r^2 = 0$) produces $y_1 = 1/(1-x)$ beside $y_2 = y_1 \ln x$ (Fig. 109).

### Visualization 4: The indicial equation in action — Case 1 to Case 2 transition (Eqs. 4, 5-8; Example 1)

**Equation:** $r(r - 1) + b_0 r + c_0 = 0$ with basis $y_1 = x^{r_1}$, $y_2 = x^{r_2}$ (Case 1) or $y_1 = x^r,\; y_2 = x^r \ln x$ (Case 2), for the Euler–Cauchy equation $x^2 y'' + b_0 x y' + c_0 y = 0$

**Sliders:** b0 (-4..4, step 0.1, default 1), c0 (-4..4, step 0.1, default 0)

A 2D Plotly panel plots the basis solutions on $x \in (0.05, 4)$,
recomputed live from the roots of the indicial quadratic: two dashed
power curves $x^{r_1}, x^{r_2}$ while the discriminant is positive
(Case 1), and — as the slider pair pushes the roots together — a
collision at the discriminant zero where the second curve swaps to
$x^r \ln x$ (Case 2, solid), with the discriminant value printed in the
legend as the decisive number. The aha is geometric: the exponents are
the *growth rates* at the singular point $x = 0$, and the logarithm is
not an algebraic trick but the only independent direction left when the
two power solutions merge; dragging c0 through the parabola
$c_0 = -(r(r-1) + b_0 r)$ envelope in the slider plane makes the viewer
watch the case structure of Theorem 2 happen in real time.

## Section 5.4: Bessel's Equation. Bessel Functions J_v(x)

Bessel's equation $x^2 y'' + xy' + (x^2 - \nu^2)y = 0$ (Eq. 1) is the ODE
of every cylindrically symmetric problem (membranes, heat flow in a
cylinder, vibrations). Its indicial equation (4)
$(r + \nu)(r - \nu) = 0$ gives roots $r_{1,2} = \pm\nu$, and with
$r = \nu$ the substitution of the Frobenius ansatz (2) yields the
recursion (5)-(8) whose normalization $a_0 = 1/(2^n n!)$ (Eq. 9) turns
the coefficients (10) into the defining series (11)
$J_n(x) = \sum_{m=0}^{\infty} \frac{(-1)^m x^{2m+n}}{2^{2m+n}\, m!\,
(n+m)!}$, extended to any $\nu \geq 0$ by the gamma function in (20)
$J_\nu(x) = x^\nu \sum_{m=0}^{\infty} \frac{(-1)^m x^{2m}}{2^{2m+\nu}\,
m!\, \Gamma(\nu + m + 1)}$. $J_0$ "looks like a cosine" and $J_1$ "like
a sine" (Fig. 110) but with irregularly spaced zeros and a damped
envelope: for large $x$, (14)
$J_\nu(x) \sim \sqrt{\frac{2}{\pi x}} \cos\left(x - \frac{\nu\pi}{2} -
\frac{\pi}{4}\right)$, because $y'' \approx 0$ swamps $y'/x$ and
$\nu^2/x^2$. The derivative formulas (21)
($[x^\nu J_\nu]' = x^\nu J_{\nu-1}$, $[x^{-\nu}J_\nu]' = -x^{-\nu}
J_{\nu+1}$, and the recursions (21c,d)) then generate every higher order
from $J_0, J_1$.

### Visualization 5: Bessel functions from their series — factorial convergence and the damped-cosine asymptote (Eqs. 11, 20, 14; Fig. 110)

**Equation:** $J_n(x) = \sum_{m=0}^{M} \frac{(-1)^m x^{2m+n}}{2^{2m+n}\, m!\, (n+m)!}$ (partial sums of Eq. 11), envelope $\pm\sqrt{2/(\pi x)}$ and asymptote $\sqrt{\frac{2}{\pi x}}\cos\left(x - \frac{n\pi}{2} - \frac{\pi}{4}\right)$ from Eq. (14)

**Sliders:** M (1..30, step 1, default 8), n_order (0..5, step 1, default 0), x_max (2..25, step 0.5, default 15)

A 2D Plotly plot shows the partial sum of the defining series (11) as a
solid restyle trace and the exact asymptotic form (14) as a dashed trace
with the $\pm\sqrt{2/(\pi x)}$ envelope in a faint band. Raising the M
slider makes the viewer watch a polynomial of degree $2M+n$ snap onto
the smooth damped oscillation within a handful of terms — the factorial
in $(n+m)!$ is the convergence engine — while the n_order slider walks
$J_0 \to J_5$ and the curve's phase slides exactly as the
$-\frac{n\pi}{2}$ term in (14) predicts. The aha: $J_n$ is *not* a
sine with a decaying amplitude glued on; the irregular zero spacing and
the envelope are both already encoded in the coefficients, and the
asymptote (14) is visible locking onto the true curve for moderate $x$.

### Visualization 6: J_v and J_{-v} — why integer order kills the second solution (Eqs. 20, 24, 25)

**Equation:** $J_\nu(x) = x^\nu \sum_{m=0}^{\infty} \frac{(-1)^m x^{2m}}{2^{2m+\nu}\, m!\, \Gamma(\nu+m+1)}$ vs. $J_{-\nu}(x) = x^{-\nu} \sum_{m=0}^{\infty} \frac{(-1)^m x^{2m}}{2^{2m-\nu}\, m!\, \Gamma(-\nu+m+1)}$, with $J_{-n}(x) = (-1)^n J_n(x)$ for integer $n$

**Sliders:** nu (0.05..3.05, step 0.05, default 0.5), x_max (1..12, step 0.5, default 10)

Two restyle traces on $(0, x_{max}]$: $J_\nu$ (solid) and $J_{-\nu}$
(dashed), both summed live from (20)/(24). For non-integer nu the
curves part company visibly — the dashed one dives like $x^{-\nu}$ near
the singular point while the solid one vanishes like $x^{\nu}$ — a basis
$\{J_\nu, J_{-\nu}\}$ of the general solution $y = c_1 J_\nu + c_2
J_{-\nu}$. Dragging nu across an integer, the dashed curve collapses
onto $\pm$ the solid one at exactly the moment the gamma poles swallow
its first $n$ coefficients, proving (25) graphically: at integer order
the "second" solution is proportional to the first, linear independence
dies, and the stage is set for the Bessel functions of the second kind
$Y_\nu$ of Sec. 5.5. The aha is the collapse itself — a discrete
catastrophe (integer $\nu$) read off a continuous slider.

## Section 5.5: Bessel Functions Y_n(x). General Solution

At integer order the indicial roots collide and $J_{-n} = (-1)^n J_n$
(Eq. 25 of Sec. 5.4) destroys the second solution, so Bessel's equation
at $\nu = 0$, written $xy'' + y' + xy = 0$ (Eq. 1), is Case 2 of
Sec. 5.3 and demands a logarithm: the ansatz (2)
$y_2(x) = J_0(x)\ln x + \sum_{m=1}^{\infty} A_m x^m$ produces the
recursion (3)-(4) with the harmonic numbers $h_m = 1 + \frac12 + \cdots
+ \frac1m$, giving (5)
$y_2 = J_0 \ln x + \frac14 x^2 - \frac{3}{128}x^4 + \frac{11}{13824}
x^6 - \cdots$. Normalizing with $a = 2/\pi$ and $b = \gamma - \ln 2$
(Euler's constant) yields the standard second kind (6)
$Y_0(x) = \frac{2}{\pi}\left[\left(\ln\frac{x}{2} + \gamma\right)J_0(x)
+ \sum_{m=1}^{\infty}\frac{(-1)^{m+1}h_m}{2^{2m}(m!)^2}x^{2m}\right]$,
and (7)
$Y_\nu(x) = \frac{1}{\sin\nu\pi}\left[J_\nu(x)\cos\nu\pi - J_{-\nu}(x)\right]$,
$Y_n(x) = \lim_{\nu\to n}Y_\nu(x)$, unifies all orders (Fig. 112:
$Y_0, Y_1$). The payoff is Theorem 1, (9): the general solution of
Bessel's equation for *every* $\nu$ is
$y(x) = c_1 J_\nu(x) + c_2 Y_\nu(x)$ — with the Hankel combinations
(10) $H_\nu^{(1,2)} = J_\nu \pm iY_\nu$ for complex-valued use.

### Visualization 7: The two-dimensional solution space — J_n, Y_n and the general solution (Eqs. 6, 7, 9; Fig. 112)

**Equation:** $y(x) = c_1 J_\nu(x) + c_2 Y_\nu(x)$ with $Y_0(x) = \frac{2}{\pi}\left[\left(\ln\frac{x}{2} + \gamma\right)J_0(x) + \sum_{m=1}^{\infty}\frac{(-1)^{m+1}h_m}{2^{2m}(m!)^2}x^{2m}\right]$ and $Y_\nu = \frac{1}{\sin \nu\pi}\left[J_\nu \cos \nu\pi - J_{-\nu}\right]$

**Sliders:** c1 (-2..2, step 0.1, default 1), c2 (-2..2, step 0.1, default 0), n_order (0..3, step 1, default 0)

A 2D Plotly panel on $(0, 12]$ draws $J_n$ and $Y_n$ as faint static
reference traces (reproducing Fig. 112) plus one bold restyle trace for
the live combination $c_1 J_n + c_2 Y_n$. With c2 = 0 the solution is
the regular oscillation that any physical membrane problem must keep at
the axis; nudging the c2 slider injects the logarithmic singularity —
the curve plunges to $-\infty$ like $\frac{2}{\pi}\ln x$ near $x = 0$ —
and the viewer sees the entire two-dimensional solution space swept out
by the slider plane. The n_order slider walks $n = 0 \to 3$ and the
singular branch's leading power $x^{-n}$ steepens accordingly. The aha:
$Y_\nu$ is not an exotic appendix but the *only* way to complete the
basis at integer order, and boundary conditions at the origin are
exactly the physical statement "choose $c_2 = 0$".

<!-- Chunk 7/7 tail: the chapter SUMMARY ("### SUMMARY OF CHAPTER 5") is
     a review table (power series method Eq. 1-2, Frobenius form Eq.
     3-4, special-function catalogue) with no new equations to animate;
     intentionally comment-only. -->