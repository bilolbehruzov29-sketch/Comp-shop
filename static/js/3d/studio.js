/**
 * Product "photo studio": renders a procedural product model on a transparent
 * background with soft studio lighting. Used by tools/render_products.mjs.
 */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { contactShadow, shadowCatcher } from './kit.js';
import { buildProduct } from './parts.js';

// Inner/outer rotations that put each product in its "hero" pose.
const POSE = {
  gpu: (m) => { m.rotation.x = -Math.PI / 2; return { outer: [0, 0, Math.PI / 2] }; },
  motherboard: (m) => { m.rotation.y = -Math.PI / 2; return { outer: [-0.42, 0, 0] }; },
  cpu: (m) => { m.rotation.z = Math.PI / 2; return {}; },
  ram: (m) => { m.rotation.z = Math.PI / 2; return {}; },
  cooler: (m, p) => { if ((p.compat || {}).type !== 'aio') m.rotation.z = Math.PI / 2; return {}; },
  ssd: (m) => { m.rotation.z = Math.PI / 2; return {}; },
};

// Camera directions (azimuth°, elevation°) for the two shots.
const VIEWS = {
  default: [[35, 22], [-40, 14]],
  cpu: [[25, 55], [-30, 35]],
  ssd: [[25, 50], [-30, 30]],
  hdd: [[30, 40], [-35, 25]],
  gpu: [[18, 12], [-50, 20]],
  motherboard: [[22, 12], [-35, 20]],
  ram: [[28, 18], [-35, 25]],
  keyboard: [[10, 45], [-35, 30]],
  mouse: [[30, 35], [-40, 25]],
  laptop: [[25, 22], [-35, 18]],
  gaming_laptop: [[25, 22], [-35, 18]],
  monitor: [[18, 8], [-38, 10]],
  case: [[38, 14], [-25, 10]],
  gaming_pc: [[38, 14], [-25, 10]],
  office_pc: [[38, 14], [-25, 10]],
  workstation: [[38, 14], [-25, 10]],
  psu: [[35, 30], [-40, 20]],
  cooler: [[35, 20], [-40, 15]],
};

export class Studio {
  constructor(width = 1200, height = 900) {
    this.w = width; this.h = height;
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    r.setPixelRatio(1); r.setSize(width, height);
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.setClearColor(0x000000, 0);
    document.body.appendChild(r.domElement);
    this.scene = new THREE.Scene();
    const pm = new THREE.PMREMGenerator(r);
    this.scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
    this.scene.environmentIntensity = 0.75;
    this.camera = new THREE.PerspectiveCamera(28, width / height, 0.05, 200);
    const key = this.key = new THREE.DirectionalLight(0xffffff, 2.6);
    key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; key.shadow.bias = -0.0004;
    this.scene.add(key, key.target);
    const rim = new THREE.DirectionalLight(0xffe9cc, 1.4); rim.position.set(-6, 5, -6); this.scene.add(rim);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x222222, 0.35));
  }

  render(p, viewIndex = 0) {
    if (this.root) { this.scene.remove(this.root); }
    const model = buildProduct(p);
    const pose = (POSE[p.kind] || (() => ({})))(model, p);
    const outer = new THREE.Group(); outer.add(model);
    if (pose.outer) outer.rotation.set(...pose.outer);
    const root = this.root = new THREE.Group(); root.add(outer);
    // centre on the floor
    const box = new THREE.Box3().setFromObject(root);
    const c = box.getCenter(new THREE.Vector3());
    outer.position.sub(new THREE.Vector3(c.x, box.min.y, c.z));
    this.scene.add(root);
    const box2 = new THREE.Box3().setFromObject(root);
    const size = box2.getSize(new THREE.Vector3());
    const sphere = box2.getBoundingSphere(new THREE.Sphere());
    // floor shadows
    const span = Math.max(size.x, size.z) * 2.2 + 1;
    const catcher = shadowCatcher(span * 3, 0.28); root.add(catcher);
    const contact = contactShadow(size.x * 1.25 + 0.3, size.z * 1.25 + 0.3, 0.45); contact.position.y = 0.002; root.add(contact);
    // camera
    const [az, el] = (VIEWS[p.kind] || VIEWS.default)[viewIndex % 2];
    const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el);
    const dir = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
    const fov = THREE.MathUtils.degToRad(this.camera.fov);
    const fitH = sphere.radius / Math.sin(fov / 2);
    const fitW = sphere.radius / Math.sin(Math.atan(Math.tan(fov / 2) * this.camera.aspect));
    const dist = Math.max(fitH, fitW) * 0.93;
    const target = sphere.center.clone(); target.y = Math.max(target.y, size.y * 0.42);
    this.camera.position.copy(target).addScaledVector(dir, dist);
    this.camera.near = dist / 50; this.camera.far = dist * 10; this.camera.updateProjectionMatrix();
    this.camera.lookAt(target);
    // key light from camera-left, above
    const kd = new THREE.Vector3(Math.sin(a + 0.8), 1.3, Math.cos(a + 0.8)).normalize().multiplyScalar(sphere.radius * 6);
    this.key.position.copy(target).add(kd); this.key.target.position.copy(target);
    const sc = this.key.shadow.camera, R = sphere.radius * 1.8;
    sc.left = -R; sc.right = R; sc.top = R; sc.bottom = -R; sc.near = 0.1; sc.far = sphere.radius * 14; sc.updateProjectionMatrix();
    this.renderer.render(this.scene, this.camera);
    return this.renderer.domElement.toDataURL('image/webp', 0.88);
  }
}
