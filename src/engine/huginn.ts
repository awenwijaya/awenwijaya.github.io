import * as T from 'three';
import type { Ground } from './ground';
import { Raven } from './raven';

const { damp, clamp } = T.MathUtils;

/** Odin's raven, here as company: flies above the hero, settles when they rest, and goes ahead when asked for a hint. */
export class Huginn extends Raven {
  readonly pos = new T.Vector3();
  private vel = new T.Vector3();
  private head = 0;
  private bank = 0;
  private perch: T.Vector3 | null = null;
  private restless = 0;

  place(p: T.Vector3) { this.pos.copy(p); this.vel.set(0, 0, 0); this.perch = null; }

  accompany(dt: number, t: number, hero: T.Vector3, heading: number, idle: number, G: Ground, scout: T.Vector3 | null) {
    const c = Math.cos(heading), s = Math.sin(heading);
    const to = new T.Vector3();
    let top = 7;
    if (scout) {
      this.perch = null;
      to.set(scout.x + Math.cos(t * 1.5) * 1.7, scout.y + 2.7 + Math.sin(t * 2.1) * 0.25, scout.z + Math.sin(t * 1.5) * 1.7); top = 15;
    } else if (idle > 1.4) {
      if (!this.perch) {
        const p = hero.clone().add(new T.Vector3(c * 1.5 - s * 1.1, 0, -s * 1.5 - c * 1.1));
        this.perch = G.nearest(p.x, p.z, 1.6, (x, y, z) => (Math.hypot(x - hero.x, z - hero.z) < 1 || Math.abs(y - hero.y) > 1.2 ? Infinity : 0)) ?? new T.Vector3(NaN);
        this.restless = 0;
      }
      if (Number.isNaN(this.perch.x)) to.set(hero.x + Math.cos(t * 0.8) * 2.6, hero.y + 3, hero.z + Math.sin(t * 0.8) * 2.6);
      else to.copy(this.perch);
    } else {
      this.perch = null;
      to.set(hero.x + c * 1.5 - s * 2.2 + Math.sin(t * 0.7) * 0.8, hero.y + 2.9 + Math.sin(t * 1.1) * 0.35, hero.z - s * 1.5 - c * 2.2 + Math.cos(t * 0.6) * 0.8); top = 11;
    }
    const d = to.clone().sub(this.pos), l = d.length();
    const landing = !!this.perch && !Number.isNaN(this.perch.x) && !scout;
    const down = landing && l < 0.09;
    if (down) { this.pos.copy(to); this.vel.set(0, 0, 0); this.restless += dt; }
    else {
      const k = Math.min(top, l * (landing ? 3 : 2.2)) / Math.max(l, 0.001);
      const e = 1 - Math.exp(-(landing && l < 1 ? 9 : 3.4) * dt);
      this.vel.lerp(d.multiplyScalar(k), e);
      this.pos.addScaledVector(this.vel, dt);
      const low = G.view(this.pos.x, this.pos.z) + (landing ? 0 : 0.7);
      if (this.pos.y < low) this.pos.y = damp(this.pos.y, low, 8, dt);
    }
    const sp = Math.hypot(this.vel.x, this.vel.z);
    const aim = sp > 0.5 ? Math.atan2(-this.vel.x, -this.vel.z) : down ? heading + 0.5 : this.head;
    const turn = Math.atan2(Math.sin(aim - this.head), Math.cos(aim - this.head));
    this.head += turn * (1 - Math.exp(-6 * dt));
    this.bank = damp(this.bank, clamp(-turn, -0.8, 0.8), 5, dt);
    this.root.position.copy(this.pos);
    this.root.scale.setScalar(0.62);
    this.root.rotation.set(0, this.head, 0);
    this.update(dt, t, !down, clamp(0.3 + this.vel.y * 0.16 + (sp < 4 ? 0.5 : 0.1), 0, 1), this.bank, clamp(this.vel.y * 0.08, -0.5, 0.5));
  }
}
