/**
 * TECHSTORE 3D parts — procedural, data-driven models of every product type.
 *
 * Each builder takes a product payload `p` ({name, brand, kind, compat, color})
 * and returns a THREE.Group in a canonical local frame (documented per builder).
 * `placeInCase()` positions components inside a case for the configurator and
 * for ready-made PC renders.
 *
 * Units: 1 unit = 10 cm.
 */
import * as THREE from 'three';
import { M, PALETTE, at, cyl, fan, hex, instanced, labelTexture, plane, rbox, rng, setShadows, tube } from './kit.js';

const C = p => (p && p.compat) || {};
const accentOf = (p, fallback = '#6fd39c') => {
  const c = (p && p.color) || fallback;
  return c === '#7fd1a1' ? fallback : c;
};
const has = (p, ...words) => words.some(w => ((p && p.name) || '').toLowerCase().includes(w.toLowerCase()));

/* =========================================================== motherboard
 * PCB in the YZ plane facing +x. Origin = top-rear corner of the board.
 * y goes down (negative), z goes to the front (positive).
 */
export const FORM = { 'E-ATX': [3.05, 2.77], ATX: [3.05, 2.44], mATX: [2.44, 2.44], ITX: [1.7, 1.7] };

export function boardLayout(p) {
  const ff = C(p).form_factor || 'ATX';
  const [H, D] = FORM[ff] || FORM.ATX;
  const itx = ff === 'ITX';
  const s = itx ? 1 : 1;
  return {
    ff, H, D, itx,
    socket: { y: itx ? -0.62 : -0.85, z: itx ? 0.72 : 0.95 },
    ram: { y: itx ? -0.95 : -1.0, z: itx ? 1.3 : 1.62, slots: itx ? 2 : (C(p).ram_slots || 4) },
    pcie: { y: itx ? -1.42 : -1.95, z: 0.12 },
    m2: { y: itx ? -1.18 : -1.6, z: itx ? 0.75 : 1.05 },
    atx: { y: itx ? -0.9 : -1.05, z: D - 0.08 },
    s,
  };
}

export function buildMotherboard(p) {
  const g = new THREE.Group();
  const L = boardLayout(p);
  const { H, D } = L;
  const acc = hex(accentOf(p, '#d8c3a0'));
  const pcb = rbox(0.016, H, D, M.pcb(`mb-${p?.name}`), 0.004);
  at(pcb, 0.008, -H / 2, D / 2); g.add(pcb);
  const heat = M.darkAlu(), black = M.plastic(0x0e0f11, 0.5);
  const so = L.socket;
  // VRM heatsinks (L-shape) with fin grooves
  const vrmTop = rbox(0.22, 0.34, 0.98, heat, 0.02); at(vrmTop, 0.13, so.y + 0.52, so.z - 0.05); g.add(vrmTop);
  const vrmSide = rbox(0.22, 0.98, 0.3, heat, 0.02); at(vrmSide, 0.13, so.y + 0.08, so.z - 0.62); g.add(vrmSide);
  const grooves = [];
  for (let i = 0; i < 5; i++) grooves.push([0.245, so.y + 0.4 + i * 0.055, so.z - 0.05]);
  g.add(instanced(new THREE.BoxGeometry(0.012, 0.018, 0.9), M.plastic(0x0b0c0e), grooves));
  g.add(at(rbox(0.23, 0.05, 0.98, M.glow(acc), 0.01), 0.14, so.y + 0.71, so.z - 0.05));
  // I/O shroud with brand
  const io = rbox(0.3, 1.15, 0.36, M.chassisLight(), 0.03); at(io, 0.16, -0.65, 0.18); g.add(io);
  const ioLabel = plane(1.0, 0.3, M.label({ w: 512, h: 160, bg: 'transparent', fg: '#d8c3a0', title: (p?.brand || '').toUpperCase(), key: 'io' }));
  at(ioLabel, 0.312, -0.65, 0.18, 0, Math.PI / 2, Math.PI / 2); ioLabel.scale.set(0.9, 0.9, 1); g.add(ioLabel);
  // CPU socket
  g.add(at(rbox(0.05, 0.62, 0.62, M.plastic(0x1c1e21, 0.4), 0.01), 0.035, so.y, so.z));
  g.add(at(rbox(0.03, 0.5, 0.5, M.chrome(), 0.008), 0.06, so.y, so.z));
  const lever = cyl(0.012, 0.012, 0.6, M.chrome(), 10); at(lever, 0.07, so.y, so.z + 0.34); g.add(lever);
  // capacitors around socket
  const capGeo = new THREE.CylinderGeometry(0.03, 0.03, 0.07, 14);
  const caps = [];
  for (let i = 0; i < 8; i++) caps.push([0.05, so.y + 0.36, so.z - 0.42 + i * 0.1, 0, 0, Math.PI / 2]);
  g.add(instanced(capGeo, M.chrome(), caps));
  // DIMM slots with latches
  for (let i = 0; i < L.ram.slots; i++) {
    const z = L.ram.z + i * 0.11;
    g.add(at(rbox(0.06, 1.38, 0.05, black, 0.008), 0.035, L.ram.y, z));
    g.add(at(rbox(0.08, 0.06, 0.05, M.plastic(0x2a2d31)), 0.05, L.ram.y + 0.71, z));
    g.add(at(rbox(0.08, 0.06, 0.05, M.plastic(0x2a2d31)), 0.05, L.ram.y - 0.71, z));
  }
  // PCIe slots: reinforced x16 + secondary
  const pv = L.pcie;
  g.add(at(rbox(0.07, 0.06, 0.9, M.chrome(), 0.01), 0.045, pv.y, pv.z + 0.45));
  if (!L.itx) g.add(at(rbox(0.06, 0.05, 0.9, black, 0.01), 0.035, pv.y - 0.6, pv.z + 0.45));
  // M.2 heatsinks
  const m2 = rbox(0.06, 0.26, 0.82, heat, 0.015); at(m2, 0.04, L.m2.y, L.m2.z); g.add(m2);
  g.add(at(rbox(0.062, 0.04, 0.7, M.beige(), 0.008), 0.045, L.m2.y + 0.09, L.m2.z));
  if (!L.itx) {
    const m2b = rbox(0.06, 0.26, 0.82, heat, 0.015); at(m2b, 0.04, pv.y - 0.32, 1.05); g.add(m2b);
    // chipset heatsink with accent strip
    const chip = rbox(0.12, 0.62, 0.66, M.alu('#8e8b86'), 0.03); at(chip, 0.07, -H + 0.62, D - 0.62); g.add(chip);
    g.add(at(plane(0.5, 0.16, M.label({ w: 512, h: 160, bg: 'transparent', fg: '#1b1a17', title: (p?.name || '').split(' ').slice(1, 3).join(' '), key: 'chip' })), 0.131, -H + 0.62, D - 0.62, 0, Math.PI / 2, 0));
  }
  // 24-pin and 8-pin power, SATA ports, CMOS battery
  g.add(at(rbox(0.11, 0.55, 0.1, black, 0.01), 0.06, L.atx.y, L.atx.z));
  g.add(at(rbox(0.1, 0.1, 0.22, black, 0.01), 0.055, -0.1, 0.55));
  if (!L.itx) for (let i = 0; i < 4; i++) g.add(at(rbox(0.07, 0.08, 0.12, black, 0.008), 0.04, -H + 0.25 + i * 0.12, D - 0.07));
  const bat = cyl(0.1, 0.1, 0.03, M.chrome(), 28); at(bat, 0.025, pv.y - 0.3, 0.6, 0, 0, Math.PI / 2); g.add(bat);
  // mounting holes
  const holes = [[-0.05, 0.05], [-0.05, D - 0.6], [-H + 0.05, 0.05], [-H + 0.05, D - 0.6], [-H / 2, 0.05], [-H / 2, D - 0.05]];
  g.add(instanced(new THREE.CylinderGeometry(0.035, 0.035, 0.02, 16), M.chrome(), holes.map(([y, z]) => [0.018, y, z, 0, 0, Math.PI / 2])));
  g.userData.layout = L;
  return g;
}

/* =================================================================== CPU
 * Chip in the YZ plane facing +x, centred at the origin.
 */
