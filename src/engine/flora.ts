import * as T from 'three';
import type { Ground } from './ground';
import { AIR, air } from './air';
import { clock } from './materials';

/** Grass that grows wherever Blender's flora map says so, leans in the wind and makes way for feet. */
export class Flora {
  group = new T.Group();
  private tiles: { m: T.Mesh; g: T.InstancedBufferGeometry; n: number; c: T.Vector3 }[] = [];

  constructor(G: Ground, density: number) {
    const N = 8, size = (G.n * G.cell) / N;
    const pos: number[][] = Array.from({ length: N * N }, () => []), tint: number[][] = Array.from({ length: N * N }, () => []);
    const per = density * G.cell * G.cell;
    for (let j = 1; j < G.n - 1; j++) for (let i = 1; i < G.n - 1; i++) {
      const c = (j * G.n + i) * 4, a = G.flora[c + 3] / 255;
      if (a < 0.03) continue;
      for (let k = per * a + Math.random(); k >= 1; k--) {
        const x = (i - G.half + Math.random() - 0.5) * G.cell, z = (j - G.half + Math.random() - 0.5) * G.cell;
        const tile = Math.min(N - 1, Math.floor((x + (G.n * G.cell) / 2) / size)) + N * Math.min(N - 1, Math.floor((z + (G.n * G.cell) / 2) / size));
        const v = 0.86 + Math.random() * 0.26, patch = Math.sin(x * 0.31 + 1.7) * Math.sin(z * 0.27) + Math.sin(x * 0.13 - z * 0.17);
        pos[tile].push(x, G.soil(x, z) - 0.05, z, Math.random() * 6.283);
        tint[tile].push(...[0, 1, 2].map((q) => Math.pow(G.flora[c + q] / 255, 2.2) * v), (0.2 + 0.24 * Math.random() + 0.07 * patch) * (0.55 + 0.45 * a));
      }
    }
    const blade = Flora.blade();
    const mat = Flora.material();
    pos.forEach((p, i) => {
      const n = p.length / 4;
      if (!n) return;
      // shuffle, so that drawing only the first half thins the tile evenly
      const P = new Float32Array(p), C = new Float32Array(tint[i]);
      for (let a = n - 1; a > 0; a--) { const b = Math.floor(Math.random() * (a + 1)); for (const A of [P, C]) for (let k = 0; k < 4; k++) { const s = A[a * 4 + k]; A[a * 4 + k] = A[b * 4 + k]; A[b * 4 + k] = s; } }
      const g = new T.InstancedBufferGeometry();
      g.index = blade.index; g.setAttribute('position', blade.getAttribute('position')); g.setAttribute('normal', blade.getAttribute('normal'));
      g.setAttribute('at', new T.InstancedBufferAttribute(P, 4)); g.setAttribute('tint', new T.InstancedBufferAttribute(C, 4));
      g.instanceCount = n;
      const box = new T.Box3();
      for (let k = 0; k < n; k++) box.expandByPoint(new T.Vector3(P[k * 4], P[k * 4 + 1], P[k * 4 + 2]));
      g.boundingSphere = box.getBoundingSphere(new T.Sphere()); g.boundingSphere.radius += 1;
      const m = new T.Mesh(g, mat);
      m.receiveShadow = true;
      this.group.add(m);
      this.tiles.push({ m, g, n, c: g.boundingSphere.center });
    });
  }

  /** Thin out what is far from the lens. */
  update(eye: T.Vector3) {
    for (const q of this.tiles) {
      const d = Math.max(0, eye.distanceTo(q.c) - 6);
      q.g.instanceCount = Math.ceil(q.n * (d < 16 ? 1 : d < 30 ? 0.62 : d < 52 ? 0.36 : 0.18));
    }
  }

  private static blade() {
    const v: number[] = [], f: number[] = [];
    for (let b = 0; b < 5; b++) {
      const a = b * 2.4, r = b ? 0.09 : 0, cx = Math.cos(a) * r, cz = Math.sin(a) * r, w = 0.022, h = [1, 0.78, 0.9, 0.66, 0.84][b], ux = Math.cos(a + 1), uz = Math.sin(a + 1), o = v.length / 3;
      const lean = 0.2 + b * 0.05;
      v.push(cx - ux * w, 0, cz - uz * w, cx + ux * w, 0, cz + uz * w, cx + ux * w * 0.75 - uz * lean * 0.3, h * 0.55, cz + uz * w * 0.75 + ux * lean * 0.3, cx - ux * w * 0.75 - uz * lean * 0.3, h * 0.55, cz - uz * w * 0.75 + ux * lean * 0.3, cx - uz * lean, h, cz + ux * lean);
      f.push(o, o + 1, o + 2, o, o + 2, o + 3, o + 3, o + 2, o + 4);
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(v, 3));
    g.setAttribute('normal', new T.Float32BufferAttribute(v.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
    g.setIndex(f);
    return g;
  }

  private static material() {
    const m = new T.MeshLambertMaterial({ side: T.DoubleSide });
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, clock, air);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 at; attribute vec4 tint; uniform float uTime; uniform vec4 uBird; uniform float uSnow; uniform vec3 uSnowC; varying vec3 vTint,vWp;')
        .replace('#include <begin_vertex>', `
          float up=position.y, H=tint.w; float c=cos(at.w), n=sin(at.w);
          vec3 q=vec3(position.x*c-position.z*n,0.,position.x*n+position.z*c)*(.55+H*1.5);
          float gust=sin(uTime*.9-at.x*.16-at.z*.11)*.5+.5;
          vec2 lean=vec2(.75,.45)*(sin(uTime*2.1+at.x*.7+at.z*.5)*.1+gust*.2);
          vec2 d=at.xz-uBird.xz; float l=length(d), tread=(1.-smoothstep(.15,.85,l))*step(abs(at.y-uBird.y+1.),1.3);
          lean+=d/max(l,.05)*tread*1.5;
          float bend=up*up*H; float y=up*H*(1.-tread*.62);
          vec3 transformed=vec3(at.x+q.x+lean.x*bend,at.y+y,at.z+q.z+lean.y*bend);
          vWp=transformed; vTint=tint.rgb*mix(.4,1.05,up)*(1.+gust*.12*up); vTint=mix(vTint,uSnowC*.75,uSnow*up*up*.45);`);
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>\nvarying vec3 vTint,vWp; ${AIR}`)
        .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=vTint;')
        .replace('#include <opaque_fragment>', 'outgoingLight=inAir(outgoingLight,vWp);\n#include <opaque_fragment>')
        .replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;');
    };
    m.customProgramCacheKey = () => 'flora';
    return m;
  }
}
