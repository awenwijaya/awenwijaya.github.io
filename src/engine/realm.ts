import * as T from 'three';
import { findsIn, type RealmId } from '../content';
import { makeSky, setAir, type Dome } from './air';
import { Drift, makeFlames, makeFlocks, makeHalos, makeLights, makeSmoke, type Flock } from './atmosphere';
import { Flora } from './flora';
import { Gate } from './gate';
import { Ground } from './ground';
import { Figure, type Act } from './person';
import { clock, dress, makeKit } from './materials';
import { themes, type Theme } from './themes';
import { Fires, makeCrowns, makeFirs, makePeaks, makeSea, NO_MIRROR, type WildAssets } from './wild';
import { firstRune } from '../ui/runes';

export interface RelicPoint { id: string; pos: T.Vector3; cam: T.Vector3; near: number; reach: number; found: boolean; reveal: number; glyph: T.Sprite; motes: T.Points; beam: T.Mesh }
interface FolkMeta { who: string; pos: number[]; yaw: number; act: Act; s: number; say?: string; path?: number[][]; speed?: number }
export interface Meta { R: number; spawn: number[]; yaw: number; folk: FolkMeta[]; smoke: number[][]; flocks: Flock[]; relics: { id: string; pos: number[]; cam: number[]; reach: number }[]; gate?: { pos: number[]; yaw: number }; flames: number[][]; labels: { key: string; pos: number[]; r?: number }[]; grid: { n: number; cell: number }; firs?: (number | string)[][]; crowns?: (number | string)[][] }

const v3 = (a: number[]) => new T.Vector3(a[0], a[1], a[2]);

function glyphTexture(ch: string) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  g.font = '92px "Noto Sans Runic"'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#fff'; g.shadowColor = '#fff'; g.shadowBlur = 10;
  g.fillText(ch, 64, 70);
  const t = new T.CanvasTexture(c);
  t.colorSpace = T.SRGBColorSpace;
  return t;
}

/** Someone who lives here: stands and works, or walks a round. */
class Local {
  readonly fig: Figure;
  readonly mouth = new T.Vector3();
  private at = 0;
  private wait = Math.random() * 4;
  private home: number;
  private v = 0;
  constructor(private m: FolkMeta, model: T.Object3D, private G: Ground) {
    this.fig = new Figure(m.who, model);
    const r = this.fig.root;
    r.position.fromArray(m.pos); r.rotation.y = this.home = T.MathUtils.degToRad(m.yaw); r.scale.setScalar(m.s);
  }
  update(dt: number, t: number, hero: T.Vector3, wind: number) {
    const m = this.m, r = this.fig.root, d = Math.hypot(hero.x - r.position.x, hero.z - r.position.z);
    const close = d < 5.2 && Math.abs(hero.y - r.position.y) < 2.5;
    let turn = 0, want = 0;
    if (m.path) {
      const p = m.path[this.at], dx = p[0] - r.position.x, dz = p[2] - r.position.z, l = Math.hypot(dx, dz);
      this.wait -= dt;
      if (l < 0.3) { this.at = (this.at + 1) % m.path.length; if (this.fig.beast ? Math.random() < 0.75 : Math.random() < 0.4) this.wait = 2 + Math.random() * (this.fig.beast ? 9 : 4); }
      else if (this.wait < 0 && !(close && d < 2.2)) {
        want = m.speed ?? 1.1;
        turn = Math.atan2(-dx, -dz) - r.rotation.y; turn = Math.atan2(Math.sin(turn), Math.cos(turn));
        r.rotation.y += turn * (1 - Math.exp(-4 * dt));
        want *= Math.max(0.15, Math.cos(turn));
      }
      this.v = T.MathUtils.damp(this.v, want, 5, dt);
      r.position.x -= Math.sin(r.rotation.y) * this.v * dt; r.position.z -= Math.cos(r.rotation.y) * this.v * dt;
      const y = this.G.floor(r.position.x, r.position.z) ?? (this.G.wet(r.position.x, r.position.z) ? p[1] : this.G.soil(r.position.x, r.position.z));
      r.position.y = T.MathUtils.damp(r.position.y, y, 9, dt);
    } else if (close && (m.act === 'idle' || m.act === 'talk' || m.act === 'guard' || m.act === 'float')) {
      let q = Math.atan2(r.position.x - hero.x, r.position.z - hero.z) - this.home; q = Math.atan2(Math.sin(q), Math.cos(q));
      r.rotation.y = T.MathUtils.damp(r.rotation.y, this.home + T.MathUtils.clamp(q, -0.8, 0.8), 2.5, dt);
    } else r.rotation.y = T.MathUtils.damp(r.rotation.y, this.home, 1.5, dt);
    const act = close && m.say && m.act === 'idle' && !this.fig.beast ? 'talk' : m.act;
    this.fig.update(dt, t, { speed: this.v, act, look: close && !this.fig.beast && !['hammer', 'reap', 'rake', 'fish'].includes(m.act) ? hero.clone().setY(hero.y + 1.6) : null, wind, turn, s: m.s });
    this.mouth.copy(r.position).y += (this.fig.beast ? 1.5 : m.act === 'sit' || m.act === 'throne' ? 1.75 : 2.15) * m.s * (m.who.startsWith('dwarf') ? 0.8 : m.who === 'sentinel' ? 1.5 : 1.04);
  }
}

