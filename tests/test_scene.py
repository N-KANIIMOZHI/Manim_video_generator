from manim import *

class TestScene(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle), run_time=1)
        self.wait(0.5)