**English** | [中文](README.zh-CN.md)

# Girls' Last Tour Tiered City

A procedural Blender model of the multi-tier city from *Girls' Last Tour* (少女终末旅行) by Tsukumizu, built entirely from Python scripts.

The goal is not a frame-by-frame replica. It is a city that *could have existed*: it roughly follows the main story's journey, most districts are simple or repeated buildings, and the places tied to key scenes of the manga and anime are modeled in more detail. The repository rebuilds exactly the model used for the demo video *阶层都市* (Tiered City).

- Demo video: [*阶层都市* on Bilibili](https://www.bilibili.com/video/BV12Up56LEo6/)
- Prebuilt model (`city_render.blend`): see [Releases](../../releases)

> Unofficial fan work. Not affiliated with the original author, publisher or anime staff. See [NOTICE.md](NOTICE.md).

## Requirements

- **Blender 4.5 or newer.** The boolean operations use the MANIFOLD solver, which does not exist in older versions.
- Optional, for the 2D maps only: Python 3 with `matplotlib` (`pip install -r requirements.txt`).
- 8 GB of RAM is enough.

## Quick start

Run everything from `city_model/`. Outputs go to `build/` at the repository root (ignored by git).

```bash
B=/path/to/blender      # macOS: /Applications/Blender.app/Contents/MacOS/Blender
cd city_model

# 1. Build the city  ->  ../build/city_greybox_v2.blend
$B -b -P build_city_v2.py

# 2. Export the clean scene used for rendering  ->  ../build/city_render.blend
#    (helper collections such as route markers and reserve boxes are hidden; geometry is unchanged)
$B -b -P make_render_blend.py -- ../build/city_greybox_v2.blend ../build/city_render.blend
```

The build is deterministic: every random generator uses a fixed seed, so the same code produces the same city. The build log prints a `LAYOUT FINGERPRINT` line you can compare between runs. A full build takes about 5 minutes on an ordinary laptop.

You can also run `build_city_v2.py` from Blender's Scripting workspace (open the file, then Run Script).

This repository contains the model only. The camera shots, materials, lighting and editing of the demo video are not included.

### 2D plan and section maps (optional)

```bash
pip install -r requirements.txt
python3 plan_maps.py          # -> ../build/maps/
```

### Validation (optional)

```bash
$B -b -P qa_check.py -- ../build/city_greybox_v2.blend ../build/qa    # intersections and floating parts
```

## Repository layout

```
city_model/
├─ build_city_v2.py       main build script: reads the spec, generates the .blend
├─ city_spec_v2.json      the city's design data: tiers, outlines, zones, chapter locations,
│                         route, connections, drainage, cameras …
├─ glt_geom.py            geometry primitives (boxes, beams, cylinders, scaffolds, spirals …)
├─ glt_detail.py          building types, pillars, slab edges, pipes
├─ scenes/                detailed key scenes; the build runs them in file-name order
├─ make_render_blend.py   exports the clean render scene
├─ qa_check.py, qa_graph.py   validation: intersections and floating-part detection
├─ plan_maps.py           2D plan and section maps
├─ make_font.py, fonts/   label font (subset of Noto Sans CJK, regenerated only if labels change)
```

Code comments and Blender object / collection names are in Chinese. Some scripts look up objects by name, so renaming objects can break later steps.

## License

- Code: **GPL-3.0-or-later** ([LICENSE](LICENSE)), required because the scripts use Blender's Python API.
- City design data, docs, and any model, render or video made from this repository: **CC BY-NC 4.0** ([LICENSE-ASSETS.txt](LICENSE-ASSETS.txt)).
- **Attribution is required in all cases.** Please credit *“Girls' Last Tour Tiered City by Zixuan Qin”* with a link to this repository. Details in [NOTICE.md](NOTICE.md).
- The author's own published videos (such as the demo video) are **all rights reserved: do not repost them without permission.** Sharing a link to the original is welcome.

## Contact

For permission to repost, commercial use, or other questions:

- Bilibili private message: UID 94633706 (https://space.bilibili.com/94633706)
- Email: zixuanqin@yahoo.com

## Use of AI

Developed with the help of AI models: Claude Opus 5.5 (Anthropic) and ChatGPT 6 Astra (OpenAI). The author directed the design, reviewed the results and made the final decisions.

## Status

This project is finished, and I do not plan to maintain it. Issues and pull requests are welcome, but I may not reply.
