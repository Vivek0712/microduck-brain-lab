// "From what it sees to what it does": one recorded run, played as a loop through the four steps.
import { Stage } from './stage.js'
import { Cortex, BrainView } from './brain.js'
const LONG = 12, SAY = { kick: 'Kick', ground_pick: 'Pick up', turn: 'Turn', stand: 'Stand', walk: 'Walk' }, INK = '#17223F', ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0))
export async function startFlow(root, duck, shapes) {
  const d = await fetch('/data/demo.json').then(r => r.ok ? r.json() : null); if (!d) { root.classList.add('still'); return }
  const $ = s => root.querySelector(s), see = $('.f-see'), c = see.getContext('2d'), wires = $('.f-wires'), w = wires.getContext('2d'), cells = [...root.querySelectorAll('.f-box')]
  const imgs = await Promise.all(d.frames.map(async s => { const i = new Image(); i.src = 'data:image/jpeg;base64,' + s; await i.decode(); return i })), numbers = bytes(d.numbers)
  const cortex = new Cortex(shapes), brain = new BrainView($('.f-brain'), cortex), stage = new Stage($('.f-duck'), duck); brain.a = -2.2; brain.back = .9; stage.near = 1.05; stage.lead = .1; stage.set(d.run)
  $('.f-bars').innerHTML = d.bars.map(([m]) => `<div><span>${SAY[m]}</span><i><b></b></i></div>`).join(''); const bars = [...root.querySelectorAll('.f-bars b')], best = d.bars.reduce((a, b, i) => b[1] > d.bars[a][1] ? i : a, 0)
  let t = 0, last = 0, level = -1, on = false; const still = matchMedia('(prefers-reduced-motion: reduce)').matches; if (still) t = 9.4
  function eyes() {                             // frames slide past, then break up into the 1,024 numbers
    const S = see.width; c.clearRect(0, 0, S, S); const turn = ease((t - 2.4) / .9), k = Math.min(imgs.length - 1, Math.floor(t / 2.4 * imgs.length))
    if (turn < 1) for (let j = 3; j >= 0; j--) { const i = imgs[Math.max(0, k - j)], o = j * S * .035; c.globalAlpha = (1 - turn) * (j ? .35 + .15 * (3 - j) : 1); c.save(); c.beginPath(); c.roundRect(S * .1 + o, S * .19 - o, S * .7, S * .7, S * .05); c.clip(); c.drawImage(i, S * .1 + o, S * .19 - o, S * .7, S * .7); c.restore() }
    if (turn > 0) { const g = S * .84 / 32; for (let i = 0; i < 1024; i++) { const x = i % 32, y = i >> 5, a = ease(turn * 2.2 - (x + y) / 52); if (a <= 0) continue; const v = numbers[i] / 255; c.globalAlpha = a; c.fillStyle = v > .5 ? `rgba(255,${208 - 90 * (v - .5) * 2 | 0},46,${.25 + (v - .5) * 1.5})` : `rgba(255,255,255,${.12 + (.5 - v) * .9})`; c.fillRect(S * .08 + x * g, S * .08 + y * g, g * .78, g * .78) } }
    c.globalAlpha = 1
  }
  function threads() {                          // dots carry the signal from one step to the next
    const R = wires.getBoundingClientRect(), q = Math.min(devicePixelRatio, 2); if (wires.width !== Math.round(R.width * q)) { wires.width = R.width * q; wires.height = R.height * q } w.setTransform(q, 0, 0, q, 0, 0); w.clearRect(0, 0, R.width, R.height)
    const at = [3.1, 6.1, 7.6]; for (let s = 0; s < 3; s++) { const A = cells[s].getBoundingClientRect(), B = cells[s + 1].getBoundingClientRect(); if (Math.abs(A.top - B.top) > 8) return
      const x0 = A.right - R.left, x1 = B.left - R.left, y = A.top - R.top + A.height / 2
      for (let i = 0; i < 16; i++) { const p = (t - at[s] - i * .05) / .55; if (p <= 0 || p >= 1) continue; const f = ((i * 7) % 16 / 15 - .5) * A.height * .6; w.fillStyle = i % 3 ? '#FFD02E' : '#F2694A'; w.beginPath(); w.arc(x0 + (x1 - x0) * p, y + f * (1 - .35 * Math.sin(p * Math.PI)), 4.2, 0, 7); w.fill() } }
  }
  function draw(dt) {
    eyes(); threads(); const l = t < 3.6 ? -1 : Math.min(d.cortex.length - 1, Math.floor((t - 3.6) / .6)); if (l !== level) { level = l; l < 0 ? cortex.rest() : cortex.set(d.cortex[l]) } cortex.step(dt); brain.frame(dt)
    bars.forEach((b, i) => { b.style.width = Math.max(1.5, d.bars[i][1] * 100 * ease((t - 6.6 - i * .07) / .6)) + '%'; b.parentNode.parentNode.classList.toggle('won', i === best && t > 7.4) })
    const go = Math.max(0, t - 8.1); stage.time = d.from + go; stage.frame(0)
    const step = t < 3.3 ? 0 : t < 6.4 ? 1 : t < 7.9 ? 2 : 3; cells.forEach((e, i) => e.parentNode.classList.toggle('on', i === step))
  }
  const loop = now => { if (!on) return; const dt = Math.max(0, Math.min(.1, (now - last) / 1000)); last = now; if (!still) { t += dt; if (t > LONG) { t = 0; stage.look = null } } draw(dt); requestAnimationFrame(loop) }
  root.at = s => { on = false; const dt = Math.max(0, s - t); t = s; draw(s < .05 ? .5 : Math.min(dt, .2)) }          // used to save the GIF frame by frame
  if (!still) t = 1.5; draw(.01); if (!still) t = 0
  new IntersectionObserver(e => { const v = e[0].isIntersecting; if (v && !on) { on = true; last = performance.now(); requestAnimationFrame(loop) } else if (!v) on = false }, { rootMargin: '80px' }).observe(root)
}
