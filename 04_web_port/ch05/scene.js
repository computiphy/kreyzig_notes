// Kreyszig Ch. 5 — Bessel membrane: modes of a circular drumhead (Three.js ES module, no build step).
//
// Math: separation of variables on the wave equation in polar coordinates gives
// the radial factor ODE — Bessel's equation (Sec. 5.4, Eq. 1):
//     x^2 y'' + x y' + (x^2 - n^2) y = 0,   x = k r,
// whose only solution regular at the axis x = 0 is the Bessel function of the
// first kind (Eq. 11):
//     J_n(x) = sum_{m=0}^inf (-1)^m x^(2m+n) / (2^(2m+n) m! (n+m)!).
// The second kind Y_n (Sec. 5.5) diverges like ln x (n=0) or x^-n (n>=1) at
// the axis, so a physical drumhead with a fixed, finite center must choose
// c2 = 0 — the boundary condition at the origin IS the statement "no Y_n".
// The rim condition J_n(k) = 0 quantizes k (nodal circles where J_n(k r) = 0),
// and the full mode is  z(r, theta, t) = J_n(k r) cos(n theta) cos(k^2 t).
// We evaluate J_n directly from the defining series (factorial convergence —
// Vis 5 of the notebook) and lift the membrane along +Y.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d1117);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(2.6, 2.2, 3.0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 0);
controls.enableDamping = true;

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dir = new THREE.DirectionalLight(0xffffff, 1.15);
dir.position.set(4, 8, 5);
scene.add(dir);

// ---------- Bessel J_n from the defining series (Eq. 11) ----------
// Factorials up to (5+40)! overflow double precision only near the tail;
// the terms are tiny there, so we accumulate in log-safe ratios instead:
// term_{m+1} / term_m = -x^2 / ((2(m+1+n... ) ... ) — simplest robust route:
// iterate the ratio directly.
function besselJ(n, x) {
  // J_n(x) via the ratio-recursion of the series terms:
  // t_0 = (x/2)^n / n!,  t_{m+1} = -t_m * x^2 / (2(m+1)(n+m+1))
  if (x === 0) return n === 0 ? 1 : 0;
  let term = Math.pow(x / 2, n) / factorial(n);
  let sum = term;
  for (let m = 0; m < 60; m++) {
    term = -term * (x * x) / (2 * (m + 1) * (n + m + 1));
    sum += term;
    if (Math.abs(term) < 1e-14 * Math.abs(sum) + 1e-18) break;
  }
  return sum;
}
const FACT = [1];
function factorial(k) {
  while (FACT.length <= k) FACT.push(FACT[FACT.length - 1] * FACT.length);
  return FACT[k];
}

// ---------- membrane grid ----------
const NR = 48;   // radial samples (r from 0 to 1)
const NT = 96;   // angular samples
const verts = (NR + 1) * (NT + 1);
const positions = new Float32Array(verts * 3);
const indices = [];
for (let i = 0; i < NR; i++) {
  for (let j = 0; j < NT; j++) {
    const a = i * (NT + 1) + j;
    const b = a + NT + 1;
    indices.push(a, b, a + 1, b, b + 1, a + 1);
  }
}
const geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
geo.setIndex(indices);

const membraneMat = new THREE.MeshStandardMaterial({
  color: 0x58a6ff, side: THREE.DoubleSide, metalness: 0.15, roughness: 0.55,
  transparent: true, opacity: 0.92,
});
const membrane = new THREE.Mesh(geo, membraneMat);
scene.add(membrane);

// wireframe overlay for structure visibility
const wireMat = new THREE.MeshBasicMaterial({ color: 0x1f6feb, wireframe: true, transparent: true, opacity: 0.18 });
const wire = new THREE.Mesh(geo, wireMat);
scene.add(wire);

