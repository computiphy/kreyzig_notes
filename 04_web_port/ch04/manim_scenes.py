from manim import *
import numpy as np

PI = np.pi


def rk4_points(f, y0, T, dt=0.01):
    """Integrate y' = f(y) from y0 over [0, T] with RK4; returns 2D points."""
    y = [float(y0[0]), float(y0[1])]
    pts = [tuple(y)]
    for _ in range(max(1, int(T / dt))):
        k1 = np.array(f(y), dtype=float)
        k2 = np.array(f([y[0] + 0.5 * dt * k1[0], y[1] + 0.5 * dt * k1[1]]), dtype=float)
        k3 = np.array(f([y[0] + 0.5 * dt * k2[0], y[1] + 0.5 * dt * k2[1]]), dtype=float)
        k4 = np.array(f([y[0] + dt * k3[0], y[1] + dt * k3[1]]), dtype=float)
        y = [y[0] + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             y[1] + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])]
        if abs(y[0]) > 50 or abs(y[1]) > 50:
            break
        pts.append(tuple(y))
    return pts


def curve_from_pts(axes, pts, **kwargs):
    """Polyline through 2D points mapped through axes.c2p."""
    mapped = [axes.c2p(a, b) for a, b in pts[::4]]  # decimate for speed
    vm = VMobject()
    vm.set_points_as_corners(mapped)
    vm.set_stroke(width=kwargs.get("stroke_width", 3))
    vm.set_color(kwargs.get("color", WHITE))
    return vm


