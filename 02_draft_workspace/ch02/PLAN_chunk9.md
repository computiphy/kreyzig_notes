<!-- Chunk 10/12: Sec. 2.8 — Visualization 6. -->

## Section 2.8: Modeling: Forced Oscillations. Resonance

Adding a harmonic drive $F_0 \cos \omega t$ to the mass–spring system gives
$my'' + cy' + ky = F_0 \cos \omega t$ with natural frequency
$\omega_0^2 = k/m$. The steady state is $y_p = a\cos \omega t + b\sin \omega
t$ with $a, b$ from the chapter's system (5); its amplitude
$C^*(\omega) = \sqrt{a^2 + b^2}$ peaks at the **practical resonance**
frequency $\omega_{\max} = \sqrt{\omega_0^2 - \frac{c^2}{2m^2}}$ whenever
$c^2 < 2mk$. With no damping the response exhibits **beats** when $\omega$
is close to $\omega_0$ and true resonance — amplitude growing linearly in
$t$ — exactly at $\omega = \omega_0$.

### Visualization 6: Beats, resonance, and the practical-resonance peak (Figs. 56, 57)

Two linked panels with $m = 1$, $k = 1$ (so $\omega_0 = 1$), $F_0 = 1$ as in
Fig. 57. The left panel plots the undamped response
$y(t) = \frac{F_0}{m(\omega_0^2 - \omega^2)}(\cos \omega t - \cos \omega_0 t)$
(zero initial conditions, eq. (12)): sweeping the drive frequency `omega`
toward $\omega_0 = 1$ shows slow **beats** when $\omega$ is close to
$\omega_0$, the beat envelope blowing up as $\omega \to \omega_0$, and the
linearly growing resonance curve $\frac{F_0}{2m\omega_0}t\sin \omega_0 t$
(eq. (11)) exactly at $\omega = \omega_0$. The right panel plots the damped
steady-state amplitude $C^*(\omega)$: a faint gray family shows
$c \in \{0.1, 0.5, 1, 2\}$ — increasing damping flattens and shifts the
peak — while the bold crimson curve is the active damping $c = 0.4$, with
its practical resonance peak $\omega_{\max} = \sqrt{\omega_0^2 -
\frac{c^2}{2m^2}} \approx 0.96$ and height
$C^*(\omega_{\max}) = \frac{2mF_0}{c\sqrt{4m^2\omega_0^2 - c^2}} \approx 2.55$
marked, and a vertical cursor tracking the current $\omega$. The "aha" is
that damping converts the infinite resonance of the undamped left panel
into a finite, tunable maximum on the right: the difference between a wine
glass shattering and a car dashboard surviving.

**Equation:** $my'' + cy' + ky = F_0 \cos \omega t$; $y_p = a\cos \omega t + b\sin \omega t$ with $a = \frac{F_0 m(\omega_0^2 - \omega^2)}{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}$, $b = \frac{F_0 \omega c}{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}$ (5); beats $y = \frac{F_0}{m(\omega_0^2 - \omega^2)}(\cos \omega t - \cos \omega_0 t)$ (12); resonance $y_p = \frac{F_0}{2m\omega_0}t\sin \omega_0 t$ (11); $C^*(\omega) = \frac{F_0}{\sqrt{m^2(\omega_0^2 - \omega^2)^2 + \omega^2 c^2}}$ (14); $\omega_{\max} = \sqrt{\omega_0^2 - \frac{c^2}{2m^2}}$ (15*)

**Sliders:** omega (drive frequency): range 0.2 to 2.0, step 0.01, default 0.9. The damping c = 0.4 is held fixed for the active curve; the gray family in the right panel shows c ∈ {0.1, 0.5, 1, 2} for comparison.