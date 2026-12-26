# How it was built

## The idea: one shot, one function
Every shot is a Python function that loads sets and characters, animates them, lights them and places the camera. `S12` is the brake, `C5` is the ice crash, `K3` is the child's close-up.

```bash
bash 13_scripts/film/all.sh final 100 16 C5   # render one shot at 1080p
python 13_scripts/film/cut.py final           # cut the film with sound
```

Finished frames are skipped, so a stopped render carries on where it was. Fixing a shot means deleting its frames and running it again.

## The loop
1. Write or change a shot.
2. Render two or three small test frames.
3. **Look at them**, and list what is wrong.
4. Fix, and test again.
5. Only then render the full shot.

Most of the quality came from step 3. Several bugs only showed up at full size, or in motion.

## Characters
Bodies start from Blender Studio's CC0 base meshes. Faces, ears, costumes, hair and rigs are built in code ([`chars`](../13_scripts/chars)). [`perf.py`](../13_scripts/anim/perf.py) is the acting system: eased channels, planted feet, hands that grip real objects, eye contact, blinks, and spring motion for ears, scarf, coat and hair.

## The realistic world
[`real/kit.py`](../13_scripts/real/kit.py) replaced the first, painted look:
- **Mountains:** elevation data of the Jungfrau and Lauterbrunnen area.
- **Snow and rock:** scans mapped in real metres. Snow only lies where the slope would hold it.
- **Forests:** scanned firs, below the tree line and off the cliffs, with snow on upward-facing branches.
- **Aurora:** many thin glowing sheets seen edge-on, which is close to how it is built in the sky.

## The crash
A first version of the simulation exploded: the ice was centred on the world origin, so the train started inside it, and stiff couplings added energy. Placing the ice correctly, letting the couplings break and releasing each car in turn fixed it.

From the moment engine and tender touch the ice, buoyancy, drag and the nose-down dive are written by hand.

## Sound
- **Score:** written in code and played by a small synthesized orchestra. It stretches to fit the picture, so changing a shot's length re-times the music.
- **Effects:** synthesized first, then layered with generated recordings for the big moments.
- **Voices:** [`voice.py`](../13_scripts/sound/voice.py) places each line, adds the right room, and turns music and effects down while somebody speaks.
- **Mouths:** [`jaws.py`](../13_scripts/film/jaws.py) reads how far every mouth is open in every frame. Lines were moved to match. In two scenes the jaw follows the loudness of the recording.

## What it cost
- The first full 1080p pass took about 9 hours 20 minutes, including tests in between.
- Shots with powder snow took up to 38 s a frame. The transformation took 6.
- Five agents working in parallel at the start used up a usage limit in about 75 minutes, twice. The rest was done by one agent.

## Running it yourself
1. Install Blender 5.2, Python 3.10+ with `numpy`, `scipy` and `Pillow`, and ffmpeg. Set `BLENDER` to your Blender program if it is not in the default Windows folder. `run.py` is written for Windows.
2. Download the assets in the [credits](CREDITS_AND_LICENSES.md) into `downloads/`. [`ph_get.py`](../13_scripts/ph_get.py) fetches the Poly Haven ones and [`real/dem.py`](../13_scripts/real/dem.py) fetches the terrain.
3. Build the libraries with the `build_*.py` files in `rail`, `peaks`, `deep`, `sky` and `chars`.
4. Render and cut with the two commands at the top.

Expect to fix paths and versions. This is working production code that was never packaged as a tool.
