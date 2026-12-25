import { epitaphs, says, finds, findsIn, profile, realms, ui, type Find, type Lang, type RealmId, type Text, type UiKey } from '../content';
import { themes } from '../engine/themes';
import { toRunes } from './runes';

export const $ = <E extends HTMLElement = HTMLElement>(q: string, r: ParentNode = document) => r.querySelector(q) as E;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);

const read = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const write = (k: string, v: string) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } };

// ---------------------------------------------------------------------- state
export const state = {
  lang: ((read('nr.lang') as Lang) || (navigator.language.toLowerCase().startsWith('id') ? 'id' : 'en')) as Lang,
  found: new Set<string>(((): string[] => { try { return JSON.parse(read('nr.found') || '[]'); } catch { return []; } })().filter((id) => finds.some((f) => f.id === id))),
  sound: false,
  realm: null as RealmId | null,
  tipSeen: read('nr.tip') === '1',
};
export const L = (t: Text) => t[state.lang];
export const tr = (k: UiKey, v: Record<string, string | number> = {}) => (ui[k] as Text)[state.lang].replace(/\{(\w+)\}/g, (_, n) => String(v[n] ?? ''));
export const saveFound = () => write('nr.found', JSON.stringify([...state.found]));
export const saveLang = () => write('nr.lang', state.lang);
export const saveTip = () => { state.tipSeen = true; write('nr.tip', '1'); };
export const realmOf = (id: RealmId) => realms.find((r) => r.id === id)!;
const ORDER: RealmId[] = ['midgard', 'vanaheim', 'jotunheim', 'svartalfheim', 'alfheim', 'niflheim', 'muspelheim', 'helheim', 'asgard'];
export const nextRealm = (from: RealmId | null): RealmId | null => {
  const i = from ? ORDER.indexOf(from) : -1;
  for (let k = 1; k <= 9; k++) { const r = ORDER[(i + k) % 9]; if (r !== from && findsIn(r).some((f) => !state.found.has(f.id))) return r; }
  return null;
};

/** Where the gate leads: the next realm with something left to find, or simply the next one once all is found. */
export const onward = (from: RealmId): RealmId => nextRealm(from) ?? ORDER[(ORDER.indexOf(from) + 1) % 9];

const I = {
  x: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3l14 14M17 3L3 17"/></svg>',
  l: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 3l-7 7 7 7"/></svg>',
  r: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 3l7 7-7 7"/></svg>',
  on: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 8v4h3l4 3.5v-11L6 8zM13 7.2c1.4 1.5 1.4 4.1 0 5.6M15.4 5c2.6 2.8 2.6 7.2 0 10"/></svg>',
  off: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 8v4h3l4 3.5v-11L6 8zM13 8l4.5 4.5M17.5 8L13 12.5"/></svg>',
};

const pips = (id: RealmId) => `<span class="pips">${findsIn(id).map((f) => `<i class="${state.found.has(f.id) ? 'f' : ''}"></i>`).join('')}</span>`;
const count = (id: RealmId) => tr('found', { n: findsIn(id).filter((f) => state.found.has(f.id)).length, m: findsIn(id).length });

// ------------------------------------------------------------------------ hub
export function renderHero() {
  document.documentElement.lang = state.lang;
  $('#hero .role').textContent = L(profile.role);
  $('#hero .intro').textContent = tr('intro');
  const to = nextRealm(null) ?? 'midgard';
  $('#hero .acts').innerHTML = `<button class="btn" type="button" data-go="${to}">${tr(state.found.size ? 'resume' : 'start', { r: realmOf(to).name })}</button><button class="btn quiet" type="button" data-saga>${tr('list')}</button>`;
  $('#hero .pick').textContent = tr('pick');
}