export function buildCPU(p) {
  const g = new THREE.Group();
  const intel = (C(p).socket || '').startsWith('LGA') || has(p, 'intel');
  const [h, d] = intel ? [0.375, 0.45] : [0.4, 0.4];
  g.add(at(rbox(0.016, h, d, M.pcb(`cpu-${p?.name}`, intel ? '#123322' : '#1a3a2a'), 0.006), 0.008, 0, 0));
  // gold pads on the back
  const pads = [];
  for (let y = -h / 2 + 0.03; y < h / 2 - 0.02; y += 0.022) for (let z = -d / 2 + 0.03; z < d / 2 - 0.02; z += 0.022) pads.push([-0.001, y, z]);
  g.add(instanced(new THREE.BoxGeometry(0.002, 0.012, 0.012), M.gold(), pads));
  // heat spreader with laser-etched text
  const ihsH = intel ? h * 0.82 : h * 0.86, ihsD = intel ? d * 0.62 : d * 0.86;
  g.add(at(rbox(0.035, ihsH, ihsD, M.alu('#d2cfc9'), 0.012), 0.035, 0, 0));
  if (intel) { g.add(at(rbox(0.02, ihsH * 0.92, d * 0.86, M.alu('#d2cfc9'), 0.01), 0.026, 0, 0)); }
  const name = (p?.name || '').replace(/^(AMD|Intel)\s+/, '');
  const lbl = plane(ihsD * 0.86, ihsH * 0.6, M.label({ w: 512, h: 360, bg: 'transparent', fg: '#4a4844', title: (p?.brand || '').toUpperCase(),
    subtitle: name, small: C(p).socket ? `${C(p).socket} · ${C(p).cores || ''}C/${C(p).threads || ''}T` : '', key: 'ihs' }));
  at(lbl, 0.0535, 0, 0, 0, Math.PI / 2, 0); g.add(lbl);
  g.add(at(new THREE.Mesh(new THREE.CircleGeometry(0.018, 3), M.gold()), 0.002, h / 2 - 0.03, -d / 2 + 0.03, 0, Math.PI / 2, 0));
  return setShadows(g);
}

/* ================================================================ cooler
 * Mounted on a CPU: origin at the CPU surface centre, extends along +x.
 * Airflow along +z. AIO: pump only; radiator via buildRadiator().
 */
export function buildCooler(p) {
  const c = C(p);
  if (c.type === 'aio') return buildPump(p);
  const g = new THREE.Group();
  const height = (c.height_mm || 155) / 100;
  const low = height < 0.8;
  const twin = has(p, 'D15', 'Pro 5', 'Peerless', 'AK620');
  const acc = accentOf(p, '#d8c3a0');
  g.add(at(rbox(0.1, 0.42, 0.42, M.copper(), 0.01), 0.05, 0, 0));
  const finMat = M.alu('#cfccc6');
  if (low) {
    const fins = [];
    for (let i = 0; i < 24; i++) fins.push([0.13 + 0.004, 0, -0.42 + i * 0.036, 0, 0, 0]);
    g.add(instanced(new THREE.BoxGeometry(0.16, 0.9, 0.012), finMat, fins));
    const f = fan(0.42, { hub: hex(acc) }); at(f, 0.3, 0, 0, 0, Math.PI / 2, 0); g.add(f); g.userData.fans = [f];
    return setShadows(g);
  }
  const stackLen = height - 0.32;
  const stacks = twin ? [-0.38, 0.38] : [0];
  const fins = [];
  const count = Math.round(stackLen / 0.022);
  for (const sz of stacks) for (let i = 0; i < count; i++) fins.push([0.3 + i * (stackLen / count), 0.05, sz, 0, 0, 0]);
  g.add(instanced(new THREE.BoxGeometry(0.008, 1.24, twin ? 0.5 : 0.55), finMat, fins));
  // heatpipes: U-shapes from the base through the stack
  const pipeMat = M.copper();
  for (let i = 0; i < (twin ? 6 : 4); i++) {
    const y = -0.25 + i * (twin ? 0.1 : 0.15);
    const z0 = twin ? -0.38 : -0.12, z1 = twin ? 0.38 : 0.12;
    g.add(tube([[height - 0.05, y, z0], [0.35, y, z0], [0.1, y, z0 * 0.4], [0.06, y, 0], [0.1, y, z1 * 0.4], [0.35, y, z1], [height - 0.05, y, z1]], 0.03, pipeMat, false, 48));
  }
  // top cover with brand
  const coverW = twin ? 1.32 : 0.6;
  g.add(at(rbox(0.04, 1.26, coverW, M.plastic(0x141518, 0.35), 0.015), height - 0.01, 0.05, 0));
  const cover = plane(coverW * 0.9, 1.1, M.label({ w: 512, h: 256, bg: 'transparent', fg: acc, title: (p?.brand || '').toUpperCase(), key: 'cool' }));
  at(cover, height + 0.012, 0.05, 0, 0, Math.PI / 2, -Math.PI / 2); g.add(cover);
  // fan(s)
  const fanZ = twin ? [0, 0.68] : [0.33];
  g.userData.fans = [];
  fanZ.forEach(z => {
    const f = fan(0.58, { hub: hex(acc), bladeColor: has(p, 'Noctua') ? 0x6b4a3a : 0x1b1d21 });
    at(f, 0.3 + stackLen / 2, 0.05, z); g.add(f); g.userData.fans.push(f);
  });
  return setShadows(g);
}

function buildPump(p) {
  const g = new THREE.Group();
  const acc = accentOf(p, '#6fd39c');
  const body = cyl(0.3, 0.32, 0.3, M.plastic(0x131417, 0.35), 48); at(body, 0.17, 0, 0, 0, 0, Math.PI / 2); g.add(body);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.29, 0.02, 10, 48), M.glow(hex(acc))); at(ring, 0.32, 0, 0, 0, Math.PI / 2, 0); g.add(ring);
  const lcd = has(p, 'LCD', 'Kraken');
  const faceMat = lcd ? M.screen(`pump-${p?.name}`, acc) : M.label({ w: 256, h: 256, bg: '#1a1c20', fg: acc, title: (p?.brand || '').toUpperCase(), align: 'center', key: 'pump' });
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.25, 48), faceMat); at(face, 0.322, 0, 0, 0, Math.PI / 2, 0); g.add(face);
  g.userData.ports = [new THREE.Vector3(0.22, 0.12, 0.3), new THREE.Vector3(0.22, -0.12, 0.3)];
  return setShadows(g);
}

/** AIO radiator: length along z, thickness along y, fans below (-y). */
export function buildRadiator(p) {
  const g = new THREE.Group();
  const len = ((C(p).radiator_mm || 360) / 100) + 0.3;
  const acc = accentOf(p, '#6fd39c');
  g.add(at(rbox(1.24, 0.27, len, M.plastic(0x15171a, 0.5), 0.02), 0, 0, 0));
  g.add(at(plane(1.12, len - 0.3, M.fins(Math.round(len * 50))), 0, -0.137, 0, Math.PI / 2, 0, 0));
  const n = Math.round((len - 0.3) / 1.2);
  g.userData.fans = [];
  for (let i = 0; i < n; i++) {
    const f = fan(0.58, { ring: hex(acc) }); at(f, 0, -0.27, -len / 2 + 0.75 + i * 1.2, Math.PI / 2, 0, 0); g.add(f); g.userData.fans.push(f);
  }
  g.userData.inlets = [new THREE.Vector3(0.4, -0.05, len / 2 - 0.05), new THREE.Vector3(0.15, -0.05, len / 2 - 0.05)];
  g.userData.len = len;
  return setShadows(g);
}

/* =================================================================== RAM
 * One DIMM: contacts at x=0, height along +x, length along y, thin along z.
 */
