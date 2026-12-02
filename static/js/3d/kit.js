/**
 * TECHSTORE 3D kit — procedural textures, PBR materials and primitives shared
 * by the PC configurator scene and the product "photo studio".
 * Everything is generated at runtime (no texture downloads).
 */
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const PALETTE = {
  chassis: 0x17191c, chassisLight: 0x24272c, pcb: 0x111614, beige: 0xd8c3a0, green: 0x6fd39c,
  alu: 0xc9c6c0, darkAlu: 0x3b3f45, gold: 0xd9b25a, copper: 0xc07a3e, black: 0x0b0c0e, rubber: 0x141516,
};

/* ------------------------------------------------------------- random */
export function rng(seed = 1) {
  let s = (typeof seed === 'string' ? [...seed].reduce((a, c) => (a * 31 + c.charCodeAt(0)) | 0, 7) : seed) >>> 0 || 1;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

/* ------------------------------------------------------------ canvas */
const texCache = new Map();
function canvasTexture(key, w, h, draw, { repeat = null, srgb = true } = {}) {
  if (texCache.has(key)) return texCache.get(key);
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  texCache.set(key, t);
  return t;
}

/** Printed circuit board with traces, pads, vias and silkscreen. */
export function pcbTexture(seed = 'pcb', base = '#0f1714') {
  return canvasTexture(`pcb-${seed}-${base}`, 1024, 1024, (g, w, h) => {
    const r = rng(seed);
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    // subtle solder-mask variation
    for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.018})`; g.fillRect(r() * w, r() * h, 2 + r() * 6, 2 + r() * 6); }
    // traces
    g.lineCap = 'round';
    for (let i = 0; i < 260; i++) {
      g.strokeStyle = `rgba(120,170,140,${0.07 + r() * 0.1})`; g.lineWidth = 1 + r() * 2.5;
      let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 4; k++) {
        const len = 30 + r() * 160;
        if (r() > 0.5) x += (r() > 0.5 ? 1 : -1) * len; else y += (r() > 0.5 ? 1 : -1) * len;
        if (r() > 0.6) { x += len * 0.4; y += len * 0.4; }
        g.lineTo(x, y);
      }
      g.stroke();
    }
    // vias & pads
    for (let i = 0; i < 700; i++) {
      g.fillStyle = r() > 0.5 ? 'rgba(200,170,90,.55)' : 'rgba(170,190,180,.25)';
      g.beginPath(); g.arc(r() * w, r() * h, 1.2 + r() * 2.2, 0, Math.PI * 2); g.fill();
    }
    // silkscreen marks
    g.fillStyle = 'rgba(230,230,225,.35)'; g.font = '600 14px Inter, Arial';
    for (let i = 0; i < 40; i++) g.fillText(['C', 'R', 'U', 'L', 'Q'][Math.floor(r() * 5)] + Math.floor(r() * 900), r() * w, r() * h);
  });
}

/** Directional brushed metal (diffuse + roughness variation). */
export function brushedTexture(tint = '#bdbab4', key = 'a') {
  return canvasTexture(`brushed-${tint}-${key}`, 512, 512, (g, w, h) => {
    const r = rng(tint + key);
    g.fillStyle = tint; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1400; i++) {
      const y = r() * h, a = r() * 0.08;
      g.fillStyle = r() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`;
      g.fillRect(0, y, w, 0.6 + r() * 1.4);
    }
  }, { repeat: [1, 1] });
}

/** Perforated mesh as an alpha map (white = solid). */
export function meshAlpha(holes = 24, hex = true) {
  return canvasTexture(`mesh-${holes}-${hex}`, 512, 512, (g, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#000';
    const step = w / holes, rad = step * 0.34;
    for (let y = 0; y <= holes; y++) for (let x = 0; x <= holes; x++) {
      const ox = hex && y % 2 ? step / 2 : 0;
      g.beginPath(); g.arc(x * step + ox, y * step, rad, 0, Math.PI * 2); g.fill();
    }
  }, { repeat: [1, 1], srgb: false });
}

/** Heatsink fins seen from the side: dark gaps between bright plates. */
export function finsTexture(count = 40, tint = '#c8c5bf') {
  return canvasTexture(`fins-${count}-${tint}`, 512, 256, (g, w, h) => {
    g.fillStyle = '#16181b'; g.fillRect(0, 0, w, h);
    const step = w / count;
    for (let i = 0; i < count; i++) {
      const grd = g.createLinearGradient(i * step, 0, i * step + step, 0);
      grd.addColorStop(0, tint); grd.addColorStop(0.55, '#7d7a75'); grd.addColorStop(1, '#2a2c30');
      g.fillStyle = grd; g.fillRect(i * step, 0, step * 0.62, h);
    }
  });
}

