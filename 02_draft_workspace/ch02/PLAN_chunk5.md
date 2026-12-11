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