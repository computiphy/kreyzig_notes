import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Kreyszig Chapter 1: 3D view of the one-parameter solution family y(t, c) = c * exp(k * t)
// across time t in [0, 3] and initial value c in [0.2, 2.5].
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
controls.target.set(0, 1.2, 0);

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
dirLight.position.set(6, 10, 6);
scene.add(dirLight);

const grid = new THREE.GridHelper(8, 16, 0x30363d, 0x21262d);
scene.add(grid);

const NT = 40;
const NC = 24;
const tMin = 0.0, tMax = 3.0;
const cMin = 0.2, cMax = 2.5;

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

// Highlighted particular solution curve y(t) = cSel * exp(k * t)
const curvePts = new Float32Array(NT * 3);
const curveGeo = new THREE.BufferGeometry();
curveGeo.setAttribute('position', new THREE.BufferAttribute(curvePts, 3));
const curveLine = new THREE.Line(
  curveGeo,
  new THREE.LineBasicMaterial({ color: 0xf85149, linewidth: 2 })
);
scene.add(curveLine);

function updateGeometry(k, cSel) {
  const posAttr = surfGeo.getAttribute('position');
  for (let i = 0; i < NT; i++) {
    const t = tMin + (tMax - tMin) * (i / (NT - 1));
    const xWorld = (t - 1.5) * 2.0;
    for (let j = 0; j < NC; j++) {
      const c = cMin + (cMax - cMin) * (j / (NC - 1));
      const zWorld = (c - 1.35) * 2.0;
      const yVal = Math.min(c * Math.exp(k * t), 6.0);
      posAttr.setXYZ(i * NC + j, xWorld, yVal, zWorld);
    }
  }
  posAttr.needsUpdate = true;
  surfGeo.computeVertexNormals();

  const cAttr = curveGeo.getAttribute('position');
  const zSel = (cSel - 1.35) * 2.0;
  for (let i = 0; i < NT; i++) {
    const t = tMin + (tMax - tMin) * (i / (NT - 1));
    const xWorld = (t - 1.5) * 2.0;
    const yVal = Math.min(cSel * Math.exp(k * t), 6.0);
    cAttr.setXYZ(i, xWorld, yVal + 0.02, zSel);
  }
  cAttr.needsUpdate = true;
}

const sliderK = document.getElementById('sliderK');
const sliderC = document.getElementById('sliderC');
const valK = document.getElementById('valK');
const valC = document.getElementById('valC');

function sync() {
  const k = parseFloat(sliderK.value);
  const c = parseFloat(sliderC.value);
  valK.textContent = k.toFixed(2);
  valC.textContent = c.toFixed(2);
  updateGeometry(k, c);
}

sliderK.addEventListener('input', sync);
sliderC.addEventListener('input', sync);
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

