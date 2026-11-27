# RC21.2 — Foundations & Roads

- Foundations were optional walkable decoration costing 1 stone; building demolition leaves a foundation. No refund on removal.
- All 16 cardinal connection variants for foundations and a separate road surface; road connects into adjacent pads at the same height. Road costs 1 stone. Place via Select > Structures > Road; remove via confirmed removal tool. No changes to terrain or elevation.
- Natural/foundation/road walk: 4/5/5 px per simulation tick; sprint: 8/9/10. Dodge stays unchanged. Road traversal reduces courier delay by 2 ticks (minimum 1), without changing charge per tile. Pathfinding remains shortest permitted path, not travel-time weighted.
- Save format v18 permits road building ID 43 and selection 27 without additional serialized arrays. Prior saves migrate. No new persistent RAM arrays.
- Focused surface suite and RC21.1 collision and RC21 Warden suites passed. No native mGBA or full inherited suite result established. See FIELD_MANUAL.md for the cumulative guide.
