import * as T from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { folkMaterial, ghostMaterial } from './materials';

const { damp, clamp, smoothstep, lerp } = T.MathUtils;
const X = new T.Vector3(1, 0, 0), UP = new T.Vector3(0, 0, 1), BACK = new T.Vector3(0, -1, 0);

export type Act = 'idle' | 'talk' | 'hammer' | 'wave' | 'drink' | 'rake' | 'fish' | 'guard' | 'sit' | 'warm' | 'reap' | 'dance' | 'float' | 'graze' | 'think' | 'throne';
export interface Motion { speed?: number; air?: number; act?: Act; /** World point to look at. */ look?: T.Vector3 | null; wind?: number; turn?: number; s?: number }

const BEASTS = ['sheep', 'goat', 'deer', 'wolf', 'horse', 'boar', 'cow'];
/** Tools that stay upright whatever the arm does. */
const UPRIGHT = ['einherji', 'valkyrie', 'elf', 'wayfarer', 'sentinel', 'modgud', 'farmer', 'fisher', 'drinker', 'skadi', 'odin'];

/**
 * Anyone with a skeleton from blender/realms/folk.py. There are no recorded animations:
 * every pose is worked out here from speed, height and what they are busy with.
 * Bones share Blender's axes (x right, y forward, z up); angles below are (nod, turn, roll):
 * nod > 0 swings a hanging limb forward, turn > 0 is to the left, roll > 0 lifts the right side.
 */
export class Figure {
  root = new T.Group();
  readonly beast: boolean;
  private bones: Record<string, T.Bone> = {};
  private now: Record<string, T.Vector3> = {};
  private want: Record<string, T.Vector3> = {};
  private base = new T.Quaternion();
  private hip: T.Vector3;
  private phase = Math.random() * 6;
  private seed = Math.random() * 100;
  private gaze = new T.Vector2();
  private nextGaze = 0;
  private lift = 0;
  private cloak: string[];
  private staff: boolean;
  /** Fires on every footfall. */
  onStep?: () => void;

  constructor(public who: string, model: T.Object3D) {
    const m = clone(model);
    this.beast = BEASTS.includes(who);
    this.staff = UPRIGHT.includes(who);
    m.traverse((o) => {
      if ((o as T.Bone).isBone) { this.bones[o.name] = o as T.Bone; this.now[o.name] = new T.Vector3(); this.want[o.name] = new T.Vector3(); }
      const k = o as T.SkinnedMesh;
      if (!k.isMesh) return;
      const glow = (k.material as T.Material).name.includes('glow');
      k.material = glow ? new T.MeshBasicMaterial({ vertexColors: true }) : who === 'shade' ? ghostMaterial() : folkMaterial();
      if (glow) (k.material as T.MeshBasicMaterial).color.setScalar(1.7);
      k.castShadow = !glow && who !== 'shade';
      k.receiveShadow = who !== 'shade';
      k.frustumCulled = false;
    });
    const top = this.bones[this.beast ? 'body' : 'hips'];
    this.base.copy(top.quaternion);
    this.hip = top.position.clone();
    this.cloak = Object.keys(this.bones).filter((k) => k.startsWith('cloak'));
    this.root.add(m);
  }

  private set(b: string, x = 0, y = 0, z = 0) { this.want[b]?.set(x, y, z); }
  private add(b: string, x = 0, y = 0, z = 0) { const v = this.want[b]; if (v) { v.x += x; v.y += y; v.z += z; } }