/** Label / sticker / laser-etched text. */
export function labelTexture({ w = 512, h = 256, bg = '#e9e6e0', fg = '#1b1a17', title = '', subtitle = '', small = '',
  accent = null, align = 'left', font = 'Inter, Arial', border = false, key = '' } = {}) {
  return canvasTexture(`label-${w}-${h}-${bg}-${fg}-${title}-${subtitle}-${small}-${accent}-${align}-${key}`, w, h, (g) => {
    if (bg === 'transparent') g.clearRect(0, 0, w, h); else { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
    if (accent) { g.fillStyle = accent; g.fillRect(0, 0, align === 'center' ? w : w * 0.035, align === 'center' ? h * 0.06 : h); }
    if (border) { g.strokeStyle = fg; g.globalAlpha = 0.35; g.lineWidth = 4; g.strokeRect(10, 10, w - 20, h - 20); g.globalAlpha = 1; }
    g.fillStyle = fg; g.textBaseline = 'alphabetic';
    const x = align === 'center' ? w / 2 : w * 0.08; g.textAlign = align === 'center' ? 'center' : 'left';
    const fit = (text, size, weight, y) => {
      let s = size; g.font = `${weight} ${s}px ${font}`;
      while (g.measureText(text).width > w * 0.86 && s > 8) { s -= 2; g.font = `${weight} ${s}px ${font}`; }
      g.fillText(text, x, y);
    };
    if (title) fit(title, h * 0.3, 800, h * (subtitle ? 0.45 : 0.6));
    if (subtitle) { g.globalAlpha = 0.85; fit(subtitle, h * 0.16, 600, h * 0.7); g.globalAlpha = 1; }
    if (small) { g.globalAlpha = 0.6; fit(small, h * 0.1, 500, h * 0.88); g.globalAlpha = 1; }
  });
}

/** Display content: an abstract, colourful wallpaper (no third-party artwork). */
export function screenTexture(seed = 'screen', accent = '#6fd39c', w = 1024, h = 640) {
  return canvasTexture(`screen-${seed}-${accent}-${w}x${h}`, w, h, (g) => {
    const r = rng(seed);
    const bg = g.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#0d1b1a'); bg.addColorStop(0.5, '#1a1f36'); bg.addColorStop(1, '#3a2a1a');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) {
      const cx = r() * w, cy = r() * h, rad = w * (0.25 + r() * 0.35);
      const gr = g.createRadialGradient(cx, cy, 0, cx, cy, rad);
      const col = [accent, '#d8c3a0', '#7aa7ff', '#ff8a65', '#b48cff'][i % 5];
      gr.addColorStop(0, col + 'aa'); gr.addColorStop(1, col + '00');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }
    g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 2;
    for (let i = 0; i < 6; i++) {
      g.beginPath(); g.moveTo(0, h * (0.55 + i * 0.07));
      for (let x = 0; x <= w; x += 32) g.lineTo(x, h * (0.55 + i * 0.07) + Math.sin(x / w * 6 + i + r() * 0.2) * h * 0.05);
      g.stroke();
    }
  });
}

/** Braided cable sleeve: parallel wires along the tube. */
export function sleeveTexture(wires = 12) {
  return canvasTexture(`sleeve-${wires}`, 64, 256, (g, w, h) => {
    g.fillStyle = '#101114'; g.fillRect(0, 0, w, h);
    const step = h / wires;
    for (let i = 0; i < wires; i++) {
      const gr = g.createLinearGradient(0, i * step, 0, i * step + step);
      gr.addColorStop(0, '#0b0c0e'); gr.addColorStop(0.5, '#3a3d44'); gr.addColorStop(1, '#0b0c0e');
      g.fillStyle = gr; g.fillRect(0, i * step, w, step);
    }
    for (let i = 0; i < 300; i++) { g.fillStyle = 'rgba(255,255,255,.05)'; g.fillRect(Math.random() * w, Math.random() * h, 2, 1); }
  }, { repeat: [24, 1] });
}

/* ----------------------------------------------------------- materials */
const matCache = new Map();
export function mat(key, factory) {
  if (!matCache.has(key)) matCache.set(key, factory());
  return matCache.get(key);
}

