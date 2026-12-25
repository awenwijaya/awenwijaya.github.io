import '@fontsource/faculty-glyphic/latin-400.css';
import '@fontsource/noto-sans-runic/runic-400.css';
import './style.css';
import { finds, findsIn, realms, says, type RealmId } from './content';
import { Sound } from './engine/audio';
import { themes } from './engine/themes';
import { World } from './engine/world';
import * as U from './ui/ui';

const { $, state, tr } = U;
const body = document.body;
const sound = new Sound();
let world: World | null = null;
let busy = false;
let queued: string | null = null;

const isRealm = (s: string): s is RealmId => realms.some((r) => r.id === s);
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));
const hash = () => location.hash.slice(1);
const go = (h: string) => { if (hash() === h) void route(); else location.hash = h; };

// -------------------------------------------------------------------- routing
async function route() {
  const h = hash();
  if (!world) return;
  if (busy) { queued = h; return; }
  if (h === 'work') { U.openSaga(); world.paused = true; return; }
  if (isRealm(h)) { if (state.realm !== h) await enter(h); }
  else if (state.realm) await leave();
  if (queued !== null) { queued = null; void route(); }
}

async function enter(id: RealmId) {
  const w = world!;
  busy = true;
  closePanel(false);
  $('#prompt').hidden = true;
  const from = state.realm;
  if (!from) { body.dataset.mode = 'cross'; await w.approach(id); }
  U.titleCard(id);
  U.mist(true, id, !!from);
  await wait(w.reduced ? 0 : from ? 320 : 480);
  const shown = performance.now();
  try {
    await w.enter(id, U.loadBar);
  } catch (e) {
    console.error(e);
    busy = false;
    $('#card').innerHTML = `<p>${tr('loadFail')}</p>`;
    U.toast(tr('loadFail'));
    await wait(1800);
    U.titleCard(null); U.mist(false);
    state.realm = null; w.leave(); body.dataset.mode = 'hub';
    history.replaceState(null, '', location.pathname + location.search);
    return;
  }
  state.realm = id;
  for (const r of w.realm!.relics) r.found = state.found.has(r.id);
  sound.realm(themes[id].tone);
  U.renderHere();
  await wait(Math.max(0, 750 - (performance.now() - shown)));
  body.dataset.mode = 'realm';
  U.mist(false, id);
  U.titleCard(id, true);
  setTimeout(() => U.titleCard(null), 1500);
  setTimeout(() => { if (state.realm === id) U.tip(); }, 2400);
  busy = false;
  (document.activeElement as HTMLElement)?.blur?.();
}

async function leave() {
  busy = true;
  closePanel(false);
  $('#tip').hidden = true; $('#prompt').hidden = true;
  U.mist(true, undefined, true);
  await wait(320);
  state.realm = null;
  world!.leave();
  sound.realm(themes.hub.tone);
  U.renderHero(); U.renderLabels();
  body.dataset.mode = 'hub';
  U.mist(false);
  busy = false;
}

// ---------------------------------------------------------------------- finds
function look() {
  const p = world?.near;
  if (!p || U.panelOpen()) return;
  world!.view(p);
  $('#prompt').hidden = true;
  const isNew = !state.found.has(p.id);
  if (isNew) { state.found.add(p.id); p.found = true; U.saveFound(); sound.bell(); U.toast(tr('newFind', { t: finds.find((f) => f.id === p.id)!.title })); }
  if (!state.tipSeen) { U.saveTip(); $('#tip').hidden = true; }
  U.openPanel(p.id);
  U.renderHere();
}
let told = state.found.size === finds.length;
/** On to the next realm: through the gate, by key, or from the prompt. */
function onward() { if (state.realm && !busy) { sound.bell(false); go(U.onward(state.realm)); } }
function closePanel(back = true) {
  if (!U.panelOpen()) return;
  U.closePanel();
  world?.unview();
  U.renderHere();
  if (back) $('#world').focus({ preventScroll: true });
  if (back && !told && state.found.size === finds.length) { told = true; setTimeout(() => U.openContact(tr('allDone')), 700); }
}
function hint() {
  const w = world!, r = state.realm;
  if (!r) return;
  const f = findsIn(r).filter((q) => !state.found.has(q.id)).map((q) => ({ q, p: w.realm!.relics.find((x) => x.id === q.id)! })).sort((a, b) => a.p.near - b.p.near)[0];
  if (!f) return;
  for (const q of w.realm!.relics) q.reveal = 0;
  f.p.reveal = 9;
  sound.bell(false);
  U.renderHere(U.L(f.q.hint));
  setTimeout(() => { if (state.realm === r) U.renderHere(); }, 9000);
}

