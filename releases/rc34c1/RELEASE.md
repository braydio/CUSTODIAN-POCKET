# RC34C.1 — Outpost Command

Focused UX-07 usability release based on exact RC34C source. No changes to economy, combat, movement, world or save encoding.

- Start opens an eight-tile command grid: Industry, Logistics, Military, World, Operator, Journal, Save world and Settings. Six task categories plus Settings have 21 direct entries, with plain-language descriptions. Reach all existing management views without cycling unrelated tabs. Previous within-screen shortcuts still work.
- B returns to the preceding screen and retains the category/task and prior panel/tab; Start resumes directly from ordinary command screens. Root L quick-saves; root R opens Start Here. Category R opens relevant guide topics. Seven concise in-game guide topics replace the three old help pages. Confirmation dialogs retain explicit A/B confirmation/cancellation. B at root resumes. Save operation still blocks input while pending.
- Updated ambiguous terminology and footer hints on selected legacy views; centralized version label used in title, regional overview and tactical command. Existing local context, construction and screen-specific operations retained. Older UI screens remain largely intact; advanced features are not hidden behind unlock-based filtering yet.
- Save v36 unchanged (navigation state is transient). The GBA cartridge header revision remains 36; display version RC34C.1. Existing RC34C saves can load without a schema change.

Validation: focused physical input navigation across all task destinations, nested backtracking, guide pages, direct resume, save/load and frozen simulation. RC34C regression test adapted to use new Journal path and release label. See validation JSON for actual run results. Native mGBA/Pizza Boy and human usability remain pending. Next feature release: RC34D territorial counteroffensives; additional legacy view simplification and progressive discoverability remain UX-07 follow-up.

ROM SHA-256: `a7102ac02198bb9f20e34752a8bd80d0280f3a85e15810a06652c89332497316`. Source archive SHA-256: `13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a`. Standalone source and ROM supplied in chat. Repository delta requires exact RC34C archive.
