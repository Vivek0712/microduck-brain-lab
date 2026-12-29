# Can a brain model drive a MicroDuck?

30 December 2026. Simulation only.

**Yes.** A duck that sees through TRIBE v2 mini, with a small decision model trained on its embeddings (a Sparrow Decider), picks the right one of five moves in 80.7% of 500 unseen rooms. The same chooser reading V-JEPA 2, the video model TRIBE is built on, gets 98.4%. By the [rule we committed first](RULE-1.md), the brain step did not help with these five moves.

![See, think, choose, move](img/see-think-choose-move.gif)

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

No falls. These runs used the first version of the movement, which did the last steps from memory. **Correction:** some of its kicks were counted when the ball was already rolling from a bump. Scored strictly, the told duck's kicks were 25 of 40, not 29. All rows share this fault, so the ball numbers in this table are a little high.

## Looking down on the way

The first duck lost sight of the thing about half a metre away. Now the head follows it all the way. A step away the duck stops, looks down, measures and lines up. After a kick it steps back and looks, and tries again if the ball is still there. It always uses the left foot. Under [Rule 2](RULE-2.md), in 60 new rooms for each move:

| Move | Before | After | Difference, 95% interval |
|---|---|---|---|
| Kick | 39 | 53 | +23.3 points, 10.0 to 36.7 |
| Ground pick | 54 | 58 | +6.7 points, 1.7 to 13.3 |

Both pass. No falls. A kick run takes about 4 s longer. The official walk already takes head commands, so nothing was trained. The kick result is for all the changes together: we did not test looking down apart from the left foot and the second try.

## Roaming

![The duck roaming a room](img/roam.gif)

Look for 4 s, choose, move, and again for 90 s, in 24 new rooms of 5 m by 5 m with two panels, three balls, three toys and another duck. The Sparrows had only been trained on rooms with one thing in them. Under [Rule 3](RULE-3.md):

| Duck | Floor visited, mean | Bumps, mean | Kicked | Reached | Falls |
|---|---|---|---|---|---|
| TRIBE v2, Sparrow | 2.5 m² | 2.5 | 9 | 9 | 0 |
| V-JEPA 2, Sparrow | 2.9 m² | 2.7 | 13 | 12 | 0 |
| Random moves | 2.1 m² | 4.9 | 7 | 3 | 0 |
| Always walks | 1.2 m² | 1.1 | 0 | 0 | 0 |

**It roams: pass.** TRIBE's duck visited 20.8 squares of 25 cm more than the one that always walks (95% interval 17.3 to 24.3).

**Its choices matter: not shown.** It kicked or reached 0.33 more things per room than the random duck, with an interval of -0.12 to 0.79. In measures the rule did not judge, it covered more floor than the random duck (+7.0 squares, 3.0 to 10.6) and bumped less (-2.4, -4.1 to -0.8).

The duck was "not sure" in 84 of 274 choices. All four ducks turn towards the side where they have been less, so some of the roaming comes from that rule and not from the brain model. The duck has no map and no destination. This is roaming, not finding the way to a place.

## Why reading V-JEPA 2 directly scored higher

TRIBE sees only the 1,024 numbers V-JEPA 2 hands it, so it cannot add detail. It was trained to keep what predicts slow brain responses to films, and a 3 cm toy on the floor matters little there. In its 1,152 numbers, 4 directions carry 90% of what varies between our rooms. The small differences we need are still in there, but faint.

**In TRIBE's favour.** Every Sparrow got the same 1,500 training steps, and TRIBE's was still improving when it stopped. After the test we trained one start five times longer and checked it on the development rooms only: TRIBE went from 88.0% to 92.7%, V-JEPA 2 from 99.0% to 99.7%, random TRIBE from 98.0% to 98.7%. So part of the gap is our short training. TRIBE was still behind, and the score above stands.

**One hint.** With a single example per kind, TRIBE was ahead, 39.1% to 35.3%. That is where the rule said it might help, but it was a side measure, the gap is small and we have not tested it further.

## What this does not show

- Nothing about a real duck or a real room. Simulated pictures look different.
- Nothing about TRIBE as a brain model. We used it for something it was not made for, with the mini weights, no sound, and 16 frames instead of 64.
- Nothing about finding the way to a place. The duck makes one choice per look among five moves.
- The duck's own position is exact in simulation. A real duck's drifts.
- The ground pick is scored by the beak coming within 3 cm. We did not check holding, and the pick itself runs without looking.
- The new movement was not run together with the choosers, so there is no new whole-run number.

## What went wrong on the way

- The walk ignores commands under about 0.25 m/s, and leans about 7 degrees left.
- Our first camera crop cut off walls and ducks.
- Bumped balls were counted as kicks twice, in an early score and again in the live runs above.
- The first versions of looking down made the kick worse, 25 against 32 of 40: the head was not low enough while walking, and the duck thought it had lost a ball that was at its feet.
- 64 frames take 5.4 s on the Mac, so the live duck uses 16. On the test rooms this made little difference for the nearest chooser.

## Cost

One rented RTX 3090 for under an hour: $0.18, then destroyed. The rest ran on a Mac.

## Next

1. Training on rooms with many things in them, so that it is less often unsure.
2. Scenes with people, sound and social cues, where a brain model should have its best chance.
3. A real MicroDuck, by someone who has one.
