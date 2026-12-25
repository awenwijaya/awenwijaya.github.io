import * as T from 'three';
import { ravenMaterial } from './materials';

const damp = T.MathUtils.damp;

/** Huginn's body: joints come from Blender as separate nodes, motion is all procedural. */
export class Raven {
  root = new T.Group();
  private tilt = new T.Group();
  private parts: Record<string, T.Object3D[]> = {};
  private rim = new T.Color('#ffffff');
  private phase = 0;
  private air = 1;
  private flap = 1;
  private look = new T.Vector2();
  private nextLook = 0;
  private hop = 0;

  constructor(gltf: T.Object3D) {
    const mat = ravenMaterial(this.rim);
    const eye = new T.MeshBasicMaterial({ color: '#ffcf7a' });
    for (const o of [...gltf.children]) {
      const [part, key] = o.name.split('__');
      (this.parts[part] ??= []).push(o);
      o.traverse((c) => {
        const m = c as T.Mesh;
        if (!m.isMesh) return;
        m.material = key.startsWith('glow') ? eye : mat;
        m.castShadow = !key.startsWith('glow');
      });
      this.tilt.add(o);
    }
    this.root.add(this.tilt);
  }

  setRim(c: string) { this.rim.set(c); }

  private rot(name: string, x: number, y = 0, z = 0) {
    for (const o of this.parts[name] ?? []) o.rotation.set(x, y, z);
  }
  private scale(name: string, s: number) {
    for (const o of this.parts[name] ?? []) { o.visible = s > 0.02; o.scale.setScalar(Math.max(s, 0.001)); }
  }

  /** @param effort 0 glide .. 1 hard flapping; bank/pitch in radians */
  update(dt: number, t: number, flying: boolean, effort: number, bank: number, pitch: number) {
    this.air = damp(this.air, flying ? 1 : 0, flying ? 9 : 6, dt);
    this.flap = damp(this.flap, effort, 4, dt);
    const a = this.air;
    this.phase += dt * (6.5 + this.flap * 7);
    const s = Math.sin(this.phase), lag = Math.sin(this.phase - 0.9);
    const amp = 0.14 + this.flap * 0.62;
    const up = 0.1 + s * amp, tip = 0.05 + lag * amp * 0.85;
    const open = T.MathUtils.smoothstep(a, 0.12, 0.5);
    this.scale('wingR', open); this.scale('wingL', open); this.scale('tipR', open); this.scale('tipL', open);
    this.scale('foldR', 1 - T.MathUtils.smoothstep(a, 0.1, 0.4)); this.scale('foldL', 1 - T.MathUtils.smoothstep(a, 0.1, 0.4));
    this.rot('wingR', 0, 0, up); this.rot('wingL', 0, 0, -up);
    // Wing tips hang from the wrist: carry them along with the inner wing.
    for (const [k, sgn] of [['R', 1], ['L', -1]] as const) {
      const w = this.parts['wing' + k]?.[0];
      if (!w) continue;
      const q = new T.Vector3(sgn * 0.61, 0.02, -0.14).multiplyScalar(open).applyEuler(w.rotation).add(w.position);
      for (const o of this.parts['tip' + k]) { o.position.copy(q); o.rotation.set(0, 0, sgn * (up + tip)); }
    }
    if (t > this.nextLook) {
      this.nextLook = t + 0.7 + Math.random() * 2.4;
      this.look.set((Math.random() - 0.5) * 1.5, (Math.random() - 0.5) * 0.5);
      if (!flying && Math.random() < 0.18) this.hop = 1;
    }
    this.hop = Math.max(0, this.hop - dt * 3.4);
    const still = 1 - a;
    for (const o of this.parts.head ?? []) {
      o.rotation.x = damp(o.rotation.x, still * (this.look.y - 0.45) - a * pitch * 0.4, 12, dt);
      o.rotation.y = damp(o.rotation.y, still * this.look.x + a * bank * 0.35, 12, dt);
    }
    this.rot('tail', a * (0.06 - s * 0.05 * this.flap) - still * 0.12, 0, a * bank * 0.4);
    this.rot('legL', a * -1.25 - still * 0.42); this.rot('legR', a * -1.25 - still * 0.42);
    this.tilt.rotation.set(pitch * a + still * 0.42, 0, -bank * a);
    this.tilt.position.y = a * (-s * 0.09 * this.flap) + still * (0.5 + Math.sin(this.hop * Math.PI) * 0.28 + Math.sin(t * 2) * 0.006);
  }
}
