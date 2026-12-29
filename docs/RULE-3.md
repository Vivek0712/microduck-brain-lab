# Rule 3: can it roam a room it has never seen?

Written on 30 December 2026, before any of these rooms was run. The code is frozen in the same commit. Only rooms 700 to 703 were tried before, to choose the size of the room.

- 24 new rooms, seeds from 62,000, 5 m by 5 m, with the test floors and colours: four walls, two panels, three balls, three toys and another duck, placed at random. The duck starts in the middle, facing a random way.
- 90 seconds of look, choose, move, over and over. A move that has begun is finished. The Sparrows are the ones from Rule 1, trained on rooms with one thing in them. Nothing was trained for this.
- Four ducks in the same rooms: TRIBE v2 with its Sparrow, V-JEPA 2 with its Sparrow, one that picks one of the five moves at random, and one that always walks.
- The turn goes to the side where the duck has been less, by its own track. This is the same for all four.
- **Measured:** floor visited, in squares of 25 cm. Bumps into walls, panels and the other duck. Balls kicked and toys reached, scored as in Rule 2. Falls.
- **It roams** if TRIBE's duck visits more floor than the one that always walks, with the 95% bootstrap interval of the difference above 0, and falls in no more than 1 of 24 rooms.
- **Its choices matter** if it also kicks and reaches more things than the random one, with that interval above 0.
- Run once. All numbers are reported, also the ones that look bad.