  update(dt: number, t: number, o: Motion) {
    for (const v of Object.values(this.want)) v.set(0, 0, 0);
    const sp = o.speed ?? 0, s = o.s ?? 1;
    let y = this.beast ? this.walkBeast(dt, t, sp / s, o) : this.walkMan(dt, t, sp / s, o);
    this.look(t, o);
    const f = sp > 0.3 ? 26 : 11;
    const q = new T.Quaternion();
    for (const [k, b] of Object.entries(this.bones)) {
      const n = this.now[k], w = this.want[k], r = k.startsWith('cloak') ? 7 : f;
      n.set(damp(n.x, w.x, r, dt), damp(n.y, w.y, r, dt), damp(n.z, w.z, r, dt));
      b.quaternion.setFromAxisAngle(X, n.x);
      if (n.y) b.quaternion.multiply(q.setFromAxisAngle(UP, n.y));
      if (n.z) b.quaternion.multiply(q.setFromAxisAngle(BACK, n.z));
    }
    if (!this.beast) y = this.support() + (o.air ?? 0 ? 0 : y);
    this.lift = damp(this.lift, y, 22, dt);
    const top = this.bones[this.beast ? 'body' : 'hips'];
    top.quaternion.premultiply(this.base);
    top.position.copy(this.hip).y += this.lift;
    if (this.staff && this.bones.handR) {
      // undo everything between the hips and the hand
      const h = this.bones.handR.quaternion.identity();
      for (const b of ['foreR', 'upperR', 'chest', 'spine', 'hips']) h.multiply(q.copy(this.bones[b].quaternion).invert());
      h.multiply(this.base);
    }
  }

  /** How high the hips can be with the lower foot on the ground. */
  private support() {
    const leg = (k: string) => { const a = this.now['thigh' + k].x, b = a + this.now['shin' + k].x; return 0.42 * Math.cos(a) * Math.cos(this.now['thigh' + k].z) + 0.41 * Math.cos(b) + 0.1; };
    const k = this.hip.y / 0.97;
    return (Math.max(leg('L'), leg('R')) - 0.93) * k;
  }

