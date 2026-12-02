/* TECHSTORE — site-wide interactions (no framework). */
(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const csrf = () => document.body.dataset.csrf ||
    (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || '';
  const T = (window.TS && window.TS.i18n) || {};

  /* ---------- fetch helper ---------- */
  async function api(url, { method = 'POST', body = null, json = null } = {}) {
    const headers = { 'X-CSRFToken': csrf(), 'X-Requested-With': 'fetch' };
    if (json !== null) { headers['Content-Type'] = 'application/json'; body = JSON.stringify(json); }
    const res = await fetch(url, { method, body, headers, credentials: 'same-origin' });
    let data = {};
    try { data = await res.json(); } catch (e) { /* not json */ }
    return { ok: res.ok, status: res.status, data };
  }
  window.TS = Object.assign(window.TS || {}, { api, toast, setCartCount });

  /* ---------- toasts ---------- */
  function toast(message, type = 'success') {
    const stack = $('#toasts');
    if (!stack || !message) return;
    const icons = { success: 'bi-check-circle-fill', error: 'bi-x-circle-fill', warning: 'bi-exclamation-triangle-fill', info: 'bi-info-circle-fill' };
    const el = document.createElement('div');
    el.className = `toast-item ${type}`;
    el.innerHTML = `<i class="bi ${icons[type] || icons.info}"></i><div></div>`;
    el.lastChild.textContent = message;
    stack.appendChild(el);
    autoHide(el);
  }
  function autoHide(el) {
    setTimeout(() => { el.classList.add('hide'); setTimeout(() => el.remove(), 400); }, 4200);
  }
  $$('.toast-item[data-autohide]').forEach(autoHide);

  function setCartCount(n) {
    $$('[data-cart-count]').forEach(b => {
      b.textContent = n; b.hidden = !n;
      b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump');
    });
  }

  /* ---------- theme ---------- */
  $$('[data-theme-toggle]').forEach(btn => btn.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    document.documentElement.setAttribute('data-bs-theme', next);
    document.cookie = `theme=${next};path=/;max-age=31536000;samesite=lax`;
    try { localStorage.setItem('theme', next); } catch (e) {}
    window.dispatchEvent(new CustomEvent('themechange', { detail: next }));
  }));

  /* ---------- colour scheme ---------- */
  const setAccent = a => {
    document.documentElement.dataset.accent = a;
    document.cookie = 'accent=' + a + ';path=/;max-age=31536000;samesite=lax';
    document.querySelectorAll('[data-accent-set]').forEach(x => x.classList.toggle('active', x.dataset.accentSet === a));
    const radio = document.querySelector('input[name=accent][value="' + a + '"]');
    if (radio) radio.checked = true;
    window.dispatchEvent(new CustomEvent('accentchange', { detail: a }));
  };
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-accent-set]');
    if (b) setAccent(b.dataset.accentSet);
  });
  document.querySelectorAll('input[name=accent]').forEach(r => r.addEventListener('change', () => setAccent(r.value)));

  /* ---------- mega menu ---------- */
  const megaBtn = $('#megaToggle'), mega = $('#megaMenu');
  if (megaBtn && mega) {
    const close = () => { mega.classList.remove('open'); megaBtn.setAttribute('aria-expanded', 'false'); };
    megaBtn.addEventListener('click', e => {
      e.stopPropagation();
      const open = !mega.classList.contains('open');
      mega.classList.toggle('open', open); megaBtn.setAttribute('aria-expanded', String(open));
    });
    document.addEventListener('click', e => { if (!mega.contains(e.target)) close(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }

  /* ---------- reveal on scroll ---------- */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
    }), { rootMargin: '0px 0px -40px 0px' });
    $$('.reveal').forEach(el => io.observe(el));
  } else { $$('.reveal').forEach(el => el.classList.add('in')); }

  /* ---------- add to cart (AJAX with graceful fallback) ---------- */
  document.addEventListener('submit', async e => {
    const form = e.target.closest('form[data-ajax-cart]');
    if (!form) return;
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    btn && (btn.disabled = true);
    try {
      const r = await api(form.action, { body: new FormData(form) });
      if (r.data && r.data.message) toast(r.data.message, r.ok ? 'success' : 'error');
      if (r.ok) {
        setCartCount(r.data.count);
        if (btn) { btn.classList.add('added'); setTimeout(() => btn.classList.remove('added'), 1600); }
      }
    } catch (err) { toast(T.error, 'error'); }
    btn && (btn.disabled = false);
  });

  /* ---------- favorites ---------- */
  document.addEventListener('click', async e => {
    const btn = e.target.closest('[data-fav]');
    if (!btn) return;
    e.preventDefault();
    const r = await api(btn.dataset.fav);
    if (r.status === 401) {
      toast(r.data.message || T.login, 'info');
      setTimeout(() => { location.href = `${window.TS.loginUrl}?next=${encodeURIComponent(location.pathname)}`; }, 900);
      return;
    }
    if (r.ok) {
      $$(`[data-fav="${btn.dataset.fav}"]`).forEach(b => b.classList.toggle('active', r.data.favorite));
      toast(r.data.message, 'success');
      if (!r.data.favorite && btn.closest('[data-remove-on-unfav]')) btn.closest('[data-remove-on-unfav]').remove();
    }
  });

  /* ---------- copy to clipboard ---------- */
  document.addEventListener('click', async e => {
    const btn = e.target.closest('[data-copy]');
    if (!btn) return;
    const text = btn.dataset.copy;
    try { await navigator.clipboard.writeText(text); }
    catch (err) {
      const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta);
      ta.select(); document.execCommand('copy'); ta.remove();
    }
    const old = btn.innerHTML;
    btn.classList.add('copied'); btn.innerHTML = `<i class="bi bi-check2"></i> ${T.copied || 'OK'}`;
    setTimeout(() => { btn.classList.remove('copied'); btn.innerHTML = old; }, 1600);
  });

  /* ---------- quantity steppers ---------- */
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-qty]');
    if (!b) return;
    const input = b.closest('.qty').querySelector('input');
    const min = +input.min || 1, max = +input.max || 99;
    input.value = Math.max(min, Math.min(max, (+input.value || 1) + (+b.dataset.qty)));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  });

  /* ---------- cart quantity live update ---------- */
  $$('form[data-cart-update]').forEach(form => {
    const input = form.querySelector('input[name=quantity]');
    let t;
    input.addEventListener('change', () => {
      clearTimeout(t);
      t = setTimeout(async () => {
        const r = await api(form.action, { body: new FormData(form) });
        if (!r.ok) { toast(T.error, 'error'); return; }
        setCartCount(r.data.count);
        const line = form.closest('[data-line]');
        if (r.data.quantity === 0) { line && line.remove(); location.reload(); return; }
        input.value = r.data.quantity;
        const lt = line && line.querySelector('[data-line-total]');
        if (lt) lt.innerHTML = r.data.line_total;
        const sum = $('#cartSummary'); if (sum) sum.innerHTML = r.data.summary;
      }, 250);
    });
  });

  /* ---------- catalog filters (live) ---------- */
  const filterForm = $('#filterForm');
  if (filterForm) {
    const results = $('#results');
    let ctrl;
    const load = async (url, push = true) => {
      results.classList.add('results-loading');
      ctrl && ctrl.abort(); ctrl = new AbortController();
      try {
        const res = await fetch(url, { headers: { 'X-Requested-With': 'fetch' }, signal: ctrl.signal });
        results.innerHTML = await res.text();
        if (push) history.pushState({}, '', url);
        $$('.reveal', results).forEach(el => el.classList.add('in'));
      } catch (err) { if (err.name !== 'AbortError') location.href = url; }
      results.classList.remove('results-loading');
    };
    const submit = () => {
      const params = new URLSearchParams(new FormData(filterForm));
      for (const [k, v] of Array.from(params.entries())) if (!v) params.delete(k);
      load(`${filterForm.action}?${params.toString()}`);
    };
    let t;
    filterForm.addEventListener('change', () => { clearTimeout(t); t = setTimeout(submit, 150); });
    filterForm.addEventListener('submit', e => { e.preventDefault(); submit(); });
    results.addEventListener('click', e => {
      const a = e.target.closest('a[data-ajax]');
      if (a) { e.preventDefault(); load(a.href); results.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    });
    results.addEventListener('change', e => {
      if (e.target.name === 'sort') {
        const s = filterForm.querySelector('input[name=sort]'); s.value = e.target.value; submit();
      }
    });
    window.addEventListener('popstate', () => load(location.href, false));
  }

  /* ---------- product gallery ---------- */
  $$('[data-gallery]').forEach(g => {
    const main = $('img', g.querySelector('.gallery-main'));
    $$('.gallery-thumbs button', g).forEach(b => b.addEventListener('click', () => {
      $$('.gallery-thumbs button', g).forEach(x => x.classList.remove('active'));
      b.classList.add('active'); main.style.opacity = 0;
      setTimeout(() => { main.src = b.dataset.src; main.style.opacity = 1; }, 150);
    }));
  });

  /* ---------- dropzone preview ---------- */
  $$('.dropzone').forEach(z => {
    const input = $('input[type=file]', z), info = $('[data-file-info]', z);
    ['dragenter', 'dragover'].forEach(ev => z.addEventListener(ev, () => z.classList.add('drag')));
    ['dragleave', 'drop'].forEach(ev => z.addEventListener(ev, () => z.classList.remove('drag')));
    input.addEventListener('change', () => {
      const f = input.files[0];
      $$('img.preview', z).forEach(i => i.remove());
      if (!f) return;
      if (info) info.textContent = `${f.name} · ${(f.size / 1048576).toFixed(2)} MB`;
      const max = +z.dataset.maxMb || 5;
      if (f.size > max * 1048576) { toast(z.dataset.tooBig || 'File is too large', 'error'); input.value = ''; return; }
      if (f.type.startsWith('image/')) {
        const img = document.createElement('img'); img.className = 'preview';
        img.src = URL.createObjectURL(f); z.appendChild(img);
      }
    });
  });

  /* ---------- confirm dialogs ---------- */
  document.addEventListener('submit', e => {
    const f = e.target.closest('form[data-confirm]');
    if (f && !confirm(f.dataset.confirm)) e.preventDefault();
  });

  /* ---------- checkout: fill from saved address ---------- */
  $$('[data-address]').forEach(b => b.addEventListener('click', () => {
    const a = JSON.parse(b.dataset.address);
    Object.entries(a).forEach(([k, v]) => { const el = document.getElementById(`id_${k}`); if (el) { el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })); } });
    $$('[data-address]').forEach(x => x.classList.remove('active')); b.classList.add('active');
  }));
})();
