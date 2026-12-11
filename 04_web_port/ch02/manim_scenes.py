from manim import *
import numpy as np


class Ch02CharacteristicTrichotomy(Scene):
    """Secs 2.1 & 2.2: Superposition family of y'' + y = 0 and the characteristic roots."""

    def construct(self):
        header = Text("Ch. 2.1 & 2.2: Superposition & Characteristic Roots", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq1 = MathTex(r"y'' + y = 0 \;\Longrightarrow\; y = c_1 \cos x + c_2 \sin x", font_size=32)
        eq1.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq1))

        axes = Axes(
            x_range=[-6.5, 6.5, 2],
            y_range=[-4.5, 4.5, 1],
            x_length=9.5,
            y_length=4.3,
            tips=False,
        ).shift(DOWN * 0.85)
        self.play(Create(axes))

        siblings = VGroup(*[
            axes.plot(lambda x, cs=cs: 3.0 * np.cos(x) + cs * np.sin(x),
                      x_range=[-6.0, 6.0], color=GRAY, stroke_width=1.5)
            for cs in (-2.0, -1.0, 1.0, 2.0)
        ])
        self.play(Create(siblings), run_time=1.4)

        selected = axes.plot(lambda x: 3.0 * np.cos(x) - 0.5 * np.sin(x),
                             x_range=[-6.0, 6.0], color=RED, stroke_width=4)
        ivp_dot = Dot(axes.c2p(0, 3.0), color=YELLOW, radius=0.09)
        ivp_lbl = MathTex(r"y(0) = 3.0,\; y'(0) = -0.5", font_size=26, color=YELLOW).next_to(ivp_dot, UR, buff=0.15)
        self.play(Create(selected), FadeIn(ivp_dot), Write(ivp_lbl))
        self.wait(1.0)

        # Characteristic plane: roots of lam^2 + a lam + 3 = 0 for three values of a
        self.play(FadeOut(siblings), FadeOut(selected), FadeOut(ivp_dot), FadeOut(ivp_lbl), FadeOut(axes))
        eq2 = MathTex(r"\lambda^2 + a\lambda + b = 0 \quad (b = 3)", font_size=32)
        eq2.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq2))

        plane = Axes(
            x_range=[-4.5, 4.5, 1],
            y_range=[-3.2, 3.2, 1],
            x_length=7.5,
            y_length=4.0,
            tips=False,
        ).shift(DOWN * 0.55)
        re_lbl = Text("Re", font_size=22, color=GRAY).next_to(plane.x_axis.get_end(), RIGHT, buff=0.08)
        im_lbl = Text("Im", font_size=22, color=GRAY).next_to(plane.y_axis.get_end(), UP, buff=0.08)
        self.play(Create(plane), FadeIn(re_lbl), FadeIn(im_lbl))

        d_complex = plane.c2p(-0.5, 1.66)
        d_double = plane.c2p(-1.73, 0.0)
        d_real1 = plane.c2p(-1.0, 0.0)
        d_real2 = plane.c2p(-3.0, 0.0)
        dots = VGroup(
            Dot(d_complex, color=BLUE, radius=0.08),
            Dot(plane.c2p(-0.5, -1.66), color=BLUE, radius=0.08),
            Dot(d_double, color=GREEN, radius=0.08),
            Dot(d_real1, color=RED, radius=0.08),
            Dot(d_real2, color=RED, radius=0.08),
        )
        lbl_c = MathTex(r"a=1", font_size=24, color=BLUE).next_to(d_complex, UR, buff=0.1)
        lbl_d = MathTex(r"a=2\sqrt{3}", font_size=24, color=GREEN).next_to(d_double, DOWN, buff=0.12)
        lbl_r = MathTex(r"a=4", font_size=24, color=RED).next_to(d_real2, DOWN, buff=0.12)
        self.play(FadeIn(dots), Write(lbl_c), Write(lbl_d), Write(lbl_r))
        self.wait(0.8)

        self.play(FadeOut(plane), FadeOut(re_lbl), FadeOut(im_lbl), FadeOut(dots),
                  FadeOut(lbl_c), FadeOut(lbl_d), FadeOut(lbl_r))
        case1 = MathTex(r"\text{I: } \; y = c_1 e^{\lambda_1 x} + c_2 e^{\lambda_2 x}", font_size=30, color=RED)
        case2 = MathTex(r"\text{II: } \; y = (c_1 + c_2 x)\,e^{-ax/2}", font_size=30, color=GREEN)
        case3 = MathTex(r"\text{III: } \; y = e^{-ax/2}(A\cos vx + B\sin vx)", font_size=30, color=BLUE)
        case1.next_to(eq2, DOWN, buff=0.5)
        case2.next_to(case1, DOWN, buff=0.45)
        case3.next_to(case2, DOWN, buff=0.45)
        self.play(Write(case1), Write(case2), Write(case3), run_time=2.0)
        self.wait(1.2)