export function renderBar() {
  $('#home').className = 'chip txt';
  $('#home').innerHTML = `${I.l}<span>${tr('tree')}</span>`;
  $('#home').setAttribute('aria-label', tr('tree'));
  $('#nav').innerHTML = `
    <button class="chip txt" type="button" data-saga>${tr('saga')}</button>
    <button class="chip txt" type="button" data-contact>${tr('contact')}</button>
    <button class="chip" type="button" data-sound aria-pressed="${state.sound}" aria-label="${tr(state.sound ? 'soundOff' : 'soundOn')}" title="${tr(state.sound ? 'soundOff' : 'soundOn')}">${state.sound ? I.on : I.off}</button>
    <button class="chip" type="button" data-lang aria-label="${tr('lang')}" title="${tr('lang')}">${state.lang === 'en' ? 'ID' : 'EN'}</button>`;
}

export function renderLabels() {
  $('#labels').innerHTML = realms.map((r) => `<button class="lab" type="button" data-go="${r.id}" data-lab="${r.id}" aria-label="${r.name}. ${count(r.id)}"><span class="tag"><b>${r.name}</b>${pips(r.id)}</span><span class="line">${esc(L(r.line))}</span></button>`).join('')
    + `<button class="lab" type="button" data-contact data-lab="messenger" aria-label="${tr('messenger')}"><span class="line">${tr('messenger')}</span></button>`
    + Object.entries({ ...epitaphs, ...says }).map(([k, t]) => `<div class="epi" data-epi="${k}" style="opacity:0">${esc(L(t))}</div>`).join('');
}

// ---------------------------------------------------------------------- realm
const MAP_POS: Record<RealmId, [number, number]> = {
  asgard: [74, 20], vanaheim: [32, 40], alfheim: [116, 40], midgard: [74, 70], jotunheim: [24, 78], svartalfheim: [124, 78], niflheim: [42, 118], muspelheim: [106, 118], helheim: [74, 128],
};
export function renderHere(hint = '') {
  if (!state.realm) return;
  const r = realmOf(state.realm), left = findsIn(r.id).some((f) => !state.found.has(f.id));
  const nx = onward(r.id);
  $('#way').textContent = realmOf(nx).name;
  $('#here').innerHTML = `<h2>${r.name}</h2><div class="st">${pips(r.id)}<span>${count(r.id)}</span></div>`
    + (hint ? `<p class="hint">${esc(hint)}</p>` : '')
    + (left && !hint ? `<button type="button" data-hint>${tr('hint')}</button>` : '')
    + `<button class="next" type="button" data-go="${nx}"><span>${tr('next', { r: realmOf(nx).name })}</span>${I.r}</button>`;
  $('#map').setAttribute('aria-label', tr('world'));
  $('#map').innerHTML = `<svg viewBox="0 0 148 148" fill="none" stroke="currentColor" stroke-width="1.5" opacity=".5"><path d="M74 20V128M74 58C60 58 40 52 32 40M74 58C88 58 108 52 116 40M74 88C58 90 36 88 24 78M74 88C90 90 112 88 124 78M74 104C64 106 52 110 42 118M74 104C84 106 96 110 106 118"/></svg>`
    + realms.map((q) => `<button type="button" data-go="${q.id}" class="${findsIn(q.id).every((f) => state.found.has(f.id)) ? 'done' : ''}" ${q.id === r.id ? 'aria-current="page"' : ''} aria-label="${q.name}. ${count(q.id)}" style="left:${(MAP_POS[q.id][0] / 148) * 100}%;top:${(MAP_POS[q.id][1] / 148) * 100}%"><i></i></button>`).join('');
}

export function mist(on: boolean, id?: RealmId, fast = false) {
  const m = $('#mist');
  if (id) m.style.setProperty('--fog', themes[id].abyss); else if (on) m.style.setProperty('--fog', themes.hub.abyss);
  m.classList.toggle('fast', fast);
  m.classList.toggle('on', on);
}
export function titleCard(id: RealmId | null, inside = false) {
  const c = $('#card');
  if (!id) { c.classList.remove('on'); return; }
  const r = realmOf(id);
  if (!inside) c.innerHTML = `<div class="runic">${toRunes(r.norse)}</div><h2>${r.name}</h2><p>${esc(L(r.line))}</p><div class="load"><i></i></div>`;
  c.classList.toggle('in', inside);
  c.classList.toggle('lit', inside);
  c.classList.add('on');
}
export const loadBar = (k: number) => { const i = $('#card .load i'); if (i) i.style.width = `${Math.round(k * 100)}%`; };