// ---------------------------------------------------------------- frame to DOM
let names: Record<string, HTMLElement> = {};
let epis: [HTMLElement, string][] = [];
let shownPrompt = '';
const place = (e: HTMLElement, x: number, y: number, up = 0) => { e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,${-up}%)`; };
function cacheLabels() {
  names = Object.fromEntries([...document.querySelectorAll<HTMLElement>('[data-lab]')].map((e) => [e.dataset.lab!, e]));
  epis = [...document.querySelectorAll<HTMLElement>('[data-epi]')].map((e) => [e, e.dataset.epi!]);
}
function frame() {
  const w = world!;
  if (!names.midgard?.isConnected) cacheLabels();
  const hub = w.mode === 'hub';
  for (const [id, e] of Object.entries(names)) {
    const show = hub && w.hubFade > 0.75 && body.dataset.mode === 'hub';
    if (!show) { if (e.style.visibility !== 'hidden') { e.style.visibility = 'hidden'; e.style.opacity = '0'; } continue; }
    const a = w.hubAnchor(id as RealmId);
    const back = w.facing(id as RealmId) < -4;
    e.style.visibility = a.on ? 'visible' : 'hidden';
    e.style.opacity = back ? '.35' : '1';
    const half = e.offsetWidth / 2 + 4;
    place(e, Math.min(innerWidth - half, Math.max(half, a.x)), a.y);
  }
  const quiet = hub || U.panelOpen() || $('#card').classList.contains('on');
  let voice = '', best = 1e9;                    // one person speaks at a time: the nearest
  if (!quiet) for (const l of w.realm?.labels ?? []) { const d = w.away(l.pos) / l.r; if (l.key in says && d < 1 && d < best) { best = d; voice = l.key; } }
  for (const [e, k] of epis) {
    const l = quiet || (k in says && k !== voice) ? undefined : w.realm?.labels.find((q) => q.key === k);
    const a = l && w.project(l.pos);
    const on = !!a && a.on && w.away(l.pos) < l.r;
    e.style.opacity = on ? '1' : '0';
    if (on) { const half = e.offsetWidth / 2 + 14, top = e.offsetHeight + 76, x = a.y < top ? a.x + half + 70 : a.x;   // a giant's words go beside the head, not over it
      place(e, Math.min(innerWidth - half, Math.max(half, x)), Math.max(top, a.y), 100); }
  }
  const b = $('#prompt'), n = hub || busy || U.panelOpen() ? null : w.near;
  if (n) {
    const key = n.id + n.found + state.lang;
    if (shownPrompt !== key || b.hidden) { shownPrompt = key; b.innerHTML = `${w.low ? '' : '<kbd>E</kbd>'}${tr(n.found ? 'again' : 'look')}`; b.hidden = false; }
    const a = w.project(n.pos, 1.1);
    const low = innerHeight - 236, high = a.y < 180;         // something tall: keep the prompt off its face, at the hero's feet
    place(b, high ? innerWidth / 2 : Math.min(innerWidth - 100, Math.max(100, a.x)), high ? low : Math.min(low, a.y - 50));
  } else if (w.atGate && !hub && !busy && !U.panelOpen()) {
    const to = U.realmOf(U.onward(w.realm!.id)).name, key = 'gate' + to + state.lang;
    if (shownPrompt !== key || b.hidden) { shownPrompt = key; b.innerHTML = `${w.low ? '' : '<kbd>E</kbd>'}${tr('enter', { r: to })}`; b.hidden = false; }
    const a = w.project(w.realm!.gate!.pos, 2.2), half = b.offsetWidth / 2 + 12;
    place(b, Math.min(innerWidth - half, Math.max(half, a.on ? a.x : innerWidth / 2)), Math.min(innerHeight - 236, Math.max(90, a.on ? a.y : innerHeight - 236)));
  } else if (!b.hidden) b.hidden = true;
  const g = quiet || busy || w.atGate ? null : w.realm?.gate, way = $('#way'), mid = g && g.near < 34 ? w.project(g.pos, 2.4) : null;
  way.style.opacity = mid?.on ? '1' : '0';
  if (g && mid?.on) { const half = way.offsetWidth / 2 + 10; place(way, Math.min(innerWidth - half, Math.max(half, mid.x)), Math.max(w.portrait ? 160 : 112, w.project(g.top).y), 100); }   // on the arch when the sky above it is off screen
  sound.speed(w.mode === 'realm' ? w.speed : 4);
}

// --------------------------------------------------------------------- events
document.addEventListener('click', (e) => {
  const t = (e.target as HTMLElement).closest<HTMLElement>('button, a');
  if (!t) return;
  const d = t.dataset;
  if (d.go) { for (const q of document.querySelectorAll<HTMLDialogElement>('dialog[open]')) q.close(); go(d.go); }
  else if (t.id === 'home') go('');
  else if ('saga' in d) go('work');
  else if ('closesaga' in d) $<HTMLDialogElement>('#saga').close();
  else if ('contact' in d) U.openContact();
  else if ('closecontact' in d) $<HTMLDialogElement>('#contact').close();
  else if ('sound' in d) { state.sound = !state.sound; sound.toggle(state.sound); U.renderBar(); $('[data-sound]').focus(); }
  else if ('lang' in d) { state.lang = state.lang === 'en' ? 'id' : 'en'; U.saveLang(); U.renderAll(); $('[data-lang]').focus(); }
  else if ('hint' in d) hint();
  else if ('tip' in d) { U.saveTip(); $('#tip').hidden = true; }
  else if (t.id === 'prompt') { if (world?.near) look(); else world?.passGate(); }
  else if ('close' in d) closePanel();
  else if (d.shot) { const [id, i] = d.shot.split(':'); U.openShot(id, +i); }
  else if (d.step) U.stepShot(+d.step);
  else if ('closeshot' in d) $<HTMLDialogElement>('#shots').close();
  else if (d.copy) {
    navigator.clipboard?.writeText(d.copy).then(() => { t.textContent = tr('copied'); setTimeout(() => (t.textContent = tr('copy')), 1600); })
      .catch(() => { const a = t.previousElementSibling; if (a) getSelection()?.selectAllChildren(a); });
  } else if ('forget' in d) {
    state.found.clear(); told = false; U.saveFound();
    world?.realm?.relics.forEach((r) => (r.found = false));
    $<HTMLDialogElement>('#contact').close(); U.renderAll();
  }
});
$('#saga').addEventListener('close', () => {
  if (world) world.paused = false;
  if (hash() === 'work') { history.replaceState(null, '', state.realm ? `#${state.realm}` : location.pathname + location.search); }
});
for (const id of ['contact', 'shots']) $(`#${id}`).addEventListener('click', (e) => { if (e.target === e.currentTarget || (e.target as HTMLElement).tagName === 'FIGURE') (e.currentTarget as HTMLDialogElement).close(); });
$('#shots').addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') U.stepShot(-1); if (e.key === 'ArrowRight') U.stepShot(1); });
$('#panel').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); closePanel(); } });
$('#labels').addEventListener('pointerover', (e) => { const id = (e.target as HTMLElement).closest<HTMLElement>('[data-lab]')?.dataset.lab; if (id && isRealm(id)) world?.warm(id); });
const mapName = (e: Event) => {
  const id = (e.target as HTMLElement).closest<HTMLElement>('[data-go]')?.dataset.go;
  let n = $('#mapname');
  if (!n) { n = document.createElement('div'); n.id = 'mapname'; document.body.append(n); }
  const on = !!id && (e.type === 'pointerover' || e.type === 'focusin');
  n.hidden = !on;
  if (on) n.textContent = U.realmOf(id as RealmId).name;
};
for (const k of ['pointerover', 'pointerout', 'focusin', 'focusout']) $('#map').addEventListener(k, mapName);
addEventListener('hashchange', () => void route());

