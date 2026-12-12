# RC40P — Reserve-aware forward night rearm

29th complete cartridge candidate. Intentional follow-up to RC40O: RC40O only permitted forward rearming when Night Reserve was OFF. RC40P permits a stocked, installed forward munitions workshop to rearm in either night policy only when projected battery energy still covers all enabled fixed loads for the remainder of the night. Night Reserve ON forecasts turrets, observation towers and logistics terminals; noncritical loads remain paused. Night Reserve OFF forecasts every enabled fixed consumer. The calculation accounts for previous reloads within the same allocation so one watt-tick of surplus cannot be spent twice. Existing field validity, manual-off/damage, proximity, physical crate, supply-route reserve, ammo cap and 30-tick cadence remain. Daytime service unchanged. No free ammo, additional charge/repair/fabrication power, raid changes, or save fields. Save format v51 unchanged.

## Qualification passed
- Eight focused reserve/rearm contracts: surplus Night Reserve reload; exact fixed-load budget blocks reload; same-tick multi-unit cap; Night Reserve OFF protects all enabled consumers; ordinary-mode surplus reload; physical crate reserve; daytime unchanged; v51 cold save/load preserves ammo and crate consumption.
- RC39B differential power suite: 320 allocation-state comparisons and 4,640 exact power report/budget comparisons.
- RC33D reconstructed suite: night reserve, power pause, maintenance, military jobs and v32 persistence.
- Python qualification harness compiles and runs; packed ARM build succeeds. Build verified 219 manifest entries and packed 216 frames (584,064 bytes).
- ROM is 16,777,216 bytes, GBA header checksum and revision 71 pass.
- Source ZIP CRC passes with 1,788 entries. Fresh extraction and independent `python build.py --packed` produced a byte-identical ROM.
- Google Drive metadata confirms both uploaded SHA-256 values exactly.

## Outstanding acceptance
No native mGBA session was run in this build environment. Owner should test the candidate with a disposable v51 save, specifically Night Reserve ON/OFF, critical-load priority, actual battery draw, crate decrement, ammo increase and multi-night survival. Full inherited 83-suite failure reconciliation, exact RC35F.1/RC36A serializer recovery, integrated natural combat reload/redeployment, feeder protection, physical carrier interdiction and uncontested territorial sovereignty remain open. RC40P is a development candidate, not final release acceptance. RC40M and all campaign saves remain untouched.

## Delivery
- [Complete ROM](https://drive.google.com/file/d/1wDqFPYrVbrBn_AWZCuHadvITjwvQbEbb/view) — 16,777,216 bytes — SHA-256 `d9654d38c58561f3c02d63e207bc7e4fd421f7d4030ad76f0a763a6b491662bb`
- [Complete source ZIP](https://drive.google.com/file/d/16B-9bYpQnmdybqTSLAfvdfywjk7b1gTI/view) — 54,476,475 bytes — SHA-256 `f4b2352e83ada4f8473721ce5665315b62c9016942d84c5aa253a111ee921acd`
- [SHA256SUMS](https://drive.google.com/file/d/1LT30Ly-_OC4HAMj4-XdQNod5OWzAimQy/view)
- [Transfer folder](https://drive.google.com/drive/folders/1yVctDSiMuzdXVhLw_4KlyKV97njfHTqB)

GitHub binary Release publication remains outstanding.
