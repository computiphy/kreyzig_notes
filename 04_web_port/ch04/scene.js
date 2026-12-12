// Kreyszig Ch. 4 — Phase Plane Machine (Three.js ES module, no build step).
//
// Math: for the constant-coefficient system y' = A y, A = [[a11, a12], [a21, a22]],
// the qualitative fate of every solution is decided by the trace p = a11 + a22,
// the determinant q = a11*a22 - a12*a21 and the discriminant D = p^2 - 4q of the
// characteristic equation lambda^2 - p*lambda + q = 0 (Sec. 4.4, Tables 4.1-4.2):
//   q < 0            -> saddle point (unstable)
//   D > 0, q > 0     -> node   (stable if p < 0, unstable if p > 0)
//   D < 0, q > 0     -> spiral (stable if p < 0) or center if p = 0
// We integrate 12 trajectories from a circle of radius 2 with RK4 and lift each
// point along the vertical axis by t, so "fate vs. time" is one 3D curve.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d1117);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(5.2, 5.8, 6.8);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0.9, 0);
controls.enableDamping = true;

scene.add(new THREE.AmbientLight(0xffffff, 0.75));
const dir = new THREE.DirectionalLight(0xffffff, 1.1);
dir.position.set(6, 10, 4);
scene.add(dir);

// Reference grid on the phase plane (y1-y2 plane is XZ; +Y is time t).
const grid = new THREE.GridHelper(8, 16, 0x30363d, 0x21262d);
scene.add(grid);

function axisLine(from, to, color) {
  const g = new THREE.BufferGeometry().setFromPoints([from, to]);
  return new THREE.Line(g, new THREE.LineBasicMaterial({ color }));
}
scene.add(axisLine(new THREE.Vector3(-4, 0, 0), new THREE.Vector3(4, 0, 0), 0xf85149)); // y1 axis
scene.add(axisLine(new THREE.Vector3(0, 0, -4), new THREE.Vector3(0, 0, 4), 0x58a6ff)); // y2 axis
scene.add(axisLine(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 4.4, 0), 0x3fb950)); // t axis

const flowGroup = new THREE.Group();
scene.add(flowGroup);

// ---------- classification (Sec. 4.4) ----------
function classify(a11, a12, a21, a22) {
  const p = a11 + a22;
  const q = a11 * a22 - a12 * a21;
  const D = p * p - 4 * q;
  let l1, l2, kind, stable, color;
  if (D >= 0) {
    const s = Math.sqrt(D);
    l1 = (p + s) / 2;
    l2 = (p - s) / 2;
    if (q < -1e-9) { kind = 'Saddle point'; stable = false; color = 0xf85149; }
    else if (Math.abs(l1 - l2) < 1e-6 && Math.abs(a12) < 1e-9 && Math.abs(a21) < 1e-9 && Math.abs(a11 - a22) < 1e-9) {
      kind = 'Proper node'; stable = p < 0;
      color = stable ? 0x3fb950 : 0xf85149;
    } else { kind = 'Node'; stable = p < 0; color = stable ? 0x3fb950 : 0xf85149; }
  } else {
    const re = p / 2, im = Math.sqrt(-D) / 2;
    l1 = re; l2 = re;
    if (Math.abs(p) < 1e-9) { kind = 'Center'; stable = true; color = 0x58a6ff; }
    else { kind = 'Spiral point'; stable = p < 0; color = stable ? 0x3fb950 : 0xf85149; }
    // imaginary part surfaced through the readout string instead
    l1 = `${re.toFixed(2)} \u00B1 ${im.toFixed(2)}i`;
  }
  return { p, q, D, l1, l2, kind, stable, color };
}

