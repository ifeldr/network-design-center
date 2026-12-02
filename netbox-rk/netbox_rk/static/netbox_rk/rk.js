/* =====================================================================
   Network Design Center per NetBox
   Disegna armadi, apparati e sale con la grafica del simulatore Network Design Center
   (https://ifeldr.github.io/network-design-center/) a partire dai dati di NetBox.
   ===================================================================== */
(function () {
  'use strict';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = n => (Math.round(n * 10) / 10).toString();
  let T = {};
  const t = k => T[k] || k;
  const PORTS = new Map();   // chiave → [porta, apparato]
  const DEVS = new Map();    // id → apparato
  const VF = ['ubiquiti', 'mikrotik', 'aruba', 'zte', 'hpe', 'synology', 'dell', 'cisco', 'ruckus'];
  const ACTIVE = ['sw', 'fw', 'router', 'hub', 'gen'];
  // preferenze dell'utente: arrivano dal server e si salvano nelle sue preferenze NetBox
  let PREF = {}, SAVE = '', timer = null, pending = {};
  const pref = () => PREF;
  const savePref = o => {
    Object.assign(PREF, o); Object.assign(pending, o);
    if (!SAVE) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      const body = JSON.stringify(pending); pending = {};
      fetch(SAVE, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': window.CSRF_TOKEN || '' }, body }).catch(() => { });
    }, 400);
  };

  /* ---------------- porte ---------------- */
  function portI(p, dev, idx, list, cls, color) {
    const key = dev.id + ':' + list + ':' + idx; PORTS.set(key, [p, dev]);
    const m = (p.on ? ' lk' : (p.d ? ' nt' : '')) + (p.pl ? ' pl' : '') + (p.off ? ' off' : '');
    const bg = p.on && p.c ? p.c : color || '';
    return `<i class="${cls}${m}" data-pi="${esc(key)}"${p.u ? ` data-u="${esc(p.u)}"` : ''}${bg ? ` style="background:${esc(bg)}"` : ''}></i>`;
  }
  function portsHtml(list, dev, lk, { rows = 1, cls = 'p', group = 6, color } = {}) {
    const n = list.length, per = Math.ceil(n / rows); let h = '<div class="ports">';
    for (let r = 0; r < rows; r++) {
      h += '<div class="rw">';
      for (let g = 0; g < per; g += group) {
        h += '<div class="g">';
        for (let k = g; k < Math.min(g + group, per); k++) { const i = r * per + k; if (i >= n) break; h += portI(list[i], dev, i, lk, cls, typeof color === 'function' ? color(list[i]) : color) }
        h += '</div>';
      }
      h += '</div>';
    }
    return h + '</div>';
  }
  function sfpHtml(list, dev) {
    if (!list.length) return '';
    if (list.length > 8) return portsHtml(list, dev, 'sfp', { rows: 2, cls: 'p sf', group: 4 });
    return `<span style="display:flex;gap:2px">${list.map((p, i) => portI(p, dev, i, 'sfp', 'sfp')).join('')}</span>`;
  }
  const rjHtml = (it, lim = 24) => (it.rj || []).length ? portsHtml(it.rj, it, 'rj', { rows: it.rj.length > lim ? 2 : 1 }) : '';
  const many = (n, max, el) => el.repeat(Math.min(n, max)) + (n > max ? `<span class="cap">+${n - max}</span>` : '');

  /* ---------------- frontale ---------------- */
  function face(it, side = 'front') {
    const ear = '<i class="ear"></i>';
    const wrap = (cls, fc) => ({ cls, html: `${ear}<div class="fc">${fc}</div>${ear}` });
    if (side === 'back') return wrap('k-back', esc(it.n));
    if (side === 'rear') {
      const fo = it.k === 'fo', rp = it.rp || [];
      return wrap((fo ? 'k-fo' : 'k-patch') + ' k-rear', portsHtml(rp, it, 'rp', { rows: rp.length > 24 ? 2 : 1, cls: fo ? 'p lc' : 'p', color: fo ? p => p.k || '#19b5c9' : null }));
    }
    const brand = it.vl ? `<span class="brand-t" ${it.vc ? `style="color:${esc(it.vc)}"` : ''}>${esc(it.vl)}</span>` : '';
    const sp = '<span style="flex:1"></span>';
    const poe = it.poe ? `<span class="cap">PoE</span>` : '';
    const fp = it.fp || [];
    if (it.v && ACTIVE.includes(it.k)) {
      const fc = `${brand}${sp}${rjHtml(it, 28)}${sfpHtml(it.sfp || [], it)}${poe}<i class="led"></i>`;
      return wrap(`k-${it.k} vf${VF.includes(it.v) ? ' v-' + it.v : ''}`, fc);
    }
    switch (it.k) {
      case 'fo': return wrap('k-fo', `<span class="cap" style="color:#cfd3d8">FO</span>${portsHtml(fp, it, 'fp', { cls: 'p lc', rows: fp.length > 24 ? 2 : 1, color: p => p.k || '#19b5c9' })}${sp}<span class="cap" style="color:#9aa1a9">${fp.length}</span>`);
      case 'patch': return wrap('k-patch', portsHtml(fp, it, 'fp', { rows: fp.length > 24 ? 2 : 1 }));
      case 'cm': return wrap('k-cm', '<i class="ring2"></i>'.repeat(5));
      case 'blank': return wrap('k-blank', '');
      case 'shelf': return wrap('k-shelf', esc(t('shelf')));
      case 'sw': return wrap('k-sw', `<i class="brand"></i>${sp}${rjHtml(it)}${sfpHtml(it.sfp || [], it)}${poe}`);
      case 'fw': return wrap('k-fw', `<i class="brand"></i><i class="lcd"></i>${sp}${rjHtml(it)}${sfpHtml(it.sfp || [], it)}<i class="led"></i>`);
      case 'router': return wrap('k-router', `<i class="brand"></i><span class="cap">ROUTER</span>${sp}${rjHtml(it)}${sfpHtml(it.sfp || [], it)}<i class="led"></i>`);
      case 'hub': return wrap('k-hub', `<span class="cap">${esc(it.m || 'HUB').slice(0, 18)}</span>${sp}${rjHtml(it)}${sfpHtml(it.sfp || [], it)}<i class="led"></i>`);
      case 'srv': {
        const small = (it.rj || []).length + (it.sfp || []).length <= 8 ? `${(it.rj || []).map((p, i) => portI(p, it, i, 'rj', 'p')).join('')}${(it.sfp || []).map((p, i) => portI(p, it, i, 'sfp', 'sfp')).join('')}` : '';
        return wrap(`k-srv${it.v ? ' vf' + (VF.includes(it.v) ? ' v-' + it.v : '') : ''}`, `${brand}<div class="bays">${'<i></i>'.repeat(it.h > 1 ? 12 : 6)}</div>${small}<i class="led"></i>`);
      }
      case 'ups': return wrap('k-ups', `<i class="lcd"></i><span>${esc(it.vl ? it.vl + ' UPS' : 'UPS')}</span>${sp}<i class="led"></i>`);
      case 'vde': { const po = it.po || { c13: 0, c19: 0 }; return wrap('k-vde', `<i class="swt"></i>${many(po.c13, 14, '<i class="c13"></i>')}${many(po.c19, 6, '<i class="c19"></i>')}`) }
      case 'unel': return wrap('k-unel', `<i class="swt"></i>${many((it.po || {}).n || 0, 10, '<i class="sk"></i>')}`);
      default: return wrap('k-gen', `${brand || `<span class="nm">${esc(it.m || it.n)}</span>`}${sp}${rjHtml(it)}${sfpHtml(it.sfp || [], it)}${fp.length ? portsHtml(fp, it, 'fp') : ''}${poe}<i class="led"></i>`);
    }
  }

  /* ---------------- grafica di NetBox ----------------
     'ndc': disegno del simulatore; 'netbox': immagini dei tipi di dispositivo e blocchi colorati per ruolo,
     come le elevazioni di NetBox; 'mixed': immagini dove ci sono, altrimenti il disegno del simulatore. */
  const STYLES = ['ndc', 'netbox', 'mixed'];
  function ink(hex) {
    const m = /^#?([0-9a-f]{6})$/i.exec(hex || ''); if (!m) return '#000';
    const n = parseInt(m[1], 16), r = n >> 16 & 255, g = n >> 8 & 255, b = n & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) > 150 ? '#000' : '#fff';
  }
  function styled(it, side = 'front', style = 'ndc') {
    if (style === 'ndc' || !STYLES.includes(style)) return face(it, side);
    const img = side === 'front' ? it.fi : it.ri;
    if (img) return { cls: 'k-img' + (side === 'front' ? '' : ' k-back-side'), html: `<img src="${esc(img)}" alt="${esc(it.n)}" draggable="false" loading="lazy">` };
    if (style === 'mixed') return face(it, side);
    const bg = it.rc || '#9e9e9e';
    return { cls: 'k-nb' + (side === 'front' ? '' : ' k-back-side'), html: `<div class="nb" style="background-color:${esc(bg)};color:${ink(bg)}">${esc(it.n)}</div>` };
  }
  function styleBar(cur) {
    const lab = { ndc: 'NDC', netbox: 'NetBox', mixed: t('Mixed') };
    const tip = { ndc: 'Network Design Center', netbox: t('NetBox graphics: device type images and role colours'), mixed: t('Device type images where available, otherwise Network Design Center') };
    return `<span class="small text-secondary ms-2">${esc(t('Graphics'))}</span> <div class="btn-group" role="group" aria-label="${esc(t('Graphics'))}">${STYLES.map(k => `<button type="button" class="btn btn-sm btn-outline-secondary${k === cur ? ' active' : ''}" data-s="${k}" title="${esc(tip[k])}" aria-pressed="${k === cur}">${esc(lab[k])}</button>`).join('')}</div>`;
  }
  const markStyle = (root, cur) => root.querySelectorAll('[data-s]').forEach(b => { b.classList.toggle('active', b.dataset.s === cur); b.setAttribute('aria-pressed', b.dataset.s === cur) });

  /* ---------------- armadio ---------------- */
  function bottomOf(R, pos, h) { return R.desc ? (R.start + R.units - 1 - (pos + h - 1)) : (pos - R.start) }
  function drawn(R, side) {
    const out = [];
    R.items.forEach(it => {
      if (it.pos == null) return;
      if (side === 'front') { if (it.face !== 'rear') out.push([it, 'front']); else if (it.fd) out.push([it, 'back']) }
      else { if (it.face === 'rear') out.push([it, 'front']); else if (it.rp && it.rp.length) out.push([it, 'rear']); else if (it.fd) out.push([it, 'back']) }
    });
    return out;
  }
  function rackHtml(R, o) {
    const uh = o.uh; let rails = '';
    for (let i = 0; i < R.units; i++) rails += `<div>${R.desc ? R.start + R.units - 1 - i : R.start + i}</div>`;
    let items = '', leg = '';
    drawn(R, o.side).forEach(([it, side]) => {
      DEVS.set(String(it.id), it);
      const f = styled(it, side, o.style); const b = bottomOf(R, it.pos, it.h);
      const sel = String(o.sel) === String(it.id) ? ' sel' : '';
      items += `<div class="it ${f.cls}${sel}" data-di="${it.id}" data-u="${esc(it.u)}" style="bottom:${b * uh}px;height:${it.h * uh}px">${f.html}</div>`;
      if (o.legend) leg += `<div style="bottom:${b * uh}px;height:${it.h * uh}px"><a href="${esc(it.u)}">${esc(it.n)}</a><em>${esc(side === 'back' ? t('rear side') : side === 'rear' ? t('rear ports') : (it.m || it.r))}</em></div>`;
    });
    // prenotazioni: unità contigue raggruppate
    (R.res || []).forEach(rs => {
      const u = [...new Set(rs.units.map(Math.floor))].sort((a, b) => a - b); let s = 0;
      for (let i = 1; i <= u.length; i++) if (i === u.length || u[i] !== u[i - 1] + 1) {
        const pos = u[s], h = u[i - 1] - u[s] + 1, b = bottomOf(R, pos, h);
        items += `<div class="rsv" style="bottom:${b * uh}px;height:${h * uh}px" title="${esc(t('Reserved') + (rs.d ? ': ' + rs.d : '') + (rs.by ? ' · ' + rs.by : ''))}">${esc(rs.d || t('Reserved'))}</div>`; s = i;
      }
    });
    const ul = o.legend ? `<div class="ulegend"><div style="bottom:0;height:${uh}px">U${R.desc ? R.start + R.units - 1 : R.start}</div><div style="bottom:${(R.units - 1) * uh}px;height:${uh}px">U${R.desc ? R.start : R.start + R.units - 1}</div></div>` : '';
    const meta = [o.room ? '' : [R.site, R.loc].filter(Boolean).join(' · '), `${R.units} U`, `${R.depth} mm`, o.side === 'rear' ? t('rear') : ''].filter(Boolean).join(' · ');
    return `<div class="rackw"><div class="rack"><div class="door"><a class="plate" href="${esc(o.room ? R.tab : R.u)}">${esc(R.n)}</a><span class="meta">${esc(meta)}</span></div>
      <div class="cab" style="--uh:${uh}px"><div class="cab-in"><div class="rail l">${rails}</div><div class="bay" style="height:${R.units * uh}px">${items}${ul}<div class="legend">${leg}</div></div><div class="rail r">${rails}</div></div></div></div></div>`;
  }

  /* ---------------- 3D ---------------- */
  const V = { rx: -14, ry: -32, z: 1, fit: 1 };
  const UH3 = 30, MM = UH3 / 44.45, FW = UH3 * 10.9 + 28;
  const cam = () => `scale(${V.z * V.fit}) rotateX(${V.rx}deg) rotateY(${V.ry}deg)`;
  const f3 = (cls, st, inner = '') => `<div class="r3-f ${cls}" style="${st}">${inner}</div>`;
  function box(w, h, d, front, cls = '') {
    return f3('fr ' + cls, `width:${w}px;height:${h}px`, front) + f3('bk ' + cls, `width:${w}px;height:${h}px;transform:translateZ(${-d}px)`)
      + f3('tp ' + cls, `width:${w}px;height:${d}px;transform-origin:top;transform:rotateX(-90deg)`) + f3('bt ' + cls, `width:${w}px;height:${d}px;top:${h}px;transform-origin:top;transform:rotateX(-90deg)`)
      + f3('lf ' + cls, `width:${d}px;height:${h}px;transform-origin:left;transform:rotateY(90deg)`) + f3('rt ' + cls, `width:${d}px;height:${h}px;left:${w}px;transform-origin:left;transform:rotateY(90deg)`);
  }
  function scene3d(R, style) {
    const H = R.units * UH3, D = R.depth * MM, OW = FW + 70, OH = H + 60;
    const items = R.items.filter(it => it.pos != null).map(it => {
      const f = styled(it, it.face === 'rear' ? 'back' : 'front', style); const h = it.h * UH3; const y = (R.units - bottomOf(R, it.pos, it.h) - it.h) * UH3;
      const dep = it.fd ? R.depth - 40 : it.dep; const d = Math.max(6, dep * MM); const over = !it.fd && dep > R.depth - 60;
      const z = it.face === 'rear' ? -(D - d) - 14 : -14;
      const tint = it.k === 'blank' ? 'blank' : ['patch', 'fo'].includes(it.k) ? 'pas' : 'att';
      return `<div class="r3-it ${over ? 'over' : ''}" data-di="${it.id}" data-u="${esc(it.u)}" style="transform:translate3d(${(OW - FW) / 2}px,${30 + y}px,${z}px)">${box(FW, h, d, `<div class="it ${f.cls}" style="position:absolute;inset:0;--uh:${UH3}px">${f.html}</div>`, tint)}</div>`;
    }).join('');
    const posts = [0, OW - 18].map(x => `<div class="r3-it" style="transform:translate3d(${x}px,0,0)">${box(18, OH, D, '', 'post')}</div>`).join('');
    return `<div class="r3-rack" style="width:${OW}px;height:${OH}px;transform:translate(-50%,-50%) translateZ(${D / 2}px)">
      <div class="r3-it">${f3('tp frame', `width:${OW}px;height:${D}px;transform-origin:top;transform:rotateX(-90deg)`) + f3('bt frame', `width:${OW}px;height:${D}px;top:${OH}px;transform-origin:top;transform:rotateX(-90deg)`)
      + f3('lf side', `width:${D}px;height:${OH}px;transform-origin:left;transform:rotateY(90deg)`) + f3('rt side', `width:${D}px;height:${OH}px;left:${OW}px;transform-origin:left;transform:rotateY(90deg)`) + f3('bk frame back', `width:${OW}px;height:${OH}px;transform:translateZ(${-D}px)`)}</div>
      ${posts}${items}<div class="r3-lbl" style="transform:translate3d(0,-34px,0)">${esc(R.n)} · ${R.units} U · ${R.depth} mm</div></div>`;
  }
  function draw3d(stage, R, style) {
    const H = R.units * UH3 + 60, D = R.depth * MM, W = FW + 70;
    stage.innerHTML = `<div class="r3" style="--uh:${UH3}px"><div class="r3-cam">${scene3d(R, style)}</div>
      <div class="r3-ctl"><button type="button" class="btn btn-sm btn-outline-secondary" data-r3v="front">${esc(t('Front'))}</button><button type="button" class="btn btn-sm btn-outline-secondary" data-r3v="side">${esc(t('Side'))}</button><button type="button" class="btn btn-sm btn-outline-secondary" data-r3v="iso">${esc(t('Perspective'))}</button><button type="button" class="btn btn-sm btn-outline-secondary" data-r3v="back">${esc(t('Rear'))}</button>
      <span class="piccola small text-secondary">${esc(t('Drag to rotate · wheel to zoom · devices reaching the back in red'))}</span></div></div>`;
    const r3 = stage.querySelector('.r3'), c = stage.querySelector('.r3-cam');
    const b = r3.getBoundingClientRect(); V.fit = Math.max(.2, Math.min(1.1, (b.height - 150) / (H + D * .5), (b.width - 60) / (W + D * .8)));
    c.style.cssText = 'position:absolute;left:50%;top:55%;width:0;height:0;transform-style:preserve-3d;transform:' + cam();
    const views = { front: [0, 0], side: [-8, -88], iso: [-14, -32], back: [0, 180] };
    r3.addEventListener('click', e => { const v = e.target.closest('[data-r3v]'); if (!v) return; [V.rx, V.ry] = views[v.dataset.r3v]; c.style.transition = 'transform .45s'; c.style.transform = cam(); setTimeout(() => c.style.transition = '', 500) });
    r3.addEventListener('pointerdown', e => {
      if (e.button > 0 || e.target.closest('.r3-ctl')) return; e.preventDefault();
      const x0 = e.clientX, y0 = e.clientY, rx = V.rx, ry = V.ry; let moved = false;
      const mv = ev => { const dx = ev.clientX - x0, dy = ev.clientY - y0; if (!moved && Math.hypot(dx, dy) < 4) return; moved = true; V.ry = ry + dx * .4; V.rx = Math.max(-80, Math.min(80, rx - dy * .3)); c.style.transform = cam() };
      window.addEventListener('pointermove', mv);
      window.addEventListener('pointerup', () => { window.removeEventListener('pointermove', mv); if (!moved) { const it = e.target.closest('[data-u]'); if (it) location.href = it.dataset.u } }, { once: true });
    });
    r3.addEventListener('wheel', e => { e.preventDefault(); V.z = Math.max(.3, Math.min(2.5, V.z * (e.deltaY < 0 ? 1.1 : 1 / 1.1))); c.style.transform = cam() }, { passive: false });
  }

  /* ---------------- suggerimenti ---------------- */
  let tip = null;
  function tipHtml(el) {
    const pk = el.dataset.pi;
    if (pk && PORTS.has(pk)) {
      const [p, d] = PORTS.get(pk);
      return `<b>${esc(p.n)}</b> · ${esc(d.n)}${p.d ? `<small>${esc(p.d)}</small>` : ''}`
        + (p.on ? `<small>${p.c ? `<span class="sw" style="background:${esc(p.c)}"></span>` : ''}${p.p ? '→ ' + esc(p.p) : esc(t('Connected'))}${p.cl ? ' · ' + esc(p.cl) : ''}${p.pl ? ' · ' + esc(t('planned')) : ''}</small>` : `<small>${esc(p.off ? t('Disabled') : t('Free'))}</small>`);
    }
    const it = DEVS.get(el.dataset.di);
    if (!it) return '';
    const cnt = (l, f) => (l || []).filter(f).length;
    const all = [...(it.rj || []), ...(it.sfp || []), ...(it.fp || [])];
    return `<b>${esc(it.n)}</b><small>${esc([it.mf, it.m].filter(Boolean).join(' '))}${it.r ? ' · ' + esc(it.r) : ''}</small>`
      + `<small>U${fmt(it.pos)}${it.h > 1 ? '–' + fmt(it.pos + it.h - 1) : ''} · ${esc(it.face === 'rear' ? t('rear') : t('front'))}${it.fd ? ' · ' + esc(t('full depth')) : ''} · ${esc(it.st)}</small>`
      + (all.length ? `<small>${esc(t('Ports'))}: ${cnt(all, p => p.on)}/${all.length} ${esc(t('connected'))}</small>` : '')
      + ([it.ip, it.sn && 'S/N ' + it.sn, it.at].filter(Boolean).length ? `<small>${esc([it.ip, it.sn && 'S/N ' + it.sn, it.at].filter(Boolean).join(' · '))}</small>` : '');
  }
  document.addEventListener('mouseover', e => {
    const el = e.target.closest('.ndc [data-pi],.ndc [data-di]'); if (!el) { if (tip) tip.hidden = true; return }
    if (!tip) { tip = document.createElement('div'); tip.className = 'ndc-tip'; document.body.appendChild(tip) }
    tip.innerHTML = tipHtml(el); tip.hidden = !tip.innerHTML;
  });
  document.addEventListener('mousemove', e => { if (tip && !tip.hidden) { const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = Math.min(innerWidth - w - 8, e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 18 + h > innerHeight ? e.clientY - h - 10 : e.clientY + 18) + 'px' } });
  document.addEventListener('click', e => {
    const el = e.target.closest('.ndc .it [data-u],.ndc .it[data-u]'); if (!el || e.target.closest('a') || el.closest('.r3')) return;
    const solo = el.closest('.ndc[data-mode=device]');
    if (solo && !el.dataset.pi) return;
    e.preventDefault(); const u = el.dataset.u; if (e.ctrlKey || e.metaKey || e.button === 1) window.open(u, '_blank'); else location.href = u;
  });

  /* ---------------- viste ---------------- */
  function linksHtml(data) {
    const l = data.links || {};
    return (l.prefs ? `<a class="small me-3" href="${esc(l.prefs)}">${esc(t('My preferences'))}</a>` : '')
      + (l.settings ? `<a class="small me-3" href="${esc(l.settings)}">${esc(t('Defaults for everyone'))}</a>` : '');
  }
  function rackView(root, data) {
    const R = data.racks[0]; const p = pref();
    const st = { side: 'front', uh: p.uh || 26, legend: p.labels !== false, mode: '2d', style: STYLES.includes(p.style) ? p.style : 'ndc' };
    root.innerHTML = `<div class="ndc-bar">
      <div class="btn-group" role="group"><button type="button" class="btn btn-sm btn-outline-primary" data-v="front">${esc(t('Front'))}</button><button type="button" class="btn btn-sm btn-outline-primary" data-v="rear">${esc(t('Rear'))}</button><button type="button" class="btn btn-sm btn-outline-primary" data-v="3d">3D</button></div>
      <label class="small text-secondary ms-2 ndc-z">${esc(t('Zoom'))} <input type="range" min="14" max="44" step="1" value="${st.uh}" data-z></label>
      ${styleBar(st.style)}
      <label class="form-check form-check-inline small mb-0 ms-2 ndc-l"><input class="form-check-input" type="checkbox" data-l ${st.legend ? 'checked' : ''}> <span class="form-check-label">${esc(t('Labels'))}</span></label>
      <span class="grow"></span>${linksHtml(data)}
      <span class="ndc-key"><span><i class="lk"></i>${esc(t('connected'))}</span><span><i></i>${esc(t('free'))}</span><span><i style="background:repeating-linear-gradient(135deg,rgba(232,162,0,.6) 0 3px,transparent 3px 6px);border:1px dashed #e8a200"></i>${esc(t('reserved'))}</span></span>
    </div><div class="ndc-stage"></div>`;
    const stage = root.querySelector('.ndc-stage');
    const draw = () => {
      root.querySelectorAll('[data-v]').forEach(b => b.classList.toggle('active', b.dataset.v === (st.mode === '3d' ? '3d' : st.side)));
      root.querySelector('.ndc-z').hidden = root.querySelector('.ndc-l').hidden = st.mode === '3d';
      if (st.mode === '3d') { stage.style.setProperty('--r3h', Math.max(560, Math.min(innerHeight - 220, 900)) + 'px'); draw3d(stage, R, st.style); return }
      stage.classList.toggle('nolegend', !st.legend);
      stage.innerHTML = rackHtml(R, { side: st.side, uh: st.uh, legend: st.legend, sel: data.device, style: st.style })
        + (R.zero.length ? `<div class="zero"><b>${esc(t('Not mounted in units'))}:</b> ${R.zero.map(z => `<a href="${esc(z.u)}">${esc(z.n)}</a>`).join('')}</div>` : '');
      const s = stage.querySelector('.it.sel'); if (s && !draw.done) { draw.done = 1; s.scrollIntoView({ block: 'center' }) }
    };
    root.addEventListener('click', e => {
      const sb = e.target.closest('[data-s]'); if (sb) { st.style = sb.dataset.s; savePref({ style: st.style }); markStyle(root, st.style); draw(); return }
      const b = e.target.closest('[data-v]'); if (!b) return; if (b.dataset.v === '3d') st.mode = '3d'; else { st.mode = '2d'; st.side = b.dataset.v } draw()
    });
    root.addEventListener('input', e => { if (e.target.matches('[data-z]')) { st.uh = +e.target.value; savePref({ uh: st.uh }); draw() } });
    root.addEventListener('change', e => {
      if (e.target.matches('[data-l]')) { st.legend = e.target.checked; savePref({ labels: st.legend }); draw() }
    });
    draw();
  }
  function roomView(root, data) {
    const p = pref(); const st = { side: 'front', uh: p.uhRoom || 14, style: STYLES.includes(p.style) ? p.style : 'ndc' };
    root.innerHTML = `<div class="ndc-bar"><div class="btn-group" role="group"><button type="button" class="btn btn-sm btn-outline-primary" data-v="front">${esc(t('Front'))}</button><button type="button" class="btn btn-sm btn-outline-primary" data-v="rear">${esc(t('Rear'))}</button></div>
      <label class="small text-secondary ms-2">${esc(t('Zoom'))} <input type="range" min="8" max="30" step="1" value="${st.uh}" data-z></label>${styleBar(st.style)}<span class="grow"></span>${linksHtml(data)}
      <span class="ndc-key"><span><i class="lk"></i>${esc(t('connected'))}</span><span><i></i>${esc(t('free'))}</span></span></div><div class="ndc-stage nolegend"></div>`;
    const stage = root.querySelector('.ndc-stage');
    const draw = () => {
      root.querySelectorAll('[data-v]').forEach(b => b.classList.toggle('active', b.dataset.v === st.side));
      if (!data.racks.length) { stage.innerHTML = `<p class="text-secondary">${esc(t('No racks'))}</p>`; return }
      const groups = {}; data.racks.forEach(R => (groups[R.loc || ''] ??= []).push(R));
      stage.innerHTML = `<div class="room">${Object.entries(groups).map(([g, l]) => `<div class="room-g">${g ? `<h3>${esc(g)}</h3>` : ''}<div class="room-row">${l.map(R => rackHtml(R, { side: st.side, uh: st.uh, legend: false, room: true, style: st.style })).join('')}</div></div>`).join('')}</div>`;
    };
    root.addEventListener('click', e => {
      const sb = e.target.closest('[data-s]'); if (sb) { st.style = sb.dataset.s; savePref({ style: st.style }); markStyle(root, st.style); draw(); return }
      const b = e.target.closest('[data-v]'); if (b) { st.side = b.dataset.v; draw() }
    });
    root.addEventListener('input', e => { if (e.target.matches('[data-z]')) { st.uh = +e.target.value; savePref({ uhRoom: st.uh }); draw() } });
    draw();
  }
  function deviceView(root, data) {
    const it = data.item; DEVS.set(String(it.id), it); const uh = data.uh || 40;
    const p = pref(); const style = STYLES.includes(p.style) ? p.style : 'ndc';
    const f = styled(it, 'front', style);
    const all = [...(it.rj || []), ...(it.sfp || []), ...(it.fp || [])];
    const rear = it.rp && it.rp.length ? styled(it, 'rear', style) : null;
    root.innerHTML = `<div class="solo" style="--uh:${uh}px"><div class="face"><div class="it ${f.cls}" data-di="${it.id}" style="height:${Math.max(1, it.h) * uh}px">${f.html}</div></div>
      ${rear ? `<div class="small text-secondary">${esc(t('Rear ports'))}</div><div class="face"><div class="it ${rear.cls}" data-di="${it.id}" style="height:${Math.max(1, it.h) * uh}px">${rear.html}</div></div>` : ''}
      <div class="solo-sum">${all.length ? `<b>${all.filter(p => p.on).length}</b> / ${all.length} ${esc(t('ports connected'))}` : ''}${it.poe ? ' · PoE' : ''}</div>
      <span class="ndc-key"><span><i class="lk"></i>${esc(t('connected'))}</span><span><i></i>${esc(t('free'))}</span><span>${esc(t('Click a port to open it'))}</span></span></div>`;
  }

  function mount(root) {
    if (root.dataset.ready) return; root.dataset.ready = 1;
    const data = JSON.parse(document.getElementById(root.dataset.src).textContent);
    try { T = { ...T, ...JSON.parse(document.getElementById(root.dataset.i18n).textContent) } } catch (_) { }
    PREF = { ...(data.prefs || {}) }; SAVE = data.save || '';
    root.dataset.mode = data.mode;
    if (data.mode === 'rack') rackView(root, data); else if (data.mode === 'room') roomView(root, data); else deviceView(root, data);
  }
  const boot = () => document.querySelectorAll('.ndc[data-src]').forEach(mount);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  document.addEventListener('htmx:afterSettle', boot);
  window.NetboxRK = { face, styled, rackHtml, boot };
})();
