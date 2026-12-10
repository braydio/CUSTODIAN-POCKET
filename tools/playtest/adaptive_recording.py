"""PT3B.2: capture the live adaptive session without sampling telemetry twice."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import zipfile
from unittest.mock import patch

import adaptive_extractor_industry as a
import headless_recording as h

B1_SHA = "9b5d7d19d7fcc4d159546e96bb15a8d21302d6c9b973d42ff25e6974d427762e"
B1_VIDEO_SHA = "b6f88b6b25579acd412d5fd468ab275af0f9d1f76b4e7f84f68d6d5292142af5"
CASES = {"short-A": (3600, 93, 49, 942), "late-A": (3648, 90, 46, 990)}
PARITY = ("inputs.csv", "telemetry.csv", "tiles.csv", "telemetry-report.json",
          "tile-report.json", "events.json", "decisions.json", "final-scenario.json",
          "adaptive-extractor-industry-report.json")

def adaptive_engine(engine):
    # screenshot(name) is a telemetry/tile wrapper. Do not call it again.
    engine = h.replace_once(engine, '    screenshot("000_initial")\n',
        '    screenshot("000_initial")\n'
        '    emu:screenshot(Cfg.out.."/video/frame_00000.png")\n')
    return h.replace_once(engine, "        if offset==s.frames then\n",
        '        emu:screenshot(Cfg.out..string.format("/video/frame_%05d.png",total))\n'
        '        if offset==s.frames then\n')

def instrument(original, run, manifest, timing):
    original(run, manifest, timing)
    config, engine = (run / "run.lua").read_text().split("\n", 1)
    h.require(h.sha(engine.encode()) == manifest["engine_sha256"], "adaptive engine mismatch")
    h.require(manifest["interactive_transport"] == 10, "wrong transport")
    (run / "video").mkdir()
    new = adaptive_engine(engine)
    manifest["recording_parent_engine_sha256"] = manifest["engine_sha256"]
    manifest["engine_sha256"] = h.sha(new.encode())
    manifest["video_capture"] = {"first": 0, "last": "terminal_frame", "rate": h.RATE,
                                 "format": "native PNG", "telemetry_wrapper_bypassed": True}
    (run / "run.lua").write_text(config + "\n" + new)
    h.write_json(run / "manifest.json", manifest)

def unique(z, name):
    paths = [n for n in z.namelist() if Path(n).name == name]
    h.require(len(paths) == 1, "expected exactly one archive member: " + name)
    return z.read(paths[0])

def check_index(index, steps, checkpoints, count):
    hashes = index["sha256"]
    h.require(index["first"] == 0 and index["last"] == count and len(hashes) == count + 1,
              "frame index length/range")
    h.require(all(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x) for x in hashes),
              "invalid frame hash")
    h.require(hashes[0] == checkpoints["000_initial.png"], "initial frame index mismatch")
    f = 0
    for i, s in enumerate(steps, 1):
        f += s["frames"]
        h.require(hashes[f] == checkpoints["%03d_%s.png" % (i, s["label"])],
                  "checkpoint index mismatch at frame " + str(f))
    h.require(f == count, "schedule length mismatch")
    return hashes

def baseline(z, case):
    prefix = "lanes/" + case + "/captures/"
    return prefix, json.loads(z.read(prefix + "final-scenario.json")), \
        json.loads(z.read(prefix + "report.json"))["screenshots"]

def b1_index(packet, evidence):
    h.require(h.file_sha(packet) == B1_SHA, "wrong PT3B.1 packet")
    with zipfile.ZipFile(packet) as z, zipfile.ZipFile(evidence) as e:
        names = z.namelist()
        h.require(len(names) == len(set(names)) == 113 and z.testzip() is None,
                  "invalid PT3B.1 archive")
        h.require(h.sha(unique(z, "gameplay.mp4")) == B1_VIDEO_SHA, "PT3B.1 MP4 hash")
        report = json.loads(unique(z, "recording-report.json"))
        h.require(report["status"] == "HEADLESS_RECORDING_VALID" and report["native_executed"] is True
                  and report["frames"] == 3600 and report["native_pngs"] == 3601
                  and report["baseline_pngs"] == 93 and report["input_and_checkpoint_parity"] is True
                  and report["video_sha256"] == B1_VIDEO_SHA, "PT3B.1 recording report")
        h.inspect_video(json.loads(unique(z, "video-probe.json")), 3600)
        index = json.loads(unique(z, "video-frame-index.json"))
        prefix, steps, checkpoints = baseline(e, "short-A")
        h.require(unique(z, "inputs.csv") == e.read(prefix + "inputs.csv"), "PT3B.1 input parity")
        return check_index(index, steps, checkpoints, 3600)

def preflight(evidence, parent, industry, packet, output):
    output.mkdir(parents=True, exist_ok=False)
    lineage = h.lineage(evidence, parent, industry, output / "lineage")
    hashes = b1_index(packet, evidence)
    result = {"status": "ADAPTIVE_RECORDING_PREFLIGHT_VALID", "native_executed": False,
              "lineage": lineage["status"], "packet_sha256": B1_SHA,
              "reference_video_sha256": B1_VIDEO_SHA, "reference_frame_hashes": len(hashes)}
    h.write_json(output / "preflight.json", result)
    return result

def runtime(runner, rom, validation, cwd):
    runner, rom, validation = (p.resolve(strict=True) for p in (runner, rom, validation))
    for p, expected in ((runner, a.s.RUNNER_SHA), (rom, a.s.ROM_SHA),
                        (validation, a.s.VALIDATION_SHA)):
        h.require(h.file_sha(p) == expected, "runtime fingerprint mismatch: " + p.name)
    env = {"PATH": os.defpath, "LC_ALL": "C"}
    h.require(h.run_checked([runner, "--version"], cwd, env, 10).strip() == a.VERSION,
              "runner version mismatch")
    linked = [line.split("=>", 1)[1].strip().split()[0] for line in
              h.run_checked(["ldd", runner], cwd, env, 10).splitlines()
              if "libmgba.so" in line and "=>" in line]
    h.require(len(linked) == 1 and h.file_sha(Path(linked[0]).resolve(strict=True)) == h.CORE_SHA,
              "linked core mismatch")
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    h.require(ffmpeg and ffprobe, "ffmpeg and ffprobe required")
    ffmpeg, ffprobe = Path(ffmpeg).resolve(), Path(ffprobe).resolve()
    h.require("libx264" in h.run_checked([ffmpeg, "-hide_banner", "-encoders"], cwd, env, 10),
              "libx264 required")
    receipt = {"runner": a.VERSION, "runner_sha256": a.s.RUNNER_SHA,
               "linked_core_sha256": h.CORE_SHA, "rom_sha256": a.s.ROM_SHA,
               "validation_sha256": a.s.VALIDATION_SHA, "display_variables_inherited": False,
               "encoders": {p.name: {"sha256": h.file_sha(p), "version":
                   h.run_checked([p, "-version"], cwd, env, 10).splitlines()[0]}
                   for p in (ffmpeg, ffprobe)}}
    return runner, rom, validation, ffmpeg, ffprobe, env, receipt

def compare_lane(run, evidence, case):
    count, pngs, markers, handoff = CASES[case]
    with zipfile.ZipFile(evidence) as z:
        prefix, steps, checkpoints = baseline(z, case)
        for name in PARITY:
            h.require((run / name).read_bytes() == z.read(prefix + name),
                      "baseline divergence: " + name)
        rep = json.loads((run / "report.json").read_text())
        h.require(rep["screenshots"] == checkpoints and len(checkpoints) == pngs,
                  "checkpoint parity")
        manifest = json.loads((run / "manifest.json").read_text())
        h.require(manifest["steps"] == a.s.normalized(steps), "schedule parity")
        names = sorted(n[len(prefix):] for n in z.namelist()
                       if n.startswith(prefix) and n.endswith(".ready"))
        h.require(len(names) == markers and sorted(p.name for p in run.glob("*.ready")) == names,
                  "decision marker set")
        for name in names:
            h.require((run / name).read_bytes() == z.read(prefix + name), "marker divergence: " + name)
        verdict = json.loads((run / "adaptive-extractor-industry-report.json").read_text())
        h.require(verdict["status"] == "ADAPTIVE_EXTRACTOR_INDUSTRY_VALID"
                  and verdict["final_frame"] == count and verdict["handoff_frame"] == handoff,
                  "native verdict mismatch")
    return manifest, checkpoints

def native_dir(root, case):
    runs = list((root / case).glob("pt3a8-*/pt1-*"))
    h.require(len(runs) == 1, "expected one native directory: " + case)
    return runs[0]

def video_check(run, ffmpeg, ffprobe, env, count):
    video = run / "gameplay.mp4"
    probe = json.loads(h.run_checked([ffprobe, "-v", "error", "-count_frames", "-show_streams",
                                     "-of", "json", video.name], run, env, 180))
    h.inspect_video(probe, count)
    h.run_checked([ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", video.name,
                   "-f", "null", "-"], run, env, 180)
    return probe

def record(evidence, parent, industry, packet, runner, rom, validation, root, case):
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    h.require(not (root / case).exists(), "lane already exists; no retry")
    h.require(shutil.disk_usage(root).free >= 3 * 1024 ** 3, "need 3 GiB free")
    preflight(evidence, parent, industry, packet, root / ("preflight-" + case))
    reference_hashes = b1_index(packet, evidence)
    runner, rom, validation, ffmpeg, ffprobe, env, receipt = runtime(runner, rom, validation, root)
    count, pngs, markers, handoff = CASES[case]
    original = a.install
    # Only install is scoped; native controller, watchdog and acceptance remain unmodified.
    with patch.object(a, "install", new=lambda run, m, timing: instrument(original, run, m, timing)):
        verdict = a.execute(runner, rom, validation, parent, industry, root / case, case.split("-")[0])
    h.require(verdict["status"] == "ADAPTIVE_EXTRACTOR_INDUSTRY_VALID", "adaptive execution refused")
    run = native_dir(root, case)
    h.write_json(run / "recording-environment.json", receipt)
    verified = a.verify(parent, industry, root, case)
    h.require(verified["status"] == "ADAPTIVE_EXTRACTOR_INDUSTRY_LANE_MATCHED", "lane verifier")
    h.write_json(run / "lane-verifier.json", verified)
    manifest, checkpoints = compare_lane(run, evidence, case)
    hashes = h.frame_index(run, manifest["steps"], checkpoints)
    if case == "short-A":
        h.require(hashes == reference_hashes, "full PT3B.1 fixed-replay frame divergence")
    h.write_json(run / "video-frame-index.json", {"first": 0, "last": count, "sha256": hashes})
    video = run / "gameplay.mp4"
    h.run_checked([ffmpeg, "-nostdin", "-v", "error", "-n", "-framerate", h.RATE,
                   "-start_number", "1", "-i", "video/frame_%05d.png", "-frames:v", str(count),
                   "-vf", "scale=480:320:flags=neighbor", "-c:v", "libx264", "-crf", "18",
                   "-pix_fmt", "yuv420p", "-video_track_timescale", "262144",
                   "-movflags", "+faststart", video.name], run, env, 180)
    h.write_json(run / "video-probe.json", video_check(run, ffmpeg, ffprobe, env, count))
    h.require(h.file_sha(rom) == a.s.ROM_SHA, "source ROM changed")
    result = {"status": "ADAPTIVE_HEADLESS_RECORDING_VALID", "case": case,
              "native_executed": True, "frames": count, "native_pngs": count + 1,
              "baseline_pngs": pngs, "markers": markers, "handoff": handoff,
              "adaptive_trace_parity": True, "fixed_replay_frame_parity": True if case == "short-A" else None,
              "video_sha256": h.file_sha(video), "rate": h.RATE, "dimensions": [480, 320],
              "audio": False}
    h.write_json(run / "recording-report.json", result)
    return result

def verify(evidence, parent, industry, packet, root):
    h.archive_check(evidence)
    reference_hashes = b1_index(packet, evidence)
    results = []
    for case, (count, pngs, markers, handoff) in CASES.items():
        run = native_dir(root, case)
        verified = a.verify(parent, industry, root, case)
        h.require(verified == json.loads((run / "lane-verifier.json").read_text()), "lane verifier changed")
        manifest, checkpoints = compare_lane(run, evidence, case)
        index = json.loads((run / "video-frame-index.json").read_text())
        hashes = check_index(index, manifest["steps"], checkpoints, count)
        h.require(hashes == h.frame_index(run, manifest["steps"], checkpoints), "raw frame index divergence")
        if case == "short-A":
            h.require(hashes == reference_hashes, "fixed replay full-frame divergence")
        report = json.loads((run / "recording-report.json").read_text())
        h.require(report["status"] == "ADAPTIVE_HEADLESS_RECORDING_VALID" and report["case"] == case
                  and report["frames"] == count and report["native_pngs"] == count + 1
                  and report["baseline_pngs"] == pngs and report["markers"] == markers
                  and report["handoff"] == handoff and report["adaptive_trace_parity"] is True
                  and report["fixed_replay_frame_parity"] is (True if case == "short-A" else None)
                  and report["video_sha256"] == h.file_sha(run / "gameplay.mp4"), "recording report mismatch")
        h.inspect_video(json.loads((run / "video-probe.json").read_text()), count)
        results.append(report)
    return {"status": "ADAPTIVE_RECORDING_VARIATION_MATCHED", "native_executed": True,
            "runs": results, "scope": "two timing variants; independent baseline parity, not parallel workers"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    for mode in ("preflight", "record", "verify"):
        s = sub.add_parser(mode)
        for name in ("evidence", "parent", "industry", "packet"):
            s.add_argument("--" + name, required=True, type=Path)
        s.add_argument("--output" if mode == "preflight" else "--root", required=True, type=Path)
        if mode == "record":
            s.add_argument("--case", choices=CASES, required=True)
            for name in ("runner", "rom", "validation"):
                s.add_argument("--" + name, required=True, type=Path)
    args = vars(p.parse_args())
    mode = args.pop("mode")
    try:
        result = {"preflight": preflight, "record": record, "verify": verify}[mode](**args)
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError,
            StopIteration, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print("REFUSED:", exc)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