class Ch02DampedMassSpring(Scene):
    """Sec 2.4: Overdamped, critically damped and underdamped free oscillations (Ex. 2)."""

    def construct(self):
        header = Text("Ch. 2.4: Damped Mass-Spring Free Oscillations", font_size=30).to_edge(UP)
        eq = MathTex(r"10y'' + cy' + 90y = 0, \quad y(0) = 0.16,\; y'(0) = 0", font_size=30).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        axes = Axes(
            x_range=[0, 8, 1],
            y_range=[-0.06, 0.26, 0.08],
            x_length=9.0,
            y_length=4.2,
            tips=False,
        ).shift(DOWN * 0.75)
        self.play(Create(axes))

        under = axes.plot(
            lambda t: np.exp(-0.5 * t) * (0.16 * np.cos(2.96 * t) + 0.16 * 0.5 / 2.96 * np.sin(2.96 * t)),
            x_range=[0, 8], color=BLUE, stroke_width=3.5)
        crit = axes.plot(lambda t: (0.16 + 0.48 * t) * np.exp(-3.0 * t),
                         x_range=[0, 8], color=GREEN, stroke_width=3.5)
        over = axes.plot(lambda t: -0.02 * np.exp(-9.0 * t) + 0.18 * np.exp(-t),
                         x_range=[0, 8], color=RED, stroke_width=3.5)
        u_lbl = MathTex(r"c=10 \text{ under}", font_size=24, color=BLUE).move_to(axes.c2p(1.6, 0.13))
        c_lbl = MathTex(r"c=60 \text{ critical}", font_size=24, color=GREEN).move_to(axes.c2p(3.4, 0.21))
        o_lbl = MathTex(r"c=100 \text{ over}", font_size=24, color=RED).move_to(axes.c2p(5.6, 0.05))
        self.play(Create(under), Write(u_lbl))
        self.play(Create(crit), Write(c_lbl))
        self.play(Create(over), Write(o_lbl))
        self.wait(1.2)


class Ch02ForcedResonance(Scene):
    """Sec 2.8: Beats, resonance, and the practical-resonance amplitude peak."""

    def construct(self):
        header = Text("Ch. 2.8: Forced Oscillations & Resonance", font_size=30).to_edge(UP)
        eq = MathTex(r"my'' + cy' + ky = F_0 \cos \omega t", font_size=32).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        beats_axes = Axes(
            x_range=[0, 60, 10],
            y_range=[-6.5, 6.5, 2],
            x_length=9.0,
            y_length=4.2,
            tips=False,
        ).shift(DOWN * 0.75)
        self.play(Create(beats_axes))

        beats = beats_axes.plot(lambda t: (np.cos(0.9 * t) - np.cos(t)) / (1 - 0.9 ** 2),
                                x_range=[0, 60], color=BLUE, stroke_width=3)
        b_lbl = MathTex(r"\omega = 0.9 \text{ beats}", font_size=26, color=BLUE).move_to(beats_axes.c2p(45, 5.2))
        self.play(Create(beats), Write(b_lbl))
        self.wait(0.8)

        self.play(FadeOut(beats), FadeOut(b_lbl), FadeOut(beats_axes))
        amp_axes = Axes(
            x_range=[0.2, 2.0, 0.4],
            y_range=[0, 5.5, 1],
            x_length=9.0,
            y_length=4.2,
            tips=False,
        ).shift(DOWN * 0.75)
        x_lbl = MathTex(r"\omega", font_size=26).next_to(amp_axes.x_axis.get_end(), RIGHT, buff=0.1)
        self.play(Create(amp_axes), FadeIn(x_lbl))

        amp = amp_axes.plot(lambda w: 1.0 / np.sqrt((1 - w ** 2) ** 2 + 0.16 * w ** 2),
                            x_range=[0.2, 2.0], color=RED, stroke_width=3.5)
        w_max = np.sqrt(1 - 0.4 ** 2 / 2)
        peak = Dot(amp_axes.c2p(w_max, 2.55), color=YELLOW, radius=0.09)
        p_lbl = MathTex(r"\omega_{\max} \approx 0.96,\; C^* \approx 2.55", font_size=26, color=YELLOW).next_to(peak, UR, buff=0.15)
        self.play(Create(amp), FadeIn(peak), Write(p_lbl))
        self.wait(1.2)


