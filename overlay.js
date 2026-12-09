// Formbot notes overlay for the Voron interactive manuals (mairisskuja).
// Data: formbot/data.js (FB_STEPS, FB_TITLES, FB_NOTES, FB_UI), generated at build time
// from FORMBOT/Voron-Trident "Build Notes/README.md".
(() => {
  const STEPS = window.FB_STEPS || [];
  const NOTES = (window.FB_NOTES || []).slice().sort((a, b) => a.o - b.o);
  const U = Object.assign({
    skip: 'Skip', change: 'Change', info: 'Info', warn: 'Caution',
    remark: 'Mapping note', original: 'Original Formbot text', untranslated: 'not translated yet',
    stale: 'Formbot changed this note; translation to update',
    title: 'Formbot notes', lede: 'Notes for the Formbot Trident R2 Ultra kit, attached to the steps of this manual. Steps with a note have an orange dot in the bottom bar.',
    general: 'General', withNote: 'Steps with a note', unplaced: 'Notes not placed on a step', button: 'Formbot', tick: 'Formbot note'
  }, window.FB_UI || {});
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

  const byStep = new Map();
  for (const n of NOTES) for (const id of n.steps) {
    if (!byStep.has(id)) byStep.set(id, []);
    byStep.get(id).push(n);
  }
  const isStep = id => !id.startsWith('_');

  const noteHtml = n => `<div class="fb-note fb-${n.kind}${n.remark ? ' fb-is-remark' : ''}">
      <div class="fb-head"><span class="fb-badge">${n.remark ? esc(U.remark) : 'Formbot'}</span>${n.remark ? '' : `<span class="fb-kind">${esc(U[n.kind] || '')}</span>`}${n.untranslated && window.FB_LANG !== 'en' ? `<span class="fb-tag">${esc(n.stale ? U.stale : U.untranslated)}</span>` : ''}<span class="fb-src">${esc(n.src)}</span></div>
      ${n.html || ''}${n.remark || ''}
      ${n.orig ? `<details><summary>${esc(U.original)}</summary><div lang="en">${n.orig}</div></details>` : ''}
    </div>`;

  // ---- Notes under the step text ----
  let box = null;
  const currentId = () => decodeURIComponent(location.hash.slice(1));
  function renderStep() {
    const anchor = $('step-notes');
    if (!anchor) return;
    if (!box || !box.isConnected) {
      box = document.createElement('div');
      box.id = 'fb-notes';
      anchor.insertAdjacentElement('afterend', box);
    }
    const list = byStep.get(currentId()) || [];
    box.hidden = !list.length;
    box.innerHTML = list.map(noteHtml).join('');
  }

  // ---- Dots on the step ticks ----
  function markTicks() {
    const tk = $('ticks');
    if (!tk) return;
    for (const b of tk.querySelectorAll('[data-i]')) {
      const has = byStep.has(STEPS[+b.dataset.i]);
      b.classList.toggle('fb-has', has);
      if (has && !b.title.includes(U.tick)) b.title += ' · ' + U.tick;
    }
  }

  // ---- Jump to a step without reloading ----
  function goTo(id) {
    const i = STEPS.indexOf(id);
    if (i < 0) return;
    const jump = () => {
      const sel = $('chapter');
      const opt = new Option('', String(i));
      sel.add(opt);
      sel.value = String(i);
      sel.dispatchEvent(new Event('change', {bubbles: true}));
      opt.remove();
    };
    if (document.body.dataset.mode === 'explore') { $('start-building').click(); setTimeout(jump, 50); }
    else jump();
    closePanel();
  }

  // ---- "Formbot" panel ----
  let panel = null, btn = null;
  function buildPanel() {
    const tools = document.querySelector('#topbar .tools');
    if (!tools) return;
    btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'tbtn fb-btn';
    btn.setAttribute('aria-expanded', 'false');
    btn.title = U.title;
    btn.innerHTML = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 2h6l3 3v9H4z"/><path d="M6 8h5M6 11h5M6 5h2"/></svg><span class="t">${esc(U.button)}</span>`;
    tools.prepend(btn);

    panel = document.createElement('section');
    panel.className = 'panel';
    panel.id = 'fb-panel';
    panel.hidden = true;
    panel.setAttribute('aria-label', U.title);
    const rows = STEPS.map((id, i) => byStep.has(id)
      ? `<li><button type="button" class="fb-go" data-id="${esc(id)}"><span class="fb-n">${i + 1}</span><span>${esc((window.FB_TITLES || {})[id] || id)}</span><span class="fb-c">${byStep.get(id).length}</span></button></li>` : '').join('');
    const unknown = [...byStep.keys()].filter(id => isStep(id) && !STEPS.includes(id));
    const unplaced = byStep.get('_unplaced') || [];
    panel.innerHTML = `<h2>${esc(U.title)}</h2>
      <p class="lede">${esc(U.lede)}</p>
      <h3 class="fb-h3">${esc(U.general)}</h3>
      ${(byStep.get('_general') || []).map(noteHtml).join('')}
      <h3 class="fb-h3">${esc(U.withNote)}</h3>
      <ul class="fb-list">${rows}</ul>
      ${unplaced.length ? `<h3 class="fb-h3">${esc(U.unplaced)}</h3>${unplaced.map(noteHtml).join('')}` : ''}
      ${unknown.length ? `<p class="fb-remark-line">? ${esc(unknown.join(', '))}</p>` : ''}`;
    document.body.appendChild(panel);

    btn.addEventListener('click', e => { e.stopPropagation(); panel.hidden ? openPanel() : closePanel(); });
    panel.addEventListener('click', e => { const b = e.target.closest('.fb-go'); if (b) goTo(b.dataset.id); });
    document.addEventListener('click', e => { if (panel && !panel.hidden && !panel.contains(e.target) && e.target !== btn) closePanel(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closePanel(); });
  }
  function openPanel() {
    for (const p of document.querySelectorAll('.panel:not(#fb-panel)')) p.hidden = true;
    for (const b of document.querySelectorAll('.tbtn[data-panel]')) b.setAttribute('aria-expanded', 'false');
    panel.hidden = false; btn.setAttribute('aria-expanded', 'true');
  }
  function closePanel() { if (panel) { panel.hidden = true; btn.setAttribute('aria-expanded', 'false'); } }

  function init() {
    buildPanel();
    const title = $('step-title'), ticks = $('ticks');
    if (title) new MutationObserver(renderStep).observe(title, {childList: true, characterData: true, subtree: true});
    if (ticks) new MutationObserver(markTicks).observe(ticks, {childList: true});
    renderStep(); markTicks();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