export function buildRAMStick(p) {
  const g = new THREE.Group();
  const acc = accentOf(p, '#6fd39c');
  const rgb = has(p, 'RGB', 'Dominator', 'Trident');
  const tall = has(p, 'Dominator', 'Trident') ? 0.46 : 0.36;
  g.add(at(rbox(0.31, 1.33, 0.012, M.pcb(`ram-${p?.name}`, '#123326'), 0.004), 0.155, 0, 0));
  const pins = [];
  for (let i = 0; i < 46; i++) pins.push([0.02, -0.62 + i * 0.027, 0.0065]);
  g.add(instanced(new THREE.BoxGeometry(0.035, 0.016, 0.002), M.gold(), pins));
  const dark = (p?.brand || '').includes('Kingston') || (p?.brand || '').includes('Corsair') ? 0x1a1b1e : 0x23262b;
  for (const side of [-1, 1]) {
    const sp = rbox(tall - 0.06, 1.33, 0.02, M.plastic(dark, 0.4), 0.01); at(sp, 0.06 + (tall - 0.06) / 2, 0, side * 0.018); g.add(sp);
    const lbl = plane(0.9, tall * 0.55, M.label({ w: 512, h: 180, bg: 'transparent', fg: '#d8c3a0',
      title: (p?.brand || '').toUpperCase(), subtitle: `${C(p).memory_type || 'DDR'}-${C(p).speed || ''}`, key: 'ram' }));
    at(lbl, 0.08 + tall * 0.42, 0, side * 0.029, 0, side > 0 ? 0 : Math.PI, side > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(lbl);
  }
  if (rgb) g.add(at(rbox(0.07, 1.3, 0.05, M.glow(hex(acc)), 0.02), tall + 0.03, 0, 0));
  else g.add(at(rbox(0.03, 1.31, 0.05, M.beige(), 0.01), tall + 0.01, 0, 0));
  return setShadows(g);
}

/* =================================================================== GPU
 * Origin at the rear end of the PCIe fingers. Length along +z, card height
 * along +x (away from the board), fans face -y.
 */
export function buildGPU(p) {
  const g = new THREE.Group();
  const c = C(p);
  const L = Math.max(1.8, (c.length_mm || 260) / 100);
  const T = L > 3.0 ? 0.65 : L > 2.4 ? 0.55 : 0.44;   // slot thickness
  const W = L > 3.0 ? 1.4 : 1.22;                     // card height
  const acc = accentOf(p, c.chipset === 'AMD' ? '#ed1c24' : '#76b900');
  const premium = has(p, 'ROG', 'Gaming X', 'MERC', 'Hellhound', 'Dominator');
  const shroudColor = has(p, 'Hellhound') ? 0x1f2a3a : has(p, 'Windforce', 'Dual') ? 0x2b2e33 : 0x141518;
  const shroud = M.plastic(shroudColor, 0.38);
  // PCB + fingers + bracket
  g.add(at(rbox(W - 0.05, 0.016, L - 0.05, M.pcb(`gpu-${p?.name}`, '#0d120f'), 0.004), W / 2, 0, L / 2));
  g.add(at(rbox(0.09, 0.016, 0.88, M.gold(), 0.002), -0.03, 0, 0.5));
  const bracket = rbox(W + 0.15, T + 0.1, 0.02, M.chrome(), 0.005); at(bracket, W / 2 - 0.05, -T / 2 + 0.05, -0.04); g.add(bracket);
  for (let i = 0; i < 3; i++) g.add(at(rbox(0.16, 0.08, 0.025, M.plastic(0x0b0c0e)), 0.25 + i * 0.3, -T / 2 + 0.05, -0.05));
  // backplate with vents and brand
  g.add(at(rbox(W, 0.025, L, M.darkAlu(), 0.01), W / 2, 0.03, L / 2));
  g.add(at(plane(W * 0.7, L * 0.4, M.label({ w: 512, h: 256, bg: 'transparent', fg: '#d8c3a0', title: (p?.brand || '').toUpperCase(),
    subtitle: c.chipset === 'AMD' ? 'RADEON' : 'GEFORCE RTX', key: 'bp' })), W / 2, 0.044, L * 0.62, -Math.PI / 2, 0, Math.PI / 2));
  // heatsink fins (visible from the edges)
  const fins = [];
  const nf = Math.round(L / 0.03);
  for (let i = 0; i < nf; i++) fins.push([W / 2, -T * 0.32, 0.08 + i * ((L - 0.16) / nf)]);
  g.add(instanced(new THREE.BoxGeometry(W * 0.96, T * 0.5, 0.006), M.alu('#bdbab4'), fins));
  // shroud: faceted frame with cut-outs for fans
  const n = L < 2.1 ? 2 : 3;
  const r = Math.min(0.52, (L - 0.2) / (n * 2.1), W * 0.42);
  const frame = rbox(W, 0.08, L, shroud, 0.03); at(frame, W / 2, -T + 0.04, L / 2); g.add(frame);
  g.add(at(rbox(0.08, T - 0.05, L, shroud, 0.03), W - 0.02, -T / 2 + 0.01, L / 2));
  g.add(at(rbox(W * 0.25, 0.09, L * 0.95, M.plastic(0x2b2f35, 0.3), 0.02), W * 0.82, -T + 0.03, L / 2));
  // top edge: brand label + RGB strip
  const edge = plane(L * 0.55, T * 0.55, M.label({ w: 768, h: 160, bg: 'transparent', fg: '#eeeae3',
    title: c.chipset === 'AMD' ? 'RADEON' : 'GEFORCE RTX', key: 'edge' }));
  at(edge, W + 0.022, -T / 2 + 0.02, L * 0.42, 0, Math.PI / 2, 0); g.add(edge);
  g.add(at(rbox(0.02, 0.05, L * (premium ? 0.85 : 0.3), M.glow(hex(acc)), 0.01), W + 0.02, -T * 0.25, premium ? L / 2 : L * 0.82));
  // power connector
  g.add(at(rbox(0.1, 0.12, 0.28, M.plastic(0x0b0c0e), 0.01), W - 0.03, 0.08, L * 0.6));
  // fans
  g.userData.fans = [];
  for (let i = 0; i < n; i++) {
    const f = fan(r, { frame: 'round', ring: premium ? hex(acc) : null, hub: PALETTE.beige });
    at(f, W / 2 - 0.02, -T - 0.01, (L / n) * (i + 0.5), Math.PI / 2, 0, 0); g.add(f); g.userData.fans.push(f);
  }
  g.userData.size = { L, T, W };
  return setShadows(g);
}

/* =================================================================== SSD
 * M.2: lies in the YZ plane facing +x, centred. SATA: 2.5" box.
 */
export function buildSSD(p) {
  const g = new THREE.Group();
  const cap = C(p).capacity_gb || 1000;
  const capTxt = cap >= 1000 ? `${cap / 1000} TB` : `${cap} GB`;
  if ((C(p).interface || 'nvme') !== 'nvme') {
    g.add(at(rbox(0.07, 0.7, 1.0, M.darkAlu(), 0.02), 0, 0, 0));
    const lbl = plane(0.9, 0.6, M.label({ w: 512, h: 340, bg: '#eeeae3', fg: '#1b1a17', title: (p?.brand || '').toUpperCase(),
      subtitle: (p?.name || '').replace(p?.brand || '', '').trim(), small: `SATA III · ${capTxt}`, accent: '#6fd39c', key: 'sata' }));
    at(lbl, 0.036, 0, 0, 0, Math.PI / 2, 0); g.add(lbl);
    return setShadows(g);
  }
  g.add(at(rbox(0.012, 0.22, 0.8, M.pcb(`ssd-${p?.name}`, '#0c0d0f'), 0.004), 0, 0, 0));
  const pins = [];
  for (let i = 0; i < 18; i++) pins.push([0.007, -0.09 + i * 0.0105, -0.385]);
  g.add(instanced(new THREE.BoxGeometry(0.002, 0.006, 0.04), M.gold(), pins));
  g.add(at(rbox(0.015, 0.16, 0.14, M.chip(), 0.004), 0.012, 0, -0.22));
  g.add(at(rbox(0.015, 0.16, 0.18, M.chip(), 0.004), 0.012, 0, 0.0));
  g.add(at(rbox(0.015, 0.16, 0.18, M.chip(), 0.004), 0.012, 0, 0.22));
  const lbl = plane(0.62, 0.2, M.label({ w: 768, h: 240, bg: '#16181b', fg: '#eeeae3', title: (p?.brand || '').toUpperCase(),
    subtitle: `${(p?.name || '').replace(p?.brand || '', '').trim()}`, accent: '#6fd39c', key: 'nvme' }));
  at(lbl, 0.021, 0, 0.0, 0, Math.PI / 2, 0); g.add(lbl);
  const notch = rbox(0.013, 0.035, 0.03, M.plastic(0x000000), 0.001); at(notch, 0, -0.03, -0.39); g.add(notch);
  return setShadows(g);
}

/* =================================================================== HDD
 * 3.5" drive lying flat, top facing +y, centred.
 */
export function buildHDD(p) {
  const g = new THREE.Group();
  g.add(at(rbox(1.02, 0.26, 1.47, M.alu('#c2bfb9'), 0.03), 0, 0, 0));
  g.add(at(rbox(0.96, 0.02, 1.41, M.alu('#d6d3cd'), 0.02), 0, 0.135, 0));
  const lbl = plane(0.8, 0.95, M.label({ w: 512, h: 600, bg: '#eeeae3', fg: '#1b1a17', title: (p?.brand || '').toUpperCase(),
    subtitle: `${(C(p).capacity_gb || 2000) / 1000} TB`, small: `${C(p).rpm || 7200} RPM · SATA 6Gb/s`, accent: (p?.brand || '').includes('WD') ? '#2a6fdb' : '#2aa36b', key: 'hdd' }));
  at(lbl, 0, 0.147, 0.15, -Math.PI / 2, 0, 0); g.add(lbl);
  const screws = [];
  for (const [x, z] of [[-0.44, -0.66], [0.44, -0.66], [-0.44, 0.66], [0.44, 0.66], [0, -0.66]]) screws.push([x, 0.146, z]);
  g.add(instanced(new THREE.CylinderGeometry(0.025, 0.025, 0.01, 12), M.chrome(), screws));
  g.add(at(rbox(0.9, 0.03, 1.2, M.pcb('hdd-pcb'), 0.01), 0, -0.14, 0));
  g.add(at(rbox(0.5, 0.12, 0.05, M.plastic(0x0b0c0e), 0.01), 0.1, -0.05, -0.75));
  return setShadows(g);
}

/* =================================================================== PSU
 * Centred box, fan on -y, modular panel on +z, label on +x.
 */
export function buildPSU(p, { fanUp = false } = {}) {
  const g = new THREE.Group();
  const fy = fanUp ? 1 : -1;
  const watt = C(p).wattage || 750;
  const len = watt >= 1000 ? 1.6 : watt >= 750 ? 1.4 : 1.25;
  const white = has(p, 'Thor');
  g.add(at(rbox(1.5, 0.86, len, white ? M.darkAlu() : M.plastic(0x141518, 0.45), 0.03), 0, 0, 0));
  const grill = new THREE.Mesh(new THREE.CircleGeometry(0.6, 48), M.mesh(0x0e0f11, 18)); at(grill, 0, fy * 0.432, 0, -fy * Math.PI / 2, 0, 0); g.add(grill);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.025, 8, 48), M.plastic(0x08090a, 0.5)); at(ring, 0, fy * 0.432, 0, Math.PI / 2, 0, 0); g.add(ring);
  const f = fan(0.54, { frame: 'round', hub: PALETTE.beige }); at(f, 0, fy * 0.36, 0, -fy * Math.PI / 2, 0, 0); g.add(f); g.userData.fans = [f];
  const rear = plane(1.4, 0.76, M.mesh(0x0e0f11, 30)); at(rear, 0, 0, -len / 2 - 0.002, 0, Math.PI, 0); g.add(rear);
  g.add(at(rbox(0.25, 0.18, 0.04, M.plastic(0x050506)), -0.45, 0.2, -len / 2 - 0.01));
  g.add(at(rbox(0.1, 0.14, 0.04, M.plastic(0x050506)), -0.45, -0.1, -len / 2 - 0.01));
  const lbl = plane(len * 0.85, 0.66, M.label({ w: 640, h: 360, bg: white ? '#1c1e22' : '#e9e6e0', fg: white ? '#eeeae3' : '#1b1a17',
    title: (p?.brand || '').toUpperCase(), subtitle: `${watt} W`, small: `80 PLUS ${C(p).efficiency || ''}`, accent: '#d8c3a0', key: 'psu' }));
  at(lbl, 0.752, 0, 0, 0, Math.PI / 2, 0); g.add(lbl);
  // modular sockets
  const socks = [];
  for (let i = 0; i < 6; i++) socks.push([-0.5 + i * 0.2, 0.15, len / 2 + 0.005]);
  for (let i = 0; i < 4; i++) socks.push([-0.3 + i * 0.2, -0.15, len / 2 + 0.005]);
  g.add(instanced(new THREE.BoxGeometry(0.15, 0.1, 0.02), M.plastic(0x050506), socks));
  return setShadows(g);
}

