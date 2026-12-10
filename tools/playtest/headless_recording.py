"""PT3B.1: fixed-schedule display-free recording, gated on PT3A.8 lineage."""
import argparse
import hashlib
import io
import json
import os
from fractions import Fraction
from pathlib import Path
import shutil
import subprocess
import zipfile

from PIL import Image
import pt1
import adaptive_extractor_industry as a
from ingest_run import protocol
from supervisor import supervise

EVIDENCE_SHA = "c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874"
CORE_SHA = "816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83"
FIXTURE_SHA = "0a185d5f0b3bfd813c0d73c831c610766b2900b8f187a02df9a643c735b3bb5d"
RATE = "262144/4389"
LANES = ("short-A", "short-B", "late-A", "late-B")
FRAMES = 3600
PREFIX = "lanes/short-A/captures/"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def file_sha(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")

def replace_once(text, old, new):
    require(text.count(old) == 1, "recording hook anchor mismatch")
    return text.replace(old, new, 1)

def recording_engine(engine):
    engine = replace_once(engine, '    screenshot("000_initial")\n',
        '    screenshot("000_initial")\n    screenshot("video/frame_00000")\n')
    return replace_once(engine, "        if offset==s.frames then\n",
        '        screenshot(string.format("video/frame_%05d",total))\n'
        '        if offset==s.frames then\n')

def archive_check(path):
    require(file_sha(path) == EVIDENCE_SHA, "wrong superseding PT3A.8 archive")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == 636 and z.testzip() is None, "invalid archive")
        index = {}
        for line in z.read("SHA256SUMS.txt").decode().splitlines():
            h, n = line.split("  ", 1)
            require(n not in index, "duplicate indexed path")
            index[n] = h
        require(set(index) == set(names) - {"SHA256SUMS.txt"}, "archive index mismatch")
        require(all(sha(z.read(n)) == h for n, h in index.items()), "archive payload mismatch")

def lineage(evidence, parent, industry, output):
    archive_check(evidence)
    output.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(evidence) as z:
        seeds = {}
        for lane in LANES:
            prefix = "lanes/" + lane + "/captures/"
            dest = output / lane / "pt3a8-archive" / "pt1-archive"
            dest.mkdir(parents=True)
            for n in z.namelist():
                if not n.startswith(prefix):
                    continue
                leaf = n[len(prefix):]
                require(leaf and Path(leaf).name == leaf and leaf not in (".", ".."), "unsafe member")
                require(Path(leaf).suffix in (".json", ".csv", ".txt", ".png", ".ready"), "unexpected member")
                (dest / leaf).write_bytes(z.read(n))
            candidates = [n for n in z.namelist() if n.startswith("lanes/" + lane + "/")
                          and n.endswith("/seed.json")]
            require(len(candidates) == 1, "missing or duplicate original seed: " + lane)
            seed = z.read(candidates[0])
            ref = a.reference(parent, industry, lane.split("-")[0])
            require(json.loads(seed) == ref["steps"][:5], "original seed differs: " + lane)
            seeds[lane] = sha(seed)
        fixture = a.fixture(parent, industry)
        fixture_bytes = (json.dumps(fixture, indent=2, sort_keys=True) + "\n").encode()
        require(sha(fixture_bytes) == FIXTURE_SHA and fixture_bytes == z.read("gates/fixture.json")
                == z.read("gates/fixture-repeat.json"), "canonical fixture reconstruction differs")
        verdict = a.verify(parent, industry, output)
        require(verdict == json.loads(z.read("verification/combined-verifier.json")),
                "canonical native verifier reconstruction differs")
        require(verdict["status"] == "ADAPTIVE_EXTRACTOR_INDUSTRY_VARIATION_MATCHED",
                "canonical verifier refused")
    receipt = {"status": "PT3A8_LINEAGE_VERIFIED", "archive_sha256": EVIDENCE_SHA,
               "fixture_sha256": FIXTURE_SHA, "seed_sha256": seeds, "verdict": verdict}
    write_json(output / "closure.json", receipt)
    return receipt

def png_hash(path):
    b = path.read_bytes()
    require(0 < len(b) <= 512 * 1024, "PNG size outside bounds")
    with Image.open(io.BytesIO(b)) as im:
        im.load()
        require(im.size == (240, 160) and im.format == "PNG", "invalid native frame")
    return sha(b)

def frame_index(run, steps, checkpoints):
    count = sum(s["frames"] for s in steps)
    directory = run / "video"
    names = ["frame_%05d.png" % i for i in range(count + 1)]
    require(set(x.name for x in directory.iterdir()) == set(names), "missing or extra video frames")
    hashes = [png_hash(directory / n) for n in names]
    require(hashes[0] == checkpoints["000_initial.png"], "frame zero differs")
    f = 0
    for i, s in enumerate(steps, 1):
        f += s["frames"]
        require(hashes[f] == checkpoints["%03d_%s.png" % (i, s["label"])],
                "video checkpoint mismatch at frame " + str(f))
    return hashes

def inspect_video(probe, count):
    streams = probe["streams"]
    require(len(streams) == 1, "unexpected audio or additional stream")
    s = streams[0]
    require(s["codec_name"] == "h264" and (s["width"], s["height"]) == (480, 320),
            "unexpected video format")
    require(int(s["nb_read_frames"]) == count and Fraction(s["avg_frame_rate"]) == Fraction(RATE),
            "video frame count/rate mismatch")

def run_checked(argv, cwd, env, timeout):
    return subprocess.run([str(x) for x in argv], cwd=cwd, env=env, check=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout, text=True).stdout