  private walkMan(dt: number, t: number, sp: number, o: Motion) {
    const w = smoothstep(sp, 0.1, 2.2), r = smoothstep(sp, 3.6, 7.4), air = o.air ?? 0, act = sp < 0.3 ? o.act ?? 'idle' : 'idle';
    const old = Math.sin(this.phase);
    this.phase += dt * (sp / lerp(1.75, 3.5, r)) * Math.PI * 2;
    const p = this.phase, a = Math.sin(p), c = Math.cos(p + 0.4);
    if (w > 0.4 && !air && old * a < 0) this.onStep?.();
    const A = lerp(0.5, 0.88, r) * w, K = lerp(0.95, 1.75, r) * w;
    for (const [k, q, e] of [['L', a, c], ['R', -a, -c]] as const) {
      const th = A * q + 0.16 * r, kn = -(0.1 * w + K * Math.max(0, e) ** 1.4 + 0.2 * r);
      this.set('thigh' + k, th); this.set('shin' + k, kn); this.set('foot' + k, -0.3 * th - 0.25 * kn - 0.25 * w * Math.max(0, -q));
      const side = k === 'R' ? -1 : 1;
      this.set('upper' + k, -q * lerp(0.46, 0.85, r) * w + 0.04 - 0.1 * r, 0, side * lerp(0.44, 0.3, r));
      this.set('fore' + k, 0.2 + lerp(0.22, 1.5, r) * w + Math.max(0, -q) * 0.3 * w, side * (0.1 + r * 0.45), 0);
    }
    const b = Math.sin(t * 1.7 + this.seed);
    this.set('hips', -0.03 * w - 0.08 * r, -0.1 * a * w, -0.035 * a * w);
    this.set('spine', -0.04 * w - 0.12 * r + b * 0.008, 0.08 * a * w, 0.02 * a * w);
    this.set('chest', -0.02 - 0.05 * r + b * 0.016, 0.13 * a * w, 0);
    this.set('neck', 0.02 + 0.1 * r, -0.05 * a * w, 0);
    this.set('head', 0.03 + 0.12 * r, -0.05 * a * w, 0);
    if (w < 0.5) {                      // weight from one leg to the other
      const q = Math.sin(t * 0.45 + this.seed) * (1 - w);
      this.add('hips', 0, 0, q * 0.035); this.add('spine', 0, 0, -q * 0.05);
      this.add(q > 0 ? 'thighL' : 'thighR', 0.14 * Math.abs(q)); this.add(q > 0 ? 'shinL' : 'shinR', -0.26 * Math.abs(q)); this.add(q > 0 ? 'footL' : 'footR', 0.12 * Math.abs(q));
      this.add('thighL', 0, 0.12, -0.04); this.add('thighR', 0, -0.12, 0.04);
    }
    if (air) {
      const u = clamp(air, -1, 1);      // 1 rising, -1 falling
      this.set('thighL', 0.95 + u * 0.15); this.set('shinL', -1.25); this.set('footL', -0.3);
      this.set('thighR', -0.1 + u * 0.1); this.set('shinR', -0.7); this.set('footR', -0.5);
      this.set('upperR', 0.35, 0, 0.35 - u * 0.2); this.set('upperL', 0.35, 0, -0.35 + u * 0.2);
      this.set('foreR', 0.7); this.set('foreL', 0.7); this.set('spine', -0.16);
    }
    if (!air && sp < 0.3) this.busy(act, t);
    else if (this.staff) { this.set('upperR', 0.12, 0, -0.25); this.set('foreR', 0.75, -0.1, 0); }

    // the cloak trails behind the body and never quite rests
    const wind = o.wind ?? 0.35, fall = air < 0 ? -air : 0;
    for (const k of this.cloak) {
      const i = +k[5], j = +k[6];
      const flap = Math.sin(t * (3.2 + r * 6) - j * 1.1 + i * 0.9 + this.seed) * (0.03 + 0.05 * wind + 0.06 * r) + Math.sin(t * 1.3 + i * 1.7) * 0.04 * wind;
      const back = 0.05 + 0.1 * wind + 0.2 * w + 0.22 * r + 0.5 * fall;
      this.set(k, -(back * [0.62, 0.5, 0.36][j]) - flap * (0.4 + j * 0.5) - (j ? 0 : 0.03 * r), 0, (o.turn ?? 0) * 0.09 * (j + 1) + (i - 1) * 0.05 * r + Math.sin(t * 1.1 + j) * 0.02 * wind);
    }
    if (act === 'float') return 0.16 + Math.sin(t * 1.1 + this.seed) * 0.07;
    return Math.abs(Math.cos(p)) * 0.055 * r + (act === 'dance' ? Math.abs(Math.sin(t * 3)) * 0.03 : 0);
  }

