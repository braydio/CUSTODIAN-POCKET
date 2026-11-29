# Operator scale acceptance — mandatory for every 3D asset series

## ART-S01 v2 retrospective (RC32 baseline)
The actual supplied ART-S01 v2 production captures omit Operator calibration (explicitly noted in CAPTURE-REPORT.md). Tile scale passed, but earlier provisional modeling acceptance must not be interpreted as architectural scale approval.

A 2D composite was generated from the exact packed RC32 op_frames and palette in rc28/assets.h and the supplied unmodified 64x64 production PNGs. RC32 source archive SHA256 6ccb9bf91d60f15bd7c95a9c601d37e736b29e151a208330872b56da639d8783; capture archive SHA256 5f2d7f31c0b436f496cf6f39bb899e27b6182ed5918c42d3386eedb07db3cf4d. Operator idle direction S, zero-based frame 15; 52x52 canvas, ground pivot (26,43), visible bounds [16,13,37,43) = 21x30 px. All eight idle directions and 46 frames/direction yield visible heights 30–33 px.

| Asset | Native alpha bbox (threshold >127, half-open) | Visible width/height | Ratio to 30px Operator |
|---|---|---|---|
| Plant | [16,16,48,51] | 32x35 | 1.167 |
| Warehouse | [16,17,48,51] | 32x34 | 1.133 |
| Workshop | [16,18,48,51] | 32x33 | 1.100 |

Building pivot (32,36), 16px/tile. Pixel extent ratios are screen-space comparisons, not physical height ratios. Building ground footprint is still 2x2. These buildings read as compact machinery rather than full-scale industrial architecture. Scale review: changes recommended before native art acceptance. ART-S02 also requires this gate; do not approve based on footprint alone.

## Required pipeline
1. Freeze the target game's actual packed Operator animation and ground anchor, source hash and current tile density. Include representative front/side/back poses and the actual vehicle sprite for vehicle-related facilities when available. Do not substitute an unrelated human mesh.
2. In the Scene Composer review scene include a calibrated ground grid, asset and Operator reference. Prefer the exact approved Operator 3D master if obtainable; otherwise composite the packed game sprites at 1:1 native pixel density and correct ground anchor. A 2D composite does not prove matched 3D perspective.
3. Retain the camera (currently provisional orthographic 65 degree elevation, yaw 0), shared density and anchors; no automatic per-asset framing. Record physical/logical footprint, visible bounds, entry/portal dimensions, relative silhouette, scale and camera. Show front/behind/adjacent placement. Capture both native 1x and integer magnification.
4. Evaluate plausible door, roof, machinery and vehicle clearances, collision footprint and occlusion. Approve perceived scale separately from projection/density and palette checks. Keep one-tile machinery distinct from habitable buildings and large industrial facilities. Do not equate screen-space bbox height to physical height.
5. Compare existing 2x2 versions with proposed larger architectural prototypes (3x3 and 4x4) before choosing. This is a design study, not approved gameplay footprint change. Larger footprints require placement, cost, collision, ports, saves, rendering and migration changes. Do not silently resize sprites, shrink Operator or change existing collision.
6. Record operator-scale evidence and explicit review outcome before production/native integration. Verify runtime visibility/occlusion, day/night and palette at 240x160, and native mGBA separately.

No game or model code modified by this audit. Existing 2x2 masters remain useful as prototypes. 65-degree architecture camera and exact Operator 3D projection remain unconfirmed against an approved editable Operator master.
