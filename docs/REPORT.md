# Can a brain model drive a MicroDuck?

30 December 2026. Simulation only.

**Yes, but the brain part made it worse.** A duck that sees through TRIBE v2 mini, with a small trained chooser, picks the right one of five moves in 80.7% of 500 unseen rooms. The same chooser reading V-JEPA 2, the video model TRIBE is built on, gets 98.4%. By the [rule we committed first](RULE-1.md), the brain part did not help.

## Results

Right moves in 500 test rooms, 100 of each kind. Floor patterns and object colours were never in the examples.

| Eyes | Sparrow | Nearest examples | Nearest, 1 / 5 / 10 per kind | Nearest, all 64 frames |
|---|---|---|---|---|
| TRIBE v2 mini | 80.7% | 56.6% | 39.1 / 49.0 / 51.2% | 56.4% |
| V-JEPA 2 Large | 98.4% | 59.8% | 35.3 / 49.2 / 52.6% | 58.0% |
| TRIBE, random weights | 95.8% | 57.4% | 35.4 / 46.0 / 50.4% | 59.0% |

Always walk: 20%. A rule on Pollen's detector: 54%.

| Difference | Points | 95% interval |
|---|---|---|
| Sparrow: TRIBE minus V-JEPA 2 | -17.6 | -20.8 to -14.6 |
| Sparrow: TRIBE minus random TRIBE | -15.0 | -17.9 to -12.3 |
| Nearest: TRIBE minus V-JEPA 2 | -3.2 | -7.6 to 1.2 |
| Nearest: TRIBE minus random TRIBE | -0.8 | -5.2 to 3.6 |

**By kind, Sparrow on TRIBE:** ball 79%, toy 58%, wall 95%, duck 100%, clear floor 72%. It loses small things. On V-JEPA 2 the lowest is clear floor at 95%.

**"Not sure":** with the limit set on development rooms, TRIBE's Sparrow answers 77% of rooms and is right in 90% of those, short of the 95% we aimed for. V-JEPA 2's answers 99% and is right in 99%.

**Whole runs,** 200 new rooms: look, choose and do the move.

| | Chose right | Whole job worked |
|---|---|---|
| Told the right move | 200 | 182 |
| V-JEPA 2, Sparrow | 196 | 180 |
| Random TRIBE, Sparrow | 188 | 172 |
| TRIBE, Sparrow | 159 | 146 |
| V-JEPA 2, nearest | 124 | 116 |
| TRIBE, nearest | 108 | 103 |
| Always walk | 40 | 40 |

No falls. The misses left at the top are the kick (29 of 40) and the ground pick (33 of 40).

## Why the brain part lost

TRIBE sees only the 1,024 numbers V-JEPA 2 hands it, so it cannot add detail. It was trained to keep what predicts slow brain responses to films, and a 3 cm toy on the floor matters little there. In its 1,152 numbers, 4 directions carry 90% of what varies between our rooms. The small differences we need are still in there, but faint.

**In TRIBE's favour.** Every Sparrow got the same 1,500 training steps, and TRIBE's was still improving when it stopped. After the test we trained one start five times longer and checked it on the development rooms only: TRIBE went from 88.0% to 92.7%, V-JEPA 2 from 99.0% to 99.7%, random TRIBE from 98.0% to 98.7%. So part of the gap is our short training. TRIBE was still behind, and the score above stands.

**One hint.** With a single example per kind, TRIBE was ahead, 39.1% to 35.3%. That is where the rule said it might help, but it was a side measure, the gap is small and we have not tested it further.

## What this does not show

- Nothing about a real duck or a real room. Simulated pictures look different.
- Nothing about TRIBE as a brain model. We used it for something it was not made for, with the mini weights, no sound, and 16 frames instead of 64.
- Nothing about finding the way. The duck makes one choice per look among five moves, with one thing in the room.
- The duck's own position is exact in simulation. A real duck's drifts.
- The ground pick is scored by the beak reaching within 3 cm. We did not check holding.

## What went wrong on the way

- The walk ignores commands under about 0.25 m/s, and leans about 7 degrees left.
- Our first camera crop cut off walls and ducks.
- An early kick score of 26 of 35 counted bumps. The strict count was 18, then 26 again once the duck paused to look.
- 64 frames take 5.4 s on the Mac, so the live duck uses 16. On the test rooms this made little difference for the nearest chooser.

## Cost

One rented RTX 3090 for under an hour: $0.18, then destroyed. The rest ran on a Mac.

## Next

1. Repeat look, choose, move, so that the duck roams a room it has never seen.
2. Scenes with people, sound and social cues, where a brain model should have its best chance.
3. A real MicroDuck, by someone who has one.