let toastT = 0;
export function toast(s: string) {
  const t = $('#toast');
  t.textContent = s; t.classList.add('on');
  clearTimeout(toastT); toastT = window.setTimeout(() => t.classList.remove('on'), 2600);
}

export function tip() {
  const t = $('#tip');
  if (state.tipSeen) { t.hidden = true; return; }
  t.innerHTML = `<p>${tr(matchMedia('(pointer: coarse)').matches ? 'moveTouch' : 'moveDesk')}</p><button type="button" data-tip>${tr('gotIt')}</button>`;
  t.hidden = false;
}

// ----------------------------------------------------------------------- slab
/** A runestone band: two painted lines with the title in runes between them, ending in a serpent's head. */
function band(host: HTMLElement, text: string) {
  const w = host.clientWidth, h = host.clientHeight;
  host.querySelector('.band')?.remove();
  const small = innerWidth < 820;
  const y = small ? 27 : 32, x = 32, end = w - (small ? 74 : 84);
  const path = small ? `M 20 ${y} L ${end} ${y}` : `M ${x} ${h - 34} L ${x} ${y + 34} Q ${x} ${y} ${x + 34} ${y} L ${end} ${y}`;
  const len = small ? end - 20 : h - 34 - y - 34 + 50 + (end - x - 34);
  // Whole words only: as many repeats as fit, or as many words as fit once.
  const size = (r: string) => [...r].length * 20;
  let runes = toRunes(text);
  while (size(runes) > len - 20 && runes.includes('᛫')) runes = runes.slice(0, runes.lastIndexOf('᛫'));
  const line = Array(Math.max(1, Math.floor(len / (size(runes) + 40)))).fill(runes).join(' ᛭ ');
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('class', 'band'); s.setAttribute('viewBox', `0 0 ${w} ${h}`); s.setAttribute('aria-hidden', 'true');
  s.innerHTML = `<defs><path id="bp" d="${path}" transform="translate(0 0)"/><mask id="bm" maskUnits="userSpaceOnUse" x="0" y="0" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/><path d="${path}" stroke="#000" stroke-width="27" fill="none"/></mask></defs>
    <path d="${path}" stroke="currentColor" stroke-width="30.5" fill="none" mask="url(#bm)"/>
    ${small ? '' : `<path d="M ${x - 14.5} ${h - 35} C ${x - 14} ${h - 18} ${x + 2} ${h - 12} ${x + 10} ${h - 20} C ${x + 6} ${h - 22} ${x + 13} ${h - 24} ${x + 14.5} ${h - 35}" stroke="currentColor" stroke-width="1.75" fill="none"/>`}
    <text dy="7.5"><textPath href="#bp" startOffset="8">${line}</textPath></text>
    <g transform="translate(${end} ${y})" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linejoin="round">
      <path d="M0 -14.5 C14 -21 34 -17 46 -5 C53 2 50 9 42 8 C34 7 30 3 24 6 C28 13 20 17 0 14.5"/>
      <path d="M9 -3 C15 -11 26 -10 31 -3 C24 2 14 3 9 -3Z" fill="currentColor"/>
      <path d="M46 -5 C54 -8 58 -14 55 -19 M24 6 C30 12 38 14 44 12"/>
      <path d="M0 -14.5 V14.5"/>
    </g>`;
  host.prepend(s);
  const t = s.querySelector('text')!;
  const spare = (len - 22 - t.getComputedTextLength()) / [...line].length;
  t.style.letterSpacing = `${Math.min(18, Math.max(1, 7 + spare)).toFixed(2)}px`;
}