/* ================================================================== case
 * Origin at the bottom centre. x = width (glass on +x), y = up, z = depth
 * (front at +z). Returns userData.dims and anchors for the interior layout.
 */
export function caseDims(p) {
  const c = C(p);
  if (c.dims) return { w: c.dims[0] / 100, h: c.dims[1] / 100, d: c.dims[2] / 100 };
  const t = c.case_type || 'Mid Tower';
  if (t === 'Mini-ITX') return { w: 1.85, h: 3.6, d: 3.75 };
  if (t === 'Mini Tower') return { w: 2.1, h: 4.1, d: 4.0 };
  if (t === 'Full Tower') return { w: 2.4, h: 5.2, d: 5.0 };
  if (t === 'Dual Chamber' || has(p, 'O11', 'Y60', 'Y70', 'H9')) return { w: 2.85, h: 4.65, d: 4.65 };
  return { w: 2.3, h: 4.6, d: 4.6 };
}

/** Visual style of a case: from compat.style/finish, or guessed from the name. */
export function caseStyle(p) {
  const c = C(p);
  let style = c.style;
  if (!style) {
    if (has(p, 'North')) style = 'wood';
    else if (has(p, 'O11', 'Y60', 'Y70', 'Vision')) style = 'panoramic';
    else if (has(p, 'Silent', 'Define', 'Pure Base 500 ', 'Shadow Base')) style = 'solid';
    else style = 'mesh';
  }
  let finish = c.finish || (has(p, 'White', 'Snow') ? 'white' : 'black');
  return { style, finish };
}

const FINISH = {
  black: { body: 0x17191c, inner: 0x111214, mesh: 0x1a1c1f, trim: 0x0a0b0c },
  white: { body: 0xe9e8e4, inner: 0xdedcd7, mesh: 0xd9d7d2, trim: 0xc9c7c2 },
  gray: { body: 0x5a5e64, inner: 0x2a2d31, mesh: 0x4a4e54, trim: 0x2f3236 },
};

