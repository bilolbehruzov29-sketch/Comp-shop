/**
 * TECHSTORE — interactive 3D PC scene for the configurator and the home hero.
 *
 * Models come from static/js/3d/parts.js (procedural, driven by product data).
 * Products with an uploaded GLB/GLTF (Product.model_3d) are loaded instead and
 * fitted into the slot box from SLOT_FIT.
 *
 * Units: 1 unit = 10 cm. Case axes: x = width (glass side +x), y = up,
 * z = depth (front +z). The case's bottom centre sits at the origin of `root`.
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { contactShadow, M, shadowCatcher } from '../3d/kit.js';
import { buildCase, caseLayout, placeInCase } from '../3d/parts.js';

/** Slot bounding boxes used to fit external GLB models (size in units). */
export const SLOT_FIT = {
  cpu: new THREE.Vector3(0.1, 0.45, 0.45),
  cooler: new THREE.Vector3(1.6, 1.3, 1.3),
  motherboard: new THREE.Vector3(0.25, 3.05, 2.44),
  ram: new THREE.Vector3(0.45, 1.35, 0.5),
  gpu: new THREE.Vector3(1.3, 0.6, 3.2),
  ssd: new THREE.Vector3(0.06, 0.24, 0.8),
  psu: new THREE.Vector3(1.5, 0.86, 1.4),
};
const SLOTS = ['motherboard', 'cpu', 'cooler', 'ram', 'gpu', 'ssd', 'psu'];
const DEFAULT_CASE = { name: 'TECHSTORE Mid Tower', brand: 'TECHSTORE', compat: { case_type: 'Mid Tower' }, color: '#d8c3a0' };