function facts(f: Find) {
  const d: string[] = [];
  if (f.built) d.push(`<dt>${tr('builtWith')}</dt><dd>${esc(f.built)}</dd>`);
  if (f.platforms) d.push(`<dt>${tr(f.kind === 'job' ? 'platforms' : 'on')}</dt><dd>${esc(f.platforms)}</dd>`);
  return d.length ? `<dl class="spec">${d.join('')}</dl>` : '';
}
const strip = (f: Find) => f.images ? `<div class="strip${f.wide ? ' wide' : ''}">${f.images.map((m, i) => `<button type="button" data-shot="${f.id}:${i}"><img src="${m.src}" alt="${esc(L(m.alt))}" width="${f.size?.[0] ?? 591}" height="${f.size?.[1] ?? 1280}" loading="lazy"></button>`).join('')}</div>` : '';
const bodyOf = (f: Find) => [
  `<p class="lead">${esc(L(f.lead))}</p>`,
  ...(f.body ?? []).map((b) => `<p>${esc(L(b))}</p>`),
  f.stat ? `<div class="stat"><b>${esc(f.stat.value)}</b><span>${esc(L(f.stat.label))}</span></div>` : '',
  f.points ? `<ul class="pts">${f.points.map((p) => `<li>${esc(L(p))}</li>`).join('')}</ul>` : '',
  f.groups ? `<div class="grp">${f.groups.map((g) => `<div><h3>${esc(L(g.name))}</h3><ul>${g.items.map((i) => `<li>${esc(i)}</li>`).join('')}</ul></div>`).join('')}</div>` : '',
  strip(f), facts(f),
  f.link ? `<p><a href="${f.link.href}" target="_blank" rel="noopener">${f.link.label}</a></p>` : '',
].join('');
const org = (f: Find) => f.org ? `<p class="org">${esc(f.org)}<span>${[f.when && L(f.when), f.terms && L(f.terms)].filter(Boolean).join(' · ')}</span></p>` : '';

let openFind: Find | null = null;
export function openPanel(id: string) {
  const f = finds.find((q) => q.id === id)!;
  openFind = f;
  const p = $('#panel');
  const nx = nextRealm(f.realm), done = findsIn(f.realm).every((q) => state.found.has(q.id));
  p.innerHTML = `<button class="x" type="button" data-close aria-label="${tr('closeX')}">${I.x}</button>
    <div class="in" tabindex="-1"><p class="kind">${esc(L(f.relic))}</p><h2 id="panel-title" tabindex="-1">${esc(f.title)}</h2>${org(f)}${bodyOf(f)}
    <p class="myth">${esc(L(f.myth))}</p>
    <div class="foot"><button class="btn" type="button" data-close>${tr('close')}</button>${done && nx ? `<button class="btn quiet" type="button" data-go="${nx}">${tr('next', { r: realmOf(nx).name })}</button>` : ''}</div></div>`;
  p.hidden = false;
  document.body.dataset.panel = id;
  requestAnimationFrame(() => { band(p, f.title); $('#panel-title').focus({ preventScroll: true }); });
}
export function closePanel() { $('#panel').hidden = true; delete document.body.dataset.panel; openFind = null; }
export const panelOpen = () => openFind?.id ?? null;
new ResizeObserver(() => { if (openFind) band($('#panel'), openFind.title); }).observe($('#panel'));

