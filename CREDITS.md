# Credits

Brain Lab stands on other people's work. None of them has endorsed it.

| What we use | From | Licence |
|---|---|---|
| TRIBE v2 mini, the brain part. Downloaded from its own page, not copied here | [facebook/tribev2-mini](https://huggingface.co/facebook/tribev2-mini) and [tribev2](https://github.com/facebookresearch/tribev2) by Meta, paper [arXiv 2605.04326](https://arxiv.org/abs/2605.04326). The folded, glowing brain on our page was inspired by Meta's [official demo](https://aidemos.atmeta.com/tribev2); no artwork or code was copied from it | CC BY-NC 4.0, so no commercial use |
| V-JEPA 2 Large, the eyes TRIBE starts from | [facebook/vjepa2-vitl-fpc64-256](https://huggingface.co/facebook/vjepa2-vitl-fpc64-256) by Meta, paper [arXiv 2506.09985](https://arxiv.org/abs/2506.09985) | MIT |
| Physics: servo model, delays and control loop. The dashboard we send moves to, through its own MCP server. Both run from a checkout, unchanged | [Quack](https://github.com/cagataycali/quack-the-microduck) by [cagataycali](https://github.com/cagataycali) | MIT |
| The robot, its walk, kicks, ground pick and object detector | [MicroDuck](https://github.com/pollen-robotics/microduck), [microduck-policies](https://huggingface.co/pollen-robotics/microduck-policies) and [microduck-object-detector](https://huggingface.co/pollen-robotics/microduck-object-detector) by Pollen Robotics | robot description and detector Apache 2.0, 3D shapes CC BY-NC-SA 4.0 |
| How to line up a kick: remember the ball's place, then trust dead reckoning | the ball game in Pollen's `robotd/src/soccer.rs` | idea only |
| Servo friction and motor measurements, through Quack | [BAM](https://github.com/Rhoban/bam) by Rhoban | Apache 2.0 |
| The average cortex on the page, fsaverage5 | [FreeSurfer](https://surfer.nmr.mgh.harvard.edu), through [nilearn](https://nilearn.github.io) | FreeSurfer licence |
| Physics engine, 3D in the browser | [MuJoCo](https://mujoco.org), [three.js](https://threejs.org) | Apache 2.0, MIT |

The duck on the page is the real MicroDuck model. `site/vendor/microduck/duck.bin` is Quack's browser version of Pollen's 3D shapes, copied unchanged and recoloured by the page. It is CC BY-NC-SA 4.0, and so are all pictures of the duck here. `site/duck.js` is adapted from Quack's `model.ts`, MIT, Copyright (c) 2026 Cagatay Cali.

Brain Lab is made by [Sparrow Decider](https://github.com/sparrow-decider) and reuses the theme and approach of our own [Move Lab](https://vivek0712.github.io/microduck-move-lab/).
