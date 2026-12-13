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