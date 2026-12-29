"""Record the one run that the page's four-step animation plays: a room of its own, TRIBE's eyes and the trained Sparrow.   python lab/demo.py     Writes site/data/demo.json"""
import base64, json
import numpy as np
import act, choose, play, world as W

c = choose.Chooser(); c.see.look, plain = (lambda f, _l=c.see.look: _l(f)), c.see.look
for seed in range(90_001, 90_020):
    seen = {}

    def pick(frames): seen["n"] = plain(choose.last_look(frames)[None])[0]; return c(frames, "tribe", "sparrow")
    r = play.episode("ball", seed, "test", pick, True); ball = np.array([f[22:25] for f in r["film"]]); fast = np.hypot(*np.diff(ball[:, :2], axis=0).T) * 25; hit = int(np.argmax(fast > .6)); print(seed, r["choice"]["move"], r["outcome"], hit / 25, flush=True)
    if r["right"] and r["outcome"]["done"] and hit > 150 and r["outcome"]["side"] and max(b[1] for b in r["choice"]["bars"]) > .8 and fast[10:max(hit - 5, 11)].max() < .15: break
else: raise SystemExit("no clean run found")
n = seen["n"]; lo, hi = np.percentile(n, [2, 98]); a = max(0, hit - 45); frames = [s for t, s in r["camera"] if 1 < t <= 5]
out = dict(seed=seed, frames=[frames[i] for i in np.linspace(0, len(frames) - 1, 14).astype(int)], numbers=base64.b64encode((np.clip((n - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8).tobytes()).decode(), cortex=r["choice"]["cortex"], bars=r["choice"]["bars"],
           run=dict(kind="ball", thing=r["thing"], rest=r["rest"], film=r["film"][a:hit + 75]), **{"from": 0})
(W.HOME / "site/data/demo.json").write_text(json.dumps(out)); print("wrote", seed, len(json.dumps(out)) // 1024, "KB")
