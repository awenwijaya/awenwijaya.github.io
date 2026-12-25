/** Everything you hear is synthesised: wind, embers, a low drone in the realm's own pitch, and a bell for finds. */
export class Sound {
  on = false;
  private ctx?: AudioContext;
  private out!: GainNode;
  private wind!: GainNode;
  private windF!: BiquadFilterNode;
  private fire!: GainNode;
  private osc: OscillatorNode[] = [];
  private tone: [number, number, number] = [98, 0.4, 0];
  private noise!: AudioBuffer;

  private boot() {
    const c = (this.ctx = new AudioContext());
    this.out = c.createGain(); this.out.gain.value = 0; this.out.connect(c.destination);
    const len = c.sampleRate * 4;
    const noise = c.createBuffer(1, len, c.sampleRate), crack = c.createBuffer(1, len, c.sampleRate);
    this.noise = noise;
    const a = noise.getChannelData(0), b = crack.getChannelData(0);
    let last = 0;
    for (let i = 0; i < len; i++) {
      last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; a[i] = last * 3.2;
      b[i] = Math.random() < 0.0006 ? (Math.random() * 2 - 1) : i ? b[i - 1] * 0.86 : 0;
    }
    const src = (buf: AudioBuffer) => { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; s.start(); return s; };
    this.windF = c.createBiquadFilter(); this.windF.type = 'bandpass'; this.windF.frequency.value = 420; this.windF.Q.value = 0.6;
    this.wind = c.createGain(); this.wind.gain.value = 0;
    src(noise).connect(this.windF).connect(this.wind).connect(this.out);
    this.fire = c.createGain(); this.fire.gain.value = 0;
    src(crack).connect(this.fire).connect(this.out);
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 520;
    const dg = c.createGain(); dg.gain.value = 0.05; lp.connect(dg).connect(this.out);
    for (const [r, d] of [[1, 0], [1.5, 3], [2, -4], [3, 5]]) {
      const o = c.createOscillator(); o.type = 'triangle'; o.detune.value = d; o.frequency.value = this.tone[0] * r;
      const g = c.createGain(); g.gain.value = 0.55 / r;
      const l = c.createOscillator(); l.frequency.value = 0.05 + Math.random() * 0.09; const lg = c.createGain(); lg.gain.value = 0.28 / r;
      l.connect(lg).connect(g.gain); l.start();
      o.connect(g).connect(lp); o.start(); this.osc.push(o);
    }
  }
  toggle(v = !this.on) {
    this.on = v;
    if (v && !this.ctx) this.boot();
    if (!this.ctx) return;
    void this.ctx.resume();
    this.out.gain.setTargetAtTime(v ? 0.8 : 0, this.ctx.currentTime, 0.4);
    this.realm(this.tone);
  }
  realm(t: [number, number, number]) {
    this.tone = t;
    if (!this.ctx) return;
    const n = this.ctx.currentTime;
    this.osc.forEach((o, i) => o.frequency.setTargetAtTime(t[0] * [1, 1.5, 2, 3][i], n, 0.8));
    this.wind.gain.setTargetAtTime(t[1] * 0.7, n, 0.8);
    this.fire.gain.setTargetAtTime(t[2] * 0.5, n, 0.8);
  }
  speed(v: number) { if (this.ctx && this.on) this.windF.frequency.setTargetAtTime(300 + v * 55, this.ctx.currentTime, 0.25); }
  /** One footfall: a short, dull puff of noise. */
  step() {
    if (!this.ctx || !this.on) return;
    const c = this.ctx, n = c.currentTime, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noise; f.type = 'lowpass'; f.frequency.value = 520 + Math.random() * 380;
    g.gain.setValueAtTime(0.0001, n); g.gain.linearRampToValueAtTime(0.34, n + 0.008); g.gain.exponentialRampToValueAtTime(0.0005, n + 0.11);
    s.connect(f).connect(g).connect(this.out); s.start(n, Math.random() * 3); s.stop(n + 0.14);
  }
  bell(up = true) {
    if (!this.ctx || !this.on) return;
    const c = this.ctx, n = c.currentTime;
    for (const [i, r] of (up ? [2, 2.5, 3, 4] : [3, 2]).entries()) {
      const o = c.createOscillator(), g = c.createGain(), t = n + i * 0.11;
      o.type = 'sine'; o.frequency.value = this.tone[0] * r * 2;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.13, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0005, t + 1.9);
      o.connect(g).connect(this.out); o.start(t); o.stop(t + 2);
    }
  }
}
