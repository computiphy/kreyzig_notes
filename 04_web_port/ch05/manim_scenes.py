from manim import *
import numpy as np
import math

PI = np.pi
EULER_GAMMA = 0.5772156649015329


# ---------------------------------------------------------------- helpers
def j_series(n, xs, M=40):
    """Bessel J_n via the defining series (Eq. 11), vectorized in x."""
    xs = np.asarray(xs, dtype=float)
    out = np.zeros_like(xs)
    for m in range(M):
        out = out + ((-1) ** m * xs ** (2 * m + n)
                     / (2.0 ** (2 * m + n)
                        * math.factorial(m) * math.factorial(n + m)))
    return out


def y0_series(xs, M=30):
    """Bessel Y_0 from the harmonic-number series (Sec. 5.5, Eq. 6)."""
    xs = np.asarray(xs, dtype=float)
    s = np.zeros_like(xs)
    h = 0.0
    for m in range(1, M + 1):
        h += 1.0 / m
        s = s + ((-1) ** (m + 1) * h
                 / (2.0 ** (2 * m) * math.factorial(m) ** 2) * xs ** (2 * m))
    j0 = j_series(0, xs, M + 8)
    return (2.0 / PI) * ((np.log(xs / 2.0) + EULER_GAMMA) * j0 + s)


def curve_from_pts(axes, pts, color=WHITE, width=3, dash=None):
    """Polyline through 2D points mapped through axes.c2p (decimated)."""
    mapped = [axes.c2p(a, b) for a, b in pts[::2]]
    vm = VMobject()
    vm.set_points_as_corners(mapped)
    vm.set_stroke(width=width, color=color)
    if dash:
        # Manim CE 0.22: dashes come from DashedVMobject, not set_stroke
        d = DashedVMobject(vm, num_dashes=60)
        d.set_stroke(width=width, color=color)
        return d
    return vm


def header(text):
    t = Text(text, font_size=26, color=BLUE)
    t.to_edge(UP)
    return t


# ---------------------------------------------------------------- 5.1a
class Ch05PowerSeriesMethod(Scene):
    """Sec. 5.1: the power-series ansatz, the recursion, and the sine example."""

    def construct(self):
        h = header("Ch. 5.1: The Power Series Method")
        self.play(FadeIn(h))

        ansatz = MathTex(
            r"y(x) = \sum_{m=0}^{\infty} a_m x^m"
            r" = a_0 + a_1 x + a_2 x^2 + \cdots", font_size=30)
        ansatz.next_to(h, DOWN, buff=0.25)
        self.play(Write(ansatz))

        ders = MathTex(
            r"y' = \sum_{m=1}^{\infty} m\, a_m x^{m-1}, \qquad "
            r"y'' = \sum_{m=2}^{\infty} m(m-1)\, a_m x^{m-2}", font_size=28)
        ders.next_to(ansatz, DOWN, buff=0.2)
        self.play(Write(ders))

        ode = MathTex(
            r"y'' + p(x)\, y' + q(x)\, y = 0"
            r"\;\Longrightarrow\; \text{equate each coefficient of } x^m "
            r"\text{to } 0", font_size=26, color=YELLOW)
        ode.next_to(ders, DOWN, buff=0.2)
        self.play(Write(ode))
        self.wait(0.6)

        rec = MathTex(
            r"y' - y = 0:\quad a_{m+1} = \frac{a_m}{m+1}"
            r"\quad\Longrightarrow\quad y = a_0\, e^x", font_size=28, color=GOLD)
        rec.next_to(ode, DOWN, buff=0.22)
        self.play(Write(rec))
        self.wait(0.8)

        # sine partial sums on axes
        axes = Axes(x_range=[0, 7, 1], y_range=[-2, 2, 1],
                    x_length=6.4, y_length=3.2,
                    axis_config={"include_tip": True,
                                 "numbers_to_exclude": [0]})
        axes.shift(DOWN * 1.1)
        labels = axes.get_axis_labels(Text("x", font_size=20), Text("y", font_size=20))
        self.play(FadeOut(VGroup(rec, ode, ders, ansatz)), Create(axes), FadeIn(labels))

        exact = curve_from_pts(axes, [(x, np.sin(x)) for x in np.linspace(0, 7, 240)],
                               color=WHITE, width=3)
        self.play(Create(exact))

        sums = []
        colors = [GREEN, YELLOW, ORANGE, RED]
        for i, nterm in enumerate([1, 3, 5, 7]):
            xs = np.linspace(0, 7, 240)
            s = np.zeros_like(xs)
            for m in range(nterm):
                s = s + (-1) ** m * xs ** (2 * m + 1) / math.factorial(2 * m + 1)
            c = curve_from_pts(axes, list(zip(xs, s)), color=colors[i], width=2)
            sums.append(c)
            self.play(Create(c), run_time=0.8)

        note = Text("each extra odd term pushes the breakaway point "
                    "outward — that gap is the remainder R_n (Eq. 8)",
                    font_size=17, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)


