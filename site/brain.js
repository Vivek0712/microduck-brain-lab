// What TRIBE predicts for a person's cortex, on the average brain (fsaverage5). It is a picture of the prediction, not a measurement.
import * as T from './vendor/three.module.min.js'
const N = 20484, H = 10242
export async function readCortex() {
  const b = await (await fetch('/vendor/cortex.bin')).arrayBuffer(), f = (b.byteLength - N * 13) / 2, at = k => Float32Array.from(new Int16Array(b, k * N * 6, N * 3), v => v / 32767)
  return { shapes: [at(0), at(1)], faces: new Uint16Array(b.slice(N * 12, N * 12 + f * 2)), deep: new Uint8Array(b, N * 12 + f * 2, N) }
}
export class Cortex {
  constructor(c) {
    Object.assign(this, { c, now: new Float32Array(N), goal: new Float32Array(N), puff: 0, open: 0, wantPuff: 0, wantOpen: 0, group: new T.Group() }); this.color = new T.BufferAttribute(new Float32Array(N * 3), 3)
    this.pos = new T.BufferAttribute(new Float32Array(c.shapes[0]), 3); this.g = new T.BufferGeometry(); this.g.setAttribute('position', this.pos); this.g.setAttribute('color', this.color); this.g.setIndex(new T.BufferAttribute(c.faces, 1)); this.g.computeVertexNormals()
    this.group.add(new T.Mesh(this.g, new T.MeshStandardMaterial({ vertexColors: true, roughness: .75 }))); this.paint()
  }
  set(b64) { const s = atob(b64); for (let i = 0; i < N; i++) this.goal[i] = (s.charCodeAt(i) - 128) / 42 }
  rest() { this.goal.fill(0) }
  paint() {                                     // grey folds, then dark red to yellow where the prediction is above its usual level
    const c = this.color.array, d = this.c.deep
    for (let i = 0; i < N; i++) { const grey = .78 - d[i] / 255 * .66, h = Math.min(1, Math.max(0, (this.now[i] - .45) / 1.5)), a = Math.min(1, h * 4), k = i * 3; c[k] = grey * (1 - a) + (.72 + .28 * Math.min(1, h * 2)) * a; c[k + 1] = grey * (1 - a) + .82 * h ** 1.3 * a; c[k + 2] = grey * (1 - a) + .03 * a }
    this.color.needsUpdate = true
  }
  shape() {
    const [A, B] = this.c.shapes, p = this.pos.array, u = this.puff, o = this.open * 1.15, cs = Math.cos(o), sn = Math.sin(o)
    for (let i = 0; i < N; i++) { const k = i * 3, s = i < H ? -1 : 1, x = A[k] + (B[k] - A[k]) * u, y = A[k + 1] + (B[k + 1] - A[k + 1]) * u; p[k] = x * cs + s * y * sn + s * this.open * .5; p[k + 1] = -s * x * sn + y * cs; p[k + 2] = A[k + 2] + (B[k + 2] - A[k + 2]) * u }
    this.pos.needsUpdate = true; this.g.computeVertexNormals()
  }
  step(dt) {
    let m = 0; const e = 1 - Math.exp(-dt * 5); for (let i = 0; i < N; i++) { const d = (this.goal[i] - this.now[i]) * e; this.now[i] += d; if (d > m || -d > m) m = Math.abs(d) } if (m > .004) this.paint()
    const a = this.wantPuff - this.puff, b = this.wantOpen - this.open; if (Math.abs(a) + Math.abs(b) > .003) { this.puff += a * e; this.open += b * e; this.shape() }
  }
}
export class BrainView {
  constructor(canvas, cortex) {
    this.canvas = canvas; this.cortex = cortex; this.r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true }); this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(24, 1.5, .1, 20); this.cam.up.set(0, 0, 1)
    this.scene.add(new T.HemisphereLight(0xffffff, 0x9fb0d0, 2.2), cortex.group); const l = this.sun = new T.DirectionalLight(0xffffff, 2); this.scene.add(l); this.a = -2.5; this.b = .38; this.idle = 0
    canvas.style.touchAction = 'pan-y'; canvas.style.cursor = 'grab'; canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); this.drag = [e.clientX, e.clientY] }); canvas.addEventListener('pointerup', () => { this.drag = null })
    canvas.addEventListener('pointermove', e => { if (!this.drag) return; this.a -= (e.clientX - this.drag[0]) * .009; this.b = Math.max(-1.2, Math.min(1.4, this.b + (e.clientY - this.drag[1]) * .008)); this.drag = [e.clientX, e.clientY]; this.idle = -6 })
  }
  frame(dt) {
    const c = this.canvas, w = c.clientWidth, h = c.clientHeight; if (w && (w !== this.w || h !== this.h)) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio, 2)); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix() }
    this.idle += dt; if (this.idle > 0 && !this.drag && !matchMedia('(prefers-reduced-motion: reduce)').matches) this.a += dt * .16
    const far = 4.7 + (this.back ?? 0) + this.cortex.open * 1.6, k = Math.cos(this.b); this.cam.position.set(Math.cos(this.a) * far * k, Math.sin(this.a) * far * k, Math.sin(this.b) * far); this.cam.lookAt(0, 0, 0); this.sun.position.copy(this.cam.position).add(new T.Vector3(0, 0, 3)); this.r.render(this.scene, this.cam)
  }
}
