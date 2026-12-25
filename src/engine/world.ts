import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { realms, type RealmId } from '../content';
import { Dome, loadSurfaces, makeSky, setAir } from './air';
import { Drift, makeHalos, makeLights } from './atmosphere';
import { Grade } from './grade';
import { Huginn } from './huginn';
import { Input } from './input';
import { clock, dress, makeKit } from './materials';
import { Figure } from './person';
import { Realm, type Meta, type RelicPoint } from './realm';
import { themes } from './themes';
import { makeCrowns, makePeaks, makeSea, NO_MIRROR, type WildAssets } from './wild';

const { damp, clamp, smoothstep, lerp } = T.MathUtils;
const asset = (p: string) => new URL(`world/${p}`, document.baseURI).href;
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const ISLAND = 3.6;
const WALK = 4.4, RUN = 8.2, GRAVITY = 21, JUMP = 7.4, EYE = 1.5;

export interface Anchor { x: number; y: number; on: boolean; depth: number }
export interface Hooks {
  hover(id: RealmId | 'messenger' | null): void;
  pick(id: RealmId | 'messenger'): void;
  frame(): void;
  step(): void;
  /** The hero walked through the gate to the next realm. */
  cross(): void;
}

export class World {
  mode: 'hub' | 'realm' = 'hub';
  realm: Realm | null = null;
  near: RelicPoint | null = null;
  viewing: RelicPoint | null = null;
  /** Close enough to the gate to be asked, and not busy with a find. */
  atGate = false;
  private side: number | null = null;
  private crossed = false;
  input: Input;
  paused = false;
  reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  hovered: RealmId | 'messenger' | null = null;
  readonly low: boolean;

  private r: T.WebGLRenderer;
  private cam = new T.PerspectiveCamera(40, 1, 0.2, 900);
  private composer?: EffectComposer;
  private pass?: RenderPass;
  private bloom?: UnrealBloomPass;
  private grade?: Grade;
  private dome: Dome;
  private wild!: WildAssets;
  private loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  private dpr: number;
  private raven!: Huginn;
  private hero!: Figure;
  private ledge!: T.Group;
  private folk = new Map<string, Promise<T.Object3D>>();
  private last = 0;
  private slow = 0;
  private frames = 0;

  // hub
  private hub = new T.Scene();
  private hubDrift!: Drift;
  private spots = {} as Record<RealmId | 'messenger', T.Vector3>;
  private minis = {} as Record<RealmId, T.Group>;
  private spin = 0;
  private spinV = 0;
  private lift = 0;
  private zoomHub = 1;
  private dive: { to: RealmId; t: number } | null = null;
  private emerge = 0;
  private emergeFrom = new T.Vector3();

  // on foot
  private pos = new T.Vector3();
  private vel = new T.Vector3();
  private heading = 0;
  private turn = 0;
  private grounded = true;
  private airTime = 0;
  private idle = 0;
  private stuck = 0;
  private route: T.Vector3[] = [];
  private face: T.Vector3 | null = null;
  private yaw = 0;
  private pitch = 0.2;
  private dist = 6.4;
  private arm = 6.4;
  private nudge = 0;
  private arrive = 0;
  private eye = new T.Vector3();
  private at = new T.Vector3();
  private offset = new T.Vector2();
  private blend = 0;
  private marker!: T.Mesh;

