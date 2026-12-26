# The Last Christmas Delivery

A 1 min 55 s animated Christmas short, built by Claude in Blender. There is no hand modelling and no hand keyframing: every shot is a Python function.

**[▶ Watch the film](media/the_last_christmas_delivery.mp4)** (1080p, with sound)

![The engine closes into a submarine, plate by plate](media/transformation.gif)

> Pip, the smallest elf in the workshop, finds one present left behind on Christmas Eve. He takes it by steam train, through an avalanche, under the ice and across the sky, to one little house.

| | | |
|---|---|---|
| ![Workshop](media/workshop.jpg) | ![Avalanche hits the train](media/crash.jpg) | ![The engine goes through the ice](media/ice.jpg) |
| ![Whale at the window](media/whale.jpg) | ![Flying over the clouds](media/aurora.jpg) | ![The child sees the present](media/gasp.jpg) |

[See every second of the film on one page](media/contact_sheet.jpg)

## The numbers

| | |
|---|---|
| Film | 41 shots, 2,702 frames, 1920×1080, 24 fps |
| Code | about 12,500 lines of Python and shell |
| Machine | one laptop: RTX 3060 (6 GB), 16 GB RAM |
| Time | about 27 hours from the first message to the final cut |
| Rendering | Cycles, 12 to 24 samples. Most frames took 4 to 12 s; shots full of powder snow took up to 38 s |
| Engine | Blender 5.2 |

## How the crash works

![Avalanche, tumble, slide and ice impact](media/crash.gif)

1. **The fall is a real simulation.** Engine, tender and two carriages are rigid bodies (46 t, 18 t, 9 t, 9 t) moving at 13 m/s. They are hit from the side on a ledge and fall 27 m to a frozen fjord. See [`crashsim.py`](13_scripts/film/crashsim.py).
2. **The film train rides on that result.** [`crashset.py`](13_scripts/film/crashset.py) moves the detailed train with the simulated positions.
3. **Every flying piece knows its own launch.** Snow, ice, glass, coal and sparks are placed by a formula inside Geometry Nodes, so there is no cache and motion blur is exact. Sizes follow a power law: mostly dust, a few big blocks. See [`fx.py`](13_scripts/real/fx.py).

## How the train becomes a submarine

The submarine's finished hull is split into its **5,826 real pieces**: plates, ribs, rivets and portholes. Each piece gets a hinge on the boiler, and a wave runs from nose to tail that swings them shut while the engine shrinks in underneath. The sound uses the same wave, so the clanks land on the plates. See [`morph.py`](13_scripts/film/morph.py).

## What went wrong, and what fixed it

The first version was rejected: "it looks like a three.js project". These are the changes that mattered most.

![Before and after: mountains](media/before_after_mountains.jpg)
![Before and after: under the ice](media/before_after_undersea.jpg)

| Problem | Cause | Fix |
|---|---|---|
| The world looked like a game | Painted shaders on invented shapes | Real Swiss elevation data, scanned trees, rock and snow, photographed skies. Characters stayed cartoon |
| Faces were smeared at the start of shots | Camera keys used eased curves while the sleigh moved in straight lines | Straight lines between the per-frame camera keys |
| Floodwater looked like white pebbles | Droplets were too big and too solid | Ragged water jets, plus spray a third of the size |
| The water jets then rendered black | Light ran out of steps passing through many transparent layers | Raised the transparency limit from 8 to 96 |
| Clouds were 80% of the render time | Noise-based fog volumes | Simulated cloud files with bigger ray steps |
| Pip stamped the bare desk | The stamp was placed by eye | Measured the desk height, then added real paper tags |
| Pip ran through a beam | Nobody checked the path against the set | Traced the ground along his run, then added a jump |
| Voices did not match the mouths | Voices came after the animation | Read every mouth movement, moved the lines onto it, and drove the jaw from the recording in two scenes |

![Before and after: the stamping](media/before_after_stamping.jpg)

More detail in **[How it was built](docs/HOW_IT_WAS_BUILT.md)**.

## What is not real

- The water surface is not a fluid simulation. It is waves, droplets and foam clouds.
- The powder snow uses ready-made cloud volumes, moved and scaled by code.
- Claude cannot hear. Timing and loudness were measured; a person judged how it sounds.
- The horses, base human meshes, scans, skies and clouds are other people's work. See [credits](docs/CREDITS_AND_LICENSES.md).
- Voices and some sound effects were generated with ElevenLabs. The music is synthesized in Python.

## What is in here

| Folder | What |
|---|---|
| [`13_scripts/film`](13_scripts/film) | One function per shot, the crash, the transformation, render queue and cutting |
| [`13_scripts/real`](13_scripts/real) | The realistic world: terrain, forests, snow, ice, clouds, aurora |
| [`13_scripts/chars`](13_scripts/chars), [`anim`](13_scripts/anim) | Character building, rigs, faces, walking, gripping, cloth and hair |
| [`13_scripts/rail`](13_scripts/rail), [`peaks`](13_scripts/peaks), [`deep`](13_scripts/deep), [`sky`](13_scripts/sky) | Train and workshop, mountains and village, submarine and sea, horses and home |
| [`13_scripts/sound`](13_scripts/sound) | Orchestra, score, effects, voice timing and the mix |
| [`docs`](docs) | How it was built, the brief, the shot list, credits |

## Running it

This is the real production code, not a one-click demo. You need Blender 5.2, Python 3.10+, ffmpeg and the assets listed in the [credits](docs/CREDITS_AND_LICENSES.md), which are not included here. [How it was built](docs/HOW_IT_WAS_BUILT.md#running-it-yourself) lists the steps.

The crash simulation runs on its own, with no assets:

```bash
python 13_scripts/run.py cpu -- -P 13_scripts/film/crashsim.py
```
