// The duck is the real MicroDuck model by Pollen Robotics (vendor/microduck, CC BY-NC-SA 4.0).
// readDuck and drawDuck are adapted from Quack's model.ts, MIT, Copyright (c) 2026 Cagatay Cali.
import * as T from './vendor/three.module.min.js'
export const V = (x, y, z) => new T.Vector3(x, y, z)
export const mat = (color, roughness = .55) => new T.MeshStandardMaterial({ color, roughness })

const FINISH = { ankle_left: 0xffa000, ankle_right: 0xffa000, foot_left: 0xffa000, foot_right: 0xffa000, bottom_head_shell: 0xff8a0a, jaw: 0xff9910, soft_mouth_top: 0xe85f09, jaw_soft: 0xff7b04, noenoeil: 0xffa000, lens: 0x17191a, face_part: 0x535559, m12_lens_holder: 0x292b2b, sole_left: 0x353939, sole_right: 0x353939, bearing_roll: 0x292b2b, trunk_base: 0x46474a, np_f970: 0x36373a, xl330: 0x323539, yaw2roll: 0xd4d2ca, upper_leg_rigidity_plate: 0xbdbbb7, neck_pitch: 0x36383d, leg: 0xd4d4d0, yaw_roll_motion: 0xd3d2ce, speaker: 0x222528 }

export async function readDuck(url) {
  const r = await fetch(url); if (!r.ok) throw Error('Could not load the duck'); const buffer = await r.arrayBuffer(), view = new DataView(buffer); if (view.getUint32(0) !== 0x4d444b31) throw Error('This is not a duck')
  const length = view.getUint32(4, true), model = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, length))), shapes = {}
  for (const [name, m] of Object.entries(model.meshes)) {
    const n = m.vertices, at = 8 + length + m.offset, p = new Uint16Array(buffer, at, n * 3), shade = new Uint8Array(buffer, at + n * 9, n), spot = new Float32Array(n * 3), color = new Float32Array(n * 3), g = new T.BufferGeometry()
    for (let i = 0; i < n * 3; i++) { spot[i] = m.lo[i % 3] + p[i] * m.span[i % 3] / 65535; color[i] = .1 + .9 * (shade[Math.floor(i / 3)] / 255) ** 1.14 }
    g.setAttribute('position', new T.BufferAttribute(spot, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buffer, at + n * 6, n * 3), 3, true)); g.setAttribute('color', new T.BufferAttribute(color, 3)); g.setIndex(new T.BufferAttribute(new Uint16Array(buffer, at + n * 10, m.triangles * 3), 1)); shapes[name] = g
  }
  return { ...model, shapes }
}

export function drawDuck({ bodies, parts, shapes }, shell) {
  const root = new T.Group(), bones = [], hinges = [], paint = {}, place = (o, { p, q }) => { o.position.fromArray(p); o.quaternion.fromArray(q).normalize() }
  for (const b of bodies) { const a = new T.Group(), h = new T.Group(); place(a, b); a.add(h); (b.parent < 0 ? root : bones[b.parent]).add(a); bones.push(h); if (b.joint >= 0) hinges[b.joint] = h }
  const jaw = new T.Group(); jaw.position.set(-.0013, 0, -.018); hinges[8].add(jaw); hinges[9] = jaw
  for (const part of parts) {
    const n = part.mesh, metal = n.startsWith('seeed_bearing') || n === 'leg', m = new T.Mesh(shapes[n], paint[n] ??= new T.MeshStandardMaterial({ color: metal ? 0xb9bcbe : FINISH[n] ?? shell, vertexColors: true, roughness: n === 'lens' ? .13 : metal ? .35 : .45, metalness: metal ? .25 : 0 }))
    place(m, part); m.castShadow = m.receiveShadow = true; if (n === 'jaw' || n === 'jaw_soft') { m.position.sub(jaw.position); jaw.add(m) } else bones[part.body].add(m)
  }
  const arm = V(0, 0, 0)
  return { root, knee: bones[4], hip: bones[2], head: bones[9], pose(p, turn, a) { root.quaternion.copy(turn); arm.set(0, 0, .12).applyQuaternion(turn); root.position.copy(p).sub(arm); hinges.forEach((h, j) => { if (j === 9) h.rotation.y = -a[j]; else h.rotation.z = a[j] }) } }
}

