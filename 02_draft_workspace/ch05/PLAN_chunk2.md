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