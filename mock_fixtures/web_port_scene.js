// Mock Three.js scene module for kreyszig-visual-lab CI fixtures.
import * as THREE from 'three';
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 100);
camera.position.z = 5;
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(960, 540);
document.getElementById('scene').appendChild(renderer.domElement);
renderer.render(scene, camera);
