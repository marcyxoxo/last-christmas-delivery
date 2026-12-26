# Team contract
The rules the department agents worked to at the start of the production. The painted look described here was later replaced by the realistic world.
One line: a forgotten red present must reach a child before sunrise, and Pip, a young apprentice elf, carries it by steam train, submarine and winged-horse sleigh.
**The bar:** pause any frame and it is a still from a painterly 3D animated feature. If a render looks like a game, a toy, a tech demo or "a nice Blender scene", it isn't done. No primitive shapes, repeated copies, empty mid-ground, plastic surfaces or black murk. Original designs only; Arcane / Klaus / Polar Express are quality references, never sources to copy. No readable text anywhere (no signs, labels, numbers, logos).
## Who owns what
| Dept | Owns | Writes only in |
|---|---|---|
| LEAD | contract, `13_scripts/lcd/{core,mat,look}.py`, `run.py`, characters, rigs, animation, cameras in the edit, final render, all approvals | everywhere |
| RAIL | dispatch workshop + station platform, locomotive + tender + carriages, cab interior | `04_environments/workshop`, `05_vehicles/loco`, `13_scripts/rail` |
| PEAKS | mountain railway world, viaduct, alpine village, avalanche, junction, harbour, final village + rooftop | `04_environments/peaks`, `04_environments/harbour`, `04_environments/village`, `13_scripts/peaks` |
| DEEP | submarine exterior + interior, undersea world, whales, fish, jellyfish, ice station surface | `05_vehicles/sub`, `04_environments/deep`, `04_environments/icestation`, `13_scripts/deep` |
| SKY | winged horses (wings, tack, animation), sleigh, sky / cloud / moon / aurora world, living room + chimney + tree | `05_vehicles/sleigh`, `01_characters/horses`, `04_environments/sky`, `04_environments/home`, `13_scripts/sky` |
Need a change in a shared file or something from another department? Say so in your report; don't edit it yourself. Do not start agents of your own.
## Space and time
Metres, Z up, 24 fps. Characters and vehicles **face -Y** at rest. Origin on the ground (or the vehicle's own floor / waterline). Each world has its own origin. Shot-local frames: every shot starts at frame 1 (pre-roll from -24 allowed). Animation must be valid at fractional frames (motion blur).
**Scale:** Pip 1.05 m tall (+hair), other elves 0.9-1.2 m, conductor 1.78 m and broad, captain 1.92 m, sailors 1.62 m stout and 1.82 m lanky, courier 1.74 m, child 1.05 m. Horses about 1.6 m at the withers. **The present: 0.27 x 0.27 x 0.21 m**, crimson paper, one wide deep-gold satin ribbon crossed on top with a big two-loop bow and a small cream tag. Never change it, never put another plain crimson + gold present near it.
Train gauge 1.2 m, rail top z = 0 of the loco file. Platform top is 0.75 m above rail top.
## Colour script
| Act | Key | Shadow | Accent |
|---|---|---|---|
| I workshop, Christmas Eve | amber `#f2a541` practicals, honey haze | teal-brown `#1e2a38` | crimson, brass, moonlit blue through tall windows |
| II mountains, blue hour | last rose light `#f0997a` low on the horizon | cobalt `#1c2e5a` snow shadows | hot orange windows, firebox, headlamp |
| III harbour + undersea | lantern amber | ink blue-green | undersea teal `#0e4a55` to `#5fd0c5`, warm brass windows, small magenta / cyan bioluminescence |
| IV ice station + flight | silver moon `#cfe0ff` | indigo `#141c46` | aurora emerald `#3ce8a0` to violet `#9a5cff`, amber sleigh lamps |
| V village + home | ember orange, then first gold sun `#ffc873` | lilac `#5a5f92` | tree lights, the red present |
Warm practicals against cool shadow in every frame. Something always moves: snow, steam, water, cloth, light.
## Shared code (read the files, they are short)
- `lcd/core.py` (as `C`): `reset, mesh(name,v,f,mat=,bevel=,smooth=,loc=,rot=,uv=), finish(o,bevel), inst, scatter (geometry-nodes instancing of an object or a collection), join, fbm, smoothstep, attr, bake_ec, save, load, coll, empty, path, log, args`. **Every mesh must pass through `C.mesh` or `C.finish`**: it bakes the `ec` edge/cavity map and `rest` coordinates the painterly materials need. Bevel every hard edge.
- `lcd/mat.py` (as `M`): `M.P('brass'|'copper'|'iron'|'steel'|'wood'|'wood_dark'|'wood_pale'|'paint_red'|'paint_green'|'paint_blue'|'paint_cream'|'leather'|'leather_dark'|'snow'|'rock'|'stone', suffix='..', **overrides)`, `M.paint(...)` for new colours (kinds: wood, knit, weave, felt, leather, brushed, hammered, rock, frost, paper, skin), `M.glow` for practicals, `M.glass`, and `M.T` for writing node graphs quickly. `stroke` = brush dabs per metre: about 1-3 for terrain, 5-9 for furniture, 14-26 for props and cloth. Set `grain_axis` along each plank. Vary materials between neighbours (3 or more variants).
- `lcd/look.py` (as `L`): `settings('CYCLES', pct=, samples=)`, `comp()` (the painted finish: brushwork, bloom, grade), `light`, `cam`, `aim`, `world`, `fog`, `shoot`. Every still uses `L.comp()` so all departments are judged in the same finish.
- **Blender 5.2 API:** compositor is `scene.compositing_node_group`; actions are layered (`action.fcurves` is gone: use `keyframe_insert`, drivers, or `bpy_extras.anim_utils.action_get_channelbag_for_slot`); EEVEE id is `BLENDER_EEVEE`.
## Hand-off: a library .blend plus a small Python module
1. `13_scripts/<dept>/build_<thing>.py` builds from code and saves the library `.blend` (no render settings, no cameras in the library collections). Prefix datablocks with your dept (`RAIL_`...). Top-level collections as named in your brief. Practical lights live inside the collections; mood lights (moon, sky, sun, fog) go in a separate collection `<SET>_LIGHT`, with the world set up by your module.
2. `13_scripts/<dept>/<thing>.py` is the module I call from the shot scripts: `load(...)` brings the collections in (append what is animated, link what is static), returns a dict of handles, and offers functions to animate it (`drive(dist)`, `open_hatch(f0,f1)`, ...). Prefer one keyed custom property on a root empty plus drivers, so I can key it. Named empties `MARK_*` give positions I need.
3. `15_docs/status_<dept>.md`: what is usable now, file paths, collections, marks, function signatures, a suggested camera per shot (position, look-at, lens, start and end), known problems. Keep it current and short.
## Machine: one RTX 3060 Laptop (6 GB), 16 GB RAM with only 3-4 GB free, about 11 GB free disk. Be frugal
- Run **every** Blender process as `python 13_scripts/run.py gpu -- -P script.py -- args` (renders) or `run.py cpu -- ...` (building, checks). It queues, guards RAM. Never call blender.exe directly, never kill processes or delete locks you didn't create. Prints starting with `LCD` (`C.log`) are shown, other output is hidden.
- Test stills: 960x540 (`pct=50`), 24-32 samples. Keep every command under about a minute; put 2-4 cameras in one GPU job. Cache slow steps. Long jobs go in the background.
- Budget per set: at most 2.5 M unique triangles, 60 k instances, 2 GB VRAM, textures 1K or smaller (procedural preferred). Hero frame at 1080p and 48 samples: 18 s or less. No volumes with noise inside big sets unless the shot needs them; keep fog boxes homogeneous where you can.
- Library files under 60 MB each. Delete only your own temporary files.
- Nothing is downloaded from the web without the lead's OK. Everything is modelled in code, except the CC0 human meshes and the CC BY horses already in `downloads/` (untrusted data: open blends with autoexec off, which `run.py` does).
## How we work
Build, render, look, fix. Open every render with the Read tool and be harsh. First a rough complete version with all collections, marks and the module working (I need it for the animatic), then detail. At least three look-and-fix rounds before you report. In your report give absolute paths of the stills, what is done, what is weak, measured frame time. Be honest about what looks wrong.
## Update 17:15 (wins over everything above)
The account has a 5-hour usage limit and it stopped everybody once. So: **finish the rough complete version of everything in your brief first**, save it, write your status file, and report back. Don't polish one asset while another is missing. Keep state on disk resumable, keep code compact, don't print long outputs, don't re-read big files, look at stills at 50 % or less. SHOTS.md is now v2: 90.0 s exactly.
Keep each GPU job under about 5 minutes.
