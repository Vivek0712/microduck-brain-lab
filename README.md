# Brain Lab

**A simulated MicroDuck that sees through a model of the human brain, and a fair test of whether the brain part helps.**

![What the duck sees: a ball, a toy and two other ducks](docs/img/first-looks.png)

Meta's [TRIBE v2](https://github.com/facebookresearch/tribev2) was trained to predict how human brains respond to video. Here it watches a simulated duck's head camera. The Sparrow, a small network we trained, turns TRIBE's inner numbers into one of five moves, and MicroDuck's official policies carry it out.

It works. The brain-driven duck picks the right move in 80.7% of 500 rooms it has never seen. Then we took the brain part out, and the duck got better.

| 500 unseen rooms, right move | Sparrow, trained | Nearest of 200 examples |
|---|---|---|
| V-JEPA 2, which TRIBE itself starts from | **98.4%** | 59.8% |
| TRIBE with random weights | 95.8% | 57.4% |
| TRIBE v2 mini | 80.7% | 56.6% |

Always walking gets 20%. A plain rule on Pollen's object detector gets 54%. In 200 more rooms the duck also had to do the move: the whole job worked 146 times with the brain part and 180 without it. A duck that is told the right move manages 182. None fell.

The rule was [written and committed](docs/RULE-1.md) before any test room existed. The full story, with what went wrong, is in [docs/REPORT.md](docs/REPORT.md).

**Simulation only.** No real duck has tried this. No person was scanned, and no brain controls the duck: TRIBE predicts an average person's response.

## Run it

```sh
./start.sh          # then open http://127.0.0.1:8097
```

Needs [uv](https://docs.astral.sh/uv), git, curl and about 4 GB. A Mac with an M4 Pro takes about half a second to look and choose. `models/sparrows.pt` and `models/chooser.npz` are not in this repository yet. Without them the page picks the moves by hand and says so.

To send each move to a duck in [Quack](https://github.com/cagataycali/quack-the-microduck)'s dashboard as well, start it with `QUACK_MCP_REPO=<a Quack checkout> python lab/quack.py` and tick the box on the page.

## How it works

1. **See.** 16 frames from the last 4 s go through V-JEPA 2 Large: 1,024 numbers.
2. **Think.** TRIBE v2 mini turns them into 1,152 numbers, and into a prediction for 20,484 points of the cortex, which the page shows.
3. **Choose.** The Sparrow (0.36 million weights) scores five moves. Not sure means stand still.
4. **Move.** Kick, ground pick, turn, stand or walk, all official MicroDuck policies. Pollen's detector says where the thing is.

The duck gets only what a real one has: camera frames, its own pose and dead reckoning. In simulation the pose is exact, which a real duck's is not.

| File | What it does |
|---|---|
| `lab/world.py` | random rooms and the head camera, on Quack's rehearsal physics |
| `lab/eyes.py` | V-JEPA 2 and TRIBE v2 mini, camera only |
| `lab/score.py` | the choosers, the Sparrow and the test |
| `lab/act.py`, `lab/detect.py` | walk up to the thing and do the move |
| `lab/live.py` | the 200 whole runs |
| `lab/quack_link.py` | sends moves to Quack through its MCP server |

## Credits

TRIBE v2 and V-JEPA 2 by Meta, Quack by [cagataycali](https://github.com/cagataycali), MicroDuck by Pollen Robotics, and more in [CREDITS.md](CREDITS.md). Our code is MIT. TRIBE v2 is CC BY-NC 4.0 and the duck's 3D shapes are CC BY-NC-SA 4.0, so the whole is for non-commercial use.
