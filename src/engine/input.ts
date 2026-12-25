import * as T from 'three';

const KEYS: Record<string, [number, number]> = {
  KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0],
};

/** Keyboard, mouse and touch. Drag looks, tap goes, two fingers or the wheel zoom. */
export class Input {
  move = new T.Vector2();
  up = false;
  boost = false;
  drag = new T.Vector2();
  zoom = 0;
  pointer = new T.Vector2(0, 0);
  dragging = false;
  lastDrag = -99;
  onTap: (p: T.Vector2) => void = () => {};
  onKey: (code: string) => boolean = () => false;
  private held = new Set<string>();
  private touches = new Map<number, { x: number; y: number }>();
  private moved = 0;
  private pinch = 0;

  constructor(el: HTMLElement) {
    addEventListener('keydown', (e) => {
      const tag = (e.target as HTMLElement).tagName;
      if (e.metaKey || e.ctrlKey || e.altKey || tag === 'INPUT' || tag === 'TEXTAREA') return;
      const onButton = tag === 'BUTTON' || tag === 'A';
      if (document.querySelector('dialog[open]:modal')) return;
      if (!e.repeat && !(onButton && (e.code === 'Enter' || e.code === 'Space')) && this.onKey(e.code)) { e.preventDefault(); return; }
      if (KEYS[e.code] || e.code === 'Space' || e.code.startsWith('Shift')) {
        if (onButton && e.code === 'Space') return;
        this.held.add(e.code);
        if (!e.code.startsWith('Shift')) e.preventDefault();
        this.read();
      }
    });
    addEventListener('keyup', (e) => { this.held.delete(e.code); this.read(); });
    addEventListener('blur', () => { this.held.clear(); this.read(); });
    el.addEventListener('pointerdown', (e) => {
      (document.activeElement as HTMLElement | null)?.blur?.();
      try { el.setPointerCapture(e.pointerId); } catch { /* synthetic pointer */ }
      this.touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (this.touches.size === 1) this.moved = 0;
      if (this.touches.size === 2) this.pinch = this.span();
      this.dragging = true;
    });
    el.addEventListener('pointermove', (e) => {
      this.pointer.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
      const p = this.touches.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX; p.y = e.clientY;
      this.moved += Math.hypot(dx, dy);
      if (this.touches.size === 2) {
        const s = this.span();
        this.zoom += (this.pinch - s) * 0.004; this.pinch = s; this.moved = 99;
      } else if (this.moved > 6) {
        this.drag.x += dx; this.drag.y += dy; this.lastDrag = performance.now();
      }
    });
    const end = (e: PointerEvent) => {
      const had = this.touches.delete(e.pointerId);
      this.dragging = this.touches.size > 0;
      if (had && e.type === 'pointerup' && this.moved <= 6 && e.button === 0) {
        this.onTap(new T.Vector2((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1));
      }
    };
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
    el.addEventListener('wheel', (e) => { e.preventDefault(); this.zoom += T.MathUtils.clamp(e.deltaY, -80, 80) * 0.0016; }, { passive: false });
  }
  private span() { const [a, b] = [...this.touches.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }
  private read() {
    this.move.set(0, 0);
    for (const k of this.held) if (KEYS[k]) { this.move.x += KEYS[k][0]; this.move.y += KEYS[k][1]; }
    if (this.move.lengthSq() > 1) this.move.normalize();
    this.up = this.held.has('Space');
    this.boost = this.held.has('ShiftLeft') || this.held.has('ShiftRight');
  }
  release() { this.held.clear(); this.read(); }
  take() { const d = this.drag.clone(); this.drag.set(0, 0); const z = this.zoom; this.zoom = 0; return { d, z }; }
}
