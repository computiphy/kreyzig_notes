from manim import *
import numpy as np


class Ch01FamilyAndExponential(Scene):
    """Secs 1.1 & 1.3: One-parameter solution family, IVP selection, and Malthus growth/decay."""

    def construct(self):
        header = Text("Ch. 1.1 & 1.3: Integral Families & Exponential Models", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq1 = MathTex(r"y' = \cos x \;\Longrightarrow\; y(x) = \sin x + c", font_size=34)
        eq1.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq1))

        axes = Axes(
            x_range=[-6.5, 6.5, 2],
            y_range=[-3.5, 3.5, 1],
            x_length=9.5,
            y_length=4.5,
            tips=False,
        ).shift(DOWN * 0.65)
        self.play(Create(axes))

        siblings = VGroup(*[
            axes.plot(lambda x, c=c: np.sin(x) + c, x_range=[-6.0, 6.0], color=GRAY, stroke_width=1.5)
            for c in (-2.0, -1.0, 1.0, 2.0)
        ])
        self.play(Create(siblings), run_time=1.4)

        selected = axes.plot(lambda x: np.sin(x), x_range=[-6.0, 6.0], color=RED, stroke_width=4)
        ivp_dot = Dot(axes.c2p(0, 0), color=YELLOW, radius=0.09)
        ivp_lbl = MathTex(r"y(0) = 0 \;\Rightarrow\; c = 0", font_size=28, color=YELLOW).next_to(ivp_dot, UR, buff=0.15)
        self.play(Create(selected), FadeIn(ivp_dot), Write(ivp_lbl))
        self.wait(1.0)

        # Transition to exponential growth/decay y' = k y
        self.play(FadeOut(siblings), FadeOut(selected), FadeOut(ivp_dot), FadeOut(ivp_lbl))
        eq2 = MathTex(r"y' = k y \;\Longrightarrow\; y(t) = c\,e^{kt}", font_size=34)
        eq2.next_to(header, DOWN, buff=0.25)
        self.play(Transform(eq1, eq2))

        axes2 = Axes(
            x_range=[0, 5, 1],
            y_range=[0, 4.5, 1],
            x_length=9.5,
            y_length=4.5,
            tips=False,
        ).shift(DOWN * 0.65)
        self.play(ReplacementTransform(axes, axes2))

        growth = axes2.plot(lambda t: 0.5 * np.exp(0.42 * t), x_range=[0, 4.8], color=BLUE, stroke_width=4)
        decay = axes2.plot(lambda t: 3.0 * np.exp(-0.5 * t), x_range=[0, 4.8], color=GREEN, stroke_width=4)
        g_lbl = MathTex(r"k > 0\ (\text{growth})", font_size=26, color=BLUE).move_to(axes2.c2p(3.4, 3.6))
        d_lbl = MathTex(r"k < 0\ (\text{decay})", font_size=26, color=GREEN).move_to(axes2.c2p(2.7, 1.3))
        self.play(Create(growth), Write(g_lbl))
        self.play(Create(decay), Write(d_lbl))
        self.wait(1.2)


class Ch01DirectionFieldEuler(Scene):
    """Sec 1.2: Direction field of y' = y + x and Euler's polygon approximation."""

    def construct(self):
        header = Text("Ch. 1.2: Direction Field & Euler's Method", font_size=30).to_edge(UP)
        eq = MathTex(r"y' = y + x,\quad y_{n+1} = y_n + h\,(y_n + x_n)", font_size=32).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        axes = Axes(
            x_range=[-0.1, 1.15, 0.2],
            y_range=[-0.1, 1.15, 0.2],
            x_length=8.5,
            y_length=4.8,
            tips=False,
        ).shift(DOWN * 0.6)
        self.play(Create(axes))

        # Direction field ticks
        ticks = VGroup()
        for xv in np.linspace(0.0, 1.0, 7):
            for yv in np.linspace(0.0, 1.0, 7):
                slope = xv + yv
                angle = np.arctan(slope)
                dx = 0.045 * np.cos(angle)
                dy = 0.045 * np.sin(angle)
                p1 = axes.c2p(xv - dx, yv - dy)
                p2 = axes.c2p(xv + dx, yv + dy)
                ticks.add(Line(p1, p2, color=GRAY, stroke_width=1.8))
        self.play(Create(ticks), run_time=1.2)

        exact = axes.plot(lambda x: np.exp(x) - x - 1.0, x_range=[0.0, 1.0], color=RED, stroke_width=3.5)
        exact_lbl = MathTex(r"y = e^x - x - 1", font_size=26, color=RED).move_to(axes.c2p(0.65, 0.72))
        self.play(Create(exact), Write(exact_lbl))

        # Euler polygon h = 0.2 from y(0) = 0
        h = 0.2
        xs, ys = [0.0], [0.0]
        for _ in range(5):
            ys.append(ys[-1] + h * (ys[-1] + xs[-1]))
            xs.append(xs[-1] + h)
        pts = [axes.c2p(x, y) for x, y in zip(xs, ys)]
        euler_lines = VGroup(*[Line(pts[i], pts[i + 1], color=BLUE, stroke_width=3.5) for i in range(5)])
        euler_dots = VGroup(*[Dot(p, color=BLUE, radius=0.06) for p in pts])
        euler_lbl = MathTex(r"\text{Euler } (h=0.2)", font_size=26, color=BLUE).move_to(axes.c2p(0.75, 0.25))
        self.play(Create(euler_lines), FadeIn(euler_dots), Write(euler_lbl), run_time=1.8)
        self.wait(1.2)