// ----------------------------------------------------------------------- list
export function openSaga(noGl = false) {
  const d = $<HTMLDialogElement>('#saga');
  const row = (f: Find) => `<article class="row" id="s-${f.id}"><div class="side"><img src="cards/${f.realm}.jpg" alt="" loading="lazy"><p>${tr('hiddenIn', { r: realmOf(f.realm).name })}</p>${noGl ? '' : `<button type="button" data-go="${f.realm}">${tr('fly')}</button>`}</div>
    <div class="main"><h4>${esc(f.title)}</h4>${org(f)}${bodyOf(f)}</div></article>`;
  const by = (k: Find['kind']) => finds.filter((f) => f.kind === k);
  const me = by('about')[0];
  const jobs = ['infashion', 'jangkar', 'dimata'].map((id) => finds.find((f) => f.id === id)!);
  d.innerHTML = `<div class="page">${noGl ? '' : `<button class="btn topx" type="button" data-closesaga>${tr('closeX')}</button>`}
    <header><h2 id="saga-title">${profile.name}</h2><p class="role">${esc(L(profile.role))}. ${esc(L(profile.place))}</p><p class="lead">${esc(L(me.lead))}</p>${(me.body ?? []).map((b) => `<p class="body">${esc(L(b))}</p>`).join('')}
    ${noGl ? `<p class="body">${tr('noGl')}</p>` : ''}<p class="body"><a href="mailto:${profile.email}">${profile.email}</a></p></header>
    <section class="sec"><h3>${tr('work')}</h3>${jobs.map(row).join('')}</section>
    <section class="sec"><h3>${tr('projects')}</h3>${by('project').map(row).join('')}</section>
    <section class="sec"><h3>${tr('tools')}</h3>${by('skills').map(row).join('')}</section></div>`;
  if (!d.open) d.showModal();
  d.scrollTop = 0;
}

export function openContact(note = '') {
  const d = $<HTMLDialogElement>('#contact');
  const li = (k: string, v: string, href: string, copy = false) => `<li><span>${k}</span><a href="${href}"${href.startsWith('http') ? ' target="_blank" rel="noopener"' : ''}>${v}</a>${copy ? `<button type="button" data-copy="${v}">${tr('copy')}</button>` : ''}</li>`;
  d.innerHTML = `<button class="x" style="top:22px" type="button" data-closecontact aria-label="${tr('closeX')}">${I.x}</button>
    <h2 id="contact-title">${tr('contactTitle')}</h2>${note ? `<p style="color:var(--ember)">${note}</p>` : ''}<p>${tr('contactLead')}</p><p>${tr('open')}</p>
    <ul class="cl">${li(tr('email'), profile.email, `mailto:${profile.email}`, true)}${li('LinkedIn', 'linkedin.com/in/awenwijaya', profile.linkedin)}${li('GitHub', 'github.com/awenwijaya', profile.github)}${li(tr('phone'), profile.phone, `tel:${profile.phone.replace(/\s/g, '')}`, true)}</ul>
    ${state.found.size ? `<p style="margin-top:18px"><button type="button" class="btn quiet" style="padding:0;font-size:15px" data-forget>${tr('restart')}</button></p>` : ''}`;
  if (!d.open) d.showModal();
}

let shotAt: [Find, number] | null = null;
export function openShot(id: string, i: number) {
  const f = finds.find((q) => q.id === id)!;
  const n = f.images!.length;
  i = (i + n) % n; shotAt = [f, i];
  const d = $<HTMLDialogElement>('#shots');
  d.setAttribute('aria-label', f.title);
  d.innerHTML = `<figure><img src="${f.images![i].src}" alt="${esc(L(f.images![i].alt))}"><figcaption>${esc(L(f.images![i].alt))}</figcaption></figure>
    <button class="p" type="button" data-step="-1" aria-label="${tr('prevShot')}">${I.l}</button><button class="n" type="button" data-step="1" aria-label="${tr('nextShot')}">${I.r}</button><button class="c" type="button" data-closeshot aria-label="${tr('closeX')}">${I.x}</button>`;
  if (!d.open) d.showModal();
}
export function stepShot(k: number) { if (shotAt) { openShot(shotAt[0].id, shotAt[1] + k); $(`#shots [data-step="${k}"]`)?.focus(); } }

export function renderAll() {
  renderHero(); renderBar(); renderLabels(); renderHere();
  if (!$('#tip').hidden) tip();
  if (openFind) openPanel(openFind.id);
  if ($<HTMLDialogElement>('#saga').open) { const y = $('#saga').scrollTop; openSaga(document.body.dataset.mode === 'list'); $('#saga').scrollTop = y; }
}
