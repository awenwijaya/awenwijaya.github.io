import * as T from 'three';
import { clock } from './materials';
import { AIR, air } from './air';
import type { Theme, Weather } from './themes';

const WX: Record<Weather, { n: number; v: [number, number, number]; size: number; sway: number; box: [number, number, number]; shape: number; add: boolean; a: number }> = {
  pollen: { n: 260, v: [0.25, 0.05, 0.1], size: 0.09, sway: 0.7, box: [46, 16, 46], shape: 0, add: true, a: 0.8 },
  motes: { n: 320, v: [0.1, 0.22, 0.05], size: 0.1, sway: 0.6, box: [50, 22, 50], shape: 0, add: true, a: 0.85 },
  snow: { n: 2200, v: [1.1, -1.35, 0.45], size: 0.075, sway: 0.8, box: [52, 26, 52], shape: 0, add: false, a: 0.8 },
  embers: { n: 420, v: [0.35, 1.25, 0.1], size: 0.09, sway: 0.9, box: [50, 24, 50], shape: 0, add: true, a: 1 },
  petals: { n: 420, v: [0.5, -0.6, 0.3], size: 0.24, sway: 1.3, box: [48, 20, 48], shape: 1, add: false, a: 0.95 },
  leaves: { n: 120, v: [0.8, -1.0, 0.3], size: 0.5, sway: 2.2, box: [64, 44, 50], shape: 1, add: false, a: 1 },
  mist: { n: 70, v: [0.5, 0.02, 0.1], size: 16, sway: 0.4, box: [76, 6, 76], shape: 2, add: false, a: 0.11 },
};

