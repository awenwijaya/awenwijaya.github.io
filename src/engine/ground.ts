import * as T from 'three';

const NO = -32768;

/**
 * What Blender knows about the ground, on one grid (see grids() in blender/common.py):
 * the tallest surface (odd = liquid), the floor wherever someone on foot can get to, the bare earth, and the grass.
 */
export class Ground {
  readonly half: number;
  readonly earth: Int16Array;
  readonly flora: Uint8Array;
  /** Cells nobody should be sent through on the way to somewhere else: the curtain of the gate. */
  private bar = new Set<number>();
  private tall: Int16Array;
  private walk: Int16Array;
  /** Floors, or the tallest thing with thin posts and trunks shaved off: what the lens must stay above. */
  private lens: Int16Array;

  constructor(bin: ArrayBuffer, readonly n: number, readonly cell: number, readonly R: number) {
    const m = n * n;
    this.half = (n - 1) / 2;
    this.tall = new Int16Array(bin, 0, m);
    this.walk = new Int16Array(bin, m * 2, m);
    this.earth = new Int16Array(bin, m * 4, m);
    this.flora = new Uint8Array(bin, m * 6, m * 4);
    const raw = new Int16Array(m);
    for (let i = 0; i < m; i++) raw[i] = this.walk[i] !== NO && this.tall[i] - this.walk[i] > 190 ? this.walk[i] : this.tall[i];
    this.lens = raw.slice();
    for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) {
      const c = j * n + i;
      this.lens[c] = Math.min(raw[c], Math.max(raw[c - 1], raw[c + 1]), Math.max(raw[c - n], raw[c + n]));
    }
  }

  private at(x: number, z: number) {
    const i = Math.round(x / this.cell + this.half), j = Math.round(z / this.cell + this.half);
    return i < 0 || j < 0 || i >= this.n || j >= this.n ? -1 : j * this.n + i;
  }
  private mix(d: Int16Array, x: number, z: number) {
    const u = x / this.cell + this.half, v = z / this.cell + this.half, n = this.n;
    const i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j;
    if (i < 0 || j < 0 || i >= n - 1 || j >= n - 1) return -40;
    const c = j * n + i, a = d[c], b = d[c + 1], e = d[c + n], h = d[c + n + 1];
    if (Math.min(a, b, e, h) <= -3900) return Math.max(a, b, e, h, -4000) / 100;
    return ((a * (1 - f) + b * f) * (1 - g) + (e * (1 - f) + h * f) * g) / 100;
  }
  /** Tallest surface. The void counts as -40. */
  y(x: number, z: number) { return this.mix(this.tall, x, z); }
  soil(x: number, z: number) { return this.mix(this.earth, x, z); }
  view(x: number, z: number) { return this.mix(this.lens, x, z); }
  wet(x: number, z: number) {
    const c = this.at(x, z);
    return c < 0 || this.tall[c] <= -3900 || (this.tall[c] & 1) !== 0;
  }
  free(x: number, z: number) { const c = this.at(x, z); return c >= 0 && this.walk[c] !== NO; }

  shut(p: T.Vector3, r: number) {
    for (let x = -r; x <= r; x += this.cell / 2) for (let z = -r; z <= r; z += this.cell / 2) if (Math.hypot(x, z) <= r) this.bar.add(this.at(p.x + x, p.z + z));
  }

  /** Height under someone's feet, or null where nobody can stand. */
  floor(x: number, z: number): number | null {
    const c0 = this.at(x, z);
    if (c0 < 0 || this.walk[c0] === NO) return null;
    const own = this.walk[c0], n = this.n;
    const u = x / this.cell + this.half, v = z / this.cell + this.half;
    const i = Math.min(n - 2, Math.max(0, Math.floor(u))), j = Math.min(n - 2, Math.max(0, Math.floor(v))), f = u - i, g = v - j, c = j * n + i;
    const q = (k: number) => { const w = this.walk[k]; return w === NO || Math.abs(w - own) > 60 ? own : w; };
    return ((q(c) * (1 - f) + q(c + 1) * f) * (1 - g) + (q(c + n) * (1 - f) + q(c + n + 1) * f) * g) / 100;
  }

  /** The best place to stand near (x, z); `cost` breaks ties and can refuse a cell with Infinity. */
  nearest(x: number, z: number, max = 6, cost: (x: number, y: number, z: number) => number = () => 0): T.Vector3 | null {
    const k = Math.ceil(max / this.cell), ci = Math.round(x / this.cell + this.half), cj = Math.round(z / this.cell + this.half);
    let best = Infinity, out: T.Vector3 | null = null;
    for (let j = Math.max(1, cj - k); j <= Math.min(this.n - 2, cj + k); j++) for (let i = Math.max(1, ci - k); i <= Math.min(this.n - 2, ci + k); i++) {
      const w = this.walk[j * this.n + i];
      if (w === NO) continue;
      const px = (i - this.half) * this.cell, pz = (j - this.half) * this.cell, d = Math.hypot(px - x, pz - z);
      if (d > max) continue;
      const s = d + cost(px, w / 100, pz);
      if (s < best) { best = s; out = new T.Vector3(px, w / 100, pz); }
    }
    return out;
  }

  /** A* over the floor, then straightened wherever there is a clear line. */
  route(from: T.Vector3, to: T.Vector3): T.Vector3[] {
    const n = this.n, W = this.walk;
    const a = this.nearest(from.x, from.z, 3), b = this.nearest(to.x, to.z, 1);
    if (!a || !b) return [];
    const s = this.at(a.x, a.z), e = this.at(b.x, b.z), ex = e % n, ey = (e / n) | 0;
    const g = new Float64Array(n * n).fill(Infinity), prev = new Int32Array(n * n).fill(-1);
    const heap: number[] = [], F = new Float64Array(n * n), done = new Uint8Array(n * n);
    const push = (c: number) => {
      heap.push(c);
      for (let i = heap.length - 1; i > 0;) { const p = (i - 1) >> 1; if (F[heap[p]] <= F[heap[i]]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; }
    };
    const pop = () => {
      const top = heap[0], last = heap.pop()!;
      if (heap.length) {
        heap[0] = last;
        for (let i = 0; ;) { let k = i * 2 + 1; if (k >= heap.length) break; if (k + 1 < heap.length && F[heap[k + 1]] < F[heap[k]]) k++; if (F[heap[i]] <= F[heap[k]]) break; [heap[k], heap[i]] = [heap[i], heap[k]]; i = k; }
      }
      return top;
    };
    const near = (c: number) => { const dx = Math.abs((c % n) - ex), dy = Math.abs(((c / n) | 0) - ey); return Math.max(dx, dy) + 0.41 * Math.min(dx, dy); };
    const open = (p: number, q: number) => W[q] !== NO && (!this.bar.has(q) || this.bar.has(p)) && Math.abs(W[q] - W[p]) <= 105;
    g[s] = 0; F[s] = near(s); push(s);
    const D = [-1, 1, -n, n];
    while (heap.length) {
      const c = pop();
      if (c === e) break;
      if (done[c]) continue;                       // each cell is settled once, however often it was queued
      done[c] = 1;
      const go = (q: number, len: number) => {
        if (done[q]) return;
        let k = len + Math.max(0, Math.abs(W[q] - W[c]) - 25) * 0.04;
        for (const d of D) if (W[q + d] === NO) { k += 0.55; break; }
        if (g[c] + k < g[q]) { g[q] = g[c] + k; prev[q] = c; F[q] = g[q] + near(q); push(q); }
      };
      for (const d of D) if (open(c, c + d)) go(c + d, 1);
      for (const h of [-1, 1]) for (const v of [-n, n]) if (open(c, c + h) && open(c, c + v) && open(c + h, c + h + v) && open(c + v, c + h + v)) go(c + h + v, 1.41);
    }
    if (prev[e] < 0 && s !== e) return [];
    const cells: T.Vector3[] = [];
    for (let c = e; c !== -1; c = prev[c]) cells.push(new T.Vector3(((c % n) - this.half) * this.cell, W[c] / 100, (((c / n) | 0) - this.half) * this.cell));
    cells.reverse();
    const out: T.Vector3[] = [];
    for (let i = 0; i < cells.length - 1;) {
      let j = Math.min(cells.length - 1, i + 46);
      while (j > i + 1 && !this.clear(cells[i], cells[j])) j--;
      out.push(cells[j]); i = j;
    }
    return out;
  }
  private clear(a: T.Vector3, b: T.Vector3) {
    const d = Math.hypot(b.x - a.x, b.z - a.z), k = Math.ceil(d / 0.2);
    let last = a.y;
    const ox = (-(b.z - a.z) / d) * 0.24, oz = ((b.x - a.x) / d) * 0.24;
    for (let i = 1; i <= k; i++) {
      const x = a.x + ((b.x - a.x) * i) / k, z = a.z + ((b.z - a.z) * i) / k;
      const c = this.at(x, z);
      if (this.walk[c] === NO || this.bar.has(c) || !this.free(x + ox, z + oz) || !this.free(x - ox, z - oz)) return false;
      if (Math.abs(this.walk[c] / 100 - last) > 0.5) return false;
      last = this.walk[c] / 100;
    }
    return true;
  }

  /** Where a view ray meets the ground, or its far end above the island. */
  hit(ray: T.Ray, far = 120) {
    const p = new T.Vector3(), safe = new T.Vector3();
    let any = false;
    for (let t = 1; t < far; t += 0.2) {
      ray.at(t, p);
      if (Math.hypot(p.x, p.z) < this.R * 0.96) { safe.copy(p); any = true; }
      const y = this.view(p.x, p.z);
      if (y > -30 && p.y <= y) return p;
      if (p.y < -12) break;
    }
    return any ? safe : null;
  }
}
