# Asset credits

## Default car model — `models/vanta_ai.glb`
- Original design: concept render generated for this project (red unbranded mid-engine supercar, no real-world brand likeness).
- 3D shape: generated from that single image with **Tencent Hunyuan3D-2** (shape model, hosted Hugging Face Space `tencent/Hunyuan3D-2`, 2026-12-05). Raw output preview: `assets/screens/ai-raw-hunyuan3d.png`.
  - License: *Tencent Hunyuan 3D 2.0 Community License Agreement* (https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE).
    Commercial use is permitted (royalty-free; a separate license from Tencent is required above 1M monthly active users).
    **Territory restriction:** the license does not apply in the European Union, United Kingdom and South Korea, and outputs may not be
    used, distributed or displayed there. Outputs may not be used to train/improve other AI models. Only the generated mesh ships
    (no model weights).
- Cleanup, orientation/scale, decimation (~88k tris), wheel separation (wheel_FL/FR/RL/RR, hub origins), material zoning
  (Paint/Smoke/Carbon/Matte/lights) and the rebuilt rear fascia were done in Blender 4.2 with `blender/ai/*.py`.
- Texture: none (the hosted texture stage was unavailable); materials are assigned per zone, so the paint is tintable by shop skins.

## Fallback car — `models/vanta_gt.glb`
- Fully original, modelled procedurally in Blender by this project (`blender/car.py`, `blender/export.py`). No third-party assets.

## Procedural car (last fallback, in `index.html`)
- Fully original three.js geometry.
