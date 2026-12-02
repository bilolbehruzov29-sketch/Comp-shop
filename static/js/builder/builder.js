/**
 * TECHSTORE — PC configurator UI.
 * The server (apps/builder/compatibility.py) is the single source of truth for
 * compatibility, power and price; this module renders its report and keeps the
 * 3D scene in sync.
 */
import { PCScene } from './pc-scene.js';

const cfg = JSON.parse(document.getElementById('builder-config').textContent);
const T = cfg.i18n;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const api = (url, opts) => window.TS.api(url, opts);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const state = {
  slots: Object.assign({}, cfg.initial.slots || {}),
  ramQty: cfg.initial.ram_qty || 1,
  active: null,
  report: null,
  options: [],
  buildId: cfg.buildId || null,
  sort: 'price',
  query: '',
};

/* ---------------------------------------------------------------- 3D stage */
const stageEl = $('#stage');
let scene = null;
try {
  scene = new PCScene(stageEl, { autoRotate: false });
  scene.setLabels($('#partLabels'), Object.fromEntries(cfg.slots.map(s => [s.key, s.label])));
  scene.labels = null; // labels off by default
} catch (e) {
  console.error(e);
  stageEl.insertAdjacentHTML('beforeend', `<div class="stage-loader">${esc(T.no_webgl)}</div>`);
}
$('[data-stage-loader]')?.remove();

const toolbar = {
  rotate: on => scene?.setAutoRotate(on),
  glass: on => scene?.setGlass(!on),
  explode: on => scene?.toggleExplode(on),
  labels: on => scene?.setLabels(on ? $('#partLabels') : null, Object.fromEntries(cfg.slots.map(s => [s.key, s.label]))),
};
$$('.stage-toolbar [data-tool]').forEach(btn => btn.addEventListener('click', () => {
  const tool = btn.dataset.tool;
  if (tool === 'reset') { scene?.resetView(); return; }
  const on = !btn.classList.contains('active');
  btn.classList.toggle('active', on);
  btn.setAttribute('aria-pressed', String(on));
  toolbar[tool](on);
  if (tool === 'labels' && !on) $('#partLabels').innerHTML = '';
}));

/* ------------------------------------------------------------- rendering */
function slotData(key) { return state.report?.parts?.[key] || null; }

function issuesFor(key) {
  return (state.report?.issues || []).filter(i => i.slots.includes(key) && i.level === 'error');
}

function renderSlots() {
  $$('[data-slot]').forEach(el => {
    const key = el.dataset.slot;
    const p = slotData(key);
    el.classList.toggle('filled', !!p);
    el.classList.toggle('active', state.active === key);
    el.classList.toggle('error', issuesFor(key).length > 0);
    const name = $('.slot-name', el), price = $('.slot-price', el), ico = $('.slot-ico', el), rm = $('.remove', el);
    if (!name) {   // mobile chip
      el.classList.toggle('active', state.active === key);
      return;
    }
    if (p) {
      name.textContent = key === 'ram' && state.ramQty > 1 ? `${p.name} × ${state.ramQty}` : p.name;
      name.classList.remove('empty');
      price.textContent = p.price_display;
      ico.innerHTML = `<img src="${esc(p.image)}" alt="">`;
      rm.hidden = false;
    } else {
      name.textContent = T.choose;
      name.classList.add('empty');
      price.textContent = '';
      ico.innerHTML = `<i class="bi ${esc(el.dataset.icon)}"></i>`;
      rm.hidden = true;
    }
  });
}

