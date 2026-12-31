<div align="center">

# Brain Lab

**A simulated MicroDuck that sees through a model of the human brain and picks its own next move.**

[Open the lab](https://vivek0712.github.io/microduck-brain-lab/) &nbsp;|&nbsp; [Read the report](docs/REPORT.md) &nbsp;|&nbsp; [Credits](CREDITS.md)

![The duck roams a room on its own. A small brain over its head glows as it looks, and a map fills in behind it](docs/img/roam.gif)

*Nobody steers. It looks, chooses and moves, then looks again, in a room it has never seen.*

</div>

## See, think, choose, move

![Camera frames become numbers, the numbers light up a brain, a choice comes out, and the duck kicks a ball](docs/img/see-think-choose-move.gif)

| | |
|---|---|
| **See** | [V-JEPA 2](https://huggingface.co/facebook/vjepa2-vitl-fpc64-256) by Meta turns the last 4 seconds of the duck's camera into 1,024 numbers. |
| **Think** | [TRIBE v2](https://github.com/facebookresearch/tribev2) by Meta predicts how 20,484 points of an average person's cortex would respond to that video. |
| **Choose** | A small [Sparrow Decider](https://github.com/sparrow-decider) reads TRIBE's embeddings and scores five moves. If it is not sure, the duck waits. |
| **Move** | MicroDuck's official policies kick, pick up, turn, wait or walk, with the duck's eyes on the target. |

**What is a Sparrow Decider?** A small decision model: it picks one answer from a fixed list and says how sure it is. This one has 0.36 million weights and was trained from scratch on TRIBE's embeddings from 1,500 simulated rooms. TRIBE and V-JEPA 2 were not changed. It is separate from the text models in the `sparrow-decider` package.

## The five situations

![A ball: kick. A small toy: pick it up. A wall: turn away. Another duck: wait. Clear floor: walk on](docs/img/scenes.png)

## How well does it work?

![Bar charts of the three tests below](docs/img/results.png)

**Choosing.** The brain-driven duck picks the right one of five moves in **80.7%** of 500 rooms it has never seen. Always walking would get 20%.

**Doing.** The duck keeps its eyes on the target, looks down and checks before it acts. In 60 new rooms for each move it kicked the ball **53** times, up from 39 when it did the last steps from memory, and reached the toy **58** times, up from 54.

**Roaming.** In 24 new rooms of 5 m by 5 m, 90 seconds each, the brain-driven duck visited **2.5 m²** of floor on average, twice as much as a duck that always walks (1.2 m²), and never fell. Against a duck that moves at random it covered more floor (2.1 m²) and bumped into things half as often (2.5 against 4.9 times). It kicked and reached 18 things against 10, a gap that could still be luck.

**What does the brain step add?** For these five moves, not accuracy. V-JEPA 2 alone already knows enough, and reading it directly scores higher. TRIBE was trained on people watching films, and it blurs small things on the floor.

| 500 unseen rooms, right move | Sparrow, trained | Nearest of 200 examples |
|---|---|---|
| V-JEPA 2, which TRIBE itself starts from | 98.4% | 59.8% |
| TRIBE with random weights | 95.8% | 57.4% |
| TRIBE v2 mini | 80.7% | 56.6% |

A plain rule on Pollen's object detector gets 54%. In 200 whole runs with the first version of the movement, the job worked 146 times with the brain step and 180 without it.

Every pass rule was committed before its test rooms were run: [choosing](docs/RULE-1.md), [doing](docs/RULE-2.md), [roaming](docs/RULE-3.md). The [report](docs/REPORT.md) also says what went wrong on the way.

> **Simulation only.** No real duck has tried this. Nobody was scanned, and no brain controls the duck: TRIBE predicts an average person's response. If you have a MicroDuck and try it, please tell us how it went.

## Run it

```sh
./start.sh          # then open http://127.0.0.1:8097
```

Needs [uv](https://docs.astral.sh/uv), git, curl and about 4 GB. A Mac with an M4 Pro takes about half a second to look and choose. The trained Sparrows are not in this repository yet. Without them the page picks the moves by hand and says so. The public page plays recorded runs, because the models are too big to run there.

To send each move to a duck in [Quack](https://github.com/cagataycali/quack-the-microduck)'s dashboard as well, start it with `QUACK_MCP_REPO=<a Quack checkout> .venv/bin/python lab/quack.py` and tick the box on the page.

<details><summary><b>What is in each file</b></summary>

| File | What it does |
|---|---|
| `lab/world.py` | random rooms and the head camera, on Quack's rehearsal physics |
| `lab/eyes.py` | V-JEPA 2 and TRIBE v2 mini, camera only |
| `lab/score.py` | the choosers, the Sparrow and the first test |
| `lab/act.py`, `lab/detect.py` | walk up to the thing, look down, check and do the move |
| `lab/roam.py`, `lab/roam_test.py` | the roaming loop and its test |
| `lab/live.py`, `lab/moves.py` | the whole runs, and the test of looking down |
| `lab/quack_link.py` | sends moves to Quack through its MCP server |
| `lab/record_site.py`, `lab/demo.py` | record what the public page plays |

</details>

## Thank you

- **Meta** for TRIBE v2 ([paper](https://arxiv.org/abs/2605.04326), [weights](https://huggingface.co/facebook/tribev2-mini), and the [official demo](https://aidemos.atmeta.com/tribev2) that inspired our glowing brain) and V-JEPA 2 ([paper](https://arxiv.org/abs/2506.09985)).
- **[cagataycali](https://github.com/cagataycali)** for [Quack](https://github.com/cagataycali/quack-the-microduck), whose physics runs under everything here and whose dashboard can receive the moves.
- **Pollen Robotics** for [MicroDuck](https://github.com/pollen-robotics/microduck), its policies and its object detector.
- FreeSurfer, nilearn, MuJoCo, BAM and three.js. Everything is listed in [CREDITS.md](CREDITS.md).

None of them has endorsed this. Our code is MIT. TRIBE v2 is CC BY-NC 4.0 and the duck's 3D shapes are CC BY-NC-SA 4.0, so the whole, pictures included, is for non-commercial use.

Made by [Sparrow Decider](https://github.com/sparrow-decider), the team behind [Move Lab](https://vivek0712.github.io/microduck-move-lab/).