def record(evidence, parent, industry, runner, rom, validation, output):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    lineage(evidence, parent, industry, output / "lineage")
    require(shutil.disk_usage(output).free >= 3 * 1024 ** 3, "need at least 3 GiB free")
    runner, rom, validation = (p.resolve(strict=True) for p in (runner, rom, validation))
    for path, expected in ((runner, a.s.RUNNER_SHA), (rom, a.s.ROM_SHA), (validation, a.s.VALIDATION_SHA)):
        require(file_sha(path) == expected, "runtime fingerprint mismatch: " + path.name)
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    require(ffmpeg and ffprobe, "ffmpeg and ffprobe required")
    ffmpeg, ffprobe = Path(ffmpeg).resolve(), Path(ffprobe).resolve()
    with zipfile.ZipFile(evidence) as z:
        scenario = output / "scenario.json"
        scenario.write_bytes(z.read(PREFIX + "final-scenario.json"))
        expected_inputs = z.read(PREFIX + "inputs.csv")
        checkpoints = json.loads(z.read(PREFIX + "report.json"))["screenshots"]
    run = pt1.prepare(rom, validation, scenario, output / "native")
    m = json.loads((run / "manifest.json").read_text())
    require(sum(s["frames"] for s in m["steps"]) == FRAMES, "wrong baseline schedule")
    (run / "video").mkdir()
    config, engine = (run / "run.lua").read_text().split("\n", 1)
    require(sha(engine.encode()) == m["engine_sha256"], "base replay engine mismatch")
    new_engine = recording_engine(engine)
    m["base_engine_sha256"] = m["engine_sha256"]
    m["engine_sha256"] = sha(new_engine.encode())
    m["video_capture"] = {"first": 0, "last": FRAMES, "rate": RATE, "format": "native PNG"}
    write_json(run / "manifest.json", m)
    (run / "run.lua").write_text(config + "\n" + new_engine)
    dirs = {k: run / ".runtime" / v for k, v in
        {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data",
         "XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():
        p.mkdir(mode=0o700, parents=True)
    env = {"PATH": os.defpath, "LC_ALL": "C", **{k:str(v) for k,v in dirs.items()}}
    require(run_checked([runner, "--version"], run, env, 10).strip() == a.VERSION,
            "runner version mismatch")
    ldd = run_checked(["ldd", runner], run, env, 10)
    linked = [line.split("=>", 1)[1].strip().split()[0] for line in ldd.splitlines()
              if "libmgba.so" in line and "=>" in line]
    require(len(linked) == 1 and file_sha(Path(linked[0]).resolve(strict=True)) == CORE_SHA,
            "linked mGBA mismatch")
    versions = {p.name: run_checked([p, "-version"], run, env, 10).splitlines()[0]
                for p in (ffmpeg, ffprobe)}
    encoders = run_checked([ffmpeg, "-hide_banner", "-encoders"], run, env, 10)
    require("libx264" in encoders, "libx264 encoder required")
    write_json(run / "recording-environment.json", {"runner": a.VERSION,
        "runner_sha256": a.s.RUNNER_SHA, "linked_core_sha256": CORE_SHA,
        "display_variables_inherited": False, "ffmpeg_versions": versions,
        "ffmpeg_sha256": file_sha(ffmpeg), "ffprobe_sha256": file_sha(ffprobe)})
    proc = supervise([str(runner), m["rom"], str(a.s.BOOT), str(FRAMES)], run, env,
                     boot=a.s.BOOT, budget=FRAMES, wall=180, stall=20)
    write_json(run / "process.json", proc)
    protocol(proc, a.s.BOOT, FRAMES)
    report = pt1.report(run)
    require(not report["errors"] and report["screenshots"] == checkpoints,
            "baseline checkpoint divergence")
    require((run / "inputs.csv").read_bytes() == expected_inputs, "baseline input divergence")
    hashes = frame_index(run, m["steps"], checkpoints)
    write_json(run / "video-frame-index.json", {"first": 0, "last": FRAMES, "sha256": hashes})
    video = run / "gameplay.mp4"
    run_checked([ffmpeg, "-nostdin", "-v", "error", "-n", "-framerate", RATE,
                 "-start_number", "1", "-i", "video/frame_%05d.png", "-frames:v", str(FRAMES),
                 "-vf", "scale=480:320:flags=neighbor", "-c:v", "libx264", "-crf", "18",
                 "-pix_fmt", "yuv420p", "-video_track_timescale", "262144",
                 "-movflags", "+faststart", video.name], run, env, 180)
    probe = json.loads(run_checked([ffprobe, "-v", "error", "-count_frames", "-show_streams",
                                   "-of", "json", video.name], run, env, 180))
    inspect_video(probe, FRAMES)
    run_checked([ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", video.name,
                 "-f", "null", "-"], run, env, 180)
    write_json(run / "video-probe.json", probe)
    require(file_sha(rom) == a.s.ROM_SHA, "source ROM changed")
    result = {"status": "HEADLESS_RECORDING_VALID", "native_executed": True,
              "frames": FRAMES, "native_pngs": FRAMES + 1, "baseline_pngs": len(checkpoints),
              "input_and_checkpoint_parity": True, "video_sha256": file_sha(video),
              "rate": RATE, "dimensions": [480, 320], "audio": False,
              "scope": "fixed short-A schedule; visual/input parity, not a new adaptive telemetry run"}
    write_json(run / "recording-report.json", result)
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    for mode in ("lineage", "record"):
        s = sub.add_parser(mode)
        for name in ("evidence", "parent", "industry", "output"):
            s.add_argument("--" + name, type=Path, required=True)
        if mode == "record":
            for name in ("runner", "rom", "validation"):
                s.add_argument("--" + name, type=Path, required=True)
    args = vars(p.parse_args())
    mode = args.pop("mode")
    try:
        result = (lineage if mode == "lineage" else record)(**args)
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError,
            StopIteration, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print("REFUSED:", exc)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
