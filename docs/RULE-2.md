# Rule 2: does looking down on the way help?

Written on 30 December 2026, before any of these rooms was run. The code is frozen in the same commit.

**Before:** the head stays level. The duck takes its last look from about half a metre and does the rest from memory.
**After:** the head follows the thing all the way. A step away the duck stops, looks down, measures and lines up. After a kick it steps back and looks, and tries again if the ball is still there, up to three times. It always kicks with the left foot, because on development rooms the right-foot kick often missed after a walk. So the kick result is for all of these changes together.

- 60 new ball rooms and 60 new toy rooms, seeds from 61,000, with the test looks. Both versions get the same rooms. Both are told the right move, so this tests the doing and not the choosing.
- A kick counts if the ball is within reach when the kick begins and then rolls at least 0.3 m. A pick-up counts if the beak comes within 3 cm of the toy, both measured at the same moment, below 4.5 cm.
- **It helps** a move if the 95% bootstrap interval of the difference is above 0. Each move is judged alone. Run once.

Both scores are stricter or fairer than in Rule 1. There, a ball already rolling from a bump could count as a kick, and the beak was compared with where the toy ended up. After this test the 40 ball and 40 toy rooms of the Rule 1 live runs are scored again the new way, as a correction.

On development rooms (seeds from 700, which were also used for tuning): kick 32 to 35 of 40, pick-up 33 to 38 of 40.