# ---------------------------------------------------------------- 5.1b
class Ch05RadiusOfConvergence(Scene):
    """Sec. 5.1: the ratio test and the fence post |x - x0| < R."""

    def construct(self):
        h = header("Ch. 5.1: Radius of Convergence — the Fence Post")
        self.play(FadeIn(h))

        ratio = MathTex(
            r"R = 1 \Big/ \lim_{m \to \infty} \left| "
            r"\frac{a_{m+1}}{a_m} \right|, \qquad "
            r"\sum_{m=0}^{\infty} \rho^m (x - x_0)^m:"
            r"\quad R = \frac{1}{\rho}", font_size=28)
        ratio.next_to(h, DOWN, buff=0.22)
        self.play(Write(ratio))

        conv = MathTex(
            r"\text{convergence for } |x - x_0| < R, "
            r"\quad \text{divergence for } |x - x_0| > R",
            font_size=24, color=YELLOW)
        conv.next_to(ratio, DOWN, buff=0.18)
        self.play(Write(conv))
        self.wait(0.6)

        axes = NumberPlane(x_range=[-4, 4, 1], y_range=[-1.5, 4.5, 1],
                           x_length=8.5, y_length=4.6)
        axes.shift(DOWN * 0.9)
        self.play(FadeOut(VGroup(conv, ratio)), Create(axes))

        rho = 0.5
        R = 1.0 / rho
        band = Polygon(axes.c2p(-R, -1.4), axes.c2p(R, -1.4),
                       axes.c2p(R, 4.4), axes.c2p(-R, 4.4))
        band.set_fill(BLUE, opacity=0.25)
        band.set_stroke(width=0)
        self.play(FadeIn(band))

        xs = np.linspace(-R + 0.02, R - 0.02, 200)
        exact = curve_from_pts(axes, list(zip(xs, 1.0 / (1.0 - rho * xs))),
                               color=WHITE, width=3)
        self.play(Create(exact))

        ps = np.linspace(-3.8, 3.8, 300)
        psum = np.zeros_like(ps)
        u = rho * ps
        for m in range(12):
            psum = psum + u ** m
        psum = np.clip(psum, -1.4, 4.4)
        diverge = curve_from_pts(axes, list(zip(ps, psum)), color=RED, width=2)
        self.play(Create(diverge), run_time=1.0)

        for xr, name in [(-R, "x_0 - R"), (R, "x_0 + R")]:
            dot = Dot(axes.c2p(xr, -1.4), color=ORANGE, radius=0.06)
            lab = Text(name, font_size=16, color=ORANGE)
            lab.next_to(dot, DOWN, buff=0.08)
            self.play(FadeIn(dot), FadeIn(lab), run_time=0.5)

        note = Text("inside the band the partial sums collapse onto "
                    "1/(1 - rho(x - x0)); outside they explode",
                    font_size=17, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)


