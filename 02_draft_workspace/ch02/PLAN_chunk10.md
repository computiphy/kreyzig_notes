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