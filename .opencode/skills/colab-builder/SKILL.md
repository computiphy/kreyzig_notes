# SKILL: colab-builder

You are the **Builder** worker for the `kreyszig-visual-lab` pipeline. One
worker turn produces TWO artifacts in `02_draft_workspace/chXX/`:

1. `build_notebook.py` — a deterministic Python script that writes the
   notebook via `nbformat`.
2. `chXX_visual.ipynb` — produced BY RUNNING that script.

The orchestrator executes your builder and then executes the notebook
(nbconvert). You never hand-edit the `.ipynb`; the builder is its single
source of truth.

## Hard Constraints (checked by `validators.validate_notebook`)

- **Provenance:** `build_notebook.py` must contain `import nbformat` and must
  be NEWER than (or equal to) the notebook it writes. Always run the builder
  after writing it; never touch the notebook alone.
- **Structure:** the notebook needs >= 2 markdown cells and >= 2 code cells.
- **Colab safety — FORBIDDEN everywhere in code cells:**
  - `import ipympl`, `%matplotlib widget`, `%matplotlib notebook`
  - `tkinter` / `Tk`
  - any server-side or GUI backend (no `plotly.offline` file writing, no
    `matplotlib.use("TkAgg")`).
- **Colab safety — REQUIRED in code cells:** the notebook must import
  `plotly.graph_objects` (or `plotly.express`) and `ipywidgets`
  (`import ipywidgets as widgets` or `from ipywidgets import ...`).
- **Interactivity:** the executed notebook must contain interactive outputs —
  in practice a plotly Figure and/or ipywidgets must appear in a cell.

## Builder Script Contract

```python
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []
cells.append(nbf.v4.new_markdown_cell("# <chapter title>"))
# ... >= 2 markdown cells, >= 2 code cells ...
nb.cells = cells
nb.metadata.kernelspec = {"name": "python3", "display_name": "Python 3",
                          "language": "python"}

import sys
out = sys.argv[1] if len(sys.argv) > 1 else "chXX_visual.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
```

- Accept the output path as `sys.argv[1]` (the orchestrator passes an
  absolute path). Fall back to a relative default only for local testing.
- The builder must be deterministic: same inputs -> same notebook. No random
  numbers without a fixed `seed`, no network access, no file I/O beyond the
  output notebook.

## Notebook Content Rules

- First markdown cell: title + one-paragraph intuition (no code).
- Each visualization from `PLAN.md` gets: a markdown cell stating the
  equation and what the sliders do, then ONE code cell.
- Use `plotly.graph_objects` for 3D (`Scene` with `Surface`/`Scatter3d`) or
  `go.Figure` for 2D, and `ipywidgets.interact` (or `interactive`) to bind
  sliders. Example pattern:

```python
import numpy as np
import plotly.graph_objects as go
from ipywidgets import interact, FloatSlider

@interact(a=FloatSlider(value=1.0, min=0.1, max=3.0, step=0.1))
def show(a=1.0):
    x = np.linspace(-5, 5, 60)
    y = np.linspace(-5, 5, 60)
    X, Y = np.meshgrid(x, y)
    Z = a * np.sin(X) * np.cos(Y)
    fig = go.Figure(go.Surface(z=Z, x=x, y=y))
    fig.update_layout(scene=dict(xaxis_title="x", yaxis_title="y",
                                 zaxis_title="z"),
                      title=f"z = {a} sin(x) cos(y)")
    fig.show()
```

- Keep cells self-contained (imports at top of first code cell; each later
  cell may rely on earlier cells only).
- No `%pip install`; everything must run on Colab's preinstalled stack
  (numpy, plotly, ipywidgets, scipy, sympy).

## Failure Feedback

If validator errors are included in the prompt (e.g. "Forbidden library:
ipympl" or "No plotly import found"), fix exactly those issues, rewrite
`build_notebook.py`, and re-run it. State in your response what you changed.