// ----------------------------------------------------------------------- boot
async function boot() {
  U.renderHero(); U.renderBar(); U.renderLabels();
  void document.fonts.load('40px "Noto Sans Runic"', 'ᚠ');
  try {
    const w = new World($<HTMLCanvasElement>('#world'), {
      hover: (id) => { for (const e of Object.values(names)) e.classList.toggle('on', e.dataset.lab === id); if (id && id !== 'messenger') w.warm(id); },
      pick: (id) => { if (id === 'messenger') U.openContact(); else go(id); },
      frame,
      step: () => sound.step(),
      cross: onward,
    });
    $('#world').setAttribute('aria-label', tr('world'));
    w.input.onKey = (c) => {
      if (busy || w.mode !== 'realm') return false;
      if (U.panelOpen()) { if (c === 'Escape' || c === 'KeyE') { closePanel(); return true; } return false; }
      if ((c === 'KeyE' || c === 'Enter') && w.near) { look(); return true; }
      if ((c === 'KeyE' || c === 'Enter') && w.atGate) { w.passGate(); return true; }
      if (c === 'KeyN') { onward(); return true; }
      if (c === 'KeyH') { hint(); return true; }
      if (c === 'Escape' || c === 'KeyM') { go(''); return true; }
      return false;
    };
    await w.loadHub(() => {});
    world = w;
    body.dataset.mode = 'hub';
    w.start();
    if (import.meta.env.DEV) Object.assign(window, { world: w, U, look });
    await route();
  } catch (e) {
    console.error(e);
    body.dataset.mode = 'list';
    U.openSaga(true);
    $('#saga').addEventListener('cancel', (ev) => ev.preventDefault());
  }
}
void boot();