const isMobile = () => matchMedia('(max-width: 768px), (pointer: coarse)').matches;
const easeOutBack = t => 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);
const easeInOut = t => (t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

function backgroundTexture(theme) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const g = c.getContext('2d');
  const dark = theme !== 'light';
  const gr = g.createRadialGradient(256, 200, 20, 256, 256, 380);
  gr.addColorStop(0, dark ? '#2a2d33' : '#fbf9f5');
  gr.addColorStop(1, dark ? '#121315' : '#e7e1d7');
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export class PCScene {
  constructor(container, opts = {}) {
    this.el = container;
    this.opts = Object.assign({ autoRotate: false, showcase: false, interactiveZoom: true }, opts);
    this.mobile = isMobile();
    this.parts = {};
    this.data = {};
    this.ramQty = 1;
    this.exploded = false;
    this.glass = true;
    this.labels = null;
    this.anim = [];
    this.clock = new THREE.Clock();
    this.loader = new GLTFLoader();
    this.gltfCache = new Map();
    this._init();
  }

  /* ------------------------------------------------------------------ setup */
  _init() {
    const w = this.el.clientWidth || 600, h = this.el.clientHeight || 500;
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: !this.mobile, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(window.devicePixelRatio, this.mobile ? 1.5 : 2));
    r.setSize(w, h);
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.0;
    r.shadowMap.enabled = true;
    r.shadowMap.type = this.mobile ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
    this.el.appendChild(r.domElement);

    const scene = this.scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(r);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.6;
    this._applyTheme(document.documentElement.dataset.theme || 'dark');
    window.addEventListener('themechange', e => this._applyTheme(e.detail));
    window.addEventListener('accentchange', () => setTimeout(() => this._recolorAccent(), 30));

    this.camera = new THREE.PerspectiveCamera(this.mobile ? 40 : 33, w / h, 0.1, 100);
    this.homeTarget = new THREE.Vector3(0, 0, 0);
    this.homePos = new THREE.Vector3(7.4, 3.6, 8.6);
    this.camera.position.copy(this.homePos);

    const c = this.controls = new OrbitControls(this.camera, r.domElement);
    c.enableDamping = true; c.dampingFactor = 0.08;
    c.minDistance = 3.5; c.maxDistance = 20;
    c.maxPolarAngle = Math.PI * 0.62;
    c.enablePan = !this.mobile && !this.opts.showcase;
    c.enableZoom = this.opts.interactiveZoom;
    c.autoRotate = this.opts.autoRotate; c.autoRotateSpeed = 1.0;
    c.target.copy(this.homeTarget);
    c.addEventListener('start', () => { this.userInteracting = true; });

    // studio lighting
    scene.add(new THREE.HemisphereLight(0xfff4e6, 0x15161a, 0.45));
    const key = this.key = new THREE.DirectionalLight(0xffffff, 2.4);
    key.position.set(6, 10, 7);
    key.castShadow = true;
    key.shadow.mapSize.set(this.mobile ? 1024 : 2048, this.mobile ? 1024 : 2048);
    Object.assign(key.shadow.camera, { left: -5, right: 5, top: 6, bottom: -5, near: 1, far: 30 });
    key.shadow.radius = 5; key.shadow.bias = -0.0004;
    scene.add(key);
    const rim = new THREE.DirectionalLight(0xd8c3a0, 1.3); rim.position.set(-7, 5, -6); scene.add(rim);
    const fill = new THREE.DirectionalLight(0xbcd2ff, 0.4); fill.position.set(-4, 2, 8); scene.add(fill);

    this.root = new THREE.Group();
    scene.add(this.root);
    this.innerLight = new THREE.PointLight(0x6fd39c, 5, 5, 1.6);

    const catcher = shadowCatcher(30, 0.3); this.root.add(catcher);
    this.contact = contactShadow(4, 6, 0.55); this.contact.position.y = 0.003; this.root.add(this.contact);

    this._setCase(null);

    if (!this.mobile) {
      // desktop post-processing: ambient occlusion → bloom for RGB → tone mapping → SMAA
      this.composer = new EffectComposer(r);
      this.composer.addPass(new RenderPass(scene, this.camera));
      try {
        this.ao = new GTAOPass(scene, this.camera, w, h);
        this.ao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.4, thickness: 1.2, scale: 1.1, samples: 16 });
        this.ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
        this.ao.blendIntensity = 0.9;
        this.composer.addPass(this.ao);
      } catch (e) { console.warn('GTAO unavailable', e); }
      this.bloom = new UnrealBloomPass(new THREE.Vector2(w, h), 0.38, 0.45, 0.96);
      this.composer.addPass(this.bloom);
      this.composer.addPass(new OutputPass());
      this.composer.addPass(new SMAAPass(w * r.getPixelRatio(), h * r.getPixelRatio()));
    }

    this._resize = () => {
      const W = this.el.clientWidth, H = this.el.clientHeight;
      if (!W || !H) return;
      this.camera.aspect = W / H; this.camera.updateProjectionMatrix();
      this.renderer.setSize(W, H);
      this.composer?.setSize(W, H);
      if (!this.userInteracting) this.camera.position.copy(this._homeFor(W, H));
    };
    new ResizeObserver(this._resize).observe(this.el);
    this._resize();

    this.visible = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(e => { this.visible = e[0].isIntersecting; }).observe(this.el);
    document.addEventListener('visibilitychange', () => { this.hidden = document.hidden; });
    this.renderer.setAnimationLoop(() => this._tick());
  }

  _homeFor(W = this.el.clientWidth, H = this.el.clientHeight) {
    const fit = W / H < 0.9 ? 1.3 : 1;
    const size = this.layout ? Math.max(this.layout.dims.h, this.layout.dims.d) / 4.6 : 1;
    return this.homePos.clone().multiplyScalar(fit * Math.max(0.85, size));
  }

  /** Current site accent colour (CSS variable --beige). */
  _siteAccent() {
    const v = getComputedStyle(document.documentElement).getPropertyValue('--beige').trim();
    return /^#[0-9a-f]{6}$/i.test(v) ? v : '#d8c3a0';
  }

  _recolorAccent() {
    if (this.data.case || !this.caseGroup) return;
    const c = new THREE.Color(this._siteAccent());
    const m = new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 2.2, roughness: 0.4 });
    this.caseGroup.traverse(o => { if (o.isMesh && o.userData.accent) o.material = m; });
  }

  _applyTheme(theme) {
    this.scene.background = backgroundTexture(theme);
  }

  _tick() {
    if (!this.visible || this.hidden) return;
    const dt = Math.min(this.clock.getDelta(), 0.05);
    const t = performance.now();
    this.anim = this.anim.filter(a => {
      const k = Math.min(1, (t - a.start) / a.duration);
      a.step(a.ease(k));
      if (k >= 1) { a.done && a.done(); return false; }
      return true;
    });
    this.root.traverse(o => { if (o.userData.rotor) o.userData.rotor.rotation.z += dt * 8; });
    if (this.camTween) {
      const k = Math.min(1, (t - this.camTween.start) / 750), e = easeInOut(k);
      this.controls.target.lerpVectors(this.camTween.fromT, this.camTween.toT, e);
      if (this.camTween.toP) this.camera.position.lerpVectors(this.camTween.fromP, this.camTween.toP, e);
      if (k >= 1) this.camTween = null;
    }
    this.controls.update();
    if (this.composer) this.composer.render(); else this.renderer.render(this.scene, this.camera);
    if (this.labels) this._updateLabels();
  }

  _animate(duration, step, done, ease = easeInOut) {
    this.anim.push({ start: performance.now(), duration, step, done, ease });
  }

  /* -------------------------------------------------------------- the case */
  _setCase(p) {
    const caseP = p || DEFAULT_CASE;
    if (this.caseGroup) this._dispose(this.caseGroup);
    const g = this.caseGroup = buildCase(p ? caseP : { ...caseP, color: this._siteAccent() }, { lights: !this.mobile });
    this.root.add(g);
    this.layout = caseLayout(caseP, this.data.motherboard);
    const { w, h, d } = this.layout.dims;
    this.root.position.y = -h / 2;
    this.homeTarget.set(0, 0, 0);
    this.contact.scale.set((w + 1.4) / 4, 1, (d + 1.2) / 6);
    this.innerLight.position.set(0.3, 1.5, d / 2 - 0.8);
    g.add(this.innerLight);
    g.userData.glass.position.x = this.glass ? w / 2 : w / 2 + 2.6;
    g.userData.glass.visible = true;
  }

  setGlass(on) {
    this.glass = on;
    const glass = this.caseGroup.userData.glass;
    const w = this.layout.dims.w;
    const from = glass.position.x, to = on ? w / 2 : w / 2 + 2.8;
    this._animate(650, k => { glass.position.x = from + (to - from) * k; glass.visible = on || k < 0.97; });
  }

  /* ------------------------------------------------------------ public API */
  async setPart(slot, product, { ramQty } = {}) {
    const qtyChanged = ramQty && ramQty !== this.ramQty;
    if (ramQty) this.ramQty = ramQty;
    const prevId = this.data[slot]?.id;
    if (product) this.data[slot] = product; else delete this.data[slot];
    if (product && prevId === product.id && !(slot === 'ram' && qtyChanged) && (this.parts[slot] || slot === 'case')) return;

    if (slot === 'case' || slot === 'motherboard') {
      if (slot === 'case') this._setCase(product);
      else this.layout = caseLayout(this.data.case || DEFAULT_CASE, product);
      // geometry of every component depends on the case/board → rebuild all
      for (const s of SLOTS) {
        if (s === slot) continue;
        if (this.data[s]) await this._rebuild(s, false);
      }
      if (slot === 'case') return;
    }
    if (slot === 'gpu' || slot === 'motherboard') {
      if (this.data.psu && slot !== 'psu') await this._rebuild('psu', false);  // cables follow the GPU/board
    }
    await this._rebuild(slot, true);
  }

  async _rebuild(slot, animated) {
    const p = this.data[slot];
    this._removePart(slot, !animated);
    if (!p) return;
    let group = null;
    if (p.model_url) {
      try { group = await this._loadModel(slot, p); } catch (e) { console.warn('GLB load failed, using procedural model', e); }
    }
    if (!group) group = placeInCase(slot, p, { layout: this.layout, ramQty: this.ramQty, data: this.data });
    if (!group) return;
    group.name = slot;
    this.parts[slot] = group;
    this.root.add(group);
    group.position.copy(this.exploded ? group.userData.explode : new THREE.Vector3());
    if (animated) this._enter(group);
  }

  _dispose(obj) {
    obj.parent?.remove(obj);
    obj.traverse(o => { if (o.isMesh || o.isInstancedMesh) o.geometry?.dispose(); });
  }

  _removePart(slot, instant = false) {
    const g = this.parts[slot];
    if (!g) return;
    delete this.parts[slot];
    if (instant) { this._dispose(g); return; }
    const s0 = g.scale.x;
    const c = g.userData.center || new THREE.Vector3();
    this._animate(240, k => { const s = Math.max(0.001, s0 * (1 - k)); g.scale.setScalar(s); g.position.copy(c).multiplyScalar(1 - s); }, () => this._dispose(g));
  }

  _enter(group) {
    const c = group.userData.center || new THREE.Vector3();
    const pivot = new THREE.Group();
    pivot.position.copy(c);
    group.children.slice().forEach(ch => { ch.position.sub(c); pivot.add(ch); });
    group.add(pivot);
    pivot.scale.setScalar(0.001);
    const lift = 0.9;
    this._animate(700, k => { pivot.scale.setScalar(Math.max(0.001, k)); pivot.position.y = c.y + lift * (1 - Math.min(1, k)); }, null, easeOutBack);
  }

  toggleExplode(on = !this.exploded) {
    this.exploded = on;
    Object.values(this.parts).forEach(g => {
      const from = g.position.clone(), to = on ? g.userData.explode.clone() : new THREE.Vector3();
      this._animate(750, k => g.position.lerpVectors(from, to, k));
    });
    if (on && this.glass) this.setGlass(false);
    return on;
  }

  setAutoRotate(on) { this.controls.autoRotate = on; }

  resetView() {
    this.camTween = { start: performance.now(), fromT: this.controls.target.clone(), toT: this.homeTarget.clone(),
      fromP: this.camera.position.clone(), toP: this._homeFor() };
  }

  focus(slot) {
    const g = this.parts[slot];
    if (!g) return;
    const local = (g.userData.center || new THREE.Vector3()).clone().add(g.position);
    const world = this.root.localToWorld(local.clone());
    const dir = this.camera.position.clone().sub(this.controls.target).normalize();
    const dist = this.mobile ? 11 : 9;
    const target = world.clone().multiplyScalar(0.5);
    this.camTween = { start: performance.now(), fromT: this.controls.target.clone(), toT: target,
      fromP: this.camera.position.clone(), toP: target.clone().add(dir.multiplyScalar(dist)) };
    if (this.glass && !this.exploded) this.setGlass(false);
    this._pulse(g);
  }

  _pulse(g) {
    const meshes = [];
    g.traverse(o => { if ((o.isMesh || o.isInstancedMesh) && o.material && o.material.emissive) meshes.push(o); });
    const orig = new Map();
    meshes.forEach(m => { if (!orig.has(m)) { orig.set(m, m.material); m.material = m.material.clone(); } });
    const hl = new THREE.Color(0xd8c3a0);
    this._animate(1100, k => {
      const s = Math.sin(k * Math.PI);
      meshes.forEach(m => { const o = orig.get(m); m.material.emissive.copy(o.emissive).lerp(hl, s * 0.35); m.material.emissiveIntensity = Math.max(o.emissiveIntensity, s * 0.6); });
    }, () => meshes.forEach(m => { m.material.dispose(); m.material = orig.get(m); }));
  }

  /* ---------------------------------------------------------- GLB models */
  async _loadModel(slot, p) {
    let gltf = this.gltfCache.get(p.model_url);
    if (!gltf) { gltf = await this.loader.loadAsync(p.model_url); this.gltfCache.set(p.model_url, gltf); }
    const model = gltf.scene.clone(true);
    const fit = SLOT_FIT[slot] || new THREE.Vector3(1, 1, 1);
    const bbox = new THREE.Box3().setFromObject(model);
    const size = bbox.getSize(new THREE.Vector3());
    const scale = Math.min(fit.x / size.x, fit.y / size.y, fit.z / size.z);
    model.scale.setScalar(scale);
    model.position.sub(bbox.getCenter(new THREE.Vector3()).multiplyScalar(scale));
    model.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    const probe = placeInCase(slot, p, { layout: this.layout, ramQty: this.ramQty, data: this.data });
    const g = new THREE.Group();
    const c = probe?.userData.center || new THREE.Vector3(0, this.layout.dims.h / 2, 0);
    model.position.add(c);
    g.add(model);
    g.userData.center = c; g.userData.explode = probe?.userData.explode || new THREE.Vector3();
    return g;
  }

  /* -------------------------------------------------------------- labels */
  setLabels(container, names) {
    this.labels = container ? { container, names, nodes: {} } : null;
    if (container) container.innerHTML = '';
  }

  _updateLabels() {
    const { container, names, nodes } = this.labels;
    const W = this.el.clientWidth, H = this.el.clientHeight;
    for (const slot of Object.keys(names)) {
      const g = this.parts[slot];
      let node = nodes[slot];
      if (!g) { if (node) node.style.opacity = 0; continue; }
      if (!node) { node = nodes[slot] = document.createElement('div'); node.className = 'part-label'; node.textContent = names[slot]; container.appendChild(node); }
      const v = this.root.localToWorld((g.userData.center || new THREE.Vector3()).clone().add(g.position)).project(this.camera);
      node.style.left = `${(v.x * 0.5 + 0.5) * W}px`;
      node.style.top = `${(-v.y * 0.5 + 0.5) * H}px`;
      node.style.opacity = v.z < 1 ? 1 : 0;
    }
  }

  /* -------------------------------------------------------- showcase build */
  showDefaultBuild() {
    const demo = {
      motherboard: { id: -1, name: 'X670E board', brand: 'TECHSTORE', compat: { form_factor: 'ATX', ram_slots: 4 }, color: '#d8c3a0' },
      cpu: { id: -2, name: 'AMD Ryzen 7', brand: 'AMD', compat: { socket: 'AM5' } },
      ram: { id: -4, name: 'Trident RGB', brand: 'TECHSTORE', compat: { modules: 2, memory_type: 'DDR5', speed: 6000 }, color: '#6fd39c' },
      ssd: { id: -6, name: '990 PRO', brand: 'TECHSTORE', compat: { interface: 'nvme', capacity_gb: 2000 } },
      gpu: { id: -5, name: 'ROG RTX', brand: 'TECHSTORE', compat: { length_mm: 305, chipset: 'NVIDIA' }, color: '#6fd39c' },
      cooler: { id: -3, name: 'Liquid 360', brand: 'TECHSTORE', compat: { type: 'aio', radiator_mm: 360 }, color: '#6fd39c' },
      psu: { id: -7, name: 'PSU', brand: 'TECHSTORE', compat: { wattage: 850, efficiency: 'Gold' } },
    };
    const order = ['motherboard', 'cpu', 'ram', 'ssd', 'gpu', 'cooler', 'psu'];
    order.forEach((slot, i) => setTimeout(() => this.setPart(slot, demo[slot]), 150 + i * 200));
  }

  dispose() {
    this.renderer.setAnimationLoop(null);
    this.renderer.dispose();
    this.el.removeChild(this.renderer.domElement);
  }
}

void M;