// static reference: rim circle at radius 1 (the fixed boundary)
function circleLine(radius, color, y = 0) {
  const pts = [];
  for (let j = 0; j <= 128; j++) {
    const th = (j / 128) * Math.PI * 2;
    pts.push(new THREE.Vector3(radius * Math.cos(th), y, radius * Math.sin(th)));
  }
  const g = new THREE.BufferGeometry().setFromPoints(pts);
  return new THREE.Line(g, new THREE.LineBasicMaterial({ color }));
}
scene.add(circleLine(1, 0xf85149));            // rim: displacement pinned to 0
scene.add(circleLine(1, 0x30363d, -0.002));    // faint duplicate for depth

// nodal-circle group (rebuilt with the sliders)
const nodalGroup = new THREE.Group();
scene.add(nodalGroup);

// ---------- sliders ----------
const el = (id) => document.getElementById(id);
const valN = el('valN'), valK = el('valK'), valPhi = el('valPhi');

function zerosOfJn(n, k) {
  // interior radii r in (0,1) where J_n(k r) changes sign -> nodal circles
  const zs = [];
  const M = 400;
  let prev = besselJ(n, 0.002 * k);
  for (let i = 1; i <= M; i++) {
    const x = (i / M) * k;
    const cur = besselJ(n, x);
    if (prev === 0 || (prev < 0) !== (cur < 0)) {
      const r = (i - 0.5) / M;
      zs.push(r);
    }
    prev = cur;
  }
  return zs;
}

function rebuild() {
  const n = parseInt(el('sliderN').value, 10);
  const k = parseFloat(el('sliderK').value);
  const phi = parseFloat(el('sliderPhi').value);
  valN.textContent = String(n);
  valK.textContent = k.toFixed(2);
  valPhi.textContent = phi.toFixed(2);

  const amp = Math.cos(phi); // membrane oscillates as cos(k^2 t); phase slider plays that clock

  // fill vertex positions: x = r cos(th), z = r sin(th), y = J_n(k r) cos(n th) amp
  let p = 0;
  for (let i = 0; i <= NR; i++) {
    const r = i / NR;
    const jr = besselJ(n, k * r);
    for (let j = 0; j <= NT; j++) {
      const th = (j / NT) * Math.PI * 2;
      positions[p++] = r * Math.cos(th);
      positions[p++] = jr * Math.cos(n * th) * amp;
      positions[p++] = r * Math.sin(th);
    }
  }
  geo.attributes.position.needsUpdate = true;
  geo.computeVertexNormals();

  // nodal circles: radii where J_n(k r) = 0 inside the drum
  while (nodalGroup.children.length) {
    const c = nodalGroup.children.pop();
    if (c.geometry) c.geometry.dispose();
    if (c.material) c.material.dispose();
  }
  const zs = zerosOfJn(n, k);
  for (const r of zs) {
    nodalGroup.add(circleLine(Math.max(r, 1e-3), 0xd29922, 0.004));
  }

  const rimOK = Math.abs(besselJ(n, k)) < 0.35; // near-eigenvalue check (rim node)
  el('readout').innerHTML =
    `mode <code>(n, k) = (${n}, ${k.toFixed(2)})</code>, &nbsp;` +
    `nodal circles inside: <code>${zs.length}</code>, &nbsp;` +
    `nodal diameters: <code>${n}</code><br>` +
    `<code>J<sub>${n}</sub>(k) = ${besselJ(n, k).toFixed(3)}</code>` +
    (rimOK ? ' &nbsp;&#10003; rim node (near eigenvalue)' : ' &nbsp;&#10007; rim not at a zero of J');
  const v = el('verdict');
  if (rimOK) { v.textContent = 'Drum eigenmode — fixed rim sits on a zero of J_n(k r)'; v.style.color = '#3fb950'; }
  else { v.textContent = 'Not an eigenmode — rim displacement leaks (try a preset)'; v.style.color = '#d29922'; }
}

['sliderN', 'sliderK', 'sliderPhi'].forEach((id) => el(id).addEventListener('input', rebuild));
document.querySelectorAll('.row button').forEach((b) =>
  b.addEventListener('click', () => {
    const [n, k] = b.dataset.nk.split(',');
    el('sliderN').value = n; el('sliderK').value = k;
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