/** GPU-only particles that wrap around whatever `center` is. */
export class Drift {
  points: T.Points;
  private u: Record<string, T.IUniform>;
  constructor(kind: Weather, color: string, dpr: number, density = 1) {
    const w = WX[kind];
    const n = Math.round(w.n * density);
    const p = new Float32Array(n * 3), r = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      p[i * 3] = Math.random() * w.box[0]; p[i * 3 + 1] = Math.random() * w.box[1]; p[i * 3 + 2] = Math.random() * w.box[2];
      r[i] = Math.random();
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(p, 3));
    g.setAttribute('r', new T.BufferAttribute(r, 1));
    this.u = {
      ...clock, c: { value: new T.Vector3() }, v: { value: new T.Vector3(...w.v) }, box: { value: new T.Vector3(...w.box) },
      size: { value: w.size }, sway: { value: w.sway }, col: { value: new T.Color(color) }, a: { value: w.a },
      h: { value: innerHeight * dpr }, shape: { value: w.shape }, fogN: { value: kind === 'mist' ? 7 : 1.2 },
    };
    const m = new T.ShaderMaterial({
      uniforms: this.u, transparent: true, depthWrite: false, blending: w.add ? T.AdditiveBlending : T.NormalBlending,
      vertexShader: `
        attribute float r; uniform float uTime,size,sway,h,fogN; uniform vec3 c,v,box; varying float vr,va;
        void main(){ vr=r; vec3 p=position+v*uTime*(.6+r*.8); p.x+=sin(uTime*(.5+r)+r*40.)*sway; p.z+=cos(uTime*(.4+r)+r*70.)*sway;
          p=mod(p-c,box)-box*.5; vec3 e=abs(p)/(box*.5); va=1.-smoothstep(.75,1.,max(e.x,max(e.y,e.z)));
          vec4 mv=viewMatrix*vec4(p+c,1.); gl_Position=projectionMatrix*mv; va*=smoothstep(fogN*.4,fogN*1.4,-mv.z);
          gl_PointSize=size*(.6+r*.8)*projectionMatrix[1][1]*h*.5/max(.1,-mv.z); }`,
      fragmentShader: `
        uniform vec3 col; uniform float a,shape,uTime; varying float vr,va;
        void main(){ vec2 q=gl_PointCoord-.5; float k;
          if(shape>1.5){ k=pow(max(0.,1.-length(q)*2.),2.); }
          else if(shape>.5){ float t=uTime*(1.+vr*2.)+vr*50.; mat2 m=mat2(cos(t),-sin(t),sin(t),cos(t)); q=m*q; q.y*=1.35+1.9*abs(sin(t*.65)); k=smoothstep(.48,.42,length(q)+abs(q.x)*.4*(1.-abs(q.x))); }
          else k=smoothstep(.5,.1,length(q));
          if(k*va<.01) discard;
          gl_FragColor=vec4(col*(.82+.36*fract(vr*7.)),k*a*va);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    this.points = new T.Points(g, m);
    this.points.frustumCulled = false;
    this.points.renderOrder = 5;
  }
  follow(p: T.Vector3) { (this.u.c.value as T.Vector3).copy(p); }
  resize(dpr: number) { this.u.h.value = innerHeight * dpr; }
}

/** Hearth smoke: every puff is one point, and all of them live on the GPU. */
export function makeSmoke(list: number[][], color: string, dpr: number): T.Points | null {
  if (!list.length) return null;
  const N = 16, p = new Float32Array(list.length * N * 3), r = new Float32Array(list.length * N * 2);
  list.forEach((s, i) => { for (let k = 0; k < N; k++) { const o = i * N + k; p.set([s[0], s[1], s[2]], o * 3); r[o * 2] = (k + Math.random() * 0.6) / N; r[o * 2 + 1] = s[3] ?? 1; } });
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('r', new T.BufferAttribute(r, 2));
  const m = new T.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { ...clock, col: { value: new T.Color(color).multiplyScalar(0.75) }, h: { value: innerHeight * dpr } },
    vertexShader: `attribute vec2 r; uniform float uTime,h; varying float a,sd; void main(){ float t=fract(uTime*.075+r.x); sd=r.x*40.;
      vec3 p=position+vec3(t*t*3.4+sin(uTime*.7+r.x*9.)*.3*t,t*5.6,t*t*1.7+cos(uTime*.6+r.x*17.)*.3*t)*r.y; vec4 mv=viewMatrix*vec4(p,1.); a=smoothstep(0.,.1,t)*pow(1.-t,1.5)*smoothstep(.8,3.,-mv.z);
      gl_Position=projectionMatrix*mv; gl_PointSize=r.y*(.5+t*2.5)*projectionMatrix[1][1]*h*.5/max(.1,-mv.z); }`,
    fragmentShader: `uniform vec3 col; varying float a,sd; void main(){ vec2 q=gl_PointCoord-.5; float d=length(q)+.05*sin(atan(q.y,q.x)*5.+sd); float k=pow(max(0.,1.-d*2.1),1.4)*a*.42; if(k<.004) discard; gl_FragColor=vec4(col,k);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const o = new T.Points(g, m);
  o.frustumCulled = false; o.renderOrder = 4;
  return o;
}

export interface Flock { kind: 'gull' | 'crow' | 'dove' | 'butterfly' | 'bees'; pos: number[]; n: number; r: number }
const WINGS: Record<Flock['kind'], { c: string[]; s: number; flap: number; v: number }> = {
  gull: { c: ['#b8c4c8', '#8f9ca2'], s: 0.46, flap: 5, v: 0.16 }, crow: { c: ['#1d2027', '#2b2f38'], s: 0.62, flap: 7, v: 0.2 }, dove: { c: ['#fff6e2', '#f1dcae'], s: 0.5, flap: 9, v: 0.2 },
  butterfly: { c: ['#f6a5c0', '#8fd3f0', '#ffd77a', '#c9a2f2'], s: 0.13, flap: 13, v: 0.5 }, bees: { c: ['#f0b52e', '#5a3a12'], s: 0.045, flap: 40, v: 1.5 },
};
/** Birds, butterflies and bees: a pair of wings each, steered in the vertex shader. */
export function makeFlocks(list: Flock[]): T.InstancedMesh | null {
  const n = list.reduce((a, f) => a + f.n, 0);
  if (!n) return null;
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute([0, 0, -0.5, 0, 0, 0.42, 1, 0, 0.12, 0, 0, 0.42, 0, 0, -0.5, -1, 0, 0.12, -0.06, 0, -0.55, 0.06, 0, -0.55, 0, 0, 0.75], 3));
  const a = new Float32Array(n * 4), b = new Float32Array(n * 4), c = new Float32Array(n * 3);
  let i = 0;
  for (const f of list) for (let k = 0; k < f.n; k++, i++) {
    const w = WINGS[f.kind], col = new T.Color(w.c[k % w.c.length]);
    a.set([f.pos[0], f.pos[1], f.pos[2], f.r * (0.35 + Math.random() * 0.75)], i * 4);
    b.set([Math.random() * 6.283, w.s * (0.8 + Math.random() * 0.4), w.flap, w.v * (0.8 + Math.random() * 0.4)], i * 4);
    c.set([col.r, col.g, col.b], i * 3);
  }
  const m = new T.ShaderMaterial({
    side: T.DoubleSide, uniforms: { ...clock, ...air },
    vertexShader: `varying vec3 vWp; attribute vec4 a,b; attribute vec3 c; uniform float uTime; varying vec3 vc; varying float l;
      vec3 path(float t){ return a.xyz+vec3(cos(t)*a.w+sin(t*2.7+b.x)*a.w*.22,sin(t*1.9+b.x*3.)*a.w*.16+sin(t*5.)*.02*a.w,sin(t*(1.+fract(b.x)*.1))*a.w+cos(t*2.1+b.x)*a.w*.2); }
      void main(){ float t=uTime*b.w+b.x*2.; vec3 p=path(t), f=normalize(path(t+.02)-p), s=normalize(cross(f,vec3(0.,1.,0.))), u=cross(s,f);
        float glide=b.z<20.?smoothstep(-.2,.5,sin(uTime*.5+b.x*7.)):1.; float k=sin(uTime*b.z+b.x*9.)*.95*glide+.12; float x=position.x; bool wing=abs(x)>.5;
        vec3 q=p+(s*(wing?x*cos(k):x)+u*(wing?abs(x)*sin(k):0.)-f*position.z)*b.y; vc=c; l=.72+.28*u.y*(wing?1.:.8); vWp=q; gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }`,
    fragmentShader: `varying vec3 vc,vWp; varying float l; ${AIR} void main(){ vec3 c=vc*l*(skyBase(vec3(0.,.4,0.))*.9+uSunC*.18+.02); gl_FragColor=vec4(inAir(c,vWp),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const im = new T.InstancedMesh(g, m, n);
  g.setAttribute('a', new T.InstancedBufferAttribute(a, 4)); g.setAttribute('b', new T.InstancedBufferAttribute(b, 4)); g.setAttribute('c', new T.InstancedBufferAttribute(c, 3));
  im.frustumCulled = false;
  return im;
}

/** One draw call for all torches in a realm. */
export function makeFlames(list: number[][], colors: [string, string]): T.InstancedMesh | null {
  if (!list.length) return null;
  const g = new T.PlaneGeometry(1.35, 1.7);
  g.translate(0, 0.56, 0);
  const cold = new T.Color(colors[1]).b > new T.Color(colors[1]).r;
  const hue = new Float32Array(list.length * 6);
  list.forEach((f, i) => (cold && f[4] ? ['#ffe08a', '#ff7a2a'] : colors).forEach((c, j) => new T.Color(c).toArray(hue, i * 6 + j * 3)));
  const both = new T.InstancedInterleavedBuffer(hue, 6);
  g.setAttribute('c0', new T.InterleavedBufferAttribute(both, 3, 0)); g.setAttribute('c1', new T.InterleavedBufferAttribute(both, 3, 3));
  const m = new T.ShaderMaterial({
    uniforms: { ...clock },
    transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide,
    vertexShader: `attribute vec3 c0,c1; uniform vec4 uBird; varying vec2 u; varying float s,vis; varying vec3 h0,h1; void main(){ u=uv; h0=c0; h1=c1; vec4 o=instanceMatrix*vec4(0,0,0,1); s=o.x*3.1+o.z*1.7; float k=length(instanceMatrix[0].xyz);
      vec3 cb=uBird.xyz-cameraPosition, q=o.xyz-cameraPosition; float cl=length(cb), al=dot(q,cb)/cl, off=length(q-cb*al/cl);
      vis=smoothstep(1.2*k,3.2*k,length(q))*(1.-.85*uBird.w*(1.-smoothstep(.6*k,1.3*k,off))*step(al,cl-.75));
      vec4 mv=viewMatrix*modelMatrix*o; mv.xy+=position.xy*k; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec2 u; varying float s,vis; varying vec3 h0,h1; uniform float uTime;
      float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec2 p=vec2((u.x-.5)*2.,u.y); float t=uTime*2.4+s; p.x+=(n(vec2(p.x*2.,p.y*3.-t))-.5)*1.5*p.y+(n(vec2(p.x*5.,p.y*7.-t*2.))-.5)*.5*p.y;
        float lick=n(vec2(p.x*3.+s,p.y*2.6-t*1.2)); float w=.52*pow(max(0.,1.-p.y*(.82+.5*lick)),.8)*smoothstep(-.02,.2,p.y); float f=smoothstep(w,w*.12,abs(p.x)); f*=.5+.95*n(vec2(p.x*4.+s,p.y*4.-t*1.6))*(1.-p.y*.3);
        f*=vis; vec3 c=mix(h1,h0,smoothstep(.25,.9,f)*(1.-p.y*.6)); float gain=2.6;
        #ifdef TONE_MAPPING
        gain=.95; c=mix(h1,c,.4);               // no film pass behind it (phones): burn lower, or it clips to white
        #endif
        gl_FragColor=vec4(c*f*gain,f);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const im = new T.InstancedMesh(g, m, list.length);
  const mt = new T.Matrix4();
  list.forEach((f, i) => im.setMatrixAt(i, mt.makeScale(f[3], f[3], f[3]).setPosition(f[0], f[1] - 0.12, f[2])));
  im.frustumCulled = false;
  im.renderOrder = 4;
  return im;
}

/** The bloom of firelight in cold air round every flame, near or far. */
export function makeHalos(list: number[][], colors: [string, string], dpr: number): T.Points | null {
  if (!list.length) return null;
  const cold = new T.Color(colors[1]).b > new T.Color(colors[1]).r, p = new Float32Array(list.length * 4), c = new Float32Array(list.length * 3);
  list.forEach((f, i) => { p.set([f[0], f[1] + 0.35 * f[3], f[2], f[3]], i * 4); new T.Color(cold && f[4] ? '#ff7a2a' : colors[1]).toArray(c, i * 3); });
  const g = new T.BufferGeometry(), both = new T.InterleavedBuffer(p, 4);
  g.setAttribute('position', new T.InterleavedBufferAttribute(both, 3, 0)); g.setAttribute('k', new T.InterleavedBufferAttribute(both, 1, 3)); g.setAttribute('c', new T.BufferAttribute(c, 3));
  const o = new T.Points(g, new T.ShaderMaterial({
    transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { ...clock, h: { value: innerHeight * dpr } },
    vertexShader: `attribute float k; attribute vec3 c; uniform float uTime,h; varying vec3 vc; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); float d=-mv.z; mv.xyz*=1.-min(.5,.6/max(d,1.2)); float s=(1.6+2.6*k)*1.9; gl_Position=projectionMatrix*mv;
      gl_PointSize=min(s*projectionMatrix[1][1]*h*.5/max(.1,d),1400.); vc=c*(.9+.1*sin(uTime*8.+position.x*3.))*smoothstep(1.,4.,d)*exp(-d*.006); }`,
    fragmentShader: `varying vec3 vc; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=pow(max(0.,1.-d),2.6)*.42; if(a<.003) discard; gl_FragColor=vec4(vc*a,a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  }));
  o.frustumCulled = false; o.renderOrder = 4;
  return o;
}

/** Light rig from a theme. */
export function makeLights(t: Theme, shadow: number) {
  const g = new T.Group();
  const hemi = new T.HemisphereLight(t.sky, t.ground, t.ambient);
  const sun = new T.DirectionalLight(t.sunColor, t.sunPower);
  const dir = new T.Vector3(...t.sun).normalize();
  sun.position.copy(dir).multiplyScalar(90);
  if (shadow) {
    sun.castShadow = true;
    sun.shadow.mapSize.setScalar(shadow);
    Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 220 });
    sun.shadow.bias = -0.0007;
    sun.shadow.normalBias = 0.06;
    sun.shadow.radius = 2.5;
  }
  g.add(hemi, sun, sun.target);
  return { group: g, sun, dir };
}
