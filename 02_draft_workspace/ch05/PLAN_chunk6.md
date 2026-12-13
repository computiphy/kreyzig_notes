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