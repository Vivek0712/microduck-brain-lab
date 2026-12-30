// One duck, one thing in its way.
import * as T from './vendor/three.module.min.js'
import { V, mat, drawDuck } from './duck.js'
export const LOOK = { ball: ['#FF8364', '#F2694A'], toy: ['#37BFB0', '#22A697'], wall: ['#B49CFF', '#9A7FF0'], duck: ['#69B1FF', '#4796EC'], clear: ['#8FD07C', '#74B961'] }

export class Stage {
  constructor(canvas, duck) {
    Object.assign(this, { canvas, model: duck, time: 0, run: null })
    this.r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true }); this.r.shadowMap.enabled = true; this.r.shadowMap.type = T.PCFSoftShadowMap
    this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(26, 2, .05, 30); this.cam.up.set(0, 0, 1)
    this.sun = new T.DirectionalLight(0xffffff, 2.7); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.radius = 6; this.sun.shadow.normalBias = .004
    Object.assign(this.sun.shadow.camera, { left: -1.6, right: 1.6, top: 1.6, bottom: -1.6, near: .1, far: 8 })
    this.scene.add(this.sun, this.sun.target, new T.HemisphereLight(0xffffff, 0xffe9d6, 2.3))
    const floor = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShadowMaterial({ opacity: .2 })); floor.receiveShadow = true; this.scene.add(floor)
    this.duck = drawDuck(duck, 0xffd21f); this.scene.add(this.duck.root); this.props = new T.Group(); this.scene.add(this.props)
    this.a = V(0, 0, 0); this.b = V(0, 0, 0); this.qa = new T.Quaternion(); this.qb = new T.Quaternion()
  }
  wear(cortex) { this.crown = cortex.group; this.crown.scale.setScalar(.066); this.crown.rotation.z = -Math.PI / 2; this.scene.add(this.crown) }
  set(run) {
    this.run = run; this.time = 0; this.look = null; this.props.clear(); this.thing = null
    const t = run.thing; if (!t) return
    const c = new T.Color(...t.rgb); let o
    if (t.kind === 'duck') { o = drawDuck(this.model, c); o.pose(V(...t.at.slice(0, 2), .12), new T.Quaternion().setFromAxisAngle(V(0, 0, 1), t.yaw), run.rest); this.props.add(o.root); return }
    const g = t.shape === 'sphere' ? new T.SphereGeometry(t.size[0], 40, 28) : t.shape === 'box' ? new T.BoxGeometry(...t.size.map(v => v * 2)) : t.shape === 'cylinder' ? new T.CylinderGeometry(t.size[0], t.size[0], t.size[1] * 2, 28).rotateX(Math.PI / 2) : t.shape === 'capsule' ? new T.CapsuleGeometry(t.size[0], t.size[1] * 2, 10, 20).rotateX(Math.PI / 2) : new T.SphereGeometry(1, 32, 24).scale(...t.size)
    o = new T.Mesh(g, mat(c)); o.castShadow = o.receiveShadow = true; o.position.set(...t.at); o.rotation.z = t.yaw; this.props.add(o); if (t.kind !== 'wall') this.thing = o
  }
  frame(dt) {
    const f = this.run?.film; if (!f) return; this.time += dt
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (w && (w !== this.w || h !== this.h)) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio, 2)); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix() }
    const x = Math.min(f.length - 1.001, this.time * 25), i = Math.floor(x), u = x - i, A = f[i], B = f[i + 1]
    this.a.fromArray(A).lerp(this.b.fromArray(B), u); this.qa.set(A[4], A[5], A[6], A[3]); this.qb.set(B[4], B[5], B[6], B[3]); this.qa.slerp(this.qb, u)
    this.duck.pose(this.a, this.qa, A.slice(7, 22).map((v, j) => v + (B[7 + j] - v) * u))
    if (this.thing && A.length > 22) this.thing.position.set(A[22], A[23], A[24])
    if (this.crown) { this.duck.root.updateMatrixWorld(true); const h = V(0, 0, 0).setFromMatrixPosition(this.duck.head.matrixWorld); h.z += .135; this.crown.position.lerp(h, this.time < .05 ? 1 : 1 - Math.exp(-dt * 9)) }
    const want = V(this.a.x + (this.lead ?? .3), this.a.y, this.near ? .13 : .17); this.look ? this.look.lerp(want, 1 - Math.exp(-dt * 3)) : this.look = want
    const far = this.near ?? (this.cam.aspect < 1.1 ? 2.3 : 1.5); this.cam.position.set(this.look.x - far * .28, this.look.y - far * .86, .1 + far * .42); this.cam.lookAt(this.look)
    this.sun.position.set(this.look.x - 1, this.look.y - 1.2, 2.6); this.sun.target.position.copy(this.look); this.r.render(this.scene, this.cam)
  }
}
