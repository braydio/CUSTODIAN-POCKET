# CUSTODIAN: Outpost — 3D-authored structure artwork

## Owner direction
Following RC32, the long-term visual target is for structure artwork to present with the dimensionality of the Operator. Adopt pre-rendered 3D assets as the proposed production pipeline, while retaining the native GBA sprite renderer and top-down gameplay. This is a roadmap decision, not a claim that the artwork has already been converted.

## Production requirements
- Maintain editable 3D masters (Blender and/or GLB), materials, provenance, and reproducible render/export scripts.
- Inspect and match the Operator's actual camera, projection, scale, lighting, palette and grounding before fixing numerical render settings.
- Render buildings with coherent roof/wall depth, silhouettes, restrained industrial materials and faction accents; prioritize readability at 240x160.
- Keep collision and construction footprints authoritative. Export anchors, ground contact and optional upper occlusion layers; avoid invisible collision or artwork implying inaccessible walkable space.
- Use offline-rendered idle, working, unpowered and damaged states where useful. Animation follows simulation state, not decorative activity disconnected from gameplay.
- Quantize and pack outputs into the existing GBA asset format; verify transparency, palette, ROM/RAM budget, draw cost, sprite overlap and native emulator performance.
- Preserve source and generated assets in version control or a documented retrievable artifact store. Do not discard masters after rasterization.

## Proposed rollout
1. RC33: establish a reusable render/export contract; pilot the assembly plant, warehouse and workshop, subject to actual baseline inspection and acceptance.
2. Convert the barracks, observation tower and bunker; validate footprints, occlusion and operational animations.
3. Convert civilian production, power and storage buildings, then the remaining structures, vehicles, enemy facilities and wrecks as separate asset families.
4. Complete visual consistency and native performance acceptance before declaring the migration finished.

Keep existing RC32 gameplay functional throughout. Exact camera parameters, model dimensions, palette and frame counts are TBD until verified against the actual Operator assets. No runtime 3D engine is required or proposed.