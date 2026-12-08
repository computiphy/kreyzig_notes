"""Mock Manim scene module for kreyszig-visual-lab CI fixtures."""
from manim import Scene, Text, Create


class LogisticGrowth(Scene):
    def construct(self):
        title = Text("Logistic Growth", font_size=48)
        self.play(Create(title))
        self.wait(0.5)