class Ch01ExactPotentialContours(Scene):
    """Sec 1.4: Exact ODE potential u(x,y) = cos(y)cosh(x) + x and level curves."""

    def construct(self):
        header = Text("Ch. 1.4: Exact ODEs & Potential Level Sets", font_size=30).to_edge(UP)
        eq = MathTex(
            r"(\cos y \cosh x + 1)\,dx - \sin y \cosh x\,dy = 0"
            r"\;\Longrightarrow\; u(x,y) = \cos y \cosh x + x = c",
            font_size=26,
        ).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        exactness = MathTex(
            r"\frac{\partial M}{\partial y} = -\sin y \cosh x = \frac{\partial N}{\partial x}",
            font_size=30,
            color=GREEN,
        ).next_to(eq, DOWN, buff=0.22)
        self.play(Write(exactness))

        axes = Axes(
            x_range=[0, 3.0, 0.5],
            y_range=[0, 2.5, 0.5],
            x_length=8.2,
            y_length=4.0,
            tips=False,
        ).shift(DOWN * 1.0)
        self.play(Create(axes))

        # Plot explicit y = arccos((c - x)/cosh(x)) branches where |(c - x)/cosh(x)| <= 1
        curves = VGroup()
        for c_val, col, w in [(-1.0, GRAY, 1.5), (0.0, GRAY, 1.5), (1.2, GRAY, 1.5), (0.358, RED, 4.0)]:
            xs = np.linspace(0.0, 2.8, 200)
            pts = []
            for xv in xs:
                ratio = (c_val - xv) / np.cosh(xv)
                if -0.99 <= ratio <= 0.99:
                    yv = np.arccos(ratio)
                    if 0.0 <= yv <= 2.45:
                        pts.append(axes.c2p(xv, yv))
            if len(pts) >= 2:
                poly = VMobject(color=col, stroke_width=w)
                poly.set_points_as_corners(pts)
                curves.add(poly)

        ivp_dot = Dot(axes.c2p(1.0, 2.0), color=YELLOW, radius=0.09)
        ivp_lbl = MathTex(r"(1, 2),\ c \approx 0.358", font_size=26, color=YELLOW).next_to(ivp_dot, UR, buff=0.12)
        self.play(Create(curves), FadeIn(ivp_dot), Write(ivp_lbl), run_time=2.0)
        self.wait(1.2)


class Ch01LogisticAndOrthogonal(Scene):
    """Secs 1.5 & 1.6: Logistic carrying capacity and confocal orthogonal trajectories."""

    def construct(self):
        header = Text("Ch. 1.5 & 1.6: Logistic Growth & Orthogonal Families", font_size=28).to_edge(UP)
        eq = MathTex(r"y' = 4y - y^2 \quad (\text{stable } y=4,\ \text{unstable } y=0)", font_size=30).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        axes = Axes(
            x_range=[0, 3.0, 0.5],
            y_range=[0, 7.5, 1],
            x_length=8.8,
            y_length=4.4,
            tips=False,
        ).shift(DOWN * 0.7)
        self.play(Create(axes))

        cap = DashedLine(axes.c2p(0, 4), axes.c2p(3.0, 4), color=GREEN, stroke_width=3)
        cap_lbl = MathTex(r"A/B = 4", font_size=26, color=GREEN).next_to(cap, RIGHT, buff=0.1)
        self.play(Create(cap), Write(cap_lbl))

        def logistic(t, y0):
            c1 = 1.0 / y0 - 0.25
            return 1.0 / (c1 * np.exp(-4.0 * t) + 0.25)

        traj = VGroup(*[
            axes.plot(lambda t, y0=y0: logistic(t, y0), x_range=[0, 2.9], color=BLUE, stroke_width=3)
            for y0 in (0.4, 1.2, 6.8)
        ])
        self.play(Create(traj), run_time=1.8)
        self.wait(0.8)

        # Orthogonal trajectories: ellipses 0.5 x^2 + y^2 = c vs parabolas y = +/- k x^2
        self.play(FadeOut(traj), FadeOut(cap), FadeOut(cap_lbl))
        eq2 = MathTex(r"\tfrac{1}{2}x^2 + y^2 = c \;\perp\; y = \pm k x^2", font_size=32).next_to(header, DOWN, buff=0.2)
        self.play(Transform(eq, eq2))

        plane = Axes(
            x_range=[-4.5, 4.5, 1],
            y_range=[-3.5, 3.5, 1],
            x_length=8.8,
            y_length=4.4,
            tips=False,
        ).shift(DOWN * 0.7)
        self.play(ReplacementTransform(axes, plane))

        ellipses = VGroup(*[
            plane.plot_parametric_curve(
                lambda th, c=c: np.array([np.sqrt(2 * c) * np.cos(th), np.sqrt(c) * np.sin(th), 0.0]),
                t_range=[0, TAU],
                color=BLUE,
                stroke_width=2.5,
            )
            for c in (1.0, 2.5, 5.0)
        ])
        parab_pos = plane.plot(lambda x: 0.45 * x ** 2, x_range=[-2.6, 2.6], color=RED, stroke_width=3)
        parab_neg = plane.plot(lambda x: -0.45 * x ** 2, x_range=[-2.6, 2.6], color=RED, stroke_width=3)
        self.play(Create(ellipses), run_time=1.4)
        self.play(Create(parab_pos), Create(parab_neg), run_time=1.2)
        self.wait(1.2)
