from manim import *
import numpy as np


class Ch03SolutionSpaceFan(Scene):
    """Sec. 3.1: the n-dimensional solution space of y'''' - 5y'' + 4y = 0."""

    def construct(self):
        header = Text("Ch. 3.1: Higher Order Linear ODEs — Solution Space", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq_ode = MathTex(r"y^{(iv)} - 5y'' + 4y = 0", font_size=32)
        eq_ode.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq_ode))

        eq_char = MathTex(
            r"\lambda^4 - 5\lambda^2 + 4 = (\lambda^2 - 1)(\lambda^2 - 4) = 0"
            r" \;\Rightarrow\; \lambda = \pm 1,\; \pm 2",
            font_size=27,
        )
        eq_char.next_to(eq_ode, DOWN, buff=0.2)
        self.play(Write(eq_char))

        eq_gen = MathTex(
            r"y = c_1 e^{-2x} + c_2 e^{-x} + c_3 e^{x} + c_4 e^{2x}",
            font_size=30, color=YELLOW,
        )
        eq_gen.next_to(eq_char, DOWN, buff=0.2)
        self.play(Write(eq_gen))

        axes = Axes(
            x_range=[-1.0, 1.0, 0.5],
            y_range=[0, 8, 2],
            x_length=7.5,
            y_length=3.4,
            tips=False,
        ).shift(DOWN * 1.15)
        self.play(Create(axes))

        basis = [
            (lambda x: np.exp(-2 * x), BLUE, r"e^{-2x}"),
            (lambda x: np.exp(-x), GREEN, r"e^{-x}"),
            (lambda x: np.exp(x), ORANGE, r"e^{x}"),
            (lambda x: np.exp(2 * x), RED, r"e^{2x}"),
        ]
        curves = VGroup()
        labels = VGroup()
        for f, col, lbl in basis:
            curves.add(axes.plot(f, x_range=[-1.0, 1.0], color=col, stroke_width=3))
            t = MathTex(lbl, font_size=22, color=col)
            t.move_to(axes.c2p(-0.85, f(-0.85)))
            labels.add(t)
        self.play(Create(curves), run_time=1.6)
        self.play(FadeIn(labels))

        w_note = MathTex(
            r"W = 72 \neq 0 \text{ for all } x"
            r" \;\Rightarrow\; \text{basis, general solution complete (Thm. 3, Ex. 5)}",
            font_size=24, color=YELLOW,
        ).to_edge(DOWN, buff=0.25)
        self.play(Write(w_note))
        self.wait(1.2)