  private busy(act: Act, t: number) {
    const q = t + this.seed, S = Math.sin;
    if (this.staff) { this.set('upperR', 0.12, 0, -0.2); this.set('foreR', 0.8, -0.1, 0); }
    switch (act) {
      case 'hammer': {
        const c = (q * 0.95) % 1, up = c < 0.62 ? smoothstep(c, 0.05, 0.6) : 1 - smoothstep(c, 0.62, 0.74);
        this.set('upperR', lerp(0.55, 1.9, up), 0, -0.3); this.set('foreR', lerp(0.55, 1.35, up));
        this.set('upperL', 0.75, 0, 0.35); this.set('foreL', 0.75, 0.3, 0);
        this.set('spine', lerp(-0.34, -0.08, up), lerp(0.1, -0.18, up)); this.set('head', -0.3);
        this.set('thighL', 0.22); this.set('shinL', -0.3); this.set('thighR', -0.12, 0, 0.08);
        break;
      }
      case 'reap':
        this.set('hips', -0.25); this.set('spine', -0.5, S(q * 1.7) * 0.35); this.set('chest', -0.12); this.set('head', 0.15);
        this.set('upperR', 0.95 + S(q * 1.7) * 0.35, 0, -0.35); this.set('foreR', 0.55); this.set('upperL', 0.9, 0, 0.3); this.set('foreL', 0.5);
        this.set('thighL', 0.5); this.set('shinL', -0.5); this.set('thighR', 0.12); this.set('shinR', -0.2);
        break;
      case 'rake':
        this.set('spine', -0.16 + S(q * 1.8) * 0.08, S(q * 1.8) * 0.2); this.set('upperR', 0.55 + S(q * 1.8) * 0.28, 0, -0.3); this.set('foreR', 0.7);
        this.set('upperL', 0.95 + S(q * 1.8) * 0.22, 0, 0.1); this.set('foreL', 0.75, -0.8, 0); this.set('head', -0.18);
        break;
      case 'drink': {
        const k = smoothstep(S(q * 0.62), 0.5, 0.9);
        this.set('upperR', lerp(0.35, 1.29, k), 0.38 * k, lerp(-0.4, -0.25, k)); this.set('foreR', lerp(1.15, 1.95, k), 0.38 * k, -1.16 * k);
        this.set('head', 0.05 + k * 0.24); this.set('spine', 0.05 * k); this.set('upperL', 0.11, -0.05, 0.64); this.set('foreL', 0.87, -0.24, 1.34);
        break;
      }
      case 'wave': this.set('upperR', 0.2, 0, 1.55); this.set('foreR', 0.15, 0, 0.55 + S(q * 6.5) * 0.4); break;
      case 'talk':
        this.set('upperR', 0.3 + S(q * 1.9) * 0.12, 0, -0.32); this.set('foreR', 1.2 + S(q * 2.7) * 0.3, 0.25 + S(q * 1.3) * 0.3, 0);
        this.set('upperL', 0.18 + S(q * 1.6 + 2) * 0.12, 0, 0.36); this.set('foreL', 0.9 + S(q * 2.2 + 1) * 0.35, -0.2, 0); this.add('head', S(q * 2.4) * 0.05);
        break;
      case 'think':
        this.set('upperR', 1.05, 0.48, -0.74); this.set('foreR', 1.99 + S(q * 1.1) * 0.03, 0, -1.13); this.set('upperL', 0.11, -0.05, 0.64); this.set('foreL', 0.87, -0.24, 1.34); this.add('head', -0.08, 0, 0.09);
        break;
      case 'fish': this.set('upperR', 0.3, 0, -0.32); this.set('foreR', 0.95 + S(q * 0.7) * 0.06); this.set('upperL', 0.55, 0, 0.12); this.set('foreL', 1.0, -0.85, 0); this.set('head', -0.2); break;
      case 'sit':
        this.set('thighL', 1.5, 0.16); this.set('thighR', 1.5, -0.16); this.set('shinL', -1.45); this.set('shinR', -1.45); this.set('footL', 0); this.set('footR', 0);
        this.set('spine', -0.1); this.set('foreL', 0.95, -0.4, 0); if (!this.staff) this.set('foreR', 0.95, 0.4, 0);
        break;
      case 'throne':                    // one hand on the arm of the seat, one on the spear
        this.set('hips'); this.set('thighL', 1.5, 0.2); this.set('thighR', 1.46, -0.12); this.set('shinL', -1.45); this.set('shinR', -1.36); this.set('footL'); this.set('footR', -0.08);
        this.set('spine', 0.03 + S(q * 0.9) * 0.008); this.set('chest'); this.set('upperR', 0.97, 0.48, -0.32); this.set('foreR', 0.58, 0.02, 0);
        this.set('upperL', 0.14, 0.06, -0.19); this.set('foreL', 1.01, -0.03, 0.6); this.add('head', -0.04);
        break;
      case 'warm':
        this.set('upperL', 0.72, 0, 0.42); this.set('foreL', 0.65 + S(q * 9) * 0.03); this.set('spine', -0.14 + S(q * 11) * 0.008); this.set('head', -0.14);
        if (!this.staff) { this.set('upperR', 0.72, 0, -0.42); this.set('foreR', 0.65 + S(q * 9 + 1) * 0.03); }
        break;
      case 'dance':
        this.set('upperR', 0.2, 0, 1.3 + S(q * 1.5) * 0.3); this.set('foreR', 0.5, 0, 0.6 + S(q * 3) * 0.2); this.set('upperL', 0.2, 0, -1.3 + S(q * 1.5) * 0.3); this.set('foreL', 0.5, 0, -0.6 + S(q * 3) * 0.2);
        this.set('hips', 0, S(q * 1.5) * 0.3, S(q * 3) * 0.08); this.set('spine', 0, 0, -S(q * 3) * 0.12); this.set('thighL', Math.max(0, S(q * 3)) * 0.35); this.set('shinL', -Math.max(0, S(q * 3)) * 0.6);
        break;
      case 'float':
        this.set('upperR', 0.35 + S(q) * 0.1, 0, -0.2); this.set('upperL', 0.35 + S(q + 1) * 0.1, 0, 0.2); this.set('foreR', 0.5); this.set('foreL', 0.5); this.set('head', -0.22); this.set('footL', -0.7); this.set('footR', -0.7);
        break;
    }
  }