export function buildCase(p, { lights = true } = {}) {
  const g = new THREE.Group();
  const dims = caseDims(p);
  const { w, h, d } = dims;
  const { style, finish } = caseStyle(p);
  const F = FINISH[finish] || FINISH.black;
  const body = M.plastic(F.body, finish === 'white' ? 0.45 : 0.6);
  body.metalness = 0.35;
  const inner = M.plastic(F.inner, 0.7);
  const trim = M.plastic(F.trim, 0.5);
  const acc = hex(accentOf(p, '#d8c3a0'));
  const t = 0.05;
  const panoramic = style === 'panoramic';
  // shell
  g.add(at(rbox(t, h, d, body, 0.02), -w / 2 + t / 2, h / 2, 0));                 // motherboard tray / back panel
  g.add(at(rbox(w, t, d, body, 0.025), 0, h - t / 2, 0));                         // top
  g.add(at(rbox(w, t, d, body, 0.025), 0, t / 2, 0));                             // bottom
  g.add(at(rbox(w, h, t, body, 0.02), 0, h / 2, -d / 2 + t / 2));                 // rear
  if (!panoramic) g.add(at(rbox(0.06, h - 0.02, 0.06, body, 0.02), w / 2 - 0.03, h / 2, d / 2 - 0.03)); // B-pillar
  // top dust filter with magnetic frame
  const topMesh = plane(w * 0.72, d * 0.74, M.mesh(F.trim, 44)); at(topMesh, 0, h + 0.002, -0.1, -Math.PI / 2, 0, 0); g.add(topMesh);
  // cable-management cut-outs with rubber grommets (next to the board's front edge)
  const grommet = M.rubber();
  for (let i = 0; i < 3; i++) {
    const gy = h - 0.9 - i * 0.95;
    g.add(at(rbox(0.012, 0.62, 0.17, M.plastic(0x050506, 0.9), 0.06), -w / 2 + t + 0.004, gy, d / 2 - 0.62));
    g.add(at(rbox(0.02, 0.66, 0.21, grommet, 0.08), -w / 2 + t + 0.002, gy, d / 2 - 0.62));
  }
  // rear: IO cut-out, exhaust mesh, PCIe slot covers with vents, PSU opening
  g.add(at(rbox(0.5, 0.75, 0.01, M.plastic(0x08090a), 0.01), -w / 2 + 0.42, h - 0.75, -d / 2 - 0.003));
  const rearMesh = plane(1.15, 1.15, M.mesh(F.trim, 22)); at(rearMesh, 0.25, h - 0.95, -d / 2 - 0.004, 0, Math.PI, 0); g.add(rearMesh);
  const slots = h > 4 ? 7 : 2;
  for (let i = 0; i < slots; i++) {
    g.add(at(rbox(0.95, 0.12, 0.012, trim, 0.004), -0.15, h - 2.05 - i * 0.2, -d / 2 - 0.006));
    g.add(at(plane(0.7, 0.06, M.mesh(0x050506, 30)), -0.15, h - 2.05 - i * 0.2, -d / 2 - 0.013, 0, Math.PI, 0));
  }
  g.add(at(rbox(1.45, 0.82, 0.01, M.plastic(0x050506), 0.02), -0.05, 0.5, -d / 2 - 0.004));
  // ---- front panel
  const front = new THREE.Group();
  if (style === 'wood') {
    const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.68, metalness: 0 });
    const n = 9;
    for (let i = 0; i < n; i++) front.add(at(rbox(0.16, h * 0.84, 0.09, wood, 0.035), -w / 2 + 0.25 + i * (w - 0.5) / (n - 1), h / 2, d / 2 + 0.07));
    front.add(at(rbox(w, h, 0.04, M.mesh(F.mesh, 34), 0.01), 0, h / 2, d / 2));
  } else if (panoramic) {
    front.add(at(rbox(w - 0.04, h - 0.1, 0.02, M.glass(), 0.01), 0, h / 2, d / 2 - 0.01));
    front.add(at(rbox(w, 0.22, 0.08, body, 0.03), 0, h - 0.11, d / 2 - 0.02));
    front.add(at(rbox(w, 0.08, 0.08, body, 0.03), 0, 0.06, d / 2 - 0.02));
  } else if (style === 'solid') {
    front.add(at(rbox(w, h, 0.07, M.alu(finish === 'white' ? '#e6e4df' : '#3a3d42'), 0.04), 0, h / 2, d / 2));
    front.add(at(rbox(0.06, h - 0.2, 0.08, M.mesh(F.trim, 20), 0.01), -w / 2 + 0.05, h / 2, d / 2));
    front.add(at(rbox(0.06, h - 0.2, 0.08, M.mesh(F.trim, 20), 0.01), w / 2 - 0.05, h / 2, d / 2));
  } else {
    front.add(at(rbox(w, h, 0.06, M.mesh(F.mesh, 52), 0.045), 0, h / 2, d / 2));
    front.add(at(rbox(w, h, 0.02, M.plastic(F.trim, 0.6), 0.02), 0, h / 2, d / 2 - 0.05));
  }
  const strip = rbox(0.035, h * 0.78, 0.02, M.glow(acc), 0.01); strip.userData.accent = true;
  at(strip, w / 2 - 0.12, h / 2, d / 2 + (style === 'wood' ? 0.12 : 0.045)); if (!panoramic) front.add(strip);
  g.add(front);
  // front IO on the top: power button with LED ring, USB-A ×2, USB-C, audio
  const io = new THREE.Group();
  io.add(at(cyl(0.055, 0.055, 0.02, M.chrome(), 32), 0, 0, 0));
  const led = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.008, 8, 32), M.glow(acc)); led.rotation.x = Math.PI / 2; led.userData.accent = true; io.add(led);
  io.add(at(rbox(0.13, 0.014, 0.05, M.plastic(0x050506), 0.004), -0.25, 0, 0));
  io.add(at(rbox(0.13, 0.014, 0.05, M.plastic(0x050506), 0.004), -0.43, 0, 0));
  io.add(at(rbox(0.09, 0.014, 0.035, M.plastic(0x050506), 0.012), -0.59, 0, 0));
  io.add(at(cyl(0.018, 0.018, 0.014, M.plastic(0x050506), 16), -0.71, 0, 0));
  io.position.set(w * 0.3, h + 0.008, d / 2 - 0.25); g.add(io);
  // PSU shroud: perforated top, logo, cable pass-through
  const shroudMat = M.plastic(F.inner === 0x111214 ? 0x1d2024 : F.inner, 0.6);
  g.add(at(rbox(w - 0.1, 0.04, d - 1.75, shroudMat, 0.01), 0, 0.98, 0.82));
  g.add(at(plane(w * 0.5, 0.6, M.mesh(0x050506, 18)), 0, 1.002, d / 2 - 0.6, -Math.PI / 2, 0, 0));
  g.add(at(rbox(w - 0.1, 0.95, 0.04, shroudMat, 0.01), 0, 0.5, -0.06));
  const logo = plane(1.2, 0.3, M.label({ w: 512, h: 128, bg: 'transparent', fg: finish === 'white' ? '#2a2c30' : '#d8c3a0', title: (p?.brand || 'TECHSTORE').toUpperCase(), key: 'shroud' }));
  at(logo, w / 2 - 0.06, 0.55, 1.2, 0, Math.PI / 2, 0); g.add(logo);
  // inner surfaces (slightly darker for depth)
  g.add(at(rbox(0.01, h - 0.2, d - 0.3, inner, 0.0), -w / 2 + t + 0.006, h / 2, -0.05));
  // feet
  for (const [x, z] of [[-w / 2 + 0.3, -d / 2 + 0.4], [w / 2 - 0.3, -d / 2 + 0.4], [-w / 2 + 0.3, d / 2 - 0.4], [w / 2 - 0.3, d / 2 - 0.4]])
    g.add(at(cyl(0.16, 0.18, 0.1, M.rubber(), 24), x, -0.05, z));
  // fans: front intake (or side intake for panoramic cases) + rear exhaust
  g.userData.fans = [];
  const ring = finish === 'white' ? 0xf2f0ec : PALETTE.green;
  // fit as many 120 mm intake fans as the front height allows (above the PSU shroud)
  const nFans = Math.max(1, Math.min(3, Math.floor((h - 1.15) / 1.18)));
  const fanSet = Array.from({ length: nFans }, (_, i) => h - 0.72 - i * 1.18);
  const blade = finish === 'white' ? 0xe6e4df : 0x1b1d21;
  if (panoramic) {
    // bottom intake on top of the PSU shroud (no front fans behind the glass)
    [0.45, 1.6].forEach(z => { const f = fan(0.55, { ring, bladeColor: blade }); at(f, 0.15, 1.13, z, -Math.PI / 2, 0, 0); g.add(f); g.userData.fans.push(f); });
  } else {
    fanSet.forEach(y => { const f = fan(0.55, { ring, bladeColor: blade }); at(f, 0, y, d / 2 - 0.16); g.add(f); g.userData.fans.push(f); });
  }
  const rf = fan(0.55, { ring: hex(acc), bladeColor: finish === 'white' ? 0xe6e4df : 0x1b1d21 }); at(rf, 0.25, h - 0.95, -d / 2 + 0.16); g.add(rf); g.userData.fans.push(rf);
  if (lights) {
    // coloured light spilling from the RGB fans gives the interior depth
    const l1 = new THREE.PointLight(ring, 2.2, 3.2, 1.8); l1.position.set(0, h * 0.5, d / 2 - 0.6); g.add(l1);
    const l2 = new THREE.PointLight(acc, 1.6, 2.6, 1.8); l2.position.set(0.2, h - 0.95, -d / 2 + 0.6); g.add(l2);
  }
  // tempered glass side panel (+x) with thumb screws
  const glass = new THREE.Group();
  glass.add(rbox(0.02, h - 0.04, d - 0.04, M.glass(), 0.015));
  if (!panoramic) for (const y of [h / 2 - 0.03, -h / 2 + 0.03]) glass.add(at(rbox(0.025, 0.06, d - 0.04, M.plastic(0x050506), 0.01), 0, y, 0));
  for (const [y, z] of [[h / 2 - 0.12, -d / 2 + 0.12], [-h / 2 + 0.12, -d / 2 + 0.12]]) glass.add(at(cyl(0.03, 0.03, 0.03, M.chrome(), 16), 0.02, y, z, 0, 0, Math.PI / 2));
  glass.position.set(w / 2, h / 2, 0);
  g.add(glass);
  g.userData.glass = glass;
  g.userData.front = front;
  g.userData.dims = dims;
  g.userData.finish = finish;
  return setShadows(g);
}

