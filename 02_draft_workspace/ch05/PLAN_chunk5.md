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