  private walkBeast(dt: number, t: number, sp: number, o: Motion) {
    const w = smoothstep(sp, 0.05, 1.2), r = smoothstep(sp, 3, 7), size = this.hip.y;
    this.phase += dt * (sp / lerp(1.7, 3.4, r) / size) * Math.PI * 2 * 0.8;
    let y = -9;
    for (const [k, q] of [['FL', 0], ['BR', 0.5], ['FR', Math.PI], ['BL', Math.PI + 0.5]] as const) {
      const a = Math.sin(this.phase + q) * lerp(0.42, 0.75, r) * w, b = -Math.max(0, Math.cos(this.phase + q + 0.3)) * lerp(0.7, 1.1, r) * w;
      this.set('leg' + k, a); this.set('shank' + k, b);
      y = Math.max(y, size * (0.52 * Math.cos(a) + 0.48 * Math.cos(a + b)) - size);
    }
    const q = t + this.seed, eat = o.act === 'graze' && w < 0.2 ? smoothstep(Math.sin(q * 0.31), -0.55, -0.2) : 0;
    const low = this.who === 'cow' || this.who === 'boar' ? 0.75 : 1.15;
    this.set('neck', -eat * low + Math.sin(this.phase * 2) * 0.05 * w, Math.sin(q * 0.4) * 0.12, 0);
    this.set('head', eat * (0.15 + Math.sin(q * 5) * 0.06) + 0.02);
    this.set('tail', -0.1 * w, Math.sin(q * 2.3) * (0.18 + 0.3 * Math.max(0, Math.sin(q * 0.7))), 0);
    this.set('body', Math.sin(this.phase * 2) * 0.03 * r, 0, Math.sin(this.phase) * 0.02 * w);
    return y;
  }

  private look(t: number, o: Motion) {
    if (t > this.nextGaze) { this.nextGaze = t + 1.6 + Math.random() * 3.4; this.gaze.set((Math.random() - 0.5) * 1.1, (Math.random() - 0.5) * 0.24); }
    let yaw = (o.speed ?? 0) > 0.6 ? this.gaze.x * 0.25 : this.gaze.x, nod = this.gaze.y;
    if (o.look) {
      const d = o.look.clone().sub(this.root.position);
      const a = Math.atan2(-d.x, -d.z) - this.root.rotation.y;
      yaw = Math.atan2(Math.sin(a), Math.cos(a));
      nod = Math.atan2(d.y - (this.hip.y * 1.6 + this.lift) * this.root.scale.y, Math.hypot(d.x, d.z));
      if (Math.abs(yaw) > 1.9) yaw = this.gaze.x;
    }
    yaw = clamp(yaw, -1.15, 1.15); nod = clamp(nod, -0.5, 0.5);
    this.add('neck', nod * 0.3, yaw * 0.35); this.add('head', nod * 0.6, yaw * 0.55); this.add('chest', 0, yaw * 0.12);
  }
}