/** Walnut texture for wooden front panels. */
function woodTexture() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 1024;
  const x = c.getContext('2d');
  const r = rng('walnut');
  x.fillStyle = '#6b4a33'; x.fillRect(0, 0, 256, 1024);
  for (let i = 0; i < 90; i++) {
    x.strokeStyle = `rgba(${r() > 0.5 ? '40,24,14' : '140,100,70'},${0.15 + r() * 0.25})`;
    x.lineWidth = 1 + r() * 3;
    const x0 = r() * 256; x.beginPath(); x.moveTo(x0, 0);
    for (let y = 0; y <= 1024; y += 64) x.lineTo(x0 + Math.sin(y / 120 + i) * (4 + r() * 8), y);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* ======================================================= in-case layout */
export function caseLayout(caseP, boardP) {
  const dims = caseDims(caseP);
  const board = boardLayout(boardP);
  // Mini-ITX cases only take ITX boards; keep the layout inside the case.
  const origin = new THREE.Vector3(-dims.w / 2 + 0.1, dims.h - 0.28, -dims.d / 2 + 0.18);
  return { dims, board, origin };
}

/** Board-local (y,z) → case coordinates. */
export function boardPoint(layout, y, z, x = 0) {
  return new THREE.Vector3(layout.origin.x + x, layout.origin.y + y, layout.origin.z + z);
}

/**
 * Build and position one component inside the case.
 * Returns a Group positioned in case coordinates, with userData.center
 * (case coords) and userData.explode (offset for the exploded view).
 */
export function placeInCase(slot, p, ctx) {
  const { layout, ramQty = 1, data = {} } = ctx;
  const B = layout.board, O = layout.origin, dims = layout.dims;
  const wrap = new THREE.Group();
  let center = new THREE.Vector3(), explode = new THREE.Vector3();
  const fans = [];
  const add = (obj) => { wrap.add(obj); if (obj.userData.fans) fans.push(...obj.userData.fans); return obj; };
  switch (slot) {
    case 'motherboard': {
      const m = add(buildMotherboard(p)); m.position.copy(O);
      center = boardPoint(layout, -B.H / 2, B.D / 2); explode.set(-0.9, 0, 0); break;
    }
    case 'cpu': {
      const m = add(buildCPU(p)); m.position.copy(boardPoint(layout, B.socket.y, B.socket.z, 0.07));
      center.copy(m.position); explode.set(1.8, 0.7, 0); break;
    }
    case 'cooler': {
      const c = C(p);
      const base = boardPoint(layout, B.socket.y, B.socket.z, 0.12);
      if (c.type === 'aio') {
        const pump = add(buildPump(p)); pump.position.copy(base);
        const rad = add(buildRadiator(p));
        const radLen = rad.userData.len;
        const rz = Math.min(0.2, dims.d / 2 - radLen / 2 - 0.2);
        rad.position.set(0.25, dims.h - 0.3, rz);
        const tubeMat = M.plastic(0x0c0d0f, 0.8);
        pump.userData.ports.forEach((pt, i) => {
          const a = pt.clone().add(base), b = rad.userData.inlets[i].clone().add(rad.position);
          wrap.add(tube([[a.x, a.y, a.z], [a.x + 0.25, a.y + 0.2, a.z + 0.35], [b.x, b.y - 0.5, b.z - 0.1], [b.x, b.y, b.z]], 0.05, tubeMat));
        });
        center.copy(base).add(new THREE.Vector3(0.3, 0.6, 0)); explode.set(0.8, 1.6, 0);
      } else {
        const m = add(buildCooler(p)); m.position.copy(base);
        center.copy(base).add(new THREE.Vector3(0.8, 0, 0)); explode.set(2.0, 0.4, 0.3);
      }
      break;
    }
    case 'ram': {
      const kit = (C(p).modules || 2) * ramQty;
      const n = Math.min(kit, B.ram.slots);
      const order = B.ram.slots >= 4 ? [1, 3, 0, 2] : [0, 1];
      for (let i = 0; i < n; i++) {
        const s = add(buildRAMStick(p)); s.position.copy(boardPoint(layout, B.ram.y, B.ram.z + order[i] * 0.11, 0.06));
      }
      center = boardPoint(layout, B.ram.y, B.ram.z + 0.15, 0.3); explode.set(1.5, 1.2, 0.2); break;
    }
    case 'gpu': {
      const m = add(buildGPU(p));
      const pv = boardPoint(layout, B.pcie.y, B.pcie.z, 0.08);
      m.position.set(pv.x, pv.y - 0.05, -dims.d / 2 + 0.22);
      const { L, T, W } = m.userData.size;
      center.set(pv.x + W / 2, pv.y - T / 2, -dims.d / 2 + 0.22 + L / 2); explode.set(1.9, -0.3, 0.4); break;
    }
    case 'ssd': {
      const m = add(buildSSD(p));
      if ((C(p).interface || 'nvme') === 'nvme') {
        m.position.copy(boardPoint(layout, B.m2.y, B.m2.z, 0.05));
        if (data.motherboard) m.visible = true;
      } else {
        m.rotation.z = Math.PI / 2; m.position.set(0.35, 1.04, 1.45);
      }
      center.copy(m.position); explode.set(1.6, 0.2, 0.8); break;
    }
    case 'psu': {
      const m = add(buildPSU(p));
      const len = (C(p).wattage || 750) >= 1000 ? 1.6 : (C(p).wattage || 750) >= 750 ? 1.4 : 1.25;
      m.position.set(-0.05, 0.5, -dims.d / 2 + 0.1 + len / 2);
      center.copy(m.position); explode.set(1.5, -1.0, 0);
      if (data.motherboard) {
        const sleeve = M.sleeve();
        const to = boardPoint(layout, B.atx.y, B.atx.z + 0.04, 0.12);
        wrap.add(tube([[0.2, 0.92, m.position.z + len / 2 - 0.1], [0.3, 1.2, dims.d / 2 - 0.9], [0.1, to.y - 0.6, to.z + 0.15], [to.x + 0.1, to.y, to.z + 0.05]], 0.1, sleeve));
      }
      if (data.gpu) {
        const gp = boardPoint(layout, B.pcie.y, B.pcie.z, 0);
        const gl = Math.max(1.8, (C(data.gpu).length_mm || 260) / 100);
        const gx = gp.x + 1.15, gz = -dims.d / 2 + 0.22 + gl * 0.6;
        wrap.add(tube([[0.45, 0.92, m.position.z + len / 2 - 0.1], [0.7, 1.4, gz + 0.3], [gx, gp.y + 0.3, gz]], 0.055, M.sleeve(0xffffff, 6)));
      }
      break;
    }
    default: return null;
  }
  wrap.userData.center = center;
  wrap.userData.explode = explode;
  wrap.userData.fans = fans;
  return wrap;
}

/* =============================================================== monitor
 * Stands on y=0, screen faces +z.
 */
export function buildMonitor(p) {
  const g = new THREE.Group();
  const c = C(p);
  const diag = parseFloat(String(c.diagonal || '27').replace(',', '.')) || 27;
  const [rw, rh] = String(c.resolution || '2560×1440').split(/[×x]/).map(Number);
  const aspect = rw && rh ? rw / rh : 16 / 9;
  const diagU = diag * 0.254;                        // inches → units
  const sh = diagU / Math.sqrt(1 + aspect * aspect), sw = sh * aspect;
  const curved = aspect > 2;
  const bez = 0.06, depth = 0.12;
  const scrMat = M.screen(`mon-${p?.name}`, accentOf(p, '#6fd39c'));
  const baseY = 1.1 + sh / 2;
  if (curved) {
    const R = sw * 0.9, theta = sw / R;
    const back = new THREE.Mesh(new THREE.CylinderGeometry(R + depth, R + depth, sh + bez * 2, 64, 1, true, Math.PI - theta / 2 - 0.02, theta + 0.04), M.plastic(0x16181b, 0.45));
    back.material.side = THREE.DoubleSide;
    const scr = new THREE.Mesh(new THREE.CylinderGeometry(R, R, sh, 64, 1, true, Math.PI - theta / 2, theta), scrMat);
    scr.material.side = THREE.BackSide;
    [back, scr].forEach(m => { m.position.set(0, baseY, R); g.add(m); });
    // inside of cylinder must show texture flipped -> rotate
    scr.scale.x = -1;
  } else {
    g.add(at(rbox(sw + bez * 2, sh + bez * 2, depth, M.plastic(0x101113, 0.4), 0.02), 0, baseY, 0));
    g.add(at(plane(sw, sh, scrMat), 0, baseY, depth / 2 + 0.002));
    g.add(at(rbox(sw * 0.5, sh * 0.6, 0.2, M.plastic(0x16181b, 0.5), 0.08), 0, baseY, -0.14));
  }
  // chin brand
  g.add(at(plane(0.8, 0.05, M.label({ w: 512, h: 64, bg: 'transparent', fg: '#8d897f', title: (p?.brand || '').toUpperCase(), align: 'center', key: 'chin' })), 0, baseY - sh / 2 - bez * 0.5, depth / 2 + 0.003));
  // stand
  const pro = has(p, 'UltraSharp', 'Odyssey', 'UltraGear');
  g.add(at(rbox(0.32, baseY - 0.05, 0.12, pro ? M.alu('#b9b6b0') : M.plastic(0x1b1d21, 0.4), 0.04), 0, (baseY - 0.05) / 2, -0.28));
  g.add(at(rbox(pro ? 1.6 : 1.9, 0.06, 1.05, pro ? M.alu('#b9b6b0') : M.plastic(0x1b1d21, 0.4), 0.03), 0, 0.03, -0.1));
  g.userData.size = { w: sw, h: baseY + sh / 2 };
  return setShadows(g);
}

/* ============================================================== keyboard
 * Lies on y=0, keys facing +y, front edge at +z.
 */
export function buildKeyboard(p) {
  const g = new THREE.Group();
  const c = C(p);
  const full = String(c.layout || '').toLowerCase().includes('full') || has(p, 'BlackWidow', 'MX Keys');
  const low = (c.switch_type || '').toLowerCase().includes('scissor') || has(p, 'MX Keys');
  const gaming = !low;
  const compact = /60|65|75/.test(String(c.layout || ''));
  const sixty = String(c.layout || '').includes('60');
  const u = 0.19, cols = full ? 22.5 : compact ? 15.4 : 18.2, rows = sixty ? 5 : 6;
  const W = cols * u + 0.3, D = rows * u + 0.35;
  const caseMat = low ? M.darkAlu() : M.plastic(0x141518, 0.5);
  const base = rbox(W, low ? 0.12 : 0.32, D, caseMat, 0.06); at(base, 0, low ? 0.06 : 0.16, 0); base.rotation.x = low ? 0 : 0.05; g.add(base);
  const keyGeo = low ? new THREE.BoxGeometry(u * 0.9, 0.04, u * 0.9) : new THREE.BoxGeometry(u * 0.86, 0.11, u * 0.86);
  const keyMat = M.plastic(low ? 0x25272b : 0x1c1e22, 0.6);
  const accMat = M.plastic(hex(accentOf(p, '#d8c3a0')), 0.5);
  const keys = [], accents = [];
  const yTop = low ? 0.15 : 0.38;
  const z0 = -D / 2 + 0.25;
  const rowsDef = [
    [1, 0.5, 1, 1, 1, 1, 0.5, 1, 1, 1, 1, 0.5, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2],
    [1.5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5],
    [1.75, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2.25],
    [2.25, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2.75],
    [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25],
  ];
  (sixty ? rowsDef.slice(1) : rowsDef).forEach((row, r0) => {
    const r = sixty ? r0 + 1 : r0;
    const zr = sixty ? r0 : r;
    let x = -W / 2 + 0.15;
    row.forEach((w, i) => {
      if (r === 0 && (i === 1 || i === 6 || i === 11)) { x += w * u; return; }
      const t = [x + (w * u) / 2, yTop, z0 + zr * u + (r > 0 && !sixty ? u * 0.25 : 0), 0, 0, 0, w, 1, 1];
      (r === 0 && i === 0) || (r === 1 && w === 2) ? accents.push(t) : keys.push(t);
      x += w * u;
    });
    if (cols > 15.5 && !compact) {
      // navigation cluster
      const nx = -W / 2 + 0.15 + 15.4 * u;
      if (r === 0 || r === 1 || r === 2) for (let k = 0; k < 3; k++) keys.push([nx + k * u + u / 2, yTop, z0 + r * u + (r > 0 ? u * 0.25 : 0)]);
      if (r === 4) keys.push([nx + u + u / 2, yTop, z0 + r * u + u * 0.25]);
      if (r === 5) for (let k = 0; k < 3; k++) keys.push([nx + k * u + u / 2, yTop, z0 + r * u + u * 0.25]);
    }
    if (full && r > 0) for (let k = 0; k < 4; k++) keys.push([-W / 2 + 0.15 + 18.7 * u + k * u + u / 2, yTop, z0 + r * u + u * 0.25]);
  });
  g.add(instanced(keyGeo, keyMat, keys));
  g.add(instanced(keyGeo, accMat, accents));
  if (gaming) {
    const col = hex(accentOf(p, '#6fd39c'));
    const soft = new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.45, roughness: 0.6 });
    const glow = rbox(W - 0.24, 0.015, D - 0.3, soft, 0.01); at(glow, 0, yTop - 0.075, 0.02); g.add(glow);
  }
  g.add(at(plane(0.8, 0.07, M.label({ w: 512, h: 64, bg: 'transparent', fg: '#8d897f', title: (p?.brand || '').toUpperCase(), key: 'kb' })), W / 2 - 0.6, yTop - 0.05, D / 2 + 0.003));
  return setShadows(g);
}

