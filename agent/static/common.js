/* AutoPulse shared: theme (light/dark), language (English / Hindi / Hinglish), session id, tiny helpers. */
(function () {
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };
  const AP = window.AP = { dict: { en: {}, hi: {}, hing: {} }, listeners: [], store };

  // ---- theme: applied immediately (this script loads in <head>) so there is no flash ----
  AP.theme = store.get('autopulse_theme') || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
  document.documentElement.dataset.theme = AP.theme;
  AP.setTheme = function (th) {
    AP.theme = th; store.set('autopulse_theme', th);
    document.documentElement.dataset.theme = th;
    document.querySelectorAll('meta[name=theme-color]').forEach(m => m.content = th === 'dark' ? '#06130d' : '#eef4ef');
    AP.listeners.forEach(f => f('theme'));
  };

  // ---- language ----
  AP.lang = store.get('autopulse_lang') || 'en';
  if (!['en', 'hi', 'hing'].includes(AP.lang)) AP.lang = 'en';
  AP.locale = () => (AP.lang === 'hi' ? 'hi-IN' : 'en-IN');
  AP.addDict = function (d) { for (const l of ['en', 'hi', 'hing']) Object.assign(AP.dict[l], d[l] || {}); };
  AP.t = function (key, vars) {
    let s = AP.dict[AP.lang][key];
    if (s == null) s = AP.dict.en[key];
    if (s == null) return key;
    if (vars) for (const k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
  };
  AP.applyStatic = function () {
    document.documentElement.lang = AP.lang === 'hi' ? 'hi' : 'en';
    document.querySelectorAll('[data-i18n]').forEach(e => { e.textContent = AP.t(e.dataset.i18n); });
    document.querySelectorAll('[data-i18n-html]').forEach(e => { e.innerHTML = AP.t(e.dataset.i18nHtml); });
    document.querySelectorAll('[data-i18n-ph]').forEach(e => { e.placeholder = AP.t(e.dataset.i18nPh); });
    document.querySelectorAll('[data-i18n-title]').forEach(e => { const v = AP.t(e.dataset.i18nTitle); e.title = v; e.setAttribute('aria-label', v); });
    document.querySelectorAll('.lang-switch button').forEach(b => b.classList.toggle('on', b.dataset.lang === AP.lang));
  };
  AP.setLang = function (l) {
    AP.lang = l; store.set('autopulse_lang', l);
    AP.applyStatic();
    AP.listeners.forEach(f => f('lang'));
  };
  AP.onChange = f => AP.listeners.push(f);

  // ---- session (per-browser demo isolation); falls back to memory if storage is blocked ----
  let mem = null;
  AP.sid = function () {
    let sid = store.get('autopulse_sid');
    if (!sid) {
      sid = mem || ('s_' + Math.random().toString(36).slice(2, 10));
      mem = sid; store.set('autopulse_sid', sid);
    }
    return sid;
  };

  AP.esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  AP.toast = function (msg) {
    const t = document.getElementById('toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(AP._tt); AP._tt = setTimeout(() => t.classList.remove('show'), 3200);
  };

  // count-up animation for numbers (respects reduced motion)
  AP.countUp = function (el, to, opts) {
    opts = opts || {};
    const dec = opts.decimals || 0, dur = opts.ms || 1100;
    const fmt = v => v.toFixed(dec) + (opts.suffix || '');
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { el.textContent = fmt(to); return; }
    const from = parseFloat(el.dataset.v || '0'); const t0 = performance.now();
    const step = now => {
      const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(from + (to - from) * e);
      if (p < 1) requestAnimationFrame(step); else el.dataset.v = to;
    };
    requestAnimationFrame(step);
  };

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.lang-switch').forEach(box => {
      box.innerHTML = '<button data-lang="en">English</button><button data-lang="hi">हिंदी</button><button data-lang="hing">Hinglish</button>';
      box.querySelectorAll('button').forEach(b => b.addEventListener('click', () => AP.setLang(b.dataset.lang)));
    });
    document.querySelectorAll('.theme-toggle').forEach(b => b.addEventListener('click', () => AP.setTheme(AP.theme === 'dark' ? 'light' : 'dark')));
  });
})();