class Ch02WronskianAndVariation(Scene):
    """Secs 2.6 & 2.10: The Wronskian of cos x, sin x and variation of parameters for y'' + y = sec x."""

    def construct(self):
        header = Text("Ch. 2.6 & 2.10: Wronskian & Variation of Parameters", font_size=28).to_edge(UP)
        eq = MathTex(r"W(y_1, y_2) = y_1 y_2' - y_2 y_1'", font_size=32).next_to(header, DOWN, buff=0.2)
        self.play(FadeIn(header), Write(eq))

        axes = Axes(
            x_range=[0, 4.5, 1],
            y_range=[-1.6, 4.4, 1],
            x_length=8.6,
            y_length=4.2,
            tips=False,
        ).shift(DOWN * 0.85)
        self.play(Create(axes))

        y1 = axes.plot(lambda x: np.cos(x), x_range=[0, 4.4], color=BLUE, stroke_width=3)
        y2 = axes.plot(lambda x: np.sin(x), x_range=[0, 4.4], color=GREEN, stroke_width=3)
        wline = DashedLine(axes.c2p(0, 1), axes.c2p(4.4, 1), color=YELLOW, stroke_width=3)
        w_lbl = MathTex(r"W(\cos x, \sin x) = 1", font_size=26, color=YELLOW).move_to(axes.c2p(2.2, 1.45))
        self.play(Create(y1), Create(y2))
        self.play(Create(wline), Write(w_lbl))
        self.wait(0.8)

        self.play(FadeOut(y1), FadeOut(y2), FadeOut(wline), FadeOut(w_lbl), FadeOut(axes))
        eq2 = MathTex(r"y_p = -y_1 \int \frac{y_2 r}{W}\,dx + y_2 \int \frac{y_1 r}{W}\,dx"
                      r"\quad (r = \sec x)", font_size=28).next_to(header, DOWN, buff=0.2)
        self.play(Write(eq2))

        axes2 = Axes(
            x_range=[0, 1.5, 0.5],
            y_range=[-2.0, 2.5, 0.5],
            x_length=8.6,
            y_length=4.2,
            tips=False,
        ).shift(DOWN * 0.85)
        self.play(Create(axes2))

        dom = axes2.plot(lambda x: x * np.sin(x), x_range=[0.02, 1.45], color=BLUE, stroke_width=3)
        corr = axes2.plot(lambda x: np.cos(x) * np.log(np.abs(np.cos(x))),
                          x_range=[0.02, 1.45], color=GRAY, stroke_width=2.5)
        yp = axes2.plot(lambda x: np.cos(x) * np.log(np.abs(np.cos(x))) + x * np.sin(x),
                        x_range=[0.02, 1.45], color=RED, stroke_width=4)
        d_lbl = MathTex(r"x \sin x", font_size=24, color=BLUE).move_to(axes2.c2p(1.05, 1.15))
        c_lbl = MathTex(r"\cos x \ln|\cos x|", font_size=24, color=GRAY).move_to(axes2.c2p(0.55, -0.55))
        p_lbl = MathTex(r"y_p", font_size=26, color=RED).move_to(axes2.c2p(1.3, 0.75))
        self.play(Create(dom), Write(d_lbl))
        self.play(Create(corr), Write(c_lbl))
        self.play(Create(yp), Write(p_lbl))
        self.wait(1.2)
