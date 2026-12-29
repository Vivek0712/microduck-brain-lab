import { readDuck } from './duck.js'
import { Stage, LOOK } from './stage.js'
import { readCortex, Cortex, BrainView } from './brain.js'
const $ = i => document.getElementById(i), SCENES = [['any', 'Surprise', 'The duck never knows'], ['ball', 'Ball', 'Kick it'], ['toy', 'Small toy', 'Pick it up'], ['wall', 'Wall', 'Turn away'], ['duck', 'Another duck', 'Wait'], ['clear', 'Clear floor', 'Walk on']]
const SAY = { kick: 'Kick', ground_pick: 'Ground pick', turn: 'Turn away', stand: 'Stand still', walk: 'Walk on', unsure: 'Not sure' }, NAME = Object.fromEntries(SCENES.map(s => [s[0], s[1]]))
let want = 'any', busy = false, queued = false, second = 0, run = null, shown = false, pics = [], last = performance.now()
const stage = new Stage($('canvas'), await readDuck('/vendor/microduck/duck.bin')), eye = $('eye').getContext('2d'), shapes = await readCortex(), brain = new Cortex(shapes), view = new BrainView($('brain'), brain), small = new Cortex(shapes)
stage.wear(small)
for (const [id, k, on, off] of [['puff', 'wantPuff', 'Fold', 'Inflate'], ['open', 'wantOpen', 'Close', 'Open']]) $(id).onclick = () => { brain[k] = 1 - brain[k]; $(id).textContent = brain[k] ? on : off; $(id).setAttribute('aria-pressed', !!brain[k]) }
for (const [k, n, d] of SCENES) { const b = document.createElement('button'); b.innerHTML = `${n}<small>${d}</small>`; b.onclick = () => { want = k; marks(); go() }; b.dataset.k = k; $('picks').append(b) }
const marks = () => document.querySelectorAll('.picks button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === want))
async function go() {
  if (busy) { queued = true; return } busy = true; $('again').disabled = true; $('verdict').textContent = 'Building a new room'; $('verdict').className = 'verdict'
  try {
    const r = await fetch('/api/run', { method: 'POST', body: JSON.stringify({ kind: want, eye: $('eye2').value, reader: $('reader').value }) }), a = await r.json(); if (!r.ok) throw Error(a.error)
    pics = await Promise.all(a.camera.map(async ([t, s]) => { const i = new Image(); i.src = 'data:image/jpeg;base64,' + s; await i.decode(); return [t, i] }))
    run = a; shown = false; stage.set(a); brain.rest(); small.rest(); second = 0; $('second').textContent = ''; const [sky, lane] = LOOK[a.kind]; document.documentElement.style.setProperty('--sky', sky); document.documentElement.style.setProperty('--lane', lane)
    $('verdict').textContent = 'Looking for 4 seconds'; $('why').textContent = ''; $('bars').replaceChildren(); $('near').replaceChildren(); $('nearText').textContent = ''
  } catch (e) { $('verdict').textContent = 'That run failed: ' + e.message; $('verdict').className = 'verdict bad' }
  busy = false; $('again').disabled = false; if (queued) { queued = false; go() }
}
function decide() {
  shown = true; const c = run.choice; $('verdict').textContent = SAY[c.move]; $('why').textContent = c.why
  for (const [m, p] of c.bars) { const d = document.createElement('div'); d.className = 'bar'; d.innerHTML = `<span>${SAY[m]}</span><i><b style="width:${p * 100}%"></b></i><span>${Math.round(p * 100)}%</span>`; $('bars').append(d) }
  if ($('quack').checked) fetch('/api/quack', { method: 'POST', body: JSON.stringify({ move: c.move, side: run.outcome.side }) }).then(r => r.json()).then(a => { $('quackSay').textContent = 'Quack: ' + (a.answer ?? a.error ?? 'no answer') }, () => { $('quackSay').textContent = 'Quack did not answer.' })
  $('nearText').textContent = c.near.length ? 'The closest saved examples, by how alike the numbers are.' : 'The saved examples will appear here once they are recorded.'
  for (const n of c.near) { const d = document.createElement('div'); d.innerHTML = `<img alt="${NAME[n.kind]}" src="data:image/jpeg;base64,${n.img}"><small>${NAME[n.kind]}</small>`; $('near').append(d) }
}
function end() {
  const o = run.outcome, tr = document.createElement('tr'); tr.innerHTML = `<td>${NAME[run.kind]}</td><td>${SAY[run.choice.move]}</td><td class="${run.right ? 'good' : 'bad'}">${run.right ? 'Yes' : 'No'}</td><td class="${o.done ? 'good' : 'bad'}">${o.done ? 'Yes' : o.fell ? 'No, it fell' : 'No'}</td>`; $('log').prepend(tr); run.logged = true
}
function tick(now) {
  const dt = Math.min(.1, (now - last) / 1000); last = now; stage.frame(dt); brain.step(dt); small.step(dt); view.frame(dt)
  if (run) { const t = stage.time; let p = pics[0]; for (const q of pics) if (q[0] <= t) p = q; if (p) eye.drawImage(p[1], 0, 0, 256, 256)
    $('phase').textContent = t < 1 ? 'The duck\'s own camera' : t < 5 ? `Looking, ${Math.ceil(5 - t)} s left` : 'Moving: ' + SAY[run.choice.move]
    const s = Math.min(4, Math.floor(t - 1)); if (run.choice.cortex && s > second) { second = s; brain.set(run.choice.cortex[s - 1]); small.set(run.choice.cortex[s - 1]); $('second').textContent = `After ${s} s of looking` }
    if (t > 5 && !shown) decide(); const over = t - run.film.length / 25; if (over > .4 && !run.logged) end(); if (over > 2.5 && $('keep').checked && !busy) { run.film.over = true; go() } }
  requestAnimationFrame(tick)
}
$('again').onclick = go; $('eye2').onchange = $('reader').onchange = go; marks(); requestAnimationFrame(tick); go()