# ---------------------------------------------------------------- 5.2
class Ch05LegendrePolynomials(Scene):
    """Sec. 5.2: Legendre's equation, termination, P_n(1) = 1, Bonnet."""

    def construct(self):
        h = header("Ch. 5.2: Legendre Polynomials — Termination")
        self.play(FadeIn(h))

        eq = MathTex(
            r"(1 - x^2)\, y'' - 2x\, y' + n(n+1)\, y = 0", font_size=30)
        eq.next_to(h, DOWN, buff=0.22)
        self.play(Write(eq))

        rec = MathTex(
            r"a_{s+2} = \frac{(n - s)(n + s - 1)}{(s + 2)(s + 1)}\, a_s"
            r"\quad:\quad n \in \mathbb{Z}_{{\geq}0} \Rightarrow "
            r"\text{series terminates at } s = n", font_size=25, color=YELLOW)
        rec.next_to(eq, DOWN, buff=0.18)
        self.play(Write(rec))

        bonnet = MathTex(
            r"(n+1)\, P_{n+1}(x) = (2n+1)\, x\, P_n(x) - n\, P_{n-1}(x)",
            font_size=26, color=GOLD)
        bonnet.next_to(rec, DOWN, buff=0.18)
        self.play(Write(bonnet))
        self.wait(0.6)

        axes = Axes(x_range=[-1.15, 1.15, 0.5], y_range=[-1.1, 1.3, 0.5],
                    x_length=7.0, y_length=4.4,
                    axis_config={"include_tip": True,
                                 "numbers_to_exclude": [0]})
        axes.shift(DOWN * 0.85)
        self.play(FadeOut(VGroup(bonnet, rec, eq)), Create(axes))

        xs = np.linspace(-1, 1, 240)
        p2 = curve_from_pts(axes, list(zip(xs, 0.5 * (3 * xs ** 2 - 1))),
                            color=GREEN, width=3)
        p3 = curve_from_pts(axes, list(zip(xs, 0.5 * (5 * xs ** 3 - 3 * xs))),
                            color=YELLOW, width=3)
        self.play(Create(p2))
        lab2 = MathTex(r"P_2 = \tfrac{1}{2}(3x^2 - 1)", font_size=22, color=GREEN)
        lab2.next_to(p2.get_end(), UR, buff=0.1)
        self.play(FadeIn(lab2))
        self.play(Create(p3))
        lab3 = MathTex(r"P_3 = \tfrac{1}{2}(5x^3 - 3x)", font_size=22, color=YELLOW)
        lab3.next_to(p3.get_end(), DR, buff=0.1)
        self.play(FadeIn(lab3))

        anchor = Dot(axes.c2p(1, 1), color=WHITE, radius=0.06)
        anchor_lab = MathTex(r"P_n(1) = 1", font_size=22, color=WHITE)
        anchor_lab.next_to(anchor, UL, buff=0.08)
        self.play(FadeIn(anchor), FadeIn(anchor_lab))

        note = Text("interior zeros grow with n — the oscillation seed "
                    "of orthogonality on [-1, 1]", font_size=17, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)