function renderSummary() {
  const r = state.report;
  if (!r) return;
  $('#total').textContent = r.total_display;
  $('#power').textContent = `${r.power} ${T.watt}`;
  $('#recPsu').textContent = `${r.recommended_psu} ${T.watt}`;
  const psu = slotData('psu');
  const watt = psu?.compat?.wattage || r.recommended_psu;
  const pct = Math.min(100, Math.round((r.power / watt) * 100));
  const fill = $('#powerFill');
  fill.style.width = `${pct}%`;
  fill.classList.toggle('over', psu && r.power > watt * 0.8);
  $('#powerHint').textContent = psu ? `${pct}% ${T.of} ${watt} ${T.watt}` : T.no_psu;

  const list = $('#issues');
  const issues = r.issues.slice().sort((a, b) => ({ error: 0, warning: 1, info: 2 }[a.level] - { error: 0, warning: 1, info: 2 }[b.level]));
  const icon = { error: 'bi-x-octagon-fill', warning: 'bi-exclamation-triangle-fill', info: 'bi-circle' };
  const okMsg = Object.keys(r.parts).length ? T.compatible : T.all_ok;
  list.innerHTML = (r.error_count ? '' : `<div class="issue ok"><i class="bi bi-check-circle-fill"></i><span>${esc(okMsg)}</span></div>`) +
    issues.map(i => `<div class="issue ${i.level}" ${i.slots[0] ? `data-goto="${esc(i.slots[0])}" role="button"` : ''}><i class="bi ${icon[i.level]}"></i><span>${esc(i.message)}</span></div>`).join('');

  const sug = $('#suggestPsu');
  if (r.suggested_psu) {
    sug.hidden = false;
    $('[data-suggest-name]', sug).textContent = r.suggested_psu.name;
    $('[data-suggest-price]', sug).textContent = r.suggested_psu.price_display;
    sug.dataset.id = r.suggested_psu.id;
  } else sug.hidden = true;

  $('#ramQty').value = state.ramQty;
  $('#ramRow').hidden = !slotData('ram');
  const canCart = r.can_order && r.is_complete;
  $('#addToCart').disabled = !canCart;
  $('#addHint').textContent = canCart ? '' : (r.error_count ? T.fix_errors : T.choose_required);
  $('#partsCount').textContent = `${Object.keys(r.parts).length}/${cfg.slots.length}`;
}

function renderOptions() {
  const box = $('#options');
  const q = state.query.trim().toLowerCase();
  let items = state.options.filter(o => !q || o.name.toLowerCase().includes(q) || o.brand.toLowerCase().includes(q));
  if (state.sort === 'price_desc') items = items.slice().sort((a, b) => b.price - a.price);
  if (!items.length) {
    box.innerHTML = `<div class="empty-state py-4"><div class="text-muted-2">${esc(T.nothing_found)}</div></div>`;
    return;
  }
  const selected = state.slots[state.active];
  box.innerHTML = items.map(o => `
    <button type="button" class="option ${o.id === selected ? 'selected' : ''} ${o.compatible ? '' : 'incompatible'}" data-pick="${o.id}" ${o.in_stock ? '' : 'disabled'}>
      <img src="${esc(o.image)}" alt="" loading="lazy">
      <span>
        <span class="o-name d-block">${esc(o.name)}</span>
        <span class="o-meta d-block">${esc(o.summary || o.brand)}</span>
        <span class="d-flex justify-content-between align-items-center mt-1">
          <span class="fw-semi">${esc(o.price_display)}</span>
          ${o.in_stock ? (o.id === selected ? `<span class="badge-soft badge-new"><i class="bi bi-check2"></i> ${esc(T.selected)}</span>` : '') : `<span class="badge-soft badge-out">${esc(T.out_of_stock)}</span>`}
        </span>
        ${o.compatible ? '' : `<span class="o-conflict d-block"><i class="bi bi-exclamation-circle"></i> ${esc(o.conflicts[0])}</span>`}
      </span>
    </button>`).join('');
}

/* ------------------------------------------------------------- data flow */
async function check() {
  const r = await api(cfg.urls.check, { json: { slots: state.slots, ram_qty: state.ramQty } });
  if (!r.ok) { window.TS.toast(T.error, 'error'); return; }
  const prev = state.report?.parts || {};
  state.report = r.data;
  state.ramQty = r.data.ram_qty;
  // keep only server-accepted parts
  state.slots = Object.fromEntries(Object.entries(r.data.parts).map(([k, p]) => [k, p.id]));
  for (const s of cfg.slots.map(x => x.key)) {
    const now = r.data.parts[s] || null;
    if ((prev[s]?.id || null) !== (now?.id || null) || s === 'ram') scene?.setPart(s, now, { ramQty: state.ramQty });
  }
  renderSlots();
  renderSummary();
}