export class Realm {
  scene = new T.Scene();
  theme: Theme;
  relics: RelicPoint[] = [];
  labels: { key: string; pos: T.Vector3; r: number }[] = [];
  locals: Local[] = [];
  spawn: T.Vector3;
  yaw: number;
  ground: Ground;
  gate: Gate | null = null;
  drift: Drift;
  sun: T.DirectionalLight;
  sunDir: T.Vector3;
  private trash: { dispose(): void }[] = [];
  private flora: Flora;
  private fires: Fires;
  private axes: [T.Vector3, T.Vector3];
  private texel: number;

  constructor(public id: RealmId, model: T.Object3D, folk: Record<string, T.Object3D>, meta: Meta, bin: ArrayBuffer, r: T.WebGLRenderer, opts: { shadow: number; dpr: number; density: number; grass: number; low: boolean }, wild: WildAssets, dome: Dome) {
    const th = (this.theme = themes[id]);
    const G = (this.ground = new Ground(bin, meta.grid.n, meta.grid.cell, meta.R));
    this.spawn = v3(meta.spawn);
    this.yaw = T.MathUtils.degToRad(meta.yaw ?? 0);
    setAir(th); dome.set(th); dome.paint(r);
    const sky = makeSky(th, clock.uTime);
    const pm = new T.PMREMGenerator(r);
    const envScene = new T.Scene();
    envScene.add(sky);
    const env = pm.fromScene(envScene, 0, 0.1, 1000);
    pm.dispose();
    this.trash.push(env);
    const deep = new Uint16Array(G.n * G.n);
    G.earth.forEach((v, i) => (deep[i] = T.DataUtils.toHalfFloat(v / 100)));
    const map = new T.DataTexture(deep, G.n, G.n, T.RedFormat, T.HalfFloatType);
    map.magFilter = map.minFilter = T.LinearFilter; map.needsUpdate = true;
    this.trash.push(map);
    const bed = { map, size: G.n * G.cell };
    const kit = makeKit(th, env.texture, false, bed);
    dress(model, kit, opts.shadow > 0);
    this.scene.add(sky, model, makePeaks(wild, th), ...makeFirs(meta.firs ?? [], wild, opts.low), ...makeCrowns(meta.crowns ?? [], wild, opts.low));
    if (th.sea) {
      model.traverse((o) => { if (o.userData.key === 'water') o.visible = false; });
      this.scene.add(makeSea(th, bed, opts.low, 1024));
    }
    const L = makeLights(th, opts.shadow);
    this.sun = L.sun; this.sunDir = L.dir;
    this.scene.add(L.group);
    this.axes = [new T.Vector3(0, 1, 0).cross(this.sunDir).normalize(), new T.Vector3()];
    this.axes[1].crossVectors(this.sunDir, this.axes[0]);
    this.texel = 80 / Math.max(1, opts.shadow);
    this.flora = new Flora(G, opts.grass);
    this.scene.add(this.flora.group);
    for (const x of [makeSmoke(meta.smoke, th.horizon, opts.dpr), makeFlocks(meta.flocks), makeHalos(meta.flames, th.flame, opts.dpr)]) if (x) this.scene.add(x);
    this.fires = new Fires(meta.flames, th, opts.low ? 3 : 8);
    this.scene.add(this.fires.group);
    this.drift = new Drift(th.weather, th.weatherColor, opts.dpr, opts.density);
    this.scene.add(this.drift.points);
    const fl = makeFlames(meta.flames, th.flame);
    if (fl) this.scene.add(fl);
    this.labels = meta.labels.map((l) => ({ key: l.key, pos: v3(l.pos), r: l.r ?? 7 }));
    for (const f of meta.folk) {
      if (!folk[f.who]) continue;
      const q = new Local(f, folk[f.who], G);
      this.locals.push(q);
      this.scene.add(q.fig.root);
      if (f.say) this.labels.push({ key: f.say, pos: q.mouth, r: f.s > 1.5 ? 9 : 5.2 });
    }

    if (meta.gate) { this.gate = new Gate(meta.gate, opts.low); G.shut(this.gate.pos, 1); this.scene.add(this.gate.group); }
    for (const o of [this.flora.group, this.drift.points]) o.traverse((q) => q.layers.set(NO_MIRROR));
    const order = findsIn(id).map((f) => f.id);
    for (const m of [...meta.relics].sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id))) this.addRelic(m);
  }

  private addRelic(m: Meta['relics'][number]) {
    const title = findsIn(this.id).find((f) => f.id === m.id)?.title ?? 'a';
    const pos = v3(m.pos);
    const tex = glyphTexture(firstRune(title));
    const glyph = new T.Sprite(new T.SpriteMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false, color: '#fff2c8' }));
    glyph.position.copy(pos).add(new T.Vector3(0, 2.5, 0));
    glyph.scale.setScalar(0.95);
    glyph.renderOrder = 8;
    const n = 46, p = new Float32Array(n * 3);
    for (let i = 0; i < n * 3; i++) p[i] = Math.random();
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(p, 3));
    const motes = new T.Points(g, new T.ShaderMaterial({
      transparent: true, depthWrite: false, blending: T.AdditiveBlending,
      uniforms: { ...clock, k: { value: 0 }, h: { value: innerHeight * devicePixelRatio } },
      vertexShader: `uniform float uTime,k,h; varying float a; void main(){ float t=fract(position.y+uTime*(.08+position.x*.1)); float an=position.x*6.283+uTime*(.4+position.z*.5); float r=(1.1+position.z*1.6)*(1.-t*.45);
        vec4 mv=modelViewMatrix*vec4(cos(an)*r,t*4.2-1.6,sin(an)*r,1.); a=k*sin(t*3.1416); gl_Position=projectionMatrix*mv; gl_PointSize=(.07+.1*position.z)*projectionMatrix[1][1]*h*.5/max(.1,-mv.z); }`,
      fragmentShader: `varying float a; void main(){ float d=smoothstep(.5,.05,length(gl_PointCoord-.5)); gl_FragColor=vec4(vec3(1.6,1.25,.7)*d*a,d*a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    }));
    motes.position.copy(pos);
    motes.frustumCulled = false;
    const bg = new T.CylinderGeometry(0.5, 0.75, 46, 14, 1, true);
    bg.translate(0, 24, 0);
    const beam = new T.Mesh(bg, new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 0 } },
      vertexShader: `varying float y; varying vec3 n,v; void main(){ y=uv.y; vec4 mv=modelViewMatrix*vec4(position,1.); n=normalMatrix*normal; v=-mv.xyz; gl_Position=projectionMatrix*mv; }`,
      fragmentShader: `uniform float k; varying float y; varying vec3 n,v; void main(){ float f=abs(dot(normalize(n.xz),normalize(v.xz))); float a=k*pow(1.-y,1.6)*smoothstep(0.,.1,y)*f*f*f*.5; gl_FragColor=vec4(vec3(1.3,1.,.55)*a,a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    }));
    beam.position.copy(pos);
    beam.visible = false;
    this.scene.add(glyph, motes, beam);
    this.trash.push(tex);
    this.relics.push({ id: m.id, pos, cam: v3(m.cam), near: 99, reach: m.reach, found: false, reveal: 0, glyph, motes, beam });
  }

  update(dt: number, t: number, hero: T.Vector3, eye: T.Vector3, viewing: boolean) {
    this.drift.follow(hero);
    this.fires.update(dt, t, hero);
    this.flora.update(eye);
    this.gate?.update(dt, hero);
    for (const q of this.locals) {
      const far = q.fig.root.position.distanceTo(eye);
      q.fig.root.visible = far < 90;
      if (far < 60) q.update(dt, t, hero, this.theme.tone[1]);
    }
    // whole texels only, or the shadows' edges crawl as he walks
    const c = this.sun.target.position.copy(hero).setY(0);
    for (const a of this.axes) c.addScaledVector(a, Math.round(c.dot(a) / this.texel) * this.texel - c.dot(a));
    this.sun.position.copy(this.sun.target.position).addScaledVector(this.sunDir, 90);
    for (const r of this.relics) {
      r.near = Math.hypot(hero.x - r.pos.x, hero.z - r.pos.z);
      r.reveal = Math.max(0, r.reveal - dt);
      const close = T.MathUtils.smoothstep(r.near, r.found ? 34 : 19, 6);
      const k = viewing ? 0 : Math.max(close, Math.min(1, r.reveal));
      const m = r.glyph.material;
      m.opacity = T.MathUtils.damp(m.opacity, k, 4, dt);
      m.color.set(r.found ? '#ff9a7a' : '#fff2c8');
      r.glyph.position.y = r.pos.y + 2.5 + Math.sin(t * 1.6 + r.pos.x) * 0.14;
      const u = (r.motes.material as T.ShaderMaterial).uniforms.k;
      u.value = T.MathUtils.damp(u.value, viewing ? 0.35 : r.found ? close * 0.35 : Math.max(close, Math.min(1, r.reveal)), 4, dt);
      const b = (r.beam.material as T.ShaderMaterial).uniforms.k;
      b.value = T.MathUtils.damp(b.value, viewing ? 0 : Math.min(1, r.reveal), viewing ? 8 : 3, dt);
      r.beam.visible = b.value > 0.01;
    }
  }

  dispose() {
    this.locals.forEach((q) => q.fig.root.removeFromParent());        // their meshes are shared between realms
    this.scene.traverse((o) => {
      const m = o as T.Mesh;
      (o as unknown as { getRenderTarget?(): T.WebGLRenderTarget }).getRenderTarget?.().dispose();
      if (!o.userData.shared) m.geometry?.dispose?.();
      const mt = m.material as T.Material | undefined;
      mt?.dispose?.();
    });
    this.sun.shadow.map?.dispose();
    this.trash.forEach((x) => x.dispose());
  }
}
