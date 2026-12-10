"""PT3B.3: two isolated Linux adaptive recording workers and serial parity."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import zipfile
from unittest.mock import patch

import adaptive_recording as r
import headless_recording as h
import supervisor

SERIAL_SHA = "766edd89d63ccfbe394473a6a73b3b82cb8950148f7d6af2556b5e6dcb1ed08c"
VIDEOS = {"short-A": "b6f88b6b25579acd412d5fd468ab275af0f9d1f76b4e7f84f68d6d5292142af5",
          "late-A": "512267cc7bf90c27af1b951e1435b96bb9d9d98c8c162bf2c1e8eb8a0b44949b"}
CASES = tuple(r.CASES)
BATCH_WALL = 900
BARRIER_WALL = 45

def atomic(path, obj):
    tmp = path.with_suffix(".tmp")
    h.write_json(tmp, obj)
    os.replace(tmp, path)

def read(path):
    return json.loads(path.read_text())

def member(z, case, name):
    paths = [n for n in z.namelist() if case in Path(n).parts and Path(n).name == name]
    h.require(len(paths) == 1, "expected one serial member: " + case + "/" + name)
    return z.read(paths[0])

def serial_reference(serial, evidence):
    h.require(h.file_sha(serial) == SERIAL_SHA, "wrong PT3B.2 serial packet")
    refs = {}
    with zipfile.ZipFile(serial) as z, zipfile.ZipFile(evidence) as e:
        names = z.namelist()
        h.require(len(names) == len(set(names)) == 339 and z.testzip() is None,
                  "serial packet integrity")
        for case, (count, pngs, markers, handoff) in r.CASES.items():
            get = lambda n: member(z, case, n)
            prefix, steps, checkpoints = r.baseline(e, case)
            for name in r.PARITY:
                h.require(get(name) == e.read(prefix + name), "serial baseline differs: " + case + "/" + name)
            rep = json.loads(get("report.json"))
            h.require(rep["screenshots"] == checkpoints and len(checkpoints) == pngs, "serial checkpoints")
            for name, digest in checkpoints.items():
                h.require(h.sha(get(name)) == digest, "serial checkpoint payload")
            for n in e.namelist():
                if n.startswith(prefix) and n.endswith(".ready"):
                    h.require(get(Path(n).name) == e.read(n), "serial ready marker")
            result = json.loads(get("recording-report.json"))
            h.require(result["status"] == "ADAPTIVE_HEADLESS_RECORDING_VALID"
                      and result["case"] == case and result["native_executed"] is True
                      and result["frames"] == count and result["native_pngs"] == count + 1
                      and result["baseline_pngs"] == pngs and result["markers"] == markers
                      and result["handoff"] == handoff and result["adaptive_trace_parity"] is True
                      and result["video_sha256"] == VIDEOS[case], "serial recording verdict")
            h.require(h.sha(get("gameplay.mp4")) == VIDEOS[case], "serial MP4 digest")
            h.inspect_video(json.loads(get("video-probe.json")), count)
            index = json.loads(get("video-frame-index.json"))
            r.check_index(index, steps, checkpoints, count)
            refs[case] = index
    return refs

def preflight(evidence, parent, industry, packet, serial, output):
    output.mkdir(parents=True, exist_ok=False)
    prior = r.preflight(evidence, parent, industry, packet, output / "parent")
    refs = serial_reference(serial, evidence)
    h.require(refs["short-A"]["sha256"] == r.b1_index(packet, evidence), "serial short full-frame mismatch")
    result = {"status": "PARALLEL_RECORDING_PREFLIGHT_VALID", "native_executed": False,
              "serial_sha256": SERIAL_SHA, "parent_status": prior["status"],
              "frame_counts": {case: len(index["sha256"]) for case, index in refs.items()}}
    h.write_json(output / "preflight.json", result)
    return result

def cpu_plan(allowed):
    cpus = sorted(set(allowed))
    h.require(len(cpus) >= 2, "at least two available logical CPUs required")
    width = 2 if len(cpus) >= 6 else 1
    return {case: cpus[i*width:(i+1)*width] for i, case in enumerate(CASES)}

def proc_identity(pid):
    try:
        # /proc stat comm may contain spaces or parentheses.
        raw = Path("/proc") / str(pid) / "stat"
        f = raw.read_text().rsplit(")", 1)[1].split()
        return {"pid": pid, "state": f[0], "ppid": int(f[1]),
                "pgrp": int(f[2]), "session": int(f[3]), "start_ticks": int(f[19])}
    except (OSError, ValueError, IndexError):
        return None

def live_native(identity, worker_pid):
    current = proc_identity(identity["pid"])
    return (current is not None and current["state"] not in ("Z", "X", "x")
            and current["start_ticks"] == identity["start_ticks"]
            and current["ppid"] == worker_pid
            and current["pgrp"] == current["session"] == current["pid"])

def wait_barrier(control, case):
    atomic(control / (case + "-ready.json"), {"worker_pid": os.getpid()})
    deadline = time.monotonic() + BARRIER_WALL
    while not all((control / (c + "-ready.json")).is_file() for c in CASES):
        h.require(time.monotonic() < deadline, "native start barrier timeout")
        time.sleep(.01)

def supervised(control, case, original, *args, **kwargs):
    wait_barrier(control, case)
    popen = subprocess.Popen
    launches = []
    def tracked(*a, **kw):
        child = popen(*a, **kw)
        # supervisor launches exactly one runner in its own session.
        identity = proc_identity(child.pid)
        launches.append(identity)
        if identity is not None:
            atomic(control / (case + "-native.json"),
                   {"worker_pid": os.getpid(), "identity": identity,
                    "observed_ns": time.monotonic_ns()})
        return child
    start = time.monotonic_ns()
    with patch.object(supervisor.subprocess, "Popen", new=tracked):
        result = original(*args, **kwargs)
    end = time.monotonic_ns()
    h.require(len(launches) == 1 and launches[0] is not None, "native launch identity missing")
    atomic(control / (case + "-interval.json"),
           {"worker_pid": os.getpid(), "native_pid": launches[0]["pid"],
            "start_ns": start, "end_ns": end, "reaped": result["reaped"],
            "status": result["status"], "returncode": result["returncode"]})
    return result

def worker(evidence, parent, industry, packet, serial, runner, rom, validation, root, case, cpus):
    root = root.resolve()
    control = root / "control"
    h.require(control.is_dir(), "worker requires initialized batch")
    os.sched_setaffinity(0, set(cpus))
    os.nice(5)
    atomic(control / (case + "-worker.json"), {"worker_pid": os.getpid(),
           "cpus": sorted(os.sched_getaffinity(0)), "nice": os.nice(0),
           "display_variables_absent": "DISPLAY" not in os.environ and "WAYLAND_DISPLAY" not in os.environ})
    original = supervisor.supervise
    with patch.object(supervisor, "supervise", new=lambda *a, **kw: supervised(control, case, original, *a, **kw)):
        result = r.record(evidence, parent, industry, packet, runner, rom, validation, root / "native", case)
    refs = serial_reference(serial, evidence)
    run = r.native_dir(root / "native", case)
    h.require(read(run / "video-frame-index.json") == refs[case], "parallel full-frame divergence: " + case)
    result = {"case": case, "status": "PARALLEL_LANE_MATCHED",
              "serial_full_frame_parity": True, "serial_video_sha256": VIDEOS[case],
              "parallel_video_sha256": result["video_sha256"],
              "mp4_byte_identical": result["video_sha256"] == VIDEOS[case]}
    atomic(control / (case + "-result.json"), result)
    return result

def overlap_sample(control, workers):
    observed = {}
    for case in CASES:
        path = control / (case + "-native.json")
        if not path.is_file():
            return None
        info = read(path)
        if info["worker_pid"] != workers[case] or not live_native(info["identity"], workers[case]):
            return None
        observed[case] = info["identity"]
    # Both are checked again in reverse order to reduce a sequential sampling race.
    for case in reversed(CASES):
        if not live_native(observed[case], workers[case]):
            return None
    return {"observed_ns": time.monotonic_ns(), "native": observed}

def batch_overlap(receipt):
    workers = receipt["workers"]
    h.require(set(workers) == set(CASES) and len(set(workers.values())) == 2, "worker identities")
    intervals = receipt["intervals"]
    h.require(set(intervals) == set(CASES), "native intervals")
    sample = receipt["overlap_sample"]
    h.require(isinstance(sample, dict), "no simultaneous live native process observation")
    identities = sample["native"]
    h.require(set(identities) == set(CASES) and len({i["pid"] for i in identities.values()}) == 2,
              "native identities")
    for case in CASES:
        i, d = identities[case], intervals[case]
        h.require(i["ppid"] == d["worker_pid"] == workers[case] and i["pid"] == d["native_pid"]
                  and i["pid"] == i["pgrp"] == i["session"] and i["state"] not in ("Z", "X", "x")
                  and d["reaped"] is True and d["status"] == "EXITED" and d["returncode"] == 0,
                  "native ownership/cleanup")
        h.require(d["start_ns"] <= sample["observed_ns"] <= d["end_ns"], "sample outside native interval")
    overlap = min(d["end_ns"] for d in intervals.values()) - max(d["start_ns"] for d in intervals.values())
    h.require(overlap > 0, "native supervision intervals did not overlap")
    return overlap

def terminate_owned(procs, control):
    # Native children are separate sessions; only signal known live identities.
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for case, p in procs.items():
            path = control / (case + "-native.json")
            if path.is_file():
                info = read(path)
                if info["worker_pid"] == p.pid and live_native(info["identity"], p.pid):
                    try: os.killpg(info["identity"]["pid"], sig)
                    except ProcessLookupError: pass
            if p.poll() is None:
                try: os.killpg(p.pid, sig)
                except ProcessLookupError: pass
        if sig == signal.SIGTERM:
            time.sleep(2)
    for p in procs.values():
        try: p.wait(timeout=3)
        except subprocess.TimeoutExpired: pass

def batch(evidence, parent, industry, packet, serial, runner, rom, validation, root):
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=False)
    control = root / "control"
    control.mkdir()
    h.require(sys.platform.startswith("linux"), "Linux /proc and affinity required")
    h.require(shutil.disk_usage(root).free >= 6 * 1024**3, "need at least 6 GiB free for two lanes")
    plan = cpu_plan(os.sched_getaffinity(0))
    preflight(evidence, parent, industry, packet, serial, root / "preflight")
    runner, rom, validation, _, _, _, runtime = r.runtime(runner, rom, validation, root)
    h.write_json(control / "runtime.json", runtime)
    common = []
    for name, path in (("evidence", evidence), ("parent", parent), ("industry", industry),
                       ("packet", packet), ("serial", serial), ("runner", runner),
                       ("rom", rom), ("validation", validation), ("root", root)):
        common += ["--" + name, str(path.resolve())]
    env = dict(os.environ)
    for name in ("DISPLAY", "WAYLAND_DISPLAY"):
        env.pop(name, None)
    procs, logs, sample = {}, {}, None
    started = time.monotonic_ns()
    try:
        for case in CASES:
            logs[case] = (control / (case + "-stdout.txt")).open("wb")
            procs[case] = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "worker",
                *common, "--case", case, "--cpus", ",".join(map(str, plan[case]))],
                env=env, stdin=subprocess.DEVNULL, stdout=logs[case], stderr=subprocess.STDOUT,
                start_new_session=True)
        ids = {case: p.pid for case, p in procs.items()}
        deadline = time.monotonic() + BATCH_WALL
        while any(p.poll() is None for p in procs.values()):
            if sample is None:
                sample = overlap_sample(control, ids)
                if sample is not None:
                    atomic(control / "overlap-sample.json", sample)
            h.require(time.monotonic() < deadline, "parallel batch wall timeout")
            time.sleep(.01)
    except BaseException:
        terminate_owned(procs, control)
        raise
    finally:
        for f in logs.values():
            f.close()
    exits = {case: p.returncode for case, p in procs.items()}
    receipt = {"workers": ids, "cpu_plan": plan, "exit_codes": exits, "overlap_sample": sample,
               "elapsed_seconds": (time.monotonic_ns() - started) / 1e9,
               "intervals": {case: read(control / (case + "-interval.json")) for case in CASES
                             if (control / (case + "-interval.json")).is_file()}}
    atomic(control / "batch.json", receipt)
    h.require(all(x == 0 for x in exits.values()), "worker failed; preserve both logs")
    batch_overlap(receipt)
    h.require(h.file_sha(rom) == r.a.s.ROM_SHA, "source ROM changed")
    return verify(evidence, parent, industry, packet, serial, root)

def verify(evidence, parent, industry, packet, serial, root):
    control = root / "control"
    receipt = read(control / "batch.json")
    h.require(receipt["exit_codes"] == dict.fromkeys(CASES, 0), "batch exits")
    overlap = batch_overlap(receipt)
    plan = receipt["cpu_plan"]
    h.require(set(plan) == set(CASES) and all(1 <= len(v) <= 2 for v in plan.values())
              and not set(plan[CASES[0]]) & set(plan[CASES[1]]), "CPU allocation")
    prior = r.verify(evidence, parent, industry, packet, root / "native")
    h.require(prior["status"] == "ADAPTIVE_RECORDING_VARIATION_MATCHED", "adaptive verifier")
    refs = serial_reference(serial, evidence)
    results = []
    for case in CASES:
        worker_info = read(control / (case + "-worker.json"))
        h.require(worker_info["worker_pid"] == receipt["workers"][case]
                  and worker_info["cpus"] == plan[case] and worker_info["nice"] >= 5
                  and worker_info["display_variables_absent"] is True, "worker environment")
        run = r.native_dir(root / "native", case)
        h.require(read(run / "video-frame-index.json") == refs[case], "serial frame parity")
        result = read(control / (case + "-result.json"))
        digest = h.file_sha(run / "gameplay.mp4")
        h.require(result == {"case":case, "status":"PARALLEL_LANE_MATCHED",
            "serial_full_frame_parity":True, "serial_video_sha256":VIDEOS[case],
            "parallel_video_sha256":digest, "mp4_byte_identical":digest == VIDEOS[case]}, "lane receipt")
        results.append(result)
    return {"status":"PARALLEL_ADAPTIVE_RECORDING_MATCHED", "native_executed":True,
            "workers":2, "observed_simultaneous_native_processes":True,
            "native_supervision_overlap_seconds":overlap / 1e9,
            "batch_elapsed_seconds":receipt["elapsed_seconds"], "runs":results,
            "scope":"two Linux workers; full serial frame and adaptive trace parity; no speedup threshold"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    for mode in ("preflight", "batch", "verify", "worker"):
        s = sub.add_parser(mode)
        for name in ("evidence", "parent", "industry", "packet", "serial"):
            s.add_argument("--" + name, type=Path, required=True)
        s.add_argument("--output" if mode == "preflight" else "--root", type=Path, required=True)
        if mode in ("batch", "worker"):
            for name in ("runner", "rom", "validation"):
                s.add_argument("--" + name, type=Path, required=True)
        if mode == "worker":
            s.add_argument("--case", choices=CASES, required=True)
            s.add_argument("--cpus", type=lambda x: [int(v) for v in x.split(",")], required=True)
    args = vars(p.parse_args())
    mode = args.pop("mode")
    try:
        result = {"preflight":preflight, "batch":batch, "verify":verify, "worker":worker}[mode](**args)
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError,
            StopIteration, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print("REFUSED:", exc)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
