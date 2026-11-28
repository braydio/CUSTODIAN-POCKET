# CUSTODIAN: Outpost — ART-S01 Military Industry master models, v1

Three original procedural hard-surface GLB 2.0 models ready for import and visual review. No external textures or buffers. PBR materials, beveled geometry, individual named mechanical pieces with local center pivots. Generated in Python, not Meshy. The preview board is rendered from the same geometry using VTK lighting, not from Scene Composer.

## Import
Import each GLB as its own asset at scale 1, rotation 0, ground position Y=0 in a standard Y-up glTF/Three.js scene. Model root origin is ground center. Width and depth exactly 2 logical units; front is +Z. If a renderer uses Z-up, apply its normal glTF import conversion. Disable auto normalization/centering if it would alter scale or ground anchor. Start with orthographic views, same camera and lighting for all assets; align the square world grid and actual Operator first. Suggested provisional view direction from (3.1,4.3,4.5) toward (0,0.6,0) in Y-up; do not assume that is the final GBA camera. At native scale verify that the footprint maps to 32x32 px; upper projection may need a separate layer rather than clipping/squashing the building. Export transparent 512x512 master captures, recording camera matrices/zoom and lighting. Use same camera across states.

## Model notes
- S01-001: open-looking fabrication bay, dual production rails, overhead bridge and lifting tool, recessed input ports, cooling plant and exhaust stacks.
- S01-002: twin armored magazines, blast shutters, physical crate stock (four crates visible in this partial-stock master), loading rollers, transfer bridge and ventilation.
- S01-003: workshop pit, vehicle lift rails, articulated mechanical repair arm, charging cabinet and hose, cooling fan and tool bench.
- Mesh names beginning MOVING identify suggested mechanical parts. Parts are separate but not rigged or animation-clipped; articulation/grouping is future work. Geometry is editable through GLB import or generator. Crates are individual mesh components rather than pre-grouped stock states. Service/assembly bays remain non-enterable in RC32 gameplay; appearance does not change collision.

## Reproduction
`python generate.py` with numpy and trimesh (versions in model-validation.json). Optional `--preview` adds VTK and Pillow. Geometry is generated algorithmically; exact binary reproducibility across dependency versions not established. The included GLBs are the authoritative delivered snapshots; SHA-256 in validation. No textures, animated states, damaged variants, GBA palette conversions or renderer integration have been accepted yet. GLB header, embedded buffers, normals, reload and bounds verified. Custom Scene Composer import and actual capture review pending. Keep all three asset scale values identical.

Next: review assembly pilot and the other two masters in Scene Composer, calibrate camera/lighting against Operator, then approve the sprite export and proceed to F01 / RC33 industrialization. The earlier gameplay roadmap is unchanged.