class Ch03WronskianDichotomy(Scene):
    """Sec. 3.1, Thm. 3: the Wronskian is identically zero or never zero."""

    def construct(self):
        header = Text("Ch. 3.1: The Wronskian Test (Thm. 3)", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        w_mat = MathTex(
            r"W(y_1, \ldots, y_n)(x) = \det"
            r"\begin{bmatrix}"
            r"y_1 & y_2 & \cdots & y_n \\ "
            r"y_1' & y_2' & \cdots & y_n' \\ "
            r"\vdots & \vdots & & \vdots \\ "
            r"y_1^{(n-1)} & y_2^{(n-1)} & \cdots & y_n^{(n-1)}"
            r"\end{bmatrix}",
            font_size=30,
        )
        w_mat.next_to(header, DOWN, buff=0.3)
        self.play(Write(w_mat))

        dichotomy = MathTex(
            r"W \equiv 0 \text{ on } I"
            r"\quad \text{OR} \quad "
            r"W(x) \neq 0 \text{ for every } x \in I",
            font_size=30, color=YELLOW,
        ).next_to(w_mat, DOWN, buff=0.3)
        self.play(Write(dichotomy))

        case_ind = MathTex(
            r"\{e^{-2x}, e^{-x}, e^{x}, e^{2x}\}"
            r"\;\Rightarrow\; W(x) = 72 \;\; (\text{independent})",
            font_size=27, color=RED,
        ).next_to(dichotomy, DOWN, buff=0.35)
        case_dep = MathTex(
            r"\{e^{-2x}, e^{-x}, e^{x}, 2e^{x}\}"
            r"\;\Rightarrow\; W(x) \equiv 0 \;\; (\text{dependent: } y_4 = 2y_3)",
            font_size=27, color=GRAY,
        ).next_to(case_ind, DOWN, buff=0.25)
        self.play(Write(case_ind))
        self.play(Write(case_dep))

        punch = MathTex(
            r"\text{one point } x_1 \text{ with } W(x_1) \neq 0"
            r" \;\Rightarrow\; \text{independence on all of } I",
            font_size=25, color=GREEN,
        ).to_edge(DOWN, buff=0.3)
        self.play(Write(punch))
        self.wait(1.2)


class Ch03MultipleRootsLambdaTrick(Scene):
    """Sec. 3.2, Ex. 3: multiple roots and the lambda-differentiation trick."""

    def construct(self):
        header = Text("Ch. 3.2: Multiple Roots — the λ-Differentiation Trick", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq_char = MathTex(
            r"\lambda^5 - 3\lambda^4 + 3\lambda^3 - \lambda^2"
            r" = \lambda^2 (\lambda - 1)^3 = 0",
            font_size=30,
        )
        eq_char.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq_char))

        roots = MathTex(
            r"\lambda = 0 \text{ (double)}, \qquad \lambda = 1 \text{ (triple)}",
            font_size=28, color=YELLOW,
        ).next_to(eq_char, DOWN, buff=0.2)
        self.play(Write(roots))

        key_id = MathTex(
            r"L[e^{\lambda x}] = P(\lambda)\, e^{\lambda x}"
            r"\;\;\text{(key identity, Eqs. 9--10)}",
            font_size=28,
        ).next_to(roots, DOWN, buff=0.3)
        self.play(Write(key_id))

        # The ladder: differentiate the exponential family in lambda.
        step0 = MathTex(r"e^{\lambda x}", font_size=34, color=BLUE)
        step1 = MathTex(r"\partial_\lambda e^{\lambda x} = x e^{\lambda x}"
                        r"\;\;\Rightarrow\;\; x e^{x}", font_size=30, color=ORANGE)
        step2 = MathTex(r"\partial_\lambda^2 e^{\lambda x} = x^2 e^{\lambda x}"
                        r"\;\;\Rightarrow\;\; x^2 e^{x}", font_size=30, color=RED)
        ladder = VGroup(step0, step1, step2).arrange(DOWN, buff=0.28)
        ladder.next_to(key_id, DOWN, buff=0.3)
        self.play(Write(step0))
        self.play(Transform(step0, step1))
        self.wait(0.4)
        self.play(Transform(step1, step2))
        self.wait(0.6)

        why = MathTex(
            r"(\lambda - 1)^3 \text{ and its first two } \lambda\text{-derivatives vanish at } \lambda = 1",
            font_size=24, color=GREEN,
        ).next_to(ladder, DOWN, buff=0.3)
        self.play(Write(why))

        basis = MathTex(
            r"y = c_1 + c_2 x + (c_3 + c_4 x + c_5 x^2)\, e^{x}",
            font_size=30, color=YELLOW,
        ).to_edge(DOWN, buff=0.3)
        self.play(Write(basis))
        self.wait(1.2)


class Ch03ComplexRootsSpiral(Scene):
    """Sec. 3.2, Ex. 2 / Fig. 73: complex roots 1, ±10i and the IVP oscillation."""

    def construct(self):
        header = Text("Ch. 3.2: Complex Roots — Oscillation About an Exponential", font_size=28)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq = MathTex(
            r"y''' - y'' + 100y' - 100y = 0"
            r"\;\Rightarrow\; (\lambda - 1)(\lambda^2 + 100) = 0",
            font_size=28,
        )
        eq.next_to(header, DOWN, buff=0.22)
        self.play(Write(eq))

        roots = MathTex(
            r"\lambda = 1,\; \pm 10i"
            r"\;\Rightarrow\; y = c_1 e^{x} + A\cos 10x + B\sin 10x",
            font_size=28, color=YELLOW,
        ).next_to(eq, DOWN, buff=0.18)
        self.play(Write(roots))

        axes = Axes(
            x_range=[0, 1.2, 0.2],
            y_range=[-12, 12, 6],
            x_length=9.5,
            y_length=3.6,
            tips=False,
        ).shift(DOWN * 0.95)
        self.play(Create(axes))

        center = axes.plot(lambda x: np.exp(x), x_range=[0, 1.2],
                           color=WHITE, stroke_width=2.5)
        env_pos = axes.plot(lambda x: np.sqrt(10.0) * np.exp(x), x_range=[0, 1.2],
                            color=GRAY, stroke_width=1.5)
        env_neg = axes.plot(lambda x: -np.sqrt(10.0) * np.exp(x), x_range=[0, 1.2],
                            color=GRAY, stroke_width=1.5)
        sol = axes.plot(
            lambda x: np.exp(x) + 3.0 * np.cos(10.0 * x) + np.sin(10.0 * x),
            x_range=[0, 1.2], color=RED, stroke_width=3.5,
        )
        self.play(Create(env_pos), Create(env_neg), run_time=1.0)
        self.play(Create(center))
        self.play(Create(sol))

        ivp = MathTex(
            r"y(0) = 4,\; y'(0) = 11,\; y''(0) = -299"
            r"\;\Rightarrow\; y = e^{x} + 3\cos 10x + \sin 10x",
            font_size=25, color=GREEN,
        ).to_edge(DOWN, buff=0.25)
        self.play(Write(ivp))
        self.wait(1.2)


