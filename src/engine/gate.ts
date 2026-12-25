import * as T from 'three';
import { clock } from './materials';

/** Seven soft bands, a drifting curtain, and the output steps every light here shares. */
const LIGHT = /* glsl */ `uniform float uTime,k; varying vec2 u;
  float h1(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); }
  float n1(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
  vec3 bow(float x){ vec3 c=mix(vec3(1.,.26,.16),vec3(1.,.66,.2),smoothstep(0.,.28,x)); c=mix(c,vec3(.3,.95,.55),smoothstep(.28,.5,x)); c=mix(c,vec3(.16,.66,1.),smoothstep(.5,.74,x)); return mix(c,vec3(.55,.34,1.),smoothstep(.74,1.,x)); }
  void put(vec3 c, float a){
    #ifdef TONE_MAPPING
    c*=.55;                                   // no film pass behind it on phones: burn lower, or it clips to white
    #endif
    gl_FragColor=vec4(c*a,a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;
const VERT = 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';

/** The way to the next realm: a curtain of Bifröst between two stones, and the bridge itself rising into the sky. */
export class Gate {
  readonly group = new T.Group();
  readonly pos: T.Vector3;
  /** Where its name floats. */
  readonly top: T.Vector3;
  /** Horizontal distance from the hero. */
  near = 99;
  private k = { value: 0.6 };
  private out: T.Vector3;
  private side: T.Vector3;

  constructor(m: { pos: number[]; yaw: number }, low: boolean) {
    const a = T.MathUtils.degToRad(m.yaw);
    this.pos = new T.Vector3(m.pos[0], m.pos[1], m.pos[2]);
    this.top = this.pos.clone().setY(this.pos.y + 6.1);
    this.out = new T.Vector3(Math.sin(a), 0, Math.cos(a));
    this.side = new T.Vector3(Math.cos(a), 0, -Math.sin(a));
    this.group.position.copy(this.pos);
    this.group.rotation.y = a;
    const mat = (fragment: string) => new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { ...clock, k: this.k }, vertexShader: VERT, fragmentShader: LIGHT + fragment,
    });

    const veil = new T.PlaneGeometry(2.9, 5.1); veil.translate(0, 2.5, 0);
    this.group.add(new T.Mesh(veil, mat(`void main(){ vec2 p=vec2((u.x-.5)*2.9,u.y*5.1); float t=uTime;
      float arch=p.y<4.05?abs(p.x)/1.42:length(vec2(p.x/1.42,(p.y-4.05)/.95)); float in1=1.-smoothstep(.82,1.,arch);
      float sway=(n1(vec2(p.y*.7,t*.35))-.5)*.5; float ray=n1(vec2((p.x+sway)*7.,p.y*.35-t*.55))*.6+n1(vec2((p.x+sway)*17.,p.y*.6-t*1.1))*.4;
      vec3 c=bow(clamp(u.x+sway*.25,0.,1.)); c=mix(c,vec3(.75,.95,1.),.04+.3*ray*ray*ray);
      float a=in1*(.16+.95*ray*ray)*(.75+.5*k)*mix(1.25,.7,p.y/5.1)+in1*smoothstep(.6,.95,arch)*.35; put(c*1.35,a); }`)));

    const floor = new T.CircleGeometry(2.05, 36); floor.rotateX(-Math.PI / 2); floor.translate(0, 0.05, 0);
    this.group.add(new T.Mesh(floor, mat('void main(){ float r=length(u-.5)*2.; put(bow(u.x)*.9,pow(max(0.,1.-r),1.5)*(.3+.5*k)); }')));

    const N = 72, v: number[] = [], uv: number[] = [], ix: number[] = [];
    for (let i = 0; i <= N; i++) {
      const t = i / N, y = 4.2 + 74 * Math.sin(t * 1.35), z = -(3 * t + 150 * t * t), x = 16 * t * t, w = 1.15 + 5 * t;
      for (const e of [-1, 1]) { v.push(x + e * w, y, z); uv.push(e / 2 + 0.5, t); }
      if (i) { const q = i * 2; ix.push(q - 2, q - 1, q, q, q - 1, q + 1); }
    }
    const bridge = new T.BufferGeometry();
    bridge.setAttribute('position', new T.Float32BufferAttribute(v, 3)); bridge.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); bridge.setIndex(ix);
    this.group.add(new T.Mesh(bridge, mat(`void main(){ float e=max(0.,sin(u.x*3.1416)); float s=.6+.6*n1(vec2(u.x*9.,u.y*26.-uTime*.8)); put(bow(u.x)*2.1,pow(e,.7)*s*smoothstep(0.,.035,u.y)*pow(max(0.,1.-u.y),1.2)*(.5+.15*k)); }`)));
    this.group.children.forEach((o) => (o.renderOrder = 3));

    if (!low) {
      const l = new T.PointLight('#9fdcff', 7, 10, 1.7);
      l.position.set(0, 2.2, 0.5);
      this.group.add(l);
    }
  }

  /** How far past the curtain (+ is the side it faces), or null when not between the stones. */
  through(p: T.Vector3) {
    const dx = p.x - this.pos.x, dz = p.z - this.pos.z;
    return Math.abs(dx * this.side.x + dz * this.side.z) < 1.3 && Math.abs(p.y - this.pos.y) < 3 ? dx * this.out.x + dz * this.out.z : null;
  }
  /** Standing before it, not merely passing by. */
  faces(p: T.Vector3) { return this.near < 3.6 && Math.abs((p.x - this.pos.x) * this.side.x + (p.z - this.pos.z) * this.side.z) < 1.7; }
  /** Where a view ray meets the curtain (or the stones beside it), if it does. */
  hit(ray: T.Ray) {
    const q = ray.intersectPlane(new T.Plane().setFromNormalAndCoplanarPoint(this.out, this.pos), new T.Vector3());
    if (!q) return null;
    const x = (q.x - this.pos.x) * this.side.x + (q.z - this.pos.z) * this.side.z, y = q.y - this.pos.y;
    return Math.abs(x) < 2 && y > 0.1 && y < 5.4 ? q : null;
  }
  /** A point on the line through the gate, `d` in front of the curtain. */
  at(d: number) { return this.pos.clone().addScaledVector(this.out, d); }
  front(p: T.Vector3) { return (p.x - this.pos.x) * this.out.x + (p.z - this.pos.z) * this.out.z >= 0 ? 1 : -1; }

  update(dt: number, hero: T.Vector3) {
    this.near = Math.hypot(hero.x - this.pos.x, hero.z - this.pos.z);
    this.k.value = T.MathUtils.damp(this.k.value, 1 - 0.7 * T.MathUtils.smoothstep(this.near, 3, 13), 3, dt);
  }
}
