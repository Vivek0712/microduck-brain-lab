# Brain Lab: progress log

Newest entry last. Everything here is simulated.

## 30 Dec 2026

**The question.** Do features trained to predict human brain activity (TRIBE v2) help a simulated MicroDuck choose the right move, compared with the same video features without the brain part?

**Stage 1, setup: done.**
- Models: `facebook/tribev2-mini` at f3463fd and `facebook/vjepa2-vitl-fpc64-256` at b3c1679. Both files match the published SHA-256.
- One look = 64 frames from the last 4 s -> V-JEPA 2 Large, layer 16 of 24, averaged over all patches (1,024 numbers) -> TRIBE's 8-layer Transformer (1,152 numbers).
- Camera only. TRIBE's sound and language inputs are left empty, which its training allowed for (modality dropout 0.3).

**Stage 1, speed check: running.**

**Speed check: done.** Apple M4 Pro, 24 GB.

| Frames per look | Time | Similarity to 64 frames (one synthetic clip) |
|---|---|---|
| 64 (what TRIBE was trained with) | 5.4 s | 1 |
| 32 | 1.5 s | 0.9985 |
| 16 | 0.55 s | 0.9939 |

TRIBE's brain part adds 0.15 s. The limit was 2 s, so 64 frames fails it on this Mac. Decision: 16 frames spread over the same 4 s for everything that runs live, and a check against 64 frames on a rented GPU.

**Stage 2, rooms and moves: done.** Development rooms, 35 per move. The camera has the real one's 62 degree view and is tilted and noisy at random.

| Move | Worked |
|---|---|
| Turn, stand, walk | 20 of 20 each |
| Kick, counting only what rolls after the kick begins | 26 of 35 |
| Ground pick, beak within 3 cm of the toy | 24 of 35 |

Things I got wrong on the way: the walk ignores commands under about 0.25 m/s; my first crop cut off walls; an early kick score of 26 counted bumps, and the strict count was 18 until the duck learned to pause and look before the last half metre.

**Stage 3, pass rule: [RULE-1.md](RULE-1.md), committed before any test room was built.**

**Stages 4 to 6: done.** 1,500 training, 300 development and 500 test looks recorded on a rented RTX 3090 ($0.18, destroyed). Test scored once. The brain part did not help: 80.7% against 98.4% without it. Whole runs: 146 and 180 of 200. The trained chooser is on the page, and moves can be sent to Quack. Full story: [REPORT.md](REPORT.md).

**Stage 7: looking down.** Asked for by Vivek after watching the runs. Kick 39 to 53 of 60, ground pick 54 to 58 of 60, under Rule 2. The page has a four-step animation of a real run.

**Stage 8: roaming.** 24 new rooms under Rule 3: 2.5 m² visited against 1.2 for always walking, no falls: pass. More kicked and reached than a random duck, 18 against 10, but not beyond chance: not shown.