export const M = {
  chassis: () => mat('chassis', () => new THREE.MeshStandardMaterial({ color: PALETTE.chassis, metalness: 0.35, roughness: 0.62 })),
  chassisLight: () => mat('chassisLight', () => new THREE.MeshStandardMaterial({ color: PALETTE.chassisLight, metalness: 0.4, roughness: 0.55 })),
  white: () => mat('white', () => new THREE.MeshStandardMaterial({ color: 0xe8e6e1, metalness: 0.15, roughness: 0.5 })),
  plastic: (color = 0x15171a, rough = 0.55) => mat(`plastic-${color}-${rough}`, () => new THREE.MeshStandardMaterial({ color, metalness: 0.05, roughness: rough })),
  rubber: () => mat('rubber', () => new THREE.MeshStandardMaterial({ color: PALETTE.rubber, metalness: 0, roughness: 0.95 })),
  alu: (tint = '#c9c6c0') => mat(`alu-${tint}`, () => new THREE.MeshStandardMaterial({ map: brushedTexture(tint), metalness: 0.85, roughness: 0.32 })),
  darkAlu: () => mat('darkAlu', () => new THREE.MeshStandardMaterial({ map: brushedTexture('#4a4e55', 'd'), metalness: 0.8, roughness: 0.38 })),
  gold: () => mat('gold', () => new THREE.MeshStandardMaterial({ color: PALETTE.gold, metalness: 1, roughness: 0.22 })),
  copper: () => mat('copper', () => new THREE.MeshStandardMaterial({ color: PALETTE.copper, metalness: 1, roughness: 0.25 })),
  chrome: () => mat('chrome', () => new THREE.MeshStandardMaterial({ color: 0xe6e6e6, metalness: 1, roughness: 0.12 })),
  pcb: (seed = 'pcb', base) => mat(`pcb-${seed}-${base}`, () => new THREE.MeshStandardMaterial({ map: pcbTexture(seed, base), metalness: 0.2, roughness: 0.55 })),
  chip: () => mat('chip', () => new THREE.MeshStandardMaterial({ color: 0x131416, metalness: 0.3, roughness: 0.45 })),
  beige: () => mat('beige', () => new THREE.MeshStandardMaterial({ color: PALETTE.beige, metalness: 0.65, roughness: 0.32 })),
  glow: (color) => mat(`glow-${color}`, () => new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 2.2, roughness: 0.4 })),
  glass: () => mat('glass', () => new THREE.MeshPhysicalMaterial({ color: 0xaab8c8, metalness: 0, roughness: 0.03, transparent: true,
    opacity: 0.1, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 0.7, depthWrite: false, side: THREE.DoubleSide })),
  mesh: (color = 0x15171a, holes = 24) => mat(`mesh-${color}-${holes}`, () => new THREE.MeshStandardMaterial({ color, metalness: 0.5,
    roughness: 0.5, alphaMap: meshAlpha(holes), alphaTest: 0.5, side: THREE.DoubleSide })),
  fins: (count = 40) => mat(`fins-${count}`, () => new THREE.MeshStandardMaterial({ map: finsTexture(count), metalness: 0.7, roughness: 0.35 })),
  sleeve: (color = 0xffffff, wires = 12) => mat(`sleeve-${color}-${wires}`, () => new THREE.MeshStandardMaterial({ color, map: sleeveTexture(wires), roughness: 0.75, metalness: 0.1 })),
  label: (opts) => mat(`label-${JSON.stringify(opts)}`, () => new THREE.MeshStandardMaterial({ map: labelTexture(opts),
    metalness: opts.metal ?? 0.1, roughness: opts.rough ?? 0.5, transparent: opts.bg === 'transparent' })),
  screen: (seed, accent) => mat(`screen-${seed}-${accent}`, () => new THREE.MeshStandardMaterial({ map: screenTexture(seed, accent),
    emissive: 0xffffff, emissiveMap: screenTexture(seed, accent), emissiveIntensity: 0.9, roughness: 0.15, metalness: 0 })),
};

/* ----------------------------------------------------------- primitives */
export function rbox(w, h, d, material, r = 0.02, segments = 3) {
  const radius = Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4);
  const geo = radius > 0.002 ? new RoundedBoxGeometry(w, h, d, segments, radius) : new THREE.BoxGeometry(w, h, d);
  const m = new THREE.Mesh(geo, material);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

export function at(obj, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  obj.position.set(x, y, z); obj.rotation.set(rx, ry, rz);
  return obj;
}

export function cyl(rTop, rBot, h, material, seg = 24) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, h, seg), material);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

/** Plane with a texture (labels, screens). Faces +z. */
export function plane(w, h, material) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  m.receiveShadow = true;
  return m;
}

export function tube(points, radius, material, closed = false, tubular = 64) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), closed);
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, tubular, radius, 12, closed), material);
  m.castShadow = true;
  return m;
}

/** Many identical meshes at once (fins, keys, contacts). */
export function instanced(geometry, material, transforms) {
  const im = new THREE.InstancedMesh(geometry, material, transforms.length);
  const o = new THREE.Object3D();
  transforms.forEach((t, i) => {
    o.position.set(t[0], t[1], t[2]); o.rotation.set(t[3] || 0, t[4] || 0, t[5] || 0);
    o.scale.set(t[6] || 1, t[7] || 1, t[8] || 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix);
  });
  im.castShadow = true; im.receiveShadow = true;
  return im;
}

