import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Kreyszig Chapter 3: the fourth-order elastic-beam equation.
//
//   EI y'''' = f(x)          (Eq. 8, load per unit length f)
//
// For a simply supported beam (y = y'' = 0 at x = 0 and x = L, Fig. 77A)
// under uniform load f(x) = f0, Eq. (9) with k = f0/EI integrates four
// times to
//
//   y(x) = (f0 / 24 EI) (x^4 - 2 L x^3 + L^3 x)     (Ex. 3)
//
// with midspan maximum 5 f0 L^4 / (384 EI) at x = L/2 (the book's positive
// direction points downward, so we render the sag as negative world-y).
// The four boundary conditions — two at each end — are exactly the n = 4
// conditions Theorem 2 needs to select one member of the 4-constant family.

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d1117);

const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(4.8, 3.4, 5.6);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(0, 0.2, 0);

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
dirLight.position.set(6, 10, 6);
scene.add(dirLight);

const grid = new THREE.GridHelper(9, 18, 0x30363d, 0x21262d);
grid.position.y = -2.8;
scene.add(grid);

// Beam ribbon: NX segments along the span, NZ across the width.
const NX = 72;
const NZ = 14;
const HALF_WIDTH = 0.38;
const X_SCALE = 0.85;   // world units per unit of beam length
const Y_SCALE = 0.34;   // deflection exaggeration for visibility
const Y_CLAMP = 2.6;

const surfGeo = new THREE.BufferGeometry();
const positions = new Float32Array(NX * NZ * 3);
const indices = [];
for (let i = 0; i < NX - 1; i++) {
  for (let j = 0; j < NZ - 1; j++) {
    const a = i * NZ + j;
    const b = (i + 1) * NZ + j;
    const c = (i + 1) * NZ + (j + 1);
    const d = i * NZ + (j + 1);
    indices.push(a, b, d, b, c, d);
  }
}
surfGeo.setIndex(indices);
surfGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

const surfMat = new THREE.MeshPhongMaterial({
  color: 0x388bfd,
  transparent: true,
  opacity: 0.72,
  side: THREE.DoubleSide,
  shininess: 60,
});
scene.add(new THREE.Mesh(surfGeo, surfMat));

// Edge line tracing the beam's neutral axis (z = 0).
const edgePts = new Float32Array(NX * 3);
const edgeGeo = new THREE.BufferGeometry();
edgeGeo.setAttribute('position', new THREE.BufferAttribute(edgePts, 3));
scene.add(new THREE.Line(edgeGeo, new THREE.LineBasicMaterial({ color: 0xf85149 })));

// Supports at x = 0 and x = L (simply supported: y = y'' = 0 there).
const supportGeo = new THREE.CylinderGeometry(0.09, 0.16, 0.55, 20);
const supportMat = new THREE.MeshPhongMaterial({ color: 0x8b949e });
const supportA = new THREE.Mesh(supportGeo, supportMat);
const supportB = new THREE.Mesh(supportGeo, supportMat);
scene.add(supportA, supportB);

// Midspan deflection marker: y_max = 5 f0 L^4 / (384 EI) at x = L/2.
const marker = new THREE.Mesh(
  new THREE.SphereGeometry(0.09, 20, 20),
  new THREE.MeshPhongMaterial({ color: 0xd29922 })
);
scene.add(marker);

// Deflection of the simply supported uniform-load beam (f0/EI = slider value).
function deflection(x, L, f0) {
  return (f0 / 24.0) * (x ** 4 - 2 * L * x ** 3 + L ** 3 * x);
}

function updateGeometry(L, f0) {
  const posAttr = surfGeo.getAttribute('position');
  const eAttr = edgeGeo.getAttribute('position');
  for (let i = 0; i < NX; i++) {
    const x = (L * i) / (NX - 1);
    const xWorld = (x - L / 2) * X_SCALE;
    const ySag = -Math.min(deflection(x, L, f0) * Y_SCALE, Y_CLAMP);
    for (let j = 0; j < NZ; j++) {
      const z = -HALF_WIDTH + (2 * HALF_WIDTH * j) / (NZ - 1);
      posAttr.setXYZ(i * NZ + j, xWorld, ySag, z);
    }
    eAttr.setXYZ(i, xWorld, ySag + 0.015, 0);
  }
  posAttr.needsUpdate = true;
  eAttr.needsUpdate = true;
  surfGeo.computeVertexNormals();

  // Reposition supports and midspan marker for the current span.
  supportA.position.set((-L / 2) * X_SCALE, -0.3, 0);
  supportB.position.set((L / 2) * X_SCALE, -0.3, 0);
  const yMax = (5 * f0 * L ** 4) / 384.0;
  marker.position.set(0, -Math.min(yMax * Y_SCALE, Y_CLAMP) + 0.02, 0);
  return yMax;
}

const sliderL = document.getElementById('sliderL');
const sliderF0 = document.getElementById('sliderF0');
const valL = document.getElementById('valL');
const valF0 = document.getElementById('valF0');
const maxDeflEl = document.getElementById('maxdefl');

function sync() {
  const L = parseFloat(sliderL.value);
  const f0 = parseFloat(sliderF0.value);
  valL.textContent = L.toFixed(2);
  valF0.textContent = f0.toFixed(2);
  const yMax = updateGeometry(L, f0);
  maxDeflEl.textContent =
    `midspan max = 5·f0·L⁴/(384·EI) = ${yMax.toFixed(3)}`;
}

sliderL.addEventListener('input', sync);
sliderF0.addEventListener('input', sync);
sync();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();