import { readDuck } from './duck.js'
import { Stage, LOOK } from './stage.js'
import { startFlow } from './flow.js'
import { startRoam } from './roam.js'
import { readCortex, Cortex, BrainView } from './brain.js'
const $ = i => document.getElementById(i), SCENES = [['any', 'Surprise', 'The duck never knows'], ['ball', 'Ball', 'Kick it'], ['toy', 'Small toy', 'Pick it up'], ['wall', 'Wall', 'Turn away'], ['duck', 'Another duck', 'Wait'], ['clear', 'Clear floor', 'Walk on']]
const SAY = { kick: 'Kick', ground_pick: 'Ground pick', turn: 'Turn away', stand: 'Stand still', walk: 'Walk on', unsure: 'Not sure' }, NAME = Object.fromEntries(SCENES.map(s => [s[0], s[1]]))
const LIVE = ['127.0.0.1', 'localhost'].includes(location.hostname) && !location.search.includes('recorded'), turnOf = {}          // the public page plays recorded runs, because the models are too big for it
let runs = 0, rights = 0, dones = 0, want = 'any', busy = false, queued = false, second = 0, next = null, run = null, shown = false, pics = [], last = performance.now()
const model = await readDuck('/vendor/microduck/duck.bin'), stage = new Stage($('canvas'), model), eye = $('eye').getContext('2d'), shapes = await readCortex(), brain = new Cortex(shapes), view = new BrainView($('brain'), brain), small = new Cortex(shapes)
stage.wear(small)
for (const [id, k, on, off] of [['puff', 'wantPuff', 'Fold', 'Inflate'], ['open', 'wantOpen', 'Close', 'Open']]) $(id).onclick = () => { brain[k] = 1 - brain[k]; $(id).textContent = brain[k] ? on : off; $(id).setAttribute('aria-pressed', !!brain[k]) }
for (const [k, n, d] of SCENES) { const b = document.createElement('button'); b.innerHTML = `${n}<small>${d}</small>`; b.onclick = () => { want = k; marks(); go() }; b.dataset.k = k; $('picks').append(b) }
const marks = () => document.querySelectorAll('.picks button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === want))
const recorded = () => { const all = SCENES.slice(1).map(s => s[0]), k = want === 'any' ? all[(turnOf.any = (turnOf.any ?? Math.floor(Math.random() * 5)) + 1) % 5] : want; turnOf[k] = (turnOf[k] ?? Math.floor(Math.random() * 6)) % 6 + 1; return fetch(`/data/runs/${k}-${turnOf[k]}.json`) }
const load = async () => {                       // the next room is made while this one plays
  const r = await (LIVE ? fetch('/api/run', { method: 'POST', body: JSON.stringify({ kind: want, eye: $('eye2').value, reader: $('reader').value }) }) : recorded()); if (!r.ok) throw Error(LIVE ? (await r.json()).error : 'the recording did not load'); const a = await r.json()
  a.pics = await Promise.all(a.camera.map(async ([t, s]) => { const i = new Image(); i.src = `data:image/${LIVE ? 'jpeg' : 'webp'};base64,` + s; await i.decode(); return [t, i] })); return a
}
const bars = list => { $('bars').replaceChildren(...list.map(([m, p]) => { const d = document.createElement('div'); d.className = 'bar'; d.innerHTML = `<span>${SAY[m]}</span><i><b style="width:${p * 100}%"></b></i><span>${p === null ? '' : Math.round(p * 100) + '%'}</span>`; return d })) }
const wait = () => { bars(['kick', 'ground_pick', 'turn', 'stand', 'walk'].map(m => [m, null])); $('why').textContent = ''; $('near').replaceChildren(); $('nearText').textContent = 'The closest of 200 saved examples appear once it has looked.' }
async function go(fresh = true) {
  if (busy) { queued = true; return } busy = true; $('again').disabled = true; if (fresh) next = null
  if (!next) { $('verdict').textContent = 'Building a new room'; $('verdict').className = 'verdict'; wait() }
  try {
    const a = await (next ?? load()); next = null; pics = a.pics; run = a; shown = false; stage.set(a); brain.rest(); small.rest(); second = 0; $('second').textContent = ''
    const [sky, lane] = LOOK[a.kind]; document.documentElement.style.setProperty('--sky', sky); document.documentElement.style.setProperty('--lane', lane)
    $('verdict').className = 'verdict'; $('verdict').textContent = 'Looking for 4 seconds'; wait(); if ($('keep').checked) { next = load(); next.catch(() => {}) }
  } catch (e) { next = null; $('verdict').textContent = 'That run failed: ' + e.message; $('verdict').className = 'verdict bad' }
  busy = false; $('again').disabled = false; if (queued) { queued = false; go() }
}
function decide() {
  shown = true; const c = run.choice; $('verdict').textContent = SAY[c.move]; $('why').textContent = c.why
  bars(c.bars)
  if ($('quack').checked) fetch('/api/quack', { method: 'POST', body: JSON.stringify({ move: c.move, side: run.outcome.side }) }).then(r => r.json()).then(a => { $('quackSay').textContent = 'Quack: ' + (a.answer ?? a.error ?? 'no answer') }, () => { $('quackSay').textContent = 'Quack did not answer.' })
  $('nearText').textContent = c.near.length ? 'The closest saved examples, by how alike the numbers are.' : 'The saved examples will appear here once they are recorded.'
  for (const n of c.near) { const d = document.createElement('div'); d.innerHTML = `<img alt="${NAME[n.kind]}" src="data:image/jpeg;base64,${n.img}"><small>${NAME[n.kind]}</small>`; $('near').append(d) }
}
function end() {
  const o = run.outcome, tr = document.createElement('tr'); tr.innerHTML = `<td>${NAME[run.kind]}</td><td>${SAY[run.choice.move]}</td><td class="${run.right ? 'good' : 'bad'}">${run.right ? 'Yes' : 'No'}</td><td class="${o.done ? 'good' : 'bad'}">${o.done ? 'Yes' : o.fell ? 'No, it fell' : 'No'}</td>`; $('log').prepend(tr); run.logged = true; while ($('log').rows.length > 50) $('log').lastChild.remove()
  runs++; rights += run.right; dones += o.done; $('tally').textContent = `${runs} ${runs === 1 ? 'run' : 'runs'}: right move ${rights}, move worked ${dones}.`
}
function tick(now) {
  const dt = Math.min(.1, (now - last) / 1000); last = now; stage.frame(dt); brain.step(dt); small.step(dt); view.frame(dt)
  if (run) { const t = stage.time; let p = pics[0]; for (const q of pics) if (q[0] <= t) p = q; if (p) eye.drawImage(p[1], 0, 0, 256, 256)
    $('phase').textContent = t < 1 ? 'The duck\'s own camera' : t < 5 ? `Looking, ${Math.ceil(5 - t)} s left` : 'Moving: ' + SAY[run.choice.move]
    const s = Math.min(4, Math.floor(t - 1)); if (run.choice.cortex && s > second) { second = s; brain.set(run.choice.cortex[s - 1]); small.set(run.choice.cortex[s - 1]); $('second').textContent = `After ${s} s of looking` }
    if (t > 5 && !shown) decide(); const over = t - run.film.length / 25; if (over > .4 && !run.logged) end(); if (over > 2.5 && $('keep').checked && !busy) go(false) }
  requestAnimationFrame(tick)
}
const pct = v => (v * 100).toFixed(1).replace('.0', '') + '%'
fetch('/data/results.json').then(r => r.ok ? r.json() : null).then(d => {
  if (!d) return; const t = d.test
  $('lead').textContent = `The brain-driven duck picked the right one of five moves in ${pct(t.tribe.sparrow.right)} of 500 test rooms. Always walking would get ${pct(t.always_walk)}. The floors, colours and layouts were all new to it.`
  $('learned').textContent = `The duck's eyes, V-JEPA 2, already know enough for these five moves: the Sparrow gets ${pct(t.vjepa.sparrow.right)} from them directly. The brain model was trained on people watching films, and it blurs small things, like a 3 cm toy on the floor. Walls and other ducks it gets right ${pct(t.tribe.sparrow.kinds[2])} and ${pct(t.tribe.sparrow.kinds[3])} of the time.`
  for (const [n, v, c] of [['V-JEPA 2 + Sparrow', t.vjepa.sparrow.right, 'var(--good)'], ['Random TRIBE + Sparrow', t.random.sparrow.right, '#A9B6CB'], ['TRIBE v2 + Sparrow', t.tribe.sparrow.right, 'var(--yolk)'], ['V-JEPA 2, nearest', t.vjepa.nearest.right, '#B4C1D8'], ['TRIBE v2, nearest', t.tribe.nearest.right, '#B4C1D8'], ['Always walk', t.always_walk, '#B4C1D8']]) { const e = document.createElement('div'); e.className = 'bar wide'; e.innerHTML = `<span>${n}</span><i><b style="width:${v * 100}%;background:${c}"></b></i><span>${pct(v)}</span>`; $('chart').append(e) }
  const m = d.moves; $('live').textContent = `Watching the target all the way down matters too. In 60 new rooms for each move, the duck kicked the ball ${m.ball.after} times instead of ${m.ball.before}, and reached the toy ${m.toy.after} times instead of ${m.toy.before}, once it kept its eyes on the target and checked again up close.`
  const o = d.roam, area = w => (o[w].squares / 16).toFixed(1) + ' m²'; $('roamText').textContent = `In 24 test rooms, 90 seconds each, the brain-driven duck visited ${area('tribe')} of floor on average, against ${area('walk')} for a duck that always walks and ${area('random')} for one that moves at random. It never fell, and it bumped into things half as often as the random one. It kicked or reached ${o.tribe.kicks + o.tribe.picks} things against ${o.random.kicks + o.random.picks}, a gap that could still be luck. The rooms above are recordings of three other rooms, the first three we made. The floor is drawn plain here: the duck saw another one.`
  if (d.extra) $('fair').textContent = `One thing in TRIBE's favour: every Sparrow got the same short training, and TRIBE's was still improving when it stopped. With five times more, it went from ${pct(d.extra.tribe[1500].right)} to ${pct(d.extra.tribe[7500].right)} on our development rooms. We checked that after the test, so it does not change the score.`
})
if (!LIVE) document.body.classList.add('recorded')
$('again').onclick = () => go(); $('eye2').onchange = $('reader').onchange = () => go(); marks(); requestAnimationFrame(tick); go(); startFlow($('flow'), model, shapes); startRoam($('roam'), model, shapes)