/* ================================================================= mouse
 * Rests on y=0, nose at +z.
 */
export function buildMouse(p) {
  const g = new THREE.Group();
  const ergo = has(p, 'MX Master', 'DeathAdder');
  const shell = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), M.plastic(has(p, 'MX Master') ? 0x2a2c30 : 0x131417, 0.35));
  shell.scale.set(0.3, 0.18, 0.62); shell.position.set(0, 0.11, 0); shell.rotation.x = -0.08; if (ergo) shell.rotation.z = -0.12; g.add(shell);
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.08, 48), M.plastic(0x0d0e10, 0.6)); skirt.scale.set(0.33, 1, 0.63); skirt.position.y = 0.05; g.add(skirt);
    const wheel = cyl(0.03, 0.03, 0.026, M.rubber(), 24); at(wheel, 0, 0.278, 0.27, 0, 0, Math.PI / 2); g.add(wheel);
  if (has(p, 'MX Master')) { const thumb = new THREE.Mesh(new THREE.SphereGeometry(0.14, 24, 16), M.plastic(0x2a2c30, 0.4)); thumb.scale.set(1, 0.6, 1.6); thumb.position.set(-0.3, 0.1, 0); g.add(thumb); }
  if (!has(p, 'MX Master', 'Superlight')) g.add(at(new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.01, 8, 48, Math.PI), M.glow(hex(accentOf(p, '#6fd39c')))), 0, 0.17, -0.2, -Math.PI / 2 + 0.4, 0, Math.PI));
  g.add(at(plane(0.3, 0.07, M.label({ w: 256, h: 64, bg: 'transparent', fg: '#8d897f', title: (p?.brand || '').toUpperCase(), align: 'center', key: 'mouse' })), 0, 0.305, -0.25, -Math.PI / 2 + 0.35, 0, 0));
  return setShadows(g);
}

/* ================================================================ laptop
 * Base on y=0, hinge at z=-depth/2, screen facing +z.
 */
function laptopStyle(p) {
  const b = (p?.brand || '').toLowerCase();
  if (b === 'apple') return { body: M.alu(has(p, 'Midnight') ? '#2c3340' : '#c9ccd1'), key: 0x18191c, deck: M.alu('#c9ccd1'), thin: true };
  if (has(p, 'ThinkPad')) return { body: M.plastic(0x18191b, 0.7), key: 0x0e0f10, deck: M.plastic(0x18191b, 0.7), trackpoint: true };
  if (p?.kind === 'gaming_laptop' || has(p, 'ROG', 'Legion', 'TUF', 'Nitro', 'Katana', 'Predator', 'Omen', 'Victus')) return { body: M.plastic(0x1a1c20, 0.45), key: 0x101113, deck: M.darkAlu(), gaming: true };
  if (b === 'hp') return { body: M.alu('#b8b6b2'), key: 0x1a1b1d, deck: M.alu('#c4c2be') };
  if (b === 'asus') return { body: M.alu('#8b98a8'), key: 0x1d2025, deck: M.alu('#97a2b0') };
  return { body: M.alu('#a9aeb5'), key: 0x1b1c1f, deck: M.alu('#b4b8be') };
}

