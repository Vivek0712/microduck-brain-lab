# Brain Lab

**A simulated MicroDuck that sees through a model of the human brain and picks its own next move.**

![Camera frames become numbers, the numbers light up a brain, the brain's numbers become a choice, and the duck kicks a ball](docs/img/see-think-choose-move.gif)

Meta's [TRIBE v2](https://github.com/facebookresearch/tribev2) was trained to predict how human brains respond to video. Here it watches a simulated duck's head camera. A small [Sparrow Decider](https://sparrowdecider.com) turns TRIBE's embeddings into one of five moves, and MicroDuck's official policies carry it out.

The brain-driven duck picks the right one of five moves in 80.7% of 500 rooms it has never seen. Always walking would get 20%.

We also tested what the brain step adds. For these five moves the duck's eyes, V-JEPA 2, already know enough, and reading them directly scores higher. The brain model was trained on people watching films, and it blurs small things on the floor.

| 500 unseen rooms, right move | Sparrow, trained | Nearest of 200 examples |
|---|---|---|
| V-JEPA 2, which TRIBE itself starts from | **98.4%** | 59.8% |
| TRIBE with random weights | 95.8% | 57.4% |
| TRIBE v2 mini | 80.7% | 56.6% |

A plain rule on Pollen's object detector gets 54%. In 200 more rooms the duck also had to do the move: the whole job worked 146 times with the brain part and 180 without it. A duck that is told the right move manages 182. None fell.

Those runs did the last steps from memory. Now the duck keeps its eyes on the target, looks down and checks before it acts. In 60 new rooms for each move, kicks went from 39 to 53 and pick-ups from 54 to 58 ([rule 2](docs/RULE-2.md)).

The first rule was [written and committed](docs/RULE-1.md) before any test room existed. The full story, with what went wrong, is in [docs/REPORT.md](docs/REPORT.md).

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
3. **Choose.** The Sparrow scores five moves. Not sure means stand still.
   *Sparrow Deciders are small decision models: they pick one answer from a fixed list and say how sure they are. This one has 0.36 million weights and was trained from scratch on TRIBE's embeddings from 1,500 simulated rooms. It is separate from the text models in the `sparrow-decider` package.*
4. **Move.** Kick, ground pick, turn, stand or walk, all official MicroDuck policies. Pollen's detector says where the thing is.

The duck gets only what a real one has: camera frames, its own pose and dead reckoning. In simulation the pose is exact, which a real duck's is not.

| File | What it does |
|---|---|
| `lab/world.py` | random rooms and the head camera, on Quack's rehearsal physics |
| `lab/eyes.py` | V-JEPA 2 and TRIBE v2 mini, camera only |
| `lab/score.py` | the choosers, the Sparrow and the test |
| `lab/act.py`, `lab/detect.py` | walk up to the thing and do the move |
| `lab/live.py`, `lab/moves.py` | the whole runs, and the test of looking down |
| `lab/demo.py` | records the run in the animation |
| `lab/quack_link.py` | sends moves to Quack through its MCP server |

## Credits

TRIBE v2 and V-JEPA 2 by Meta, Quack by [cagataycali](https://github.com/cagataycali), MicroDuck by Pollen Robotics, and more in [CREDITS.md](CREDITS.md). Our code is MIT. TRIBE v2 is CC BY-NC 4.0 and the duck's 3D shapes are CC BY-NC-SA 4.0, so the whole is for non-commercial use.