# ---------------------------------------------------------------- 5.3
class Ch05FrobeniusIndicial(Scene):
    """Sec. 5.3: the Frobenius ansatz, indicial equation, three cases."""

    def construct(self):
        h = header("Ch. 5.3: Frobenius Method — the Indicial Equation")
        self.play(FadeIn(h))

        ansatz = MathTex(
            r"y(x) = x^r \sum_{m=0}^{\infty} a_m x^m, "
            r"\quad a_0 \neq 0", font_size=30)
        ansatz.next_to(h, DOWN, buff=0.22)
        self.play(Write(ansatz))

        ind = MathTex(
            r"r(r - 1) + b_0\, r + c_0 = 0", font_size=30, color=YELLOW)
        ind.next_to(ansatz, DOWN, buff=0.18)
        self.play(Write(ind))

        cases = VGroup(*[MathTex(s, font_size=22) for s in [
            r"\mathrm{Case\;1:}\; r_1 \neq r_2,\; r_1 - r_2 \notin \mathbb{Z}"
            r"\;\Rightarrow\; y_i = x^{r_i}(\cdots)",
            r"\mathrm{Case\;2:}\; r_1 = r_2 = r"
            r"\;\Rightarrow\; y_2 = y_1 \ln x + x^r(A_1 x + \cdots)",
            r"\mathrm{Case\;3:}\; r_1 - r_2 \in \mathbb{Z}^+"
            r"\;\Rightarrow\; \text{logarithm may be forced}",
        ]]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        cases.next_to(ind, DOWN, buff=0.2)
        for c in cases:
            self.play(Write(c), run_time=0.7)
        self.wait(0.8)

        # Case 1 basis vs Case 2 logarithm on (0, 3]
        axes = Axes(x_range=[0.05, 3, 1], y_range=[-3, 3, 1],
                    x_length=6.8, y_length=4.2,
                    axis_config={"include_tip": True})
        axes.shift(DOWN * 0.75)
        self.play(FadeOut(VGroup(cases, ind, ansatz)), Create(axes))

        xs = np.linspace(0.08, 3, 200)
        r1, r2 = 2.0, -1.0
        c1 = curve_from_pts(axes, list(zip(xs, xs ** r1)), color=GREEN, width=3)
        c2 = curve_from_pts(axes, list(zip(xs, xs ** r2)), color=BLUE, width=2,
                            dash=0.12)
        self.play(Create(c1), FadeIn(c2))
        l1 = MathTex(r"x^{r_1} = x^2", font_size=20, color=GREEN)
        l1.next_to(c1.get_end(), UP, buff=0.05)
        l2 = MathTex(r"x^{r_2} = x^{-1}", font_size=20, color=BLUE)
        l2.move_to(axes.c2p(2.55, -0.5))
        self.play(FadeIn(l1), FadeIn(l2))

        # double root: the logarithm takes over
        logc = curve_from_pts(axes, list(zip(xs, np.log(xs))), color=RED, width=3)
        self.play(FadeOut(c2), Create(logc), run_time=1.2)
        l2b = MathTex(r"y_2 = x^r \ln x \; (r = 0)", font_size=20, color=RED)
        l2b.next_to(logc.get_end(), UP, buff=0.05)
        self.play(Transform(l2, l2b))

        note = Text("exponents are growth rates at the singular point "
                    "x = 0; the log is the only independent direction "
                    "left when the powers merge", font_size=16, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)


# ---------------------------------------------------------------- 5.4
class Ch05BesselSeriesAndAsymptote(Scene):
    """Sec. 5.4: Bessel's equation, the defining series, the asymptote."""

    def construct(self):
        h = header("Ch. 5.4: Bessel Functions — Series and Asymptote")
        self.play(FadeIn(h))

        eq = MathTex(
            r"x^2 y'' + x y' + (x^2 - \nu^2)\, y = 0", font_size=30)
        eq.next_to(h, DOWN, buff=0.22)
        self.play(Write(eq))

        ind = MathTex(
            r"(r + \nu)(r - \nu) = 0"
            r"\;\Rightarrow\; r_{1,2} = \pm \nu", font_size=26, color=YELLOW)
        ind.next_to(eq, DOWN, buff=0.16)
        self.play(Write(ind))

        series = MathTex(
            r"J_n(x) = \sum_{m=0}^{\infty} "
            r"\frac{(-1)^m\, x^{2m+n}}{2^{2m+n}\, m!\, (n+m)!}",
            font_size=28, color=GOLD)
        series.next_to(ind, DOWN, buff=0.16)
        self.play(Write(series))

        asym = MathTex(
            r"J_\nu(x) \sim \sqrt{\frac{2}{\pi x}}\, "
            r"\cos\!\left( x - \frac{\nu\pi}{2} - \frac{\pi}{4} \right)",
            font_size=28, color=GREEN)
        asym.next_to(series, DOWN, buff=0.16)
        self.play(Write(asym))
        self.wait(0.8)

        # plot J_0 with envelope and asymptote on (0.2, 12]
        axes = Axes(x_range=[0.2, 12, 2], y_range=[-1.05, 1.05, 0.5],
                    x_length=8.6, y_length=4.2,
                    axis_config={"include_tip": True})
        axes.shift(DOWN * 0.8)
        self.play(FadeOut(VGroup(asym, series, ind, eq)), Create(axes))

        xs = np.linspace(0.25, 12, 400)
        j0 = curve_from_pts(axes, list(zip(xs, j_series(0, xs, 44))),
                            color=GOLD, width=3)
        env = np.sqrt(2.0 / (PI * xs))
        env_up = curve_from_pts(axes, list(zip(xs, env)), color=GREY_A, width=1.5,
                                dash=0.08)
        env_dn = curve_from_pts(axes, list(zip(xs, -env)), color=GREY_A, width=1.5,
                                dash=0.08)
        asy = curve_from_pts(
            axes, list(zip(xs, np.sqrt(2.0 / (PI * xs))
                           * np.cos(xs - 0.0 - PI / 4))),
            color=GREEN, width=2, dash=0.1)
        self.play(FadeIn(env_up), FadeIn(env_dn), run_time=0.8)
        self.play(Create(j0), run_time=1.4)
        self.play(FadeIn(asy), run_time=1.0)

        lab = MathTex(r"J_0 \mathrm{\;from\;series\;(11)}", font_size=18, color=GOLD)
        lab.next_to(j0.get_start(), UP, buff=0.05)
        lab2 = MathTex(r"\mathrm{asymptote\;(14)}", font_size=18, color=GREEN)
        lab2.move_to(axes.c2p(9.4, -0.8))
        self.play(FadeIn(lab), FadeIn(lab2))

        note = Text("factorial convergence; envelope x^(-1/2); "
                    "irregular zeros — not a sine with glued-on decay",
                    font_size=17, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)


# ---------------------------------------------------------------- 5.5
class Ch05BesselSecondKind(Scene):
    """Sec. 5.5: the collapse J_{-n} = (-1)^n J_n and Y_n completing the basis."""

    def construct(self):
        h = header("Ch. 5.5: Second Kind Y_n — Completing the Basis")
        self.play(FadeIn(h))

        collapse = MathTex(
            r"J_{-n}(x) = (-1)^n\, J_n(x)"
            r"\;\Rightarrow\; \{J_\nu, J_{-\nu}\} \mathrm{\;dies\;at\;integer\;order}",
            font_size=26, color=RED)
        collapse.next_to(h, DOWN, buff=0.22)
        self.play(Write(collapse))

        y0 = MathTex(
            r"Y_0(x) = \frac{2}{\pi} \left[ \left( \ln \frac{x}{2} + \gamma "
            r"\right) J_0(x) + \sum_{m=1}^{\infty} "
            r"\frac{(-1)^{m+1} h_m}{2^{2m} (m!)^2}\, x^{2m} \right]",
            font_size=26)
        y0.next_to(collapse, DOWN, buff=0.18)
        self.play(Write(y0))

        gen = MathTex(
            r"y(x) = c_1\, J_\nu(x) + c_2\, Y_\nu(x)"
            r"\quad \mathrm{(Theorem\;1,\;every\;order)}",
            font_size=27, color=YELLOW)
        gen.next_to(y0, DOWN, buff=0.18)
        self.play(Write(gen))
        self.wait(0.8)

        # plot J_0 and Y_0 on (0.1, 12]
        axes = Axes(x_range=[0.1, 12, 2], y_range=[-3.2, 1.4, 1],
                    x_length=8.6, y_length=4.6,
                    axis_config={"include_tip": True})
        axes.shift(DOWN * 0.85)
        self.play(FadeOut(VGroup(gen, y0, collapse)), Create(axes))

        xs = np.linspace(0.12, 12, 400)
        j0 = curve_from_pts(axes, list(zip(xs, j_series(0, xs, 44))),
                            color=GOLD, width=3)
        y0c = curve_from_pts(axes, list(zip(xs, y0_series(xs, 34))),
                             color=RED, width=3, dash=0.1)
        self.play(Create(j0))
        self.play(FadeIn(y0c), run_time=1.4)

        lab_j = MathTex(r"J_0", font_size=22, color=GOLD)
        lab_j.next_to(j0.get_end(), UP, buff=0.05)
        lab_y = MathTex(r"Y_0 \sim \frac{2}{\pi} \ln x", font_size=20, color=RED)
        lab_y.move_to(axes.c2p(1.6, -2.4))
        self.play(FadeIn(lab_j), FadeIn(lab_y))

        note = Text("boundary condition at the axis = \"choose c2 = 0\": "
                    "Y_n is the only way to complete the basis",
                    font_size=17, color=GREY_A)
        note.to_edge(DOWN)
        self.play(FadeIn(note))
        self.wait(1.2)
