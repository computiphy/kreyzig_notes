import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Kreyszig Chapter 2: 3D view of the damped mass-spring family
// 10 y'' + c y' + 90 y = 0, y(0) = y0, y'(0) = 0 across damping c in [0, 120]
// and time t in [0, 8]. The three characteristic regimes (overdamped,
// critical, underdamped) appear as a continuous morphing of the surface.
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d1117);

const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(5.5, 4.2, 6.2);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(0, 0.4, 0);

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
dirLight.position.set(6, 10, 6);
scene.add(dirLight);

const grid = new THREE.GridHelper(8, 16, 0x30363d, 0x21262d);
scene.add(grid);

const NT = 48;
const NC = 32;
const tMin = 0.0, tMax = 8.0;
const cMin = 0.0, cMax = 120.0;

const surfGeo = new THREE.BufferGeometry();
const positions = new Float32Array(NT * NC * 3);
const indices = [];
for (let i = 0; i < NT - 1; i++) {
  for (let j = 0; j < NC - 1; j++) {
    const a = i * NC + j;
    const b = (i + 1) * NC + j;
    const c = (i + 1) * NC + (j + 1);
    const d = i * NC + (j + 1);
    indices.push(a, b, d, b, c, d);
  }
}
surfGeo.setIndex(indices);
surfGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

const surfMat = new THREE.MeshPhongMaterial({
  color: 0x388bfd,
  transparent: true,
  opacity: 0.55,
  side: THREE.DoubleSide,
  shininess: 60,
});
scene.add(new THREE.Mesh(surfGeo, surfMat));

// Highlighted IVP solution curve for the selected (c, y0)
const curvePts = new Float32Array(NT * 3);
const curveGeo = new THREE.BufferGeometry();
curveGeo.setAttribute('position', new THREE.BufferAttribute(curvePts, 3));
const curveLine = new THREE.Line(
  curveGeo,
  new THREE.LineBasicMaterial({ color: 0xf85149, linewidth: 2 })
);
scene.add(curveLine);

// Exact IVP solution of 10 y'' + c y' + 90 y = 0, y(0)=y0, y'(0)=0
function soln(t, c, y0) {
  const m = 10.0, k = 90.0;
  const disc = c * c - 4 * m * k;
  if (disc > 1e-9) {
    const r1 = (-c + Math.sqrt(disc)) / (2 * m);
    const r2 = (-c - Math.sqrt(disc)) / (2 * m);
    const A = -y0 * r2 / (r1 - r2);
    const B = y0 * r1 / (r1 - r2);
    return A * Math.exp(r1 * t) + B * Math.exp(r2 * t);
  }
  if (Math.abs(disc) <= 1e-9) {
    const a = c / (2 * m);
    return (y0 + a * y0 * t) * Math.exp(-a * t);
  }
  const alpha = c / (2 * m);
  const nu = Math.sqrt(k / m - alpha * alpha);
  return Math.exp(-alpha * t) *
    (y0 * Math.cos(nu * t) + (y0 * alpha / nu) * Math.sin(nu * t));
}

function updateGeometry(cSel, y0) {
  const posAttr = surfGeo.getAttribute('position');
  for (let i = 0; i < NT; i++) {
    const t = tMin + (tMax - tMin) * (i / (NT - 1));
    const xWorld = (t - 4.0) * 0.55;
    for (let j = 0; j < NC; j++) {
      const c = cMin + (cMax - cMin) * (j / (NC - 1));
      const zWorld = (c - 60.0) * 0.055;
      const yVal = Math.max(-0.6, Math.min(0.6, soln(t, c, y0)));
      posAttr.setXYZ(i * NC + j, xWorld, yVal, zWorld);
    }
  }
  posAttr.needsUpdate = true;
  surfGeo.computeVertexNormals();

  const cAttr = curveGeo.getAttribute('position');
  const zSel = (cSel - 60.0) * 0.055;
  for (let i = 0; i < NT; i++) {
    const t = tMin + (tMax - tMin) * (i / (NT - 1));
    const xWorld = (t - 4.0) * 0.55;
    const yVal = Math.max(-0.6, Math.min(0.6, soln(t, cSel, y0)));
    cAttr.setXYZ(i, xWorld, yVal + 0.02, zSel);
  }
  cAttr.needsUpdate = true;
}

const sliderC = document.getElementById('sliderC');
const sliderY0 = document.getElementById('sliderY0');
const valC = document.getElementById('valC');
const valY0 = document.getElementById('valY0');

function sync() {
  const c = parseFloat(sliderC.value);
  const y0 = parseFloat(sliderY0.value);
  valC.textContent = c.toFixed(0);
  valY0.textContent = y0.toFixed(2);
  updateGeometry(c, y0);
}

sliderC.addEventListener('input', sync);
sliderY0.addEventListener('input', sync);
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
