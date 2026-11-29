# ART-QA-01 — Fixed-scale sprite quality pilot

For CUSTODIAN: Outpost GBA. Start with existing ART-S05 v1 (unchanged models). The pilot compares only lighting and downsampling at fixed scale. It does not alter gameplay, geometry, collision or existing captures.

Install Python dependencies in a virtual environment: `python -m pip install numpy pillow`.

From the Scene Composer backend project root, with ART-S05 and ART-QA-01 extracted as siblings:

```bash
python ART-QA-01/qa.py prepare ART-S05 ART-S05-QA
python ART-S05-QA/baseline/capture.py production --prefix ART-S05-QA/baseline --out ART-S05-QA/evidence/baseline
python ART-S05-QA/contrast/capture.py production --prefix ART-S05-QA/contrast --out ART-S05-QA/evidence/contrast
python ART-QA-01/qa.py compare ART-S05-QA ART-S05-QA/results
```

Reuse the running local service. If the project root differs, adjust --prefix to the actual path relative to that root. Both output directories must be new. The inherited capture client defaults to port 8766, with --port available. Ten serial production captures: relay and stronghold power pairs and active carrier, each baseline vs contrast. Contrast changes only sun 2.4→1.6, ambient .10→.07, key 420→300, fill 110→70. Rim and practical lights unchanged. Same exact geometry, camera and scale. Do not edit assets or scenes during captures. No actual v2.4 render execution was tested here.

Review results/comparison.png and comparison-dark.png at 100% zoom, then individual 240x160 previews. Four columns: baseline BOX, baseline Lanczos, contrast BOX, contrast Lanczos. 512→64 pixel canvas, 16px per world unit, provisional ground anchor (32,36). Existing packed RC32 Operator at its original size. Offline paving background. No HUD or native draw ordering; no runtime acceptance. Each candidate has RGBA, palette-preview and indexed PNGs, plus bright/dark viewports using the same indices. `metrics.json` reports alpha bounds, opaque pixel count, color count, mean absolute RGB palette error, and power-state silhouette overlap and changed pixel fraction. No automatic visual ranking; inspect actual readability and comfort. Palette uses nearest RGB distance in the RC32 brightest-base phase (phase 0), excludes transparent index 0, zero-valued unused slots and 224+ UI/reserved slots. Existing day/night palette table used for bright/dark previews. This is not an approved packer or an assertion that every chosen palette slot is safe in the current gameplay branch. Re-extract the palette against the gameplay thread's actual target release before handoff. No dithering by default. Alpha threshold 128; compare both filters for thin edges and halos. If crimson cannot survive the current palette, coordinate a reserved palette allocation with the gameplay thread instead of silently changing the global palette.

Validation: prepare generated 10 production and 10 review manifests; compare completed 20 candidate combinations using local transparent geometry previews as fixtures (same image reused for both variants/states deliberately, not real Cycles evidence); 8 power-state fixture comparisons returned equal masks and no changed colors. Real production captures and acceptance remain pending.