async function loadOptions(slot) {
  const box = $('#options');
  box.innerHTML = Array.from({ length: 4 }, () => '<div class="skeleton" style="height:84px"></div>').join('');
  const res = await fetch(cfg.urls.options.replace('__slot__', slot), { headers: { 'X-Requested-With': 'fetch' } });
  const data = await res.json();
  if (state.active !== slot) return;
  state.options = data.items || [];
  renderOptions();
}

async function activate(slot, { focus = true } = {}) {
  state.active = slot;
  state.query = ''; $('#optSearch').value = '';
  const meta = cfg.slots.find(s => s.key === slot);
  $('#optTitle').textContent = meta ? meta.label : '';
  renderSlots();
  if (focus && state.slots[slot]) scene?.focus(slot);
  await loadOptions(slot);
}

async function pick(id) {
  const slot = state.active;
  state.slots[slot] = id;
  await check();
  if (scene && state.slots[slot]) setTimeout(() => scene.focus(slot), 350);
  await loadOptions(slot);
  // move on to the next empty slot on small screens / for a guided flow
  const next = cfg.slots.map(s => s.key).find(k => !state.slots[k]);
  if (next && next !== slot && window.matchMedia('(min-width: 992px)').matches) {
    $(`[data-slot="${next}"]`)?.classList.add('pulse');
  }
}

/* ---------------------------------------------------------------- events */
document.addEventListener('click', async e => {
  const rm = e.target.closest('.remove');
  if (rm) {
    e.stopPropagation();
    const slot = rm.closest('[data-slot]').dataset.slot;
    delete state.slots[slot];
    await check();
    if (state.active === slot) loadOptions(slot);
    return;
  }
  const slotEl = e.target.closest('[data-slot]');
  if (slotEl) { activate(slotEl.dataset.slot); return; }
  const opt = e.target.closest('[data-pick]');
  if (opt && !opt.disabled) { pick(+opt.dataset.pick); return; }
  const go = e.target.closest('[data-goto]');
  if (go) { activate(go.dataset.goto); return; }
});

$('#optSearch').addEventListener('input', e => { state.query = e.target.value; renderOptions(); });
$('#optSort').addEventListener('change', e => { state.sort = e.target.value; renderOptions(); });

$('#ramQty').addEventListener('change', async e => {
  state.ramQty = Math.max(1, Math.min(cfg.maxRam, +e.target.value || 1));
  await check();
  if (state.active === 'ram') loadOptions('ram');
});

$('#suggestPsu').addEventListener('click', async () => {
  state.slots.psu = +$('#suggestPsu').dataset.id;
  await check();
  activate('psu', { focus: true });
});

$('#addToCart').addEventListener('click', async () => {
  const btn = $('#addToCart'); btn.disabled = true;
  const r = await api(cfg.urls.addToCart, { json: { slots: state.slots, ram_qty: state.ramQty, name: $('#buildName').value } });
  window.TS.toast(r.data.message || T.error, r.ok ? 'success' : 'error');
  if (r.ok) { window.TS.setCartCount(r.data.count); setTimeout(() => { location.href = r.data.redirect; }, 700); }
  else btn.disabled = false;
});

$('#saveBuild').addEventListener('click', async () => {
  const r = await api(cfg.urls.save, { json: { slots: state.slots, ram_qty: state.ramQty, name: $('#buildName').value, build_id: state.buildId } });
  if (r.status === 401) { window.TS.toast(r.data.message, 'info'); setTimeout(() => { location.href = r.data.login; }, 900); return; }
  window.TS.toast(r.data.message || T.error, r.ok ? 'success' : 'error');
  if (r.ok) state.buildId = r.data.build_id;
});

$('#resetBuild').addEventListener('click', async () => {
  if (!confirm(T.confirm_reset)) return;
  state.slots = {}; state.ramQty = 1; state.buildId = null;
  await api(cfg.urls.reset, { json: {} });
  await check();
  activate(cfg.slots[0].key, { focus: false });
});

/* ------------------------------------------------------------------ init */
(async () => {
  await check();
  const firstEmpty = cfg.slots.map(s => s.key).find(k => !state.slots[k]) || cfg.slots[0].key;
  activate(cfg.focusSlot || firstEmpty, { focus: false });
})();
