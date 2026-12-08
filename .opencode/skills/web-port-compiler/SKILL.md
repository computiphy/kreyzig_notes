# SKILL: web-port-compiler

You are the **Compiler** worker for the `kreyszig-visual-lab` pipeline. One
worker turn writes the interactive web port for chapter `chXX` into
`04_web_port/chXX/`:

1. `index.html` — standalone page that loads Three.js as an ES module.
2. `scene.js` — Three.js scene code (ES module, no build step).
3. `manim_scenes.py` — Manim Community `Scene` class(es) rendering the
   chapter's key equations as animations.

The orchestrator then runs `manim -ql manim_scenes.py` with `cwd` set to
this directory and feeds any stderr back to you. Write clean, runnable
source only.

## Hard Constraints (checked by `validators.validate_web_port`)

- All three files must exist and be non-empty.
- `manim_scenes.py` must define at least one class that subclasses
  `manim.scene.Scene` from the Manim Community package (`from manim import *`
  or `from manim.scene import Scene`), with a `construct(self)` method.
- `scene.js` must import Three.js (e.g.
  `import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';`
  or an equivalent import-map setup in `index.html`).
- No local file paths, no server-side code, no network calls beyond CDNs.

## index.html Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Kreyszig chXX — Interactive Web Port</title>
  <style>body { margin: 0; background: #111; color: #eee; font-family: sans-serif; }
         #hud { position: fixed; top: 8px; left: 8px; }
         input[type=range] { width: 180px; } </style>
  <script type="importmap">
    { "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
                   "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/" } }
  </script>
</head>
<body>
  <div id="hud">
    <label>a <input id="sliderA" type="range" min="0.1" max="3" step="0.05" value="1"></label>
  </div>
  <script type="module" src="scene.js"></script>
</body>
</html>
```

## scene.js Requirements

- Import THREE from the import map; create `Scene`, `PerspectiveCamera`,
  `WebGLRenderer`, a light, and orbit-style drag controls (use
  `three/addons/controls/OrbitControls.js`).
- Render the chapter's central object (e.g. a parametrized surface
  `ParametricGeometry`, or basis-vector arrows for a determinant demo).
- Bind the HTML sliders (`#sliderA` etc.) to live geometry/material updates
  inside the render loop.
- Keep it to one self-contained module; comments explaining the math.

## manim_scenes.py Requirements

```python
from manim import *

class ChXXKeyEquation(Scene):
    def construct(self):
        eq = MathTex(r"\nabla \cdot \mathbf{F} = \frac{\partial^2 \phi}{\partial x^2} + ...")
        self.play(Write(eq))
        self.wait(1)
```

- Animate each major equation from PLAN.md with `MathTex` + `Write`/
  `Transform`/`FadeIn`; label axes/terms when helpful.
- Must run headless with `manim -ql manim_scenes.py` in the chapter's web
  directory. If the orchestrator returns manim stderr, fix exactly the
  syntax/attribute errors it reports (e.g. removed Manim CE API names).

## Failure Feedback Loop

The orchestrator captures `manim -ql` stderr and re-prompts you. Common
fixes: use `MathTex` (not `Tex`) for LaTeX; Manim CE renamed some classes
(`ScaledString` etc.); avoid `self.add_sound`; ensure the scene class is at
module top level so manim can find it.