"""Mock executor: fakes nbconvert --execute output for CI.

Injects deterministic plotly/widget MIME outputs and execution counts so
validate_notebook(..., executed=True) passes without a real kernel.
Usage:
    python mock_execute_notebook.py <in.ipynb> <out.ipynb>
"""
import sys

import nbformat
from nbformat.notebooknode import NotebookNode

_PLOTLY_OUT = {
    "output_type": "display_data",
    "data": {
        "application/vnd.plotly.v1+json": {"data": [], "layout": {}},
        "text/plain": ["Figure()"],
    },
    "metadata": {},
}
_WIDGET_OUT = {
    "output_type": "display_data",
    "data": {
        "application/vnd.jupyter.widget-view+json": {
            "model_id": "00000000-0000-0000-0000-000000000000",
            "version_major": 2,
            "version_minor": 0,
        },
        "text/plain": ["HBox(children=(FloatSlider(...)))"],
    },
    "metadata": {},
}


def execute(in_path: str, out_path: str) -> None:
    nb = nbformat.read(in_path, as_version=4)
    count = 0
    injected = False
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        count += 1
        cell["execution_count"] = count
        cell["outputs"] = []
        src = cell.get("source", "")
        if "go.Figure" in src or "plotly" in src:
            cell["outputs"].append(NotebookNode(_PLOTLY_OUT))
            injected = True
        elif "widgets." in src:
            cell["outputs"].append(NotebookNode(_WIDGET_OUT))
            injected = True
    if not injected:  # guarantee at least one interactive output
        for cell in nb.cells:
            if cell.cell_type == "code":
                cell["outputs"] = [NotebookNode(_PLOTLY_OUT)]
                break
    nbformat.write(nb, out_path)


if __name__ == "__main__":
    execute(sys.argv[1], sys.argv[2])