export function buildLaptop(p) {
  const g = new THREE.Group();
  const c = C(p);
  const sizeIn = parseFloat(String(c.screen || '15.6').replace(',', '.')) || 15.6;
  const st = laptopStyle(p);
  const sw = sizeIn * 0.254 * 0.872, sh = sw / 1.6 * (sizeIn < 15 && !has(p, 'MacBook') ? 1.0 : 0.94);
  const W = sw + 0.24, D = sh + 0.5, T = st.thin ? 0.12 : st.gaming ? 0.24 : 0.17;
  const base = rbox(W, T, D, st.body, 0.05); at(base, 0, T / 2, 0); g.add(base);
  const deck = rbox(W - 0.04, 0.01, D - 0.04, st.deck, 0.0); at(deck, 0, T + 0.004, 0); g.add(deck);
  // keyboard
  const u = Math.min(0.18, (W - 0.6) / 15.5);
  const keys = [];
  const kz0 = -D / 2 + 0.22;
  for (let r = 0; r < 6; r++) for (let k = 0; k < 15; k++) keys.push([-7 * u + k * u, T + 0.015, kz0 + r * u * 0.92, 0, 0, 0, r === 5 && k > 4 && k < 10 ? 1 : 1, 1, r === 0 ? 0.6 : 1]);
  g.add(instanced(new THREE.BoxGeometry(u * 0.86, 0.015, u * 0.8), M.plastic(st.key, 0.55), keys));
  if (st.gaming) g.add(at(rbox(15 * u, 0.002, 6 * u * 0.92, M.glow(hex(accentOf(p, '#ff4d4d'))), 0.0), -0.5 * u, T + 0.0105, kz0 + 2.3 * u));
  if (st.trackpoint) g.add(at(cyl(0.02, 0.02, 0.025, M.plastic(0xd2272c, 0.6)), 0, T + 0.02, kz0 + 3.3 * u));
  // trackpad
  g.add(at(rbox(sw * 0.38, 0.004, D * 0.26, M.plastic(st.thin ? 0xb9bcc1 : 0x2a2c30, 0.3), 0.0), 0, T + 0.011, D / 2 - D * 0.18));
  if (st.gaming) {
    const vents = [];
    for (let i = 0; i < 18; i++) vents.push([-W / 2 + 0.3 + i * 0.05, T * 0.5, -D / 2 - 0.002]);
    g.add(instanced(new THREE.BoxGeometry(0.025, T * 0.5, 0.01), M.plastic(0x050506), vents));
    g.add(at(rbox(W * 0.7, 0.02, 0.03, M.glow(hex(accentOf(p, '#ff4d4d'))), 0.01), 0, T * 0.5, D / 2 + 0.01));
  }
  // lid
  const lid = new THREE.Group();
  const lidT = st.thin ? 0.06 : 0.09;
  lid.add(at(rbox(W, sh + 0.3, lidT, st.body, 0.04), 0, (sh + 0.3) / 2, 0));
  lid.add(at(rbox(W - 0.04, sh + 0.26, 0.004, M.plastic(0x050506, 0.2), 0.03), 0, (sh + 0.3) / 2, lidT / 2 + 0.001));
  lid.add(at(plane(sw, sh, M.screen(`lap-${p?.name}`, accentOf(p, '#7aa7ff'))), 0, (sh + 0.3) / 2 + 0.03, lidT / 2 + 0.004));
  lid.add(at(plane(0.7, 0.06, M.label({ w: 512, h: 64, bg: 'transparent', fg: '#8d897f', title: (p?.brand || '').toUpperCase(), align: 'center', key: 'lap' })), 0, 0.07, lidT / 2 + 0.005));
  if (st.gaming) lid.add(at(plane(0.5, 0.5, M.label({ w: 256, h: 256, bg: 'transparent', fg: accentOf(p, '#ff4d4d'), title: '◆', align: 'center', key: 'lid' })), 0, (sh + 0.3) / 2, -lidT / 2 - 0.004, 0, Math.PI, 0));
  lid.position.set(0, T, -D / 2 + 0.03);
  lid.rotation.x = -0.32;
  g.add(lid);
  g.add(at(cyl(0.05, 0.05, W * 0.7, st.body, 16), 0, T, -D / 2 + 0.03, 0, 0, Math.PI / 2));
  return setShadows(g);
}

/* ============================================================ ready PCs */
const SYSTEM_PRESETS = {
  default: { gpu: 300, cooler: 'air', board: 'ATX', ram: 2 },
};

/** A complete PC (case + parts) for ready-made systems. */
export function buildDesktop(p) {
  const g = new THREE.Group();
  const c = C(p);
  const office = p?.kind === 'office_pc';
  const work = p?.kind === 'workstation';
  const gpuName = String(c.gpu_model || '');
  const big = /4080|4090|4070 Ti|A2000/.test(gpuName);
  const caseP = { name: work ? 'Workstation Tower' : office ? 'Office mini' : 'TECHSTORE Mid Tower', brand: p?.brand || 'TECHSTORE',
    compat: { case_type: office ? 'Mini Tower' : 'Mid Tower' }, color: office ? '#d8c3a0' : accentOf(p, '#6fd39c') };
  const caseG = buildCase(caseP);
  g.add(caseG);
  const boardP = { name: `${p?.brand} board`, brand: p?.brand, compat: { form_factor: office ? 'mATX' : 'ATX', ram_slots: 4 }, color: '#d8c3a0' };
  const layout = caseLayout(caseP, boardP);
  const data = { motherboard: boardP };
  const parts = {
    motherboard: boardP,
    cpu: { name: c.cpu_model || 'CPU', brand: /Intel/.test(String(p?.name) + gpuName) ? 'Intel' : 'AMD', compat: {} },
    ram: { name: 'RGB memory', brand: p?.brand, compat: { modules: (c.ram_gb || 16) >= 64 ? 4 : 2, memory_type: 'DDR5' }, color: accentOf(p, '#6fd39c') },
    ssd: { name: 'NVMe', brand: p?.brand, compat: { interface: 'nvme' } },
    psu: { name: 'PSU', brand: p?.brand, compat: { wattage: big ? 1000 : 750, efficiency: 'Gold' } },
    cooler: big || work ? { name: 'AIO', brand: p?.brand, compat: { type: 'aio', radiator_mm: 360 }, color: accentOf(p, '#6fd39c') }
      : { name: 'Tower', brand: p?.brand, compat: { type: 'air', height_mm: 155 }, color: '#d8c3a0' },
  };
  if (!office || /RTX|Radeon|A\d000/.test(gpuName)) {
    parts.gpu = { name: gpuName, brand: p?.brand, compat: { length_mm: big ? 330 : 280, chipset: /Radeon/.test(gpuName) ? 'AMD' : 'NVIDIA' }, color: accentOf(p, '#6fd39c') };
    data.gpu = parts.gpu;
  }
  for (const [slot, part] of Object.entries(parts)) {
    const placed = placeInCase(slot, part, { layout, data });
    if (placed) g.add(placed);
  }
  // ready PCs are photographed with the glass on
  void SYSTEM_PRESETS;
  return g;
}

/* ================================================================ router */
export function buildProduct(p) {
  switch (p.kind) {
    case 'cpu': return buildCPU(p);
    case 'gpu': return buildGPU(p);
    case 'motherboard': return buildMotherboard(p);
    case 'ram': {
      const g = new THREE.Group();
      const n = Math.min(C(p).modules || 2, 4);
      for (let i = 0; i < n; i++) { const s = buildRAMStick(p); s.position.z = (i - (n - 1) / 2) * 0.22; g.add(s); }
      return g;
    }
    case 'ssd': return buildSSD(p);
    case 'hdd': return buildHDD(p);
    case 'psu': return buildPSU(p, { fanUp: true });
    case 'case': return buildCase(p);
    case 'cooler': {
      if (C(p).type !== 'aio') return buildCooler(p);
      const g = new THREE.Group();
      const rad = buildRadiator(p); const len = rad.userData.len;
      rad.rotation.x = -Math.PI / 2; rad.position.set(0, len / 2 + 0.02, 0); g.add(rad);
      const pump = buildPump(p); pump.rotation.y = -Math.PI / 2; pump.position.set(1.15, 0.33, 0.9); g.add(pump);
      const tm = M.plastic(0x0c0d0f, 0.8);
      g.add(tube([[0.4, len - 0.1, 0.12], [0.7, len - 0.2, 0.6], [1.1, 0.9, 0.95], [1.05, 0.62, 0.75]], 0.05, tm));
      g.add(tube([[0.15, len - 0.1, 0.12], [0.55, len - 0.4, 0.7], [1.3, 0.85, 0.95], [1.27, 0.62, 0.75]], 0.05, tm));
      return g;
    }
    case 'monitor': return buildMonitor(p);
    case 'keyboard': return buildKeyboard(p);
    case 'mouse': return buildMouse(p);
    case 'laptop': case 'gaming_laptop': return buildLaptop(p);
    case 'gaming_pc': case 'office_pc': case 'workstation': return buildDesktop(p);
    default: return new THREE.Group();
  }
}

export { rng };
void labelTexture;