class Ch04TwoTankMixing(Scene):
    """Sec. 4.1, Ex. 1 / Fig. 78: two circulating tanks equalize toward the mean."""

    def construct(self):
        header = Text("Ch. 4.1: Two-Tank Mixing — Conservation Drives Everything", font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq_sys = MathTex(
            r"y_1' = -\tfrac{Q}{100}\, y_1 + \tfrac{Q}{100}\, y_2,"
            r"\quad y_2' = \tfrac{Q}{100}\, y_1 - \tfrac{Q}{100}\, y_2",
            font_size=28,
        )
        eq_sys.next_to(header, DOWN, buff=0.2)
        self.play(Write(eq_sys))

        eq_sol = MathTex(
            r"Q = 2,\; K = 150:\quad "
            r"y_1 = 75 - 75\, e^{-0.04t},\quad y_2 = 75 + 75\, e^{-0.04t}",
            font_size=28, color=YELLOW,
        )
        eq_sol.next_to(eq_sys, DOWN, buff=0.18)
        self.play(Write(eq_sol))

        axes = Axes(
            x_range=[0, 120, 20],
            y_range=[0, 160, 40],
            x_length=8.6,
            y_length=3.4,
            tips=False,
        ).shift(DOWN * 0.95)
        self.play(Create(axes))

        y1 = axes.plot(lambda t: 75 - 75 * np.exp(-0.04 * t), x_range=[0, 120],
                       color=BLUE, stroke_width=3)
        y2 = axes.plot(lambda t: 75 + 75 * np.exp(-0.04 * t), x_range=[0, 120],
                       color=RED, stroke_width=3)
        mean = DashedLine(axes.c2p(0, 75), axes.c2p(120, 75),
                          color=GRAY, stroke_width=2, dash_length=0.12)
        self.play(Create(y1), Create(y2), run_time=1.4)
        self.play(Create(mean))

        lbl1 = MathTex(r"y_1", font_size=24, color=BLUE).move_to(axes.c2p(103, 60))
        lbl2 = MathTex(r"y_2", font_size=24, color=RED).move_to(axes.c2p(103, 92))
        self.play(FadeIn(lbl1), FadeIn(lbl2))

        note = MathTex(
            r"(y_1 + y_2)' = 0 \;\Rightarrow\; \text{total conserved, both} \to 75"
            r"\;\; (y_1 = 50 \text{ at } t = \ln 3 / 0.04 \approx 27.5 \text{ min})",
            font_size=22, color=GREEN,
        ).to_edge(DOWN, buff=0.22)
        self.play(Write(note))
        self.wait(1.0)


class Ch04ConversionToSystem(Scene):
    """Sec. 4.1, Thm. 1 / Ex. 3: a second-order ODE *is* a flow in the plane."""

    def construct(self):
        header = Text("Ch. 4.1: Conversion — One Second-Order ODE Is a System", font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq_ode = MathTex(r"m\, y'' + c\, y' + k\, y = 0", font_size=30)
        eq_ode.next_to(header, DOWN, buff=0.2)
        self.play(Write(eq_ode))

        eq_sub = MathTex(
            r"y_1 = y,\; y_2 = y' \;\Rightarrow\; y_1' = y_2,"
            r"\quad y_2' = -\tfrac{k}{m}\, y_1 - \tfrac{c}{m}\, y_2",
            font_size=26,
        )
        eq_sub.next_to(eq_ode, DOWN, buff=0.18)
        self.play(Write(eq_sub))

        eq_eig = MathTex(
            r"m = 1,\; c = 2,\; k = 0.75:\;\; \lambda^2 + 2\lambda + 0.75"
            r" = (\lambda + 0.5)(\lambda + 1.5) = 0",
            font_size=26, color=YELLOW,
        )
        eq_eig.next_to(eq_sub, DOWN, buff=0.18)
        self.play(Write(eq_eig))

        # Overdamped phase trajectory (Fig. 80b style): y(0) = 1, y'(0) = 0.
        axes = Axes(
            x_range=[0, 3, 1],
            y_range=[-1.1, 1.1, 0.5],
            x_length=4.2,
            y_length=2.5,
            tips=False,
        ).shift(DOWN * 0.95 + LEFT * 2.6)
        self.play(Create(axes))

        def traj(t):
            y1 = 1.5 * np.exp(-0.5 * t) - 0.5 * np.exp(-1.5 * t)
            y2 = -0.75 * np.exp(-0.5 * t) + 0.75 * np.exp(-1.5 * t)
            return np.array([y1, y2, 0.0])

        path = axes.plot_parametric_curve(traj, t_range=[0, 6],
                                          color=ORANGE, stroke_width=3.5)
        self.play(Create(path))
        self.play(FadeIn(Dot(axes.c2p(1, 0), color=WHITE, radius=0.05)))

        notes = VGroup(
            MathTex(r"\lambda_1 = -0.5,\;\; \lambda_2 = -1.5", font_size=24, color=BLUE),
            MathTex(r"\text{overdamped } (c^2 > 4mk)\text{: trajectory enters }"
                    r"\mathbf{0} \text{ along an eigenvector}", font_size=20),
            MathTex(r"\text{sweep } c:\; c^2 < 4mk \Rightarrow \text{spiral};\;"
                    r"c = 0 \Rightarrow \text{ellipse}", font_size=20, color=RED),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        notes.move_to(RIGHT * 2.6 + DOWN * 0.9)
        self.play(Write(notes[0]))
        self.play(Write(notes[1]))
        self.play(Write(notes[2]))
        self.wait(1.0)


class Ch04EigenAnsatzAndNodeFan(Scene):
    """Sec. 4.3: the eigenvalue ansatz + Example 1's improper-node fan (Fig. 82)."""

    def construct(self):
        header = Text("Ch. 4.3: The Eigenvalue Ansatz and the Phase Plane", font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq1 = MathTex(
            r"\mathbf{y} = \mathbf{x}\, e^{\lambda t} \;\Rightarrow\; "
            r"A \mathbf{x} = \lambda \mathbf{x}"
            r"\;\;(\text{ansatz } \mathbf{y} = \mathbf{x} e^{\lambda t} \text{ for } "
            r"\mathbf{y}' = A\mathbf{y})",
            font_size=24,
        )
        eq1.next_to(header, DOWN, buff=0.18)
        self.play(Write(eq1))

        eq2 = MathTex(
            r"A = \begin{pmatrix} -3 & 1 \\ 1 & -3 \end{pmatrix}:"
            r"\;\; \lambda^2 + 6\lambda + 8 = 0 \;\Rightarrow\; "
            r"\lambda_1 = -2,\;\; \lambda_2 = -4",
            font_size=26, color=YELLOW,
        )
        eq2.next_to(eq1, DOWN, buff=0.16)
        self.play(Write(eq2))

        eq3 = MathTex(
            r"\mathbf{y} = c_1 \begin{pmatrix} 1 \\ 1 \end{pmatrix} e^{-2t}"
            r" + c_2 \begin{pmatrix} 1 \\ -1 \end{pmatrix} e^{-4t}",
            font_size=26, color=GREEN,
        )
        eq3.next_to(eq2, DOWN, buff=0.16)
        self.play(Write(eq3))

        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            x_length=4.0,
            y_length=4.0,
            tips=False,
        ).shift(DOWN * 0.9 + LEFT * 2.7)
        self.play(Create(axes))

        e1 = DashedLine(axes.c2p(-2.6, -2.6), axes.c2p(2.6, 2.6),
                        color=GRAY, stroke_width=2, dash_length=0.12)
        e2 = DashedLine(axes.c2p(-2.6, 2.6), axes.c2p(2.6, -2.6),
                        color=GRAY, stroke_width=2, dash_length=0.12)
        self.play(Create(e1), Create(e2))

        curves = VGroup()
        for i in range(10):
            th = i / 10 * TAU
            x0, y0 = 2.3 * np.cos(th), 2.3 * np.sin(th)
            c1, c2 = (x0 + y0) / 2, (x0 - y0) / 2
            curves.add(axes.plot_parametric_curve(
                lambda t, c1=c1, c2=c2: np.array([
                    c1 * np.exp(-2 * t) + c2 * np.exp(-4 * t),
                    c1 * np.exp(-2 * t) - c2 * np.exp(-4 * t), 0.0]),
                t_range=[0, 3.2],
                color=BLUE if i % 2 == 0 else BLUE_C,
                stroke_width=2.5,
            ))
        self.play(Create(curves), run_time=1.6)

        notes = VGroup(
            MathTex(r"\lambda_1 = -2 \;(\text{slow}),\quad "
                    r"\lambda_2 = -4 \;(\text{fast})", font_size=22, color=BLUE),
            MathTex(r"e^{-4t} \text{ dies faster} \Rightarrow \text{every trajectory}"
                    r"\text{ enters } \mathbf{0}", font_size=21),
            MathTex(r"\text{tangent to the slow eigenvector }"
                    r"\begin{pmatrix} 1 \\ 1 \end{pmatrix} \;(\text{Fig. 82})",
                    font_size=21),
            MathTex(r"\text{improper node: stable and attractive}",
                    font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.26, aligned_edge=LEFT)
        notes.move_to(RIGHT * 2.8 + DOWN * 0.7)
        self.play(Write(notes), run_time=1.4)
        self.wait(1.0)


class Ch04FiveCriticalTypes(Scene):
    """Sec. 4.3, Exs. 1-5 / Figs. 82-86: the gallery of critical-point types."""

    def construct(self):
        header = Text("Ch. 4.3: Five Critical-Point Types — Figs. 82-86", font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        def mini():
            return Axes(x_range=[-2.6, 2.6, 1.3], y_range=[-2.6, 2.6, 1.3],
                        x_length=2.15, y_length=2.15, tips=False)

        # Ex. 1 — improper node: closed-form fan for [[-3, 1], [1, -3]].
        ax1 = mini()
        g1 = VGroup()
        for i in range(6):
            th = i / 6 * TAU
            x0, y0 = 2.2 * np.cos(th), 2.2 * np.sin(th)
            c1, c2 = (x0 + y0) / 2, (x0 - y0) / 2
            g1.add(ax1.plot_parametric_curve(
                lambda t, c1=c1, c2=c2: np.array([
                    c1 * np.exp(-2 * t) + c2 * np.exp(-4 * t),
                    c1 * np.exp(-2 * t) - c2 * np.exp(-4 * t), 0.0]),
                t_range=[0, 2.6], color=BLUE, stroke_width=2))
        g1.add(DashedLine(ax1.c2p(-2.4, -2.4), ax1.c2p(2.4, 2.4),
                          color=GRAY, stroke_width=1.5, dash_length=0.1))

        # Ex. 2 — proper node (A = I): every direction carries a trajectory.
        ax2 = mini()
        g2 = VGroup(*[
            Arrow(ax2.c2p(0, 0), ax2.c2p(2.4 * np.cos(a), 2.4 * np.sin(a)),
                  color=BLUE, stroke_width=2, buff=0,
                  max_tip_length_to_length_ratio=0.14,
                  max_stroke_width_to_length_ratio=10)
            for a in np.linspace(0, TAU, 10, endpoint=False)
        ])

        # Ex. 3 — saddle diag(1, -1): hyperbolas y1 y2 = const.
        ax3 = mini()
        g3 = VGroup()
        for c in (0.8, 2.3):
            r = np.sqrt(c)
            for sx, sy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                g3.add(ax3.plot_parametric_curve(
                    lambda s, r=r, sx=sx, sy=sy: np.array(
                        [sx * r * np.exp(s), sy * r * np.exp(-s), 0.0]),
                    t_range=[-1.5, 1.5], color=ORANGE, stroke_width=2))

        # Ex. 4 — center [[0, 1], [-4, 0]]: closed ellipses 2 y1^2 + y2^2/2 = C.
        ax4 = mini()
        g4 = VGroup(
            ax4.plot_parametric_curve(
                lambda s: np.array([np.cos(s), 2 * np.sin(s), 0.0]),
                t_range=[0, TAU], color=GREEN, stroke_width=2),
            ax4.plot_parametric_curve(
                lambda s: np.array([np.sqrt(2.5) * np.cos(s),
                                    np.sqrt(10) * np.sin(s), 0.0]),
                t_range=[0, TAU], color=GREEN_D, stroke_width=2),
        )

        # Ex. 5 — spiral point [[-1, 1], [-1, -1]]: r = c e^{-t}.
        ax5 = mini()
        g5 = ax5.plot_parametric_curve(
            lambda th: np.array([2.4 * np.exp(-0.16 * th) * np.cos(th),
                                 2.4 * np.exp(-0.16 * th) * np.sin(th), 0.0]),
            t_range=[0, 5.5 * PI], color=PURPLE, stroke_width=2.5)

        labels = VGroup(
            Text("improper node\nλ = −2, −4", font_size=15),
            Text("proper node\nA = I (double λ)", font_size=15),
            Text("saddle\ny₁y₂ = const", font_size=15),
            Text("center\nellipses", font_size=15),
            Text("spiral point\nr = c·e^(−t)", font_size=15),
        )
        pairs = VGroup(*[
            VGroup(ax, lbl).arrange(DOWN, buff=0.22)
            for ax, lbl in zip((ax1, ax2, ax3, ax4, ax5), labels)
        ]).arrange(RIGHT, buff=0.42).shift(DOWN * 0.5)

        self.play(Create(VGroup(ax1, ax2, ax3, ax4, ax5)), FadeIn(labels))
        self.play(Create(g1), Create(g2), run_time=1.6)
        self.play(Create(g3), run_time=1.4)
        self.play(Create(g4), Create(g5), run_time=1.4)
        self.wait(1.0)


class Ch04StabilityChart(Scene):
    """Sec. 4.4 / Fig. 92: the (p, q) stability chart classifies everything."""

    def construct(self):
        header = Text("Ch. 4.4: The Stability Chart — p = tr A vs q = det A",
                      font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq = MathTex(
            r"\lambda^2 - p\lambda + q = 0,\quad p = a_{11} + a_{22},\;"
            r"q = \det A,\quad \Delta = p^2 - 4q = (\lambda_1 - \lambda_2)^2",
            font_size=24,
        )
        eq.next_to(header, DOWN, buff=0.2)
        self.play(Write(eq))

        plane = NumberPlane(x_range=[-8, 8, 2], y_range=[-8, 8, 2],
                            x_length=6.6, y_length=5.4).shift(DOWN * 0.55)
        self.play(Create(plane))

        parab = plane.plot(lambda p: p ** 2 / 4, x_range=[-5.6, 5.6],
                           color=YELLOW, stroke_width=3)
        self.play(Create(parab))

        regions = VGroup(
            Text("stable spiral\nΔ < 0, p < 0", font_size=15, color=GREEN)
            .move_to(plane.c2p(-3.6, 5.2)),
            Text("stable node\nΔ > 0, p < 0", font_size=15, color=GREEN)
            .move_to(plane.c2p(-4.2, 0.8)),
            Text("saddle\nq < 0 (unstable)", font_size=15, color=RED)
            .move_to(plane.c2p(3.8, -4.2)),
            Text("unstable\np > 0", font_size=15, color=RED)
            .move_to(plane.c2p(4.6, 5.2)),
            Text("center", font_size=14, color=BLUE_C)
            .move_to(plane.c2p(1.3, 6.6)),
        )
        self.play(FadeIn(regions))

        examples = [
            ((-6, 8), "Ex. 1 node", BLUE),
            ((2, 1), "Ex. 2 proper", BLUE_C),
            ((0, -1), "Ex. 3 saddle", RED),
            ((0, 4), "Ex. 4 center", GREEN),
            ((-2, 2), "Ex. 5 spiral", PURPLE),
        ]
        dots = VGroup()
        for (p_, q_), name, col in examples:
            dots.add(Dot(plane.c2p(p_, q_), color=col, radius=0.07))
            dots.add(Text(name, font_size=13, color=col)
                     .next_to(Dot(plane.c2p(p_, q_)), UR, buff=0.12))
        self.play(FadeIn(dots))

        note = MathTex(
            r"p = \lambda_1 + \lambda_2,\quad q = \lambda_1 \lambda_2"
            r"\;\Rightarrow\; \text{type + stability with no eigen computation}",
            font_size=22, color=YELLOW,
        ).to_edge(DOWN, buff=0.2)
        self.play(Write(note))
        self.wait(1.0)


class Ch04PendulumPortrait(Scene):
    """Sec. 4.5, Exs. 1-2 / Figs. 93-94: pendulum centers, saddles, separatrices."""

    def construct(self):
        header = Text("Ch. 4.5: Pendulum Phase Plane — Energy Decides the Motion",
                      font_size=26)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq = MathTex(
            r"\ddot{u} + k \sin u = 0 \;\Rightarrow\; y_1' = y_2,\;\;"
            r"y_2' = -k \sin y_1;\qquad \tfrac{1}{2} y_2^2 - k \cos y_1 = C",
            font_size=25,
        )
        eq.next_to(header, DOWN, buff=0.2)
        self.play(Write(eq))

        k = 1.0
        axes = Axes(
            x_range=[-2 * PI, 2 * PI, PI],
            y_range=[-4, 4, 2],
            x_length=9.6,
            y_length=3.1,
            tips=False,
        ).shift(DOWN * 0.85)
        self.play(Create(axes))

        # Separatrix C = k through the saddles: y2 = +/- 2 cos(y1/2).
        sep1 = axes.plot(lambda x: 2 * np.cos(x / 2), x_range=[-2 * PI, 2 * PI],
                         color=YELLOW, stroke_width=3)
        sep2 = axes.plot(lambda x: -2 * np.cos(x / 2), x_range=[-2 * PI, 2 * PI],
                         color=YELLOW, stroke_width=3)
        self.play(Create(sep1), Create(sep2), run_time=1.2)

        # Closed oscillation orbits C < k (inside the figure-eights).
        def orbit(C):
            xmax = float(np.arccos(-C / k))
            pos = axes.plot(lambda x: np.sqrt(max(2 * (C + k * np.cos(x)), 0.0)),
                            x_range=[-xmax, xmax], color=GREEN, stroke_width=2)
            neg = axes.plot(lambda x: -np.sqrt(max(2 * (C + k * np.cos(x)), 0.0)),
                            x_range=[-xmax, xmax], color=GREEN, stroke_width=2)
            return VGroup(pos, neg)

        self.play(Create(orbit(0.35)), Create(orbit(0.9)), run_time=1.2)

        # Whirling orbits C > k (pendulum runs over the top).
        wh1 = axes.plot(lambda x: np.sqrt(2 * (2.2 + k * np.cos(x))),
                        x_range=[-2 * PI, 2 * PI], color=BLUE, stroke_width=2)
        wh2 = axes.plot(lambda x: -np.sqrt(2 * (2.2 + k * np.cos(x))),
                        x_range=[-2 * PI, 2 * PI], color=BLUE, stroke_width=2)
        self.play(Create(wh1), Create(wh2))

        cps = VGroup(
            Dot(axes.c2p(0, 0), color=GREEN, radius=0.06),
            Dot(axes.c2p(-2 * PI, 0), color=GREEN, radius=0.06),
            Dot(axes.c2p(2 * PI, 0), color=GREEN, radius=0.06),
            Dot(axes.c2p(-PI, 0), color=RED, radius=0.06),
            Dot(axes.c2p(PI, 0), color=RED, radius=0.06),
        )
        self.play(FadeIn(cps))

        note = MathTex(
            r"\text{damping } c\dot{u}:\;\; \text{centers} \to \text{stable spirals},"
            r"\;\; \text{saddles stay saddles } (q = -k < 0 \text{ regardless of } c)",
            font_size=22, color=ORANGE,
        ).to_edge(DOWN, buff=0.2)
        self.play(Write(note))
        self.wait(1.0)


class Ch04LotkaVolterra(Scene):
    """Sec. 4.5, Ex. 3 / Fig. 95: predator-prey cycles around an ecological center."""

    def construct(self):
        header = Text("Ch. 4.5: Lotka-Volterra — A Center That Is an Ecosystem",
                      font_size=27)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq = MathTex(
            r"y_1' = a y_1 - b\, y_1 y_2,\quad y_2' = k\, y_1 y_2 - l\, y_2",
            font_size=28,
        )
        eq.next_to(header, DOWN, buff=0.2)
        self.play(Write(eq))

        eq_cp = MathTex(
            r"(0,0):\; \lambda_1 = a > 0,\; \lambda_2 = -l < 0 \;(\text{saddle});"
            r"\qquad (l/k,\, a/b):\; \lambda = \pm i\sqrt{al}\;(\text{center})",
            font_size=24, color=YELLOW,
        )
        eq_cp.next_to(eq, DOWN, buff=0.18)
        self.play(Write(eq_cp))

        axes = Axes(
            x_range=[0, 5, 1],
            y_range=[0, 5, 1],
            x_length=4.4,
            y_length=4.0,
            tips=False,
        ).shift(DOWN * 0.95 + LEFT * 2.7)
        self.play(Create(axes))

        a, b, kk, l = 2.0, 1.0, 1.0, 1.0

        def f(y):
            return [a * y[0] - b * y[0] * y[1], kk * y[0] * y[1] - l * y[1]]

        pts = rk4_points(f, (2.4, 2.4), T=9.0, dt=0.004)
        cycle = curve_from_pts(axes, pts, color=BLUE, stroke_width=3)
        self.play(Create(cycle), run_time=1.6)

        # Faint linearized ellipse (ka/b) y1~^2 + (bl/k) y2~^2 = const around (1, 2).
        ell = axes.plot_parametric_curve(
            lambda s: np.array([1 + 0.7 * np.cos(s),
                                2 + 0.7 * np.sqrt(2) * np.sin(s), 0.0]),
            t_range=[0, TAU], color=GRAY, stroke_width=1.5)
        self.play(Create(ell))
        self.play(FadeIn(Dot(axes.c2p(1, 2), color=YELLOW, radius=0.06)))

        notes = VGroup(
            MathTex(r"\text{counterclockwise: prey peaks, then predator}"
                    r"\text{ peaks a quarter cycle later}", font_size=20),
            MathTex(r"\text{true orbits are ovals that brush the axes,"
                    r"\text{ not the gray ellipses}", font_size=20),
            MathTex(r"\text{lynx-hare data cycles} \approx 10 \text{ yr (Fig. 95)}",
                    font_size=20, color=GREEN),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        notes.move_to(RIGHT * 2.5 + DOWN * 0.9)
        self.play(Write(notes), run_time=1.2)
        self.wait(1.0)


class Ch04NonhomogeneousStructure(Scene):
    """Sec. 4.6: y = y^h + y^p and undetermined coefficients for systems."""

    def construct(self):
        header = Text("Ch. 4.6: Nonhomogeneous Systems — Transient + Steady",
                      font_size=27)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq_sys = MathTex(
            r"\mathbf{y}' = A\, \mathbf{y} + \mathbf{g}(t),"
            r"\quad \mathbf{g} \not\equiv 0",
            font_size=30,
        )
        eq_sys.next_to(header, DOWN, buff=0.24)
        self.play(Write(eq_sys))

        eq_split = MathTex(
            r"\mathbf{y} = \mathbf{y}^{(h)} + \mathbf{y}^{(p)}",
            font_size=34, color=YELLOW,
        )
        eq_split.next_to(eq_sys, DOWN, buff=0.32)
        self.play(Write(eq_split))

        why = MathTex(
            r"\text{difference of two solutions solves } \mathbf{y}' = A\mathbf{y}"
            r"\;\Rightarrow\; \mathbf{y}^{(h)} \text{ spans all of them}",
            font_size=24,
        )
        why.next_to(eq_split, DOWN, buff=0.3)
        self.play(Write(why))

        trial = MathTex(
            r"\mathbf{g} = \text{exp / poly / sin-cos} \;\Rightarrow\;"
            r"\mathbf{y}^{(p)} = \text{same family, vector coefficients}",
            font_size=24,
        )
        trial.next_to(why, DOWN, buff=0.3)
        self.play(Write(trial))

        annihilator = MathTex(
            r"\text{annihilator on both sides} \;\Rightarrow\;"
            r"\text{higher-order homogeneous problem} \;\Rightarrow\;"
            r"\text{match terms}",
            font_size=23, color=BLUE,
        )
        annihilator.next_to(trial, DOWN, buff=0.28)
        self.play(Write(annihilator))

        fate = MathTex(
            r"\mathbf{y}^{(h)}:\; \text{transient near the forced equilibrium}"
            r"\qquad \mathbf{y}^{(p)}:\; \text{steady response to } \mathbf{g}",
            font_size=23, color=GREEN,
        ).to_edge(DOWN, buff=0.3)
        self.play(Write(fate))
        self.wait(1.0)