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
  `plotly.graph_objects` (or `plotly.express`).
- **Interactivity:** the executed notebook must contain interactive outputs —
  in practice a plotly Figure (`application/vnd.plotly.v1+json`) must appear
  in a cell, using native client-side Plotly `sliders` (`method="restyle"`).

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
  `go.Figure` for 2D, with **native client-side Plotly `sliders`**
  (`method="restyle"` targeting ONLY the active trace indices) and top-level
  `fig.show()`. Add static background/sibling traces once before the active
  trace(s) so sliders never recreate traces or re-initialize Plotly.js.
  **NEVER use `ipywidgets.interact` / `@interact` with `fig.show()`** (it
  destroys and rebuilds the ~3.5 MB Plotly iframe on every tick, causing
  severe lag, flickering, and blank-plot sandbox failures in Google Colab).
  Pin `pio.renderers.default = 'plotly_mimetype'` off-Colab for fast
  `nbconvert` execution. Example pattern:

```python
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio

try:
    import google.colab  # noqa: F401
except ImportError:
    pio.renderers.default = "plotly_mimetype"

x = np.linspace(-2 * np.pi, 2 * np.pi, 500)
c_values = np.round(np.arange(-4.0, 4.1, 0.1), 1)

fig = go.Figure()
for cs in (-3, -2, -1, 1, 2, 3):
    fig.add_trace(go.Scatter(
        x=x, y=np.sin(x) + cs, mode="lines",
        line=dict(color="lightgray", width=1),
        showlegend=False, hoverinfo="skip",
    ))

# Active traces at indices 6 and 7
fig.add_trace(go.Scatter(
    x=x, y=np.sin(x), mode="lines",
    line=dict(color="crimson", width=3),
    name="y = sin x + 0.0",
))
fig.add_trace(go.Scatter(
    x=[0.0], y=[0.0], mode="markers",
    marker=dict(color="crimson", size=10, symbol="circle-open", line=dict(width=2)),
    showlegend=False, hoverinfo="skip",
))

steps = [
    dict(
        method="restyle",
        args=[{"y": [np.sin(x) + c, [c]], "name": [f"y = sin x + {c:.1f}", ""]}, [6, 7]],
        label=f"{c:.1f}",
    )
    for c in c_values
]
fig.update_layout(
    title="Integral curves of y' = cos x (family y = sin x + c)",
    xaxis_title="x", yaxis_title="y", template="plotly_white",
    sliders=[dict(active=40, currentvalue={"prefix": "c = "}, pad={"t": 50}, steps=steps)],
)
fig.show()
```

- Keep cells self-contained (imports at top of each code cell).
- No `%pip install`; everything must run on Colab's preinstalled stack
  (numpy, plotly, scipy, sympy).

## Failure Feedback

If validator errors are included in the prompt (e.g. "Forbidden library:
ipympl" or "No plotly import found"), fix exactly those issues, rewrite
`build_notebook.py`, and re-run it. State in your response what you changed.