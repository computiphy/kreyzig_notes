"""Mock builder: writes a Colab-safe interactive notebook fixture.

Mimics what the colab-builder agent produces. Usage:
    python mock_build_notebook.py <out.ipynb>
"""
import sys

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def build(out_path: str) -> None:
    nb = new_notebook()
    nb.cells = [
        new_markdown_cell(
            "# Colab Practical: Chapter 1 — Logistic Growth Sandbox\n\n"
            "Explore $y' = ay - by^2$ interactively. (Note: we avoid `ipympl` "
            "here on purpose; Colab renders plotly/ipywidgets natively.)"
        ),
        new_code_cell(
            "import numpy as np\n"
            "import plotly.graph_objects as go\n"
            "import ipywidgets as widgets\n"
            "from IPython.display import display"
        ),
        new_markdown_cell("## Slope field with sliders for a and b"),
        new_code_cell(
            "a = widgets.FloatSlider(value=1.0, min=0.0, max=3.0, step=0.1)\n"
            "b = widgets.FloatSlider(value=1.0, min=0.0, max=2.0, step=0.1)\n"
            "fig = go.Figure()\n"
            "display(fig, widgets.VBox([a, b]))"
        ),
    ]
    nbformat.write(nb, out_path)


if __name__ == "__main__":
    build(sys.argv[1])
