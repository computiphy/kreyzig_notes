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