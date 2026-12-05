# Asset credits

## Default car model — `models/vanta_trellis.glb`
- Original design: concept renders generated for this project (red unbranded mid-engine supercar; front 3/4, side and rear 3/4 views). No real-world brand likeness.
- 3D mesh + texture: generated from those images with **Microsoft TRELLIS** (multi-image mode) via the Hugging Face Space
  `trellis-community/TRELLIS` (2026-12-05). TRELLIS code and model are released under the **MIT License**
  (https://github.com/microsoft/TRELLIS/blob/main/LICENSE); no territorial or usage restrictions on generated outputs.
  Raw output preview: `assets/screens/ai-raw-trellis.png`.
- Cleanup in Blender 4.2 by this project (`blender/ai/stageT.py`, `stageS.py`, `stageBT.py`, `smoothT.py`, `expT.py`): orientation/scale, X-symmetrize, smoothing, smudge cleanup,
  spike/shard removal, subdivision + decimation (~90k tris), wheel separation (wheel_FL/FR/RL/RR), LED tail bar, Draco + WebP export.

## Fallback car — `models/vanta_gt.glb`
- Fully original, modelled procedurally in Blender by this project (`blender/car.py`, `blender/export.py`). No third-party assets.

## Procedural car (last fallback, in `index.html`)
- Fully original three.js geometry.
