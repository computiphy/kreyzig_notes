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