class Ch03ModificationRule(Scene):
    """Sec. 3.3, Ex. 1 / Fig. 74: resonance at a triple root forces y_p = 5x^3 e^{-x}."""

    def construct(self):
        header = Text("Ch. 3.3: Modification Rule — Resonance Forces x³", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq = MathTex(
            r"y''' + 3y'' + 3y' + y = 30 e^{-x}",
            font_size=30,
        )
        eq.next_to(header, DOWN, buff=0.25)
        self.play(Write(eq))

        char = MathTex(
            r"(\lambda + 1)^3 = 0"
            r"\;\Rightarrow\; y_h = (c_1 + c_2 x + c_3 x^2)\, e^{-x}",
            font_size=28,
        ).next_to(eq, DOWN, buff=0.22)
        self.play(Write(char))

        fail = MathTex(
            r"Ce^{-x},\; Cxe^{-x},\; Cx^2 e^{-x}"
            r"\;\Rightarrow\; \text{all duplicate } y_h: \text{ trials fail}",
            font_size=27, color=RED,
        ).next_to(char, DOWN, buff=0.35)
        self.play(Write(fail))

        climb = MathTex(
            r"y_p = C x^3 e^{-x}:"
            r"\;\; (D+1)^3\left[C x^3 e^{-x}\right] = 6C e^{-x} = 30 e^{-x}"
            r"\;\Rightarrow\; C = 5",
            font_size=26, color=GREEN,
        ).next_to(fail, DOWN, buff=0.3)
        self.play(Write(climb))

        ans = MathTex(
            r"y = (3 - 25x^2)\, e^{-x} + 5x^3 e^{-x}",
            font_size=30, color=YELLOW,
        )
        ans.next_to(climb, DOWN, buff=0.35)
        self.play(Write(ans))

        note = MathTex(
            r"\text{root multiplicity } m = 3"
            r"\;\Rightarrow\; y_p \text{ is forced up by } x^3",
            font_size=24, color=BLUE,
        ).to_edge(DOWN, buff=0.28)
        self.play(Write(note))
        self.wait(1.2)


class Ch03ElasticBeam(Scene):
    """Sec. 3.3, Ex. 3 / Figs. 76–77: EI y'''' = f and the simply supported beam."""

    def construct(self):
        header = Text("Ch. 3.3: The Fourth-Order Elastic-Beam Equation", font_size=30)
        header.to_edge(UP)
        self.play(FadeIn(header))

        eq1 = MathTex(
            r"M(x) = EI\, y''(x), \quad M''(x) = f(x)"
            r"\;\Rightarrow\; EI\, y^{(iv)} = f(x)",
            font_size=28,
        )
        eq1.next_to(header, DOWN, buff=0.22)
        self.play(Write(eq1))

        eq2 = MathTex(
            r"y = \frac{f_0}{24\,EI}\left(x^4 - 2Lx^3 + L^3 x\right),"
            r"\quad y(0) = y''(0) = y(L) = y''(L) = 0",
            font_size=25,
        ).next_to(eq1, DOWN, buff=0.2)
        self.play(Write(eq2))

        axes = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 3.6, 1],
            x_length=8.5,
            y_length=3.4,
            tips=False,
        ).shift(DOWN * 0.85)
        self.play(Create(axes))

        def beam(L):
            return lambda x: (x ** 4 - 2 * L * x ** 3 + L ** 3 * x) / 24.0

        spans = [(1.0, BLUE), (2.0, GREEN), (3.0, ORANGE), (4.0, RED)]
        curves = VGroup()
        for L, col in spans:
            curves.add(axes.plot(beam(L), x_range=[0, L], color=col, stroke_width=3))
        self.play(Create(curves), run_time=1.6)

        max_lbl = MathTex(
            r"y_{\max} = \frac{5 f_0 L^4}{384\, EI}"
            r"\;\; (\text{midspan: } L^4 \text{ scaling})",
            font_size=26, color=YELLOW,
        ).to_edge(DOWN, buff=0.25)
        self.play(Write(max_lbl))
        self.wait(1.2)