  constructor(private canvas: HTMLCanvasElement, private hooks: Hooks) {
    const coarse = matchMedia('(pointer: coarse)').matches;
    this.low = coarse || (navigator as { deviceMemory?: number }).deviceMemory! <= 4;
    this.dpr = Math.min(devicePixelRatio, this.low ? 1.6 : 2);
    this.r = new T.WebGLRenderer({ canvas, antialias: this.low, powerPreference: 'high-performance' });
    this.r.toneMapping = T.ACESFilmicToneMapping;
    this.cam.layers.enable(NO_MIRROR);
    this.dome = new Dome(this.low ? 384 : 768, this.low ? 4 : 2, this.low ? 12 : 22, clock.uTime);
    this.r.shadowMap.enabled = true;
    this.r.shadowMap.type = T.PCFShadowMap;
    if (!this.low) {
      const rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 });
      this.composer = new EffectComposer(this.r, rt);
      this.pass = new RenderPass(this.hub, this.cam);
      this.bloom = new UnrealBloomPass(new T.Vector2(4, 4), 0.42, 0.62, 1.0);
      this.composer.addPass(this.pass);
      this.composer.addPass(this.bloom);
      this.composer.addPass((this.grade = new Grade()));
    }
    this.input = new Input(canvas);
    this.input.onTap = (p) => this.tap(p);
    addEventListener('resize', () => this.resize());
    this.resize();
  }

  // ------------------------------------------------------------------ loading
  async loadHub(progress: (k: number) => void) {
    const [spots] = await Promise.all([fetch(asset('hub.json')).then((r) => r.json() as Promise<Record<string, number[]>>), MeshoptDecoder.ready]);
    for (const [k, v] of Object.entries(spots)) if (k !== 'crowns') this.spots[k as RealmId] = new T.Vector3(v[0], v[1], v[2]);
    let done = 0;
    const step = <X,>(p: Promise<X>) => p.then((x) => { progress(++done / 18); return x; });
    const pic = (f: string, srgb = false) => new T.TextureLoader().loadAsync(asset(`tex/${f}`)).then((t) => { if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; });
    const wild = Promise.all([step(this.loader.loadAsync(asset('peaks.glb'))), step(pic('peaks.webp')), step(pic('fir.webp', true)), step(pic('leaf.webp', true)), step(loadSurfaces(asset('tex/surfaces.webp'), this.low ? 2 : 8))]);
    const [tree, raven, ledge, hero, ...minis] = await Promise.all([
      step(this.loader.loadAsync(asset('hub.glb'))), step(this.loader.loadAsync(asset('raven.glb'))),
      step(this.loader.loadAsync(asset('ledge.glb'))), step(this.loader.loadAsync(asset('folk/hero.glb'))),
      ...realms.map((r) => step(this.loader.loadAsync(asset(`mini/${r.id}.glb`)))),
    ]);
    const [peaks, peaksMap, fir, leaf] = await wild;
    peaks.scene.updateMatrixWorld(true);
    let ring!: T.Mesh;
    peaks.scene.traverse((o) => { if ((o as T.Mesh).isMesh) ring = o as T.Mesh; });
    this.wild = { peaks: ring, peaksMap, fir, leaf };
    const th = themes.hub;
    setAir(th); this.dome.set(th); this.dome.paint(this.r); this.grade?.set(th); this.r.toneMappingExposure = th.grade.exposure;
    const sky = makeSky(th, clock.uTime);
    const pm = new T.PMREMGenerator(this.r);
    const es = new T.Scene(); es.add(sky);
    const env = pm.fromScene(es, 0, 0.1, 1000).texture;
    pm.dispose();
    this.hub.add(sky, makePeaks(this.wild, th), makeSea(th, null, this.low, 1024), ...makeCrowns((spots as unknown as { crowns?: number[][] }).crowns ?? [], this.wild, this.low, 1.25));
    dress(tree.scene, makeKit(th, env), true);
    this.hub.add(tree.scene);
    const L = makeLights(th, this.low ? 1024 : 2048);
    Object.assign(L.sun.shadow.camera, { left: -26, right: 26, top: 30, bottom: -26 });
    this.hub.add(L.group);
    const mk = makeKit(th, env, true);
    realms.forEach((r, i) => {
      const g = new T.Group();
      const m = minis[i].scene;
      dress(m, mk, true);
      m.scale.setScalar(ISLAND / 37);
      g.add(m);
      g.position.copy(this.spots[r.id]);
      this.hub.add(g);
      this.minis[r.id] = g;
    });
    // every world on the tree keeps a fire burning, and the crown holds some of that light
    for (const r of realms) {
      const p = this.spots[r.id], f = themes[r.id];
      const h = makeHalos([[p.x, p.y + 0.5, p.z + 0.6, 0.5]], f.flame, this.dpr);
      if (h) this.hub.add(h);
      if (this.low) continue;
      const l = new T.PointLight(f.fire[0], 9, 8, 1.6);
      l.position.set(p.x, p.y + 1.7, p.z + 2.6);
      this.hub.add(l);
    }
    for (const [x, y, z, k, d] of [[0, 15.5, 5.5, 190, 26], [-5, 1.5, 6, 60, 18], [6, 1.5, 6, 60, 18]]) { const l = new T.PointLight('#ffa552', k, d, 1.7); l.position.set(x, y, z); this.hub.add(l); }
    this.hubDrift = new Drift(th.weather, th.weatherColor, this.dpr);
    this.hub.add(this.hubDrift.points);
    this.ledge = new T.Group();
    dress(ledge.scene, makeKit(th, env), false);
    this.ledge.add(ledge.scene);
    this.hub.add(this.ledge);
    this.hero = new Figure('hero', hero.scene);
    this.hero.onStep = () => this.mode === 'realm' && this.hooks.step();
    this.ledge.add(this.hero.root);
    this.raven = new Huginn(raven.scene);
    this.raven.setRim('#c9dbe2');
    this.hub.add(this.raven.root);
    this.marker = new T.Mesh(new T.RingGeometry(0.3, 0.4, 28).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#fff4d6', transparent: true, opacity: 0, depthWrite: false }));
    this.marker.renderOrder = 6;
    this.fitHub();
  }

  warm(id: RealmId) { for (const f of [`${id}.glb`, `${id}.bin`, `${id}.json`]) void fetch(asset(f)).catch(() => {}); }

  /** Fly into the island on the tree; resolves when the mist should close. */
  approach(id: RealmId) {
    if (this.mode !== 'hub' || this.reduced) return Promise.resolve();
    this.dive = { to: id, t: 0 };
    return new Promise<void>((ok) => setTimeout(ok, 900));
  }

  private person(who: string) {
    if (!this.folk.has(who)) this.folk.set(who, this.loader.loadAsync(asset(`folk/${who}.glb`)).then((g) => g.scene));
    return this.folk.get(who)!;
  }

  async enter(id: RealmId, progress: (k: number) => void) {
    const about = fetch(asset(`${id}.json`)).then((r) => r.json() as Promise<Meta & { relics: never[] }>);
    const cast = about.then(async (m) => {
      const who = [...new Set(m.folk.map((f) => f.who))];
      return Object.fromEntries((await Promise.all(who.map((w) => this.person(w).catch(() => null)))).map((o, i) => [who[i], o]).filter(([, o]) => o)) as Record<string, T.Object3D>;
    });
    const [g, meta, bin, folk] = await Promise.all([
      this.loader.loadAsync(asset(`${id}.glb`), (e) => e.total && progress(e.loaded / e.total)), about,
      fetch(asset(`${id}.bin`)).then((r) => { if (!r.ok) throw new Error('ground'); return r.arrayBuffer(); }), cast,
    ]);
    const old = this.realm;
    const R = (this.realm = new Realm(id, g.scene, folk, meta, bin, this.r, { shadow: this.low ? 1536 : 3072, dpr: this.dpr, density: this.low ? 0.6 : 1, grass: this.low ? 5 : 15, low: this.low }, this.wild, this.dome));
    this.grade?.set(R.theme); this.r.toneMappingExposure = R.theme.grade.exposure;
    this.mode = 'realm';
    this.dive = null; this.viewing = null; this.near = null; this.route = []; this.face = null; this.lastView = null;
    this.atGate = this.crossed = false; this.side = null;
    R.scene.add(this.raven.root, this.hero.root, this.marker);
    old?.dispose();
    this.raven.setRim(R.theme.horizon);
    this.hero.root.scale.setScalar(1);
    const at = R.ground.nearest(R.spawn.x, R.spawn.z, 8) ?? R.spawn;
    this.pos.copy(at);
    this.vel.set(0, 0, 0);
    this.grounded = true; this.airTime = 0;
    this.heading = this.yaw = R.yaw; this.pitch = 0.1; this.dist = this.arm = this.portrait ? 8 : 6.8; this.idle = 0; this.blend = 0;
    this.raven.place(at.clone().add(new T.Vector3(3, 9, 6)));
    this.arrive = this.reduced ? 0 : 1;
    this.setScene(R.scene);
    this.camRealm(0, true);
    await this.r.compileAsync(R.scene, this.cam).catch(() => {});
  }

  leave() {
    const from = this.realm?.id;
    this.mode = 'hub';
    this.viewing = null; this.near = null; this.dive = null; this.atGate = false;
    this.hub.add(this.raven.root);
    this.ledge.add(this.hero.root);
    this.hero.root.position.set(0, 0, 0); this.hero.root.rotation.set(0, 0, 0);
    this.raven.setRim('#c9dbe2');
    this.realm?.dispose();
    this.realm = null;
    this.setScene(this.hub);
    setAir(themes.hub); this.dome.set(themes.hub); this.grade?.set(themes.hub); this.r.toneMappingExposure = themes.hub.grade.exposure;
    if (from && !this.reduced) { this.emerge = 1; this.emergeFrom.copy(this.spots[from]); }
  }

  private setScene(s: T.Scene) { if (this.pass) this.pass.scene = s; }

  // ------------------------------------------------------------------ actions
  view(p: RelicPoint) {
    this.viewing = p; this.input.release();
    const G = this.realm!.ground;
    const d = p.cam.clone().sub(p.pos).setY(0).normalize();
    const side = new T.Vector3(-d.z, 0, d.x);
    // Stand to the left of the relic, where the slab won't cover him, and out of the lens's way.
    const spot = p.pos.clone().addScaledVector(d, 1.5).addScaledVector(side, 1.9);
    const line = p.cam.clone().setY(0), end = p.pos.clone().setY(0), ray = new T.Line3(line, end), c = new T.Vector3();
    const to = G.nearest(spot.x, spot.z, 4.5, (x, y, z) => {
      const off = ray.closestPointToPoint(c.set(x, 0, z), true, new T.Vector3()).distanceTo(c);
      return (off < 1.1 ? 4 : 0) + Math.max(0, Math.abs(y - p.pos.y + 1) - 1) * 1.5 + (Math.hypot(x - p.cam.x, z - p.cam.z) < 2.5 ? 6 : 0);
    });
    this.route = to ? G.route(this.pos, to) : [];
    this.face = p.pos;
  }
  unview() {
    if (!this.viewing) return;
    const p = this.viewing;
    this.viewing = null; this.route = []; this.face = null;
    const d = this.eye.clone().sub(p.pos);
    this.yaw = Math.atan2(d.x, d.z);
    this.pitch = 0.11;
  }

  /** Walk there, or as near as anyone can get. */
  private walkTo(p: T.Vector3, max: number, reach = 0) {
    const G = this.realm!.ground;
    const to = G.nearest(p.x, p.z, max, (x, y, z) => (Math.hypot(x - p.x, z - p.z) < reach ? 9 : 0) + Math.abs(y - p.y) * (reach ? 0.3 : 0.8));
    this.route = to ? G.route(this.pos, to) : [];
    this.face = null; this.stuck = 0;
    if (!to || !this.route.length) return;
    this.marker.position.set(to.x, (G.floor(to.x, to.z) ?? to.y) + 0.07, to.z);
    (this.marker.material as T.MeshBasicMaterial).opacity = 1;
  }

  /** Walk up to the gate and on through the curtain. */
  passGate() {
    const g = this.realm?.gate;
    if (!g || this.viewing) return;
    const s = g.front(this.pos), d = Math.abs(g.through(this.pos) ?? 9);
    this.route = [...(d > 1.7 ? this.realm!.ground.route(this.pos, g.at(1.6 * s)) : []), g.at(0), g.at(-1.5 * s)];
    this.face = null; this.stuck = 0;
  }

  private tap(p: T.Vector2) {
    const ray = new T.Raycaster();
    ray.setFromCamera(p, this.cam);
    if (this.mode === 'hub') {
      const id = this.pickHub(ray.ray);
      if (id && !this.dive) this.hooks.pick(id);
      return;
    }
    if (!this.realm || this.viewing || this.arrive > 0.4) return;
    const relic = this.realm.relics.find((r) => ray.ray.distanceToPoint(r.pos) < 1.6 && r.near < 24);
    if (relic) { this.walkTo(relic.pos, relic.reach + 1, 2); this.face = relic.pos; return; }
    const h = this.realm.ground.hit(ray.ray), g = this.realm.gate, eye = this.cam.position;
    const gh = g && g.near < 34 ? g.hit(ray.ray) : null;
    if (g && ((gh && (!h || eye.distanceTo(h) > eye.distanceTo(gh) - 2.5)) || (h && h.distanceTo(g.pos) < 1.3))) { this.passGate(); return; }
    if (h) this.walkTo(h, 9);
  }

  private pickHub(ray: T.Ray): RealmId | 'messenger' | null {
    let best: RealmId | 'messenger' | null = null, bd = 1e9;
    const hit = new T.Vector3(), s = new T.Sphere();
    for (const [id, p] of Object.entries(this.spots) as [RealmId | 'messenger', T.Vector3][]) {
      s.center.copy(p); s.radius = id === 'messenger' ? 1.1 : ISLAND * 0.95;
      if (ray.intersectSphere(s, hit)) { const d = hit.distanceTo(this.cam.position); if (d < bd) { bd = d; best = id; } }
    }
    return best;
  }

  // -------------------------------------------------------------- projections
  private tmp = new T.Vector3();
  project(p: T.Vector3, dy = 0): Anchor {
    const v = this.tmp.copy(p); v.y += dy;
    const depth = v.distanceTo(this.cam.position);
    v.project(this.cam);
    return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight, on: v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1, depth };
  }
  hubAnchor(id: RealmId | 'messenger') { return this.project(this.spots[id], id === 'messenger' ? 0.9 : -ISLAND * 0.62); }
  get hubFade() { return this.dive ? 0 : 1 - this.emerge; }
  facing(id: RealmId) { const p = this.spots[id]; return p.x * Math.sin(this.spin) + p.z * Math.cos(this.spin); }

  // -------------------------------------------------------------------- loop
  get portrait() { return innerWidth < 820; }

  resize() {
    const w = innerWidth, h = innerHeight;
    this.cam.aspect = w / h;
    this.r.setPixelRatio(this.dpr);
    this.r.setSize(w, h, false);
    this.composer?.setPixelRatio(this.dpr);
    this.composer?.setSize(w, h);
    this.hubDrift?.resize(this.dpr);
    this.realm?.drift.resize(this.dpr);
    this.cam.updateProjectionMatrix();
  }

  start() { this.last = performance.now(); this.r.setAnimationLoop((n) => this.tick(n)); }

  private tick(now: number) {
    const raw = (now - this.last) / 1000;
    this.last = now;
    if (this.paused) return;
    const dt = clamp(raw, 0.001, 0.05);
    this.adapt(raw);
    clock.uTime.value += dt;
    const t = clock.uTime.value;
    if (this.mode === 'hub') this.tickHub(dt, t);
    else this.tickRealm(dt, t);
    this.cam.setViewOffset(innerWidth, innerHeight, -this.offset.x * innerWidth, -this.offset.y * innerHeight, innerWidth, innerHeight);
    this.cam.updateMatrixWorld();
    this.dome.paint(this.r);
    if (this.grade) { this.grade.uniforms.uTime.value = t; this.grade.uniforms.uAspect.value = innerWidth / innerHeight; }
    if (this.composer) this.composer.render(dt);
    else this.r.render(this.mode === 'hub' ? this.hub : this.realm!.scene, this.cam);
    this.hooks.frame();
  }

  /** Drop resolution before dropping frames. */
  private adapt(raw: number) {
    if (raw > 0.2) return;
    this.frames++; this.slow += raw;
    if (this.frames < 90) return;
    const avg = this.slow / this.frames;
    this.frames = 0; this.slow = 0;
    if (avg > 0.026 && this.dpr > 0.8) { this.dpr = Math.max(0.8, this.dpr * 0.8); this.resize(); }
  }

  // --------------------------------------------------------------------- hub
  private hubDist = 60;
  private fitHub() {
    const f = Math.tan(T.MathUtils.degToRad(this.cam.fov / 2));
    const tall = this.portrait;
    const w = tall ? 38 : 41, h = 42;
    const usable = tall ? this.cam.aspect : this.cam.aspect * 0.7;
    this.hubDist = Math.max(h / (2 * f) / (tall ? 0.66 : 1), w / (2 * f * usable)) + 4;
  }
  private tickHub(dt: number, t: number) {
    this.cam.fov = 30;
    clock.uBird.value.w = 0;
    this.fitHub();
    const { d, z } = this.input.take();
    this.spinV = damp(this.spinV, 0, 3, dt) - d.x * 0.0011;
    this.spin += this.spinV * dt * 22 * 0.18;
    if (!this.input.dragging && !this.dive) this.spin = damp(this.spin, Math.round(this.spin / (Math.PI * 2)) * Math.PI * 2, 0.35, dt);
    this.lift = clamp(this.lift + d.y * 0.0016, -0.25, 0.5);
    if (!this.input.dragging) this.lift = damp(this.lift, 0, 0.6, dt);
    this.zoomHub = clamp(this.zoomHub + z, 0.62, 1.12);
    const px = this.reduced || this.low ? 0 : this.input.pointer.x, py = this.reduced || this.low ? 0 : this.input.pointer.y;
    const a = this.spin + px * 0.1 + (this.reduced ? 0 : Math.sin(t * 0.12) * 0.035), e = 0.075 + this.lift - py * 0.035;
    const D = this.hubDist * this.zoomHub;
    const c = new T.Vector3(0, 9.9, 0);
    const eye = new T.Vector3(Math.sin(a) * Math.cos(e) * D, c.y + Math.sin(e) * D, Math.cos(a) * Math.cos(e) * D);
    const at = c.clone();
    this.offset.set(this.portrait ? 0 : 0.155, this.portrait ? 0.13 : 0);
    let k = 0, s: T.Vector3 | null = null;
    if (this.dive) { this.dive.t = Math.min(1, this.dive.t + dt / 1.15); k = this.dive.t ** 2.4; s = this.spots[this.dive.to]; }
    else if (this.emerge > 0) { this.emerge = Math.max(0, this.emerge - dt / 1.7); k = this.emerge ** 2.6; s = this.emergeFrom; }
    if (s) {
      const from = s.clone().add(new T.Vector3(0, 1.6, 5.4));
      eye.lerp(from, k); at.lerp(s, Math.min(1, k * 1.5));
      this.offset.multiplyScalar(1 - Math.min(1, k * 1.4));
    }
    this.cam.position.copy(eye);
    this.cam.lookAt(at);
    this.hubDrift.follow(c);
    if (!this.dive && this.emerge <= 0) {
      // He stands on a rock between you and the tree, and it turns with you.
      const f = Math.tan(T.MathUtils.degToRad(15)), L = this.portrait ? 29 : 18.5, right = new T.Vector3(Math.cos(a), 0, -Math.sin(a)), fwd = at.clone().sub(eye).normalize(), up = new T.Vector3().crossVectors(right, fwd);
      const sx = this.portrait ? -0.68 : -0.235, sy = this.portrait ? -0.93 : -0.7;
      this.ledge.position.copy(eye).addScaledVector(fwd, L).addScaledVector(right, (sx - 2 * this.offset.x) * f * this.cam.aspect * L).addScaledVector(up, (sy + 2 * this.offset.y) * f * L);
      this.ledge.rotation.y = a + (this.portrait ? 0.2 : -0.22);
      this.ledge.visible = true;
    } else if (this.emerge > 0) this.ledge.visible = false;
    this.hero.update(dt, t, { speed: 0, act: 'idle', wind: this.reduced ? 0.2 : 1.5, look: this.dive ? this.spots[this.dive.to] : null });

    // hover
    if (!this.input.dragging && !this.dive && !this.low) {
      const ray = new T.Raycaster(); ray.setFromCamera(this.input.pointer, this.cam);
      const id = this.pickHub(ray.ray);
      if (id !== this.hovered) { this.hovered = id; this.canvas.style.cursor = id ? 'pointer' : 'grab'; this.hooks.hover(id); }
    }
    for (const r of realms) {
      const m = this.minis[r.id], on = this.hovered === r.id || this.dive?.to === r.id;
      m.scale.setScalar(damp(m.scale.x, on ? 1.09 : 1, 7, dt));
      m.position.y = this.spots[r.id].y + (this.reduced ? 0 : Math.sin(t * 0.6 + this.spots[r.id].x) * 0.1) + (m.scale.x - 1) * 4;
    }

    // Huginn circles the crown until he is given somewhere to be
    const u = t * 0.24;
    const p = new T.Vector3(Math.cos(u) * 19, 14.5 + Math.sin(u * 1.7) * 3.6, Math.sin(u) * 13 + 4);
    const tan = new T.Vector3(-Math.sin(u) * 19, Math.cos(u * 1.7) * 6.1, Math.cos(u) * 13);
    let bank = 0.38, effort = smoothstep(Math.sin(t * 0.9), 0.2, 0.9);
    if (this.dive) {
      const q = this.spots[this.dive.to].clone().add(new T.Vector3(0.3, 1.2, 3.2));
      const kk = smoothstep(this.dive.t, 0, 1);
      tan.copy(q).sub(p); p.lerp(q, kk); bank = 0; effort = 1;
    }
    this.raven.root.position.copy(p);
    this.raven.root.scale.setScalar(this.dive ? lerp(1.5, 0.35, smoothstep(this.dive.t, 0.2, 1)) : 1.5);
    this.raven.root.rotation.set(0, Math.atan2(-tan.x, -tan.z), 0);
    this.raven.update(dt, t, true, effort, bank, clamp(Math.atan2(tan.y, Math.hypot(tan.x, tan.z)), -0.5, 0.5));
  }

  // ------------------------------------------------------------------- realm
  private tickRealm(dt: number, t: number) {
    const R = this.realm!, G = R.ground, I = this.input;
    this.cam.fov = this.portrait ? 54 : 46;
    this.arrive = Math.max(0, this.arrive - dt / 2.4);

    // where to
    const want = new T.Vector3();
    const free = !this.viewing && this.arrive < 0.55;
    const keys = free && I.move.lengthSq() > 0;
    if (keys) {
      this.route = []; this.face = null;
      const s = Math.sin(this.yaw), c = Math.cos(this.yaw);
      want.set(-s * I.move.y + c * I.move.x, 0, -c * I.move.y - s * I.move.x).multiplyScalar(I.boost ? RUN : WALK);
    } else if (this.route.length) {
      let left = 0, q = this.pos;
      for (const p of this.route) { left += Math.hypot(p.x - q.x, p.z - q.z); q = p; }
      const to = this.route[0], dx = to.x - this.pos.x, dz = to.z - this.pos.z, d = Math.hypot(dx, dz);
      if (d < (this.route.length > 1 ? 0.35 : 0.16)) this.route.shift();
      else want.set(dx, 0, dz).multiplyScalar(Math.min(left > 9 || I.boost ? RUN * 0.92 : WALK, left * 3.2 + 0.7) / d);
      this.stuck = Math.hypot(this.vel.x, this.vel.z) < 0.5 ? this.stuck + dt : 0;
      if (this.stuck > 0.9) { this.route = []; this.stuck = 0; }
    }

    const e = this.grounded ? (want.lengthSq() ? 9 : 13) : 2.6;
    this.vel.x = damp(this.vel.x, want.x, e, dt); this.vel.z = damp(this.vel.z, want.z, e, dt);
    if (this.grounded && free && I.up) { this.vel.y = JUMP; this.grounded = false; this.airTime = 0.2; }
    this.step(dt, G);
    const side = R.gate?.through(this.pos) ?? null;
    if (!this.crossed && !this.viewing && side !== null && this.side !== null && side * this.side <= 0) { this.crossed = true; this.hooks.cross(); }
    this.side = side;

    // feet
    const f = G.floor(this.pos.x, this.pos.z) ?? this.pos.y;
    if (this.grounded) {
      if (this.pos.y - f > 0.5) { this.grounded = false; this.vel.y = 0; this.airTime = 0; }
      else this.pos.y = damp(this.pos.y, f, 17, dt);
    }
    if (!this.grounded) {
      this.airTime += dt;
      this.vel.y -= GRAVITY * dt; this.pos.y += this.vel.y * dt;
      if (this.pos.y <= f) {
        if (this.vel.y <= 0 || f - this.pos.y > 0.6) { this.grounded = true; if (this.vel.y < -4) this.hooks.step(); this.vel.y = 0; }
        this.pos.y = damp(this.pos.y, f, 30, dt);
      }
    }

    const sp = Math.hypot(this.vel.x, this.vel.z);
    let turn = 0;
    if (sp > 0.4) turn = wrap(Math.atan2(-this.vel.x, -this.vel.z) - this.heading);
    else if (this.face) turn = wrap(Math.atan2(this.pos.x - this.face.x, this.pos.z - this.face.z) - this.heading) * 0.6;
    this.heading += turn * (1 - Math.exp(-11 * dt));
    this.turn = damp(this.turn, clamp(turn, -1, 1), 6, dt);
    this.idle = sp > 0.4 || !this.grounded ? 0 : this.idle + dt;
    this.hero.root.position.copy(this.pos);
    this.hero.root.rotation.set(0, this.heading, 0);
    const at = this.viewing ?? (this.near && this.idle > 0.3 ? this.near : null);
    const chat = at ? null : R.locals.find((q) => q.mouth.distanceTo(this.pos) < 5 && !q.fig.beast);
    this.hero.update(dt, t, {
      speed: this.grounded || this.airTime < 0.09 ? sp : sp * 0.3, air: this.grounded || this.airTime < 0.09 ? 0 : clamp(this.vel.y / 5, -1, 1) || 0.01, turn: this.turn,
      act: this.viewing && this.idle > 0.5 ? 'think' : 'idle', look: at?.pos ?? chat?.mouth ?? null, wind: R.theme.tone[1],
    });
    this.raven.accompany(dt, t, this.pos, this.heading, this.idle, G, this.viewing ? null : R.relics.find((r) => r.reveal > 0)?.pos ?? null);

    // camera
    const { d, z } = I.take();
    if (!this.viewing) {
      this.yaw -= d.x * 0.0052;
      this.pitch = clamp(this.pitch + d.y * 0.0036, -0.18, 1.3);
      this.dist = clamp(this.dist * (1 + z), 2.6, 26);
      const since = performance.now() - I.lastDrag;
      if (sp > 1.5 && since > 1100) {
        const diff = wrap(this.heading - this.yaw);
        const k = keys ? (I.move.y > 0 ? 1.3 : Math.abs(I.move.x) > 0 && I.move.y === 0 ? 0.7 : 0) : 1.1;
        this.yaw += diff * (1 - Math.exp(-k * dt));
        this.pitch = damp(this.pitch, 0.11, 0.35, dt);
      }
    }
    this.camRealm(dt);
    clock.uBird.value.set(this.pos.x, this.pos.y + 1, this.pos.z, 1 - this.blend);
    R.update(dt, t, this.pos, this.eye, !!this.viewing);
    this.near = null;
    if (!this.viewing && this.arrive < 0.3) for (const r of R.relics) if (r.near < r.reach && Math.abs(this.pos.y - r.pos.y) < 9 && (!this.near || r.near < this.near.near)) this.near = r;
    this.atGate = !this.near && !this.viewing && !this.crossed && this.arrive < 0.3 && !!R.gate?.faces(this.pos);
    const mm = this.marker.material as T.MeshBasicMaterial;
    mm.opacity = this.route.length && !this.viewing ? Math.max(0.25, mm.opacity - dt * 0.5) : Math.max(0, mm.opacity - dt * 3);
    this.marker.scale.setScalar(1 + (1 - mm.opacity) * 0.7);
  }

  /** Move, and slide along whatever is in the way. */
  private step(dt: number, G: Realm['ground']) {
    const v = Math.hypot(this.vel.x, this.vel.z);
    if (v < 0.01) return;
    const ux = this.vel.x / v, uz = this.vel.z / v, l = v * dt;
    const open = (x: number, z: number) => {
      const f = G.floor(x, z);
      return f !== null && f - this.pos.y < (this.grounded ? 1.12 : 0.75) && this.pos.y - f < 3.4;
    };
    for (const a of [0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05, 1.4, -1.4]) {
      const c = Math.cos(a), s = Math.sin(a), rx = ux * c - uz * s, rz = ux * s + uz * c;
      const x = this.pos.x + rx * l * c, z = this.pos.z + rz * l * c;
      if (!open(x, z) || !open(x + rx * 0.2, z + rz * 0.2)) continue;
      const up = (G.floor(x + rx * 0.4, z + rz * 0.4) ?? this.pos.y) - this.pos.y;
      if (this.grounded && up > 0.55) { this.vel.y = Math.sqrt(2 * GRAVITY * (up + 0.12)); this.grounded = false; this.airTime = 0; }
      this.pos.x = x; this.pos.z = z;
      if (a) { this.vel.x = rx * v * c; this.vel.z = rz * v * c; }
      return;
    }
    this.vel.x = this.vel.z = 0;
  }

  private camRealm(dt: number, snap = false) {
    const G = this.realm!.ground;
    const s = this.arrive ** 2;
    const at = this.pos.clone(); at.y += EYE + 0.42 + Math.max(0, this.dist - 7) * 0.05;
    const want = this.dist + s * 24, yaw = this.yaw + s * 0.5;
    const dir = new T.Vector3(), p = new T.Vector3();
    const aim = (pitch: number) => dir.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
    /** How far the lens can back away before a hillside or a roof gets between. */
    const room = (pitch: number) => {
      aim(pitch);
      for (let d = 0.9; d < want; d += 0.3) { p.copy(at).addScaledVector(dir, d); if (G.view(p.x, p.z) + 0.3 > p.y) return Math.max(1.3, d - 0.3); }
      return want;
    };
    // look down over an obstacle first, close in only if that does not help
    let best = this.pitch + s * 0.5, bd = room(best);
    if (bd < want * 0.8) for (const up of [0.2, 0.4, 0.62]) { const q = Math.min(1.3, this.pitch + s * 0.5 + up), d = room(q); if (d > bd + 0.8) { bd = d; best = q; } if (d >= want * 0.8) break; }
    const base = this.pitch + s * 0.5;
    this.nudge = snap ? best - base : damp(this.nudge, best - base, 4, dt);
    bd = room(base + this.nudge);
    this.arm = snap ? bd : damp(this.arm, bd, bd < this.arm ? 14 : 2.6, dt);
    const eye = at.clone().addScaledVector(aim(base + this.nudge), this.arm);
    this.blend = snap ? 0 : damp(this.blend, this.viewing ? 1 : 0, this.reduced ? 60 : 3.2, dt);
    const v = this.viewing ?? this.lastView;
    if (this.viewing) this.lastView = this.viewing;
    const off = new T.Vector2();
    if (v && this.blend > 0.001) {
      const k = smoothstep(this.blend, 0, 1);
      const c = v.cam.clone();
      if (this.portrait) c.sub(v.pos).multiplyScalar(1.35).add(v.pos);
      eye.lerp(c, k); at.lerp(v.pos, k);
      off.set(this.portrait ? 0 : -0.19, this.portrait ? -0.27 : 0).multiplyScalar(k);
    }
    this.offset.copy(off);
    this.eye.lerp(eye, snap || this.reduced ? 1 : 1 - Math.exp(-(this.viewing ? 9 : 13) * dt));
    this.at.lerp(at, snap ? 1 : 1 - Math.exp(-15 * dt));
    this.cam.position.copy(this.eye);
    this.cam.lookAt(this.at);
  }
  private lastView: RelicPoint | null = null;

  /** Distance from the hero. */
  away(p: T.Vector3) { return p.distanceTo(this.pos); }
  get speed() { return Math.hypot(this.vel.x, this.vel.z); }
  /** For automated checks. */
  debugPlace(x: number, z: number, yaw = 0) {
    const p = this.realm!.ground.nearest(x, z, 12);
    if (p) this.pos.copy(p);
    this.route = []; this.face = null; this.vel.set(0, 0, 0); this.grounded = true; this.yaw = this.heading = yaw; this.arrive = 0;
    return p?.toArray();
  }
}
