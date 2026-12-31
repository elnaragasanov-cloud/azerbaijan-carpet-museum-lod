/* Interactive knowledge graph of the dataset (no external library).
   Data: output/graph.json, written by scripts/build_resources.py. */
(function () {
  const box = document.getElementById('kg');
  if (!box) return;
  const svg = box.querySelector('svg');
  const panel = box.querySelector('.kg-panel');
  const finder = document.getElementById('kg-find');
  const showSources = document.getElementById('kg-sources');
  const resetBtn = document.getElementById('kg-reset');
  const NS = 'http://www.w3.org/2000/svg';
  const css = getComputedStyle(document.documentElement);
  const v = (name, fallback) => (css.getPropertyValue(name) || '').trim() || fallback;
  const COLORS = {
    org: v('--indigo', '#3d4f8a'), person: v('--red', '#6e1a2c'), place: v('--green', '#3d6b4a'),
    object: v('--saffron', '#b7791f'), event: v('--plum', '#6b3d6b'), concept: v('--teal', '#2f6f73'),
    date: '#8c7b6b', work: '#5c4a44', source: '#c9b8a6'
  };
  const LEGEND = [['org', 'Organisation'], ['person', 'Person'], ['place', 'Place'], ['object', 'Object / collection'],
    ['event', 'Event'], ['concept', 'Concept'], ['date', 'Time-span'], ['work', 'Wikipedia page'], ['source', 'Source / author']];
  const legend = document.getElementById('kg-legend');
  legend.innerHTML = LEGEND.map(([k, l]) => `<span><i style="background:${COLORS[k]}"></i>${l}</span>`).join('');

  const el = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  const defs = el('defs', {}, svg);
  const marker = el('marker', { id: 'kg-arrow', viewBox: '0 0 10 10', refX: 10, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, defs);
  el('path', { d: 'M0,0 L10,5 L0,10 z', fill: '#b9a99a' }, marker);
  const view = el('g', {}, svg);
  const gLinks = el('g', {}, view), gLabels = el('g', {}, view), gNodes = el('g', {}, view);

  let all, nodes = [], links = [], byId = {}, alpha = 1, selected = null, running = false;
  let scale = 1, tx = 0, ty = 0;
  const W = () => svg.clientWidth || 800, H = () => svg.clientHeight || 600;
  const radius = n => n.id === 'organization/ancm' ? 14 : n.core ? 9 : n.group === 'source' ? 4.5 : 6.5;

  function applyView() { view.setAttribute('transform', `translate(${tx},${ty}) scale(${scale})`); }

  function build() {
    const withSources = showSources.checked;
    nodes = all.nodes.filter(n => withSources || n.group !== 'source');
    const keep = new Set(nodes.map(n => n.id));
    links = all.links.filter(l => keep.has(l.source) && keep.has(l.target))
      .map(l => ({ ...l, s: byId[l.source], t: byId[l.target], weak: l.label === 'schema:mentions' || l.label === 'cito:cites' }));
    nodes.forEach(n => { n.links = links.filter(l => l.s === n || l.t === n); });
    gLinks.textContent = ''; gLabels.textContent = ''; gNodes.textContent = '';
    links.forEach(l => {
      l.line = el('line', { class: 'kg-link' + (l.weak ? ' weak' : ''), 'marker-end': 'url(#kg-arrow)' }, gLinks);
      l.text = el('text', { class: 'kg-link-label', 'text-anchor': 'middle' }, gLabels);
      l.text.textContent = l.label;
    });
    nodes.forEach(n => {
      const g = el('g', { class: 'kg-node', tabindex: 0, role: 'button', 'aria-label': `${n.label} (${n.type})` }, gNodes);
      el('circle', { r: radius(n), fill: COLORS[n.group] || '#999' }, g);
      if (n.group !== 'source' || n.links.length > 6) {
        const t = el('text', { x: radius(n) + 4, y: 4 }, g);
        t.textContent = n.label.length > 34 ? n.label.slice(0, 32) + '…' : n.label;
        n.labelW = radius(n) + 6 + t.textContent.length * 6.1;
      }
      const title = el('title', {}, g); title.textContent = `${n.label} – ${n.type}`;
      g.addEventListener('pointerdown', e => startDrag(e, n));
      g.addEventListener('click', () => select(n));
      g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(n); } });
      n.g = g;
    });
    finder.innerHTML = '<option value="">Find an entity…</option>' + nodes.slice().sort((a, b) => a.label.localeCompare(b.label))
      .map(n => `<option value="${esc(n.id)}">${esc(n.label)}</option>`).join('');
    if (selected && !keep.has(selected.id)) selected = null;
    select(selected, true);
    settle();
  }

  function place() {
    const cx = W() / 2, cy = H() / 2;
    all.nodes.forEach((n, i) => {
      const a = i * 2.39996, r = n.id === 'organization/ancm' ? 0 : (n.group === 'source' ? 260 : 60 + 9 * Math.sqrt(i) * 4);
      n.x = cx + r * Math.cos(a); n.y = cy + r * Math.sin(a); n.vx = 0; n.vy = 0;
    });
  }

  function tick() {
    const cx = W() / 2, cy = H() / 2;
    for (let i = 0; i < nodes.length; i++) {
      const a = nodes[i];
      for (let j = i + 1; j < nodes.length; j++) {
        const b = nodes[j];
        let dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy;
        if (d2 < 1) { dx = Math.random() - .5; dy = Math.random() - .5; d2 = 1; }
        const charge = (a.group === 'source' ? 0.35 : 1) * (b.group === 'source' ? 0.35 : 1) * 9000;
        const f = charge / d2 * alpha;
        const d = Math.sqrt(d2);
        a.vx -= dx / d * f; a.vy -= dy / d * f; b.vx += dx / d * f; b.vy += dy / d * f;
      }
    }
    links.forEach(l => {
      const ds = l.s.links.length, dt = l.t.links.length;
      const len = l.weak ? 260 : (l.s.group === 'source' || l.t.group === 'source') ? 50 : 120;
      const strength = (l.weak ? 0.08 : 1) / Math.min(ds, dt), bias = ds / (ds + dt);
      const dx = l.t.x - l.s.x, dy = l.t.y - l.s.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
      const k = (d - len) / d * strength * alpha;
      l.t.vx -= dx * k * bias; l.t.vy -= dy * k * bias;
      l.s.vx += dx * k * (1 - bias); l.s.vy += dy * k * (1 - bias);
    });
    // labels must not overlap: treat every labelled node as a box and push overlapping boxes apart
    const boxed = nodes.filter(n => n.labelW);
    for (let i = 0; i < boxed.length; i++) {
      const a = boxed[i];
      for (let j = i + 1; j < boxed.length; j++) {
        const b = boxed[j];
        const ox = Math.min(a.x + a.labelW, b.x + b.labelW) - Math.max(a.x - radius(a), b.x - radius(b));
        const oy = Math.min(a.y + 9, b.y + 9) - Math.max(a.y - 9, b.y - 9) + 6;
        if (ox <= 0 || oy <= 0) continue;
        const k = 0.25 * (alpha > 0.1 ? 1 : 0.5);
        if (oy < ox) { const sy = a.y < b.y ? -1 : 1; a.vy += sy * oy * k; b.vy -= sy * oy * k; }
        else { const sx = a.x < b.x ? -1 : 1; a.vx += sx * ox * k; b.vx -= sx * ox * k; }
      }
    }
    nodes.forEach(n => {
      n.vx += (cx - n.x) * 0.012 * alpha; n.vy += (cy - n.y) * 0.012 * alpha;
      if (n.fixed) { n.vx = n.vy = 0; return; }
      n.vx *= 0.6; n.vy *= 0.6;
      n.x += n.vx; n.y += n.vy;
    });
    alpha *= 0.985;
  }

  function settle() {
    alpha = 1;
    for (let i = 0; i < 600; i++) tick();
    alpha = 0;
    draw();
    fit();
  }

  function fit() {
    if (!nodes.length) return;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    nodes.forEach(n => { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x + (n.labelW || 20)); y1 = Math.max(y1, n.y); });
    const pad = 30, w = W(), h = H();
    scale = Math.min(1.4, Math.max(0.3, Math.min((w - 2 * pad) / (x1 - x0 || 1), (h - 2 * pad) / (y1 - y0 || 1))));
    tx = (w - (x0 + x1) * scale) / 2; ty = (h - (y0 + y1) * scale) / 2;
    applyView();
  }

  function draw() {
    links.forEach(l => {
      const dx = l.t.x - l.s.x, dy = l.t.y - l.s.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
      const r = radius(l.t) + 2;
      l.line.setAttribute('x1', l.s.x); l.line.setAttribute('y1', l.s.y);
      l.line.setAttribute('x2', l.t.x - dx / d * r); l.line.setAttribute('y2', l.t.y - dy / d * r);
      l.text.setAttribute('x', (l.s.x + l.t.x) / 2); l.text.setAttribute('y', (l.s.y + l.t.y) / 2 - 3);
    });
    nodes.forEach(n => n.g.setAttribute('transform', `translate(${n.x},${n.y})`));
  }

  function start() {
    if (running) return;
    running = true;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const step = () => {
      const k = reduce ? 40 : 2;
      for (let i = 0; i < k && alpha > 0.02; i++) tick();
      draw();
      if (alpha > 0.02) requestAnimationFrame(step); else running = false;
    };
    requestAnimationFrame(step);
  }

  function toGraph(e) {
    const r = svg.getBoundingClientRect();
    return { x: (e.clientX - r.left - tx) / scale, y: (e.clientY - r.top - ty) / scale };
  }

  function startDrag(e, n) {
    e.stopPropagation();
    n.g.setPointerCapture(e.pointerId);
    n.fixed = true;
    const move = ev => { const p = toGraph(ev); n.x = p.x; n.y = p.y; alpha = Math.max(alpha, 0.12); start(); };
    const up = () => { n.fixed = false; n.g.removeEventListener('pointermove', move); n.g.removeEventListener('pointerup', up); };
    n.g.addEventListener('pointermove', move);
    n.g.addEventListener('pointerup', up);
  }

  // pan and zoom
  svg.addEventListener('pointerdown', e => {
    if (e.target.closest('.kg-node')) return;
    svg.setPointerCapture(e.pointerId); svg.classList.add('panning');
    const x0 = e.clientX - tx, y0 = e.clientY - ty; let moved = false;
    const move = ev => { tx = ev.clientX - x0; ty = ev.clientY - y0; moved = true; applyView(); };
    const up = () => {
      svg.classList.remove('panning'); svg.removeEventListener('pointermove', move); svg.removeEventListener('pointerup', up);
      if (!moved) select(null);
    };
    svg.addEventListener('pointermove', move); svg.addEventListener('pointerup', up);
  });
  svg.addEventListener('wheel', e => {
    e.preventDefault();
    const r = svg.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    const k = Math.min(4, Math.max(0.3, scale * (e.deltaY < 0 ? 1.12 : 1 / 1.12)));
    tx = mx - (mx - tx) * k / scale; ty = my - (my - ty) * k / scale; scale = k; applyView();
  }, { passive: false });

  function select(n, quiet) {
    selected = n;
    box.classList.toggle('focus', !!n);
    nodes.forEach(m => m.g.classList.remove('near', 'selected'));
    links.forEach(l => { l.line.classList.remove('near'); l.text.classList.remove('near'); });
    if (!n) {
      panel.innerHTML = '<p class="note">Click a node (or choose an entity in the list) to see its relations. Drag the nodes; scroll to zoom; drag the background to move the graph.</p>'
        + `<p class="note">${nodes.length} resources and ${links.length} relations are shown.</p>`;
      finder.value = '';
      return;
    }
    n.g.classList.add('near', 'selected');
    n.links.forEach(l => { l.line.classList.add('near'); l.text.classList.add('near'); l.s.g.classList.add('near'); l.t.g.classList.add('near'); });
    finder.value = n.id;
    const out = n.links.filter(l => l.s === n), inc = n.links.filter(l => l.t === n);
    const item = (pred, m, dir) => `<li><span class="pred">${dir} ${esc(pred)}</span><br><button type="button" data-id="${esc(m.id)}">${esc(m.label)}</button></li>`;
    panel.innerHTML = `<span class="ent ${esc(n.group === 'source' ? 'work' : n.group)}">${esc(n.type)}</span>
      <h3>${esc(n.label)}</h3>
      <p><a href="resource/${esc(n.id)}/">Open the resource page →</a></p>
      ${n.same.length ? '<p class="auths">' + n.same.map(s => `<a class="auth" href="${esc(s.href)}">${esc(s.label)}</a>`).join(' ') + '</p>' : ''}
      ${out.length ? '<h4>Outgoing (' + out.length + ')</h4><ul>' + out.map(l => item(l.label, l.t, '→')).join('') + '</ul>' : ''}
      ${inc.length ? '<h4>Incoming (' + inc.length + ')</h4><ul>' + inc.map(l => item(l.label, l.s, '←')).join('') + '</ul>' : ''}`;
    panel.querySelectorAll('button[data-id]').forEach(b => b.addEventListener('click', () => select(byId[b.dataset.id])));
    if (!quiet) n.g.focus({ preventScroll: true });
  }

  finder.addEventListener('change', () => select(byId[finder.value] || null));
  showSources.addEventListener('change', build);
  resetBtn.addEventListener('click', () => { place(); select(null); settle(); });

  // full screen: the tools, the graph and the panel fill the window, and the screen where the browser allows it
  const full = document.getElementById('kg-full'), fullBtn = document.getElementById('kg-fullscreen');
  function setFull(on) {
    if (full.classList.contains('is-full') === on) return;
    full.classList.toggle('is-full', on);
    document.documentElement.classList.toggle('kg-locked', on);
    fullBtn.textContent = on ? 'Exit full screen' : 'Full screen';
    if (on && full.requestFullscreen) full.requestFullscreen().catch(() => {});
    if (!on && document.fullscreenElement) document.exitFullscreen();
    if (!on) full.scrollIntoView({ block: 'start', behavior: 'instant' });
    requestAnimationFrame(fit);
  }
  fullBtn.addEventListener('click', () => setFull(!full.classList.contains('is-full')));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setFull(false); });
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) setFull(false); });
  window.addEventListener('resize', () => { if (full.classList.contains('is-full')) requestAnimationFrame(fit); });

  fetch('output/graph.json').then(r => r.json()).then(data => {
    all = data;
    all.nodes.forEach(n => { byId[n.id] = n; });
    place();
    build();
  }).catch(() => { panel.innerHTML = '<p class="note">The graph data (output/graph.json) could not be loaded.</p>'; });
})();
