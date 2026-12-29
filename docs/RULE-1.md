# Rule 1: does the brain part help?

Written and committed before any test room was built or scored. Not changed afterwards. Simulation only.

## The question
A simulated MicroDuck looks for 4 s through its head camera and picks one of five moves. Do TRIBE v2 mini's inner numbers, trained to predict human brain activity, lead to better choices than the video features TRIBE itself starts from?

## Rooms
Five kinds: ball (kick), small toy (ground pick), wall (turn), another duck (stand), clear floor (walk on). Every room has a random floor, light, furniture, camera tilt, noise and distance. 40% have a coloured flat patch as a decoy.
- **Examples:** 300 rooms per kind, seeds from 10,000. The first 40 per kind are the memory of the nearest-example chooser. All 300 train the Sparrow.
- **Development:** 60 per kind, seeds from 40,000, same looks as the examples. All settings are picked here.
- **Test:** 100 per kind, seeds from 50,000. Floor patterns and object colours that the examples never have. Scored once.

## Eyes compared
1. **TRIBE:** the 1,152 numbers after TRIBE's last Transformer layer.
2. **V-JEPA 2 Large:** the 1,024 numbers TRIBE is given. The control that matters.
3. **TRIBE, random weights:** the same shape with nothing learned.

Main setting: 16 frames over 4 s, which is what runs live. Each eye is read two ways, (a) one look held for 4 s and (b) eight looks half a second apart, the way Meta's own code feeds a video. Development picks one way per eye.

## Choosers
- **Nearest examples:** a vote of the k closest, k from 1, 3, 5, 10, 20, with or without scaling each number. Development picks per eye.
- **Sparrow:** a small network on the same numbers, the same size and training for every eye, 5 random starts. Development picks when to stop.

## What counts
**Main measure:** right moves out of the 500 test rooms, with an answer forced in every room.

**"The brain part helps" needs all of this, for at least one chooser:** TRIBE beats V-JEPA 2 by 3 points or more, it beats random TRIBE by 3 points or more, and the 95% interval of both paired differences (10,000 bootstrap draws over rooms) stays above 0. For the Sparrow, the five starts are averaged per room.

Anything else is reported as "the brain part did not help here".

**Also reported, whatever they show:** few examples (1, 5 and 10 per kind), the full 64 frames, each kind of room, "not sure" (the lowest confidence limit with 95% right on development), an always-walk duck, and a plain rule that uses only Pollen's object detector.

**Live runs:** 40 new test rooms per kind, seeds from 60,000. The duck looks, chooses and moves. A run counts when the right move worked: ball rolled 30 cm after the kick began, beak within 3 cm of the toy, turned 60 degrees without touching the wall, waited 4 s without touching the duck, or walked 40 cm. Falls count as failures. A duck that is told the right move gives the ceiling.

## What I expect
TRIBE sees only what V-JEPA 2 hands it, so it cannot add detail about the picture. It could only help by arranging the numbers better. I expect it not to beat V-JEPA 2 with many examples. If it helps anywhere, it should be with very few.