/**
 * A PC fan facing +z. Curved, swept blades; optional RGB ring.
 * userData.rotor spins around z.
 */
export function fan(radius, { ring = null, frame = 'square', hub = PALETTE.beige, blades = 9, bladeColor = 0x1b1d21 } = {}) {
  const g = new THREE.Group();
  const d = radius * 0.25;
  if (frame === 'square') {
    const s = radius * 2.05;
    const shape = new THREE.Shape();
    const rr = radius * 0.12;
    shape.moveTo(-s / 2 + rr, -s / 2); shape.lineTo(s / 2 - rr, -s / 2); shape.quadraticCurveTo(s / 2, -s / 2, s / 2, -s / 2 + rr);
    shape.lineTo(s / 2, s / 2 - rr); shape.quadraticCurveTo(s / 2, s / 2, s / 2 - rr, s / 2); shape.lineTo(-s / 2 + rr, s / 2);
    shape.quadraticCurveTo(-s / 2, s / 2, -s / 2, s / 2 - rr); shape.lineTo(-s / 2, -s / 2 + rr); shape.quadraticCurveTo(-s / 2, -s / 2, -s / 2 + rr, -s / 2);
    const hole = new THREE.Path(); hole.absarc(0, 0, radius * 0.97, 0, Math.PI * 2, true); shape.holes.push(hole);
    const fr = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: false, curveSegments: 40 }), M.plastic(0x111214, 0.6));
    fr.position.z = -d / 2; fr.castShadow = true; g.add(fr);
  } else {
    const fr = new THREE.Mesh(new THREE.TorusGeometry(radius * 0.99, radius * 0.05, 10, 48), M.plastic(0x111214, 0.6));
    g.add(fr);
  }
  if (ring) {
    const rgb = new THREE.Mesh(new THREE.TorusGeometry(radius * 0.95, radius * 0.022, 8, 64), M.glow(ring));
    rgb.position.z = d * 0.45; g.add(rgb);
  }
  const rotor = new THREE.Group();
  // swept blades defined in polar coordinates (hub → tip)
  const r0 = radius * 0.3, r1 = radius * 0.93, width = (Math.PI * 2 / blades) * 0.78, sweep = 0.55;
  const bladeShape = new THREE.Shape();
  const pt = (r, a) => [r * Math.cos(a), r * Math.sin(a)];
  bladeShape.moveTo(...pt(r0, 0));
  for (let i = 1; i <= 12; i++) { const t = i / 12; bladeShape.lineTo(...pt(r0 + (r1 - r0) * t, sweep * t * t)); }
  for (let i = 12; i >= 0; i--) { const t = i / 12; bladeShape.lineTo(...pt(r0 + (r1 - r0) * t, sweep * t * t + width * (0.75 + 0.25 * t))); }
  const bladeGeo = new THREE.ExtrudeGeometry(bladeShape, { depth: radius * 0.015, bevelEnabled: false, curveSegments: 4 });
  const bladeMat = mat(`blade-${bladeColor}`, () => new THREE.MeshStandardMaterial({ color: bladeColor, metalness: 0, roughness: 0.75, envMapIntensity: 0.4 }));
  for (let i = 0; i < blades; i++) {
    const b = new THREE.Mesh(bladeGeo, bladeMat);
    b.rotation.z = (i / blades) * Math.PI * 2;
    b.castShadow = true; rotor.add(b);
  }
  const hubM = cyl(radius * 0.3, radius * 0.3, d * 0.7, M.plastic(0x15171a, 0.5), 32); hubM.rotation.x = Math.PI / 2; rotor.add(hubM);
  const cap = new THREE.Mesh(new THREE.CircleGeometry(radius * 0.24, 32), mat(`cap-${hub}`, () => new THREE.MeshStandardMaterial({ color: hub, metalness: 0.7, roughness: 0.3 })));
  cap.position.z = d * 0.36; rotor.add(cap);
  g.add(rotor);
  g.userData.rotor = rotor;
  return g;
}

/** Shadow-catcher ground (renders only shadows). */
export function shadowCatcher(size = 12, opacity = 0.35) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.ShadowMaterial({ opacity }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true;
  return m;
}

export function contactShadow(w = 6, d = 6, opacity = 0.55) {
  const tex = canvasTexture(`contact-${opacity}`, 256, 256, (g) => {
    const gr = g.createRadialGradient(128, 128, 8, 128, 128, 128);
    gr.addColorStop(0, `rgba(0,0,0,${opacity})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  return m;
}

export function setShadows(obj, cast = true, receive = true) {
  obj.traverse(o => { if (o.isMesh) { o.castShadow = cast; o.receiveShadow = receive; } });
  return obj;
}

export const hex = c => (typeof c === 'string' ? new THREE.Color(c).getHex() : c);