// ---------- RK4 integration of y' = A y ----------
function integrate(a11, a12, a21, a22, y0, T, dt) {
  const f = (y) => [a11 * y[0] + a12 * y[1], a21 * y[0] + a22 * y[1]];
  const pts = [[y0[0], y0[1], 0]];
  let y = [y0[0], y0[1]];
  const steps = Math.round(T / dt);
  for (let i = 1; i <= steps; i++) {
    const k1 = f(y);
    const k2 = f([y[0] + 0.5 * dt * k1[0], y[1] + 0.5 * dt * k1[1]]);
    const k3 = f([y[0] + 0.5 * dt * k2[0], y[1] + 0.5 * dt * k2[1]]);
    const k4 = f([y[0] + dt * k3[0], y[1] + dt * k3[1]]);
    y = [
      y[0] + (dt / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
      y[1] + (dt / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
    ];
    if (Math.abs(y[0]) > 40 || Math.abs(y[1]) > 40) break; // escape guard
    pts.push([y[0], i * dt, y[1]]);
  }
  return pts;
}

// ---------- rebuild the flow whenever a slider moves ----------
const el = (id) => document.getElementById(id);
const sliders = ['sliderA11', 'sliderA12', 'sliderA21', 'sliderA22'];
const vals = { sliderA11: el('valA11'), sliderA12: el('valA12'), sliderA21: el('valA21'), sliderA22: el('valA22') };

function rebuild() {
  // dispose previous geometry/materials
  while (flowGroup.children.length) {
    const c = flowGroup.children.pop();
    if (c.geometry) c.geometry.dispose();
    if (c.material) c.material.dispose();
  }

  const a11 = parseFloat(el('sliderA11').value);
  const a12 = parseFloat(el('sliderA12').value);
  const a21 = parseFloat(el('sliderA21').value);
  const a22 = parseFloat(el('sliderA22').value);
  vals.sliderA11.textContent = a11.toFixed(1);
  vals.sliderA12.textContent = a12.toFixed(1);
  vals.sliderA21.textContent = a21.toFixed(1);
  vals.sliderA22.textContent = a22.toFixed(1);

  const info = classify(a11, a12, a21, a22);

  // Integration horizon: long enough for stable flows to reach the origin,
  // short enough that unstable flows stay on screen.
  const growth = Math.max(
    typeof info.l1 === 'string' ? parseFloat(info.l1) : info.l1,
    typeof info.l2 === 'string' ? parseFloat(info.l2) : info.l2,
  );
  const T = growth < -0.02 ? Math.min(9, 4.2 / -growth) : 4;

  const N = 12;
  for (let i = 0; i < N; i++) {
    const th = (i / N) * Math.PI * 2;
    const pts = integrate(a11, a12, a21, a22, [2 * Math.cos(th), 2 * Math.sin(th)], T, 0.02);
    const v3 = pts.map(([y1, t, y2]) => new THREE.Vector3(y1, 0.55 * t, y2));
    const geo = new THREE.BufferGeometry().setFromPoints(v3);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: info.color }));
    flowGroup.add(line);
    // arrowhead along the final tangent marks increasing t
    if (v3.length > 2) {
      const tip = v3[v3.length - 1];
      const d = tip.clone().sub(v3[v3.length - 2]).normalize();
      const arrow = new THREE.ArrowHelper(d, tip.clone().addScaledVector(d, -0.34), 0.34, info.color, 0.16, 0.1);
      flowGroup.add(arrow);
    }
  }

  const fmt = (v) => (typeof v === 'string' ? v : v.toFixed(2));
  el('readout').innerHTML =
    `p = tr A = <code>${info.p.toFixed(2)}</code>, &nbsp;q = det A = <code>${info.q.toFixed(2)}</code>, &nbsp;&#916; = p&#178; &#8722; 4q = <code>${info.D.toFixed(2)}</code><br>` +
    `&#955;&#8321; = <code>${fmt(info.l1)}</code>, &nbsp;&#955;&#8322; = <code>${fmt(info.l2)}</code>`;
  const v = el('verdict');
  v.textContent = `${info.kind} — ${info.stable ? 'stable' : 'unstable'}`;
  v.style.color = '#' + info.color.toString(16).padStart(6, '0');
}

sliders.forEach((id) => el(id).addEventListener('input', rebuild));
document.querySelectorAll('.row button').forEach((b) =>
  b.addEventListener('click', () => {
    const [a11, a12, a21, a22] = b.dataset.a.split(',');
    el('sliderA11').value = a11; el('sliderA12').value = a12;
    el('sliderA21').value = a21; el('sliderA22').value = a22;
    rebuild();
  }));

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

rebuild();
renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);
});