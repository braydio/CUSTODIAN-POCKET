"""PT1.2A: bounded Linux runtime discovery; no ROM, save, or emulator replay."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import subprocess
import tempfile
import time

def capture(argv, cwd, env, timeout=8.0, cap=65536):
    """Trusted local executable, no shell, bounded combined stdout/stderr."""
    start = time.monotonic()
    buf = bytearray()
    reason = "EXITED"
    try:
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             start_new_session=True)
    except OSError as exc:
        return {"status":"START_ERROR","returncode":None,"output":str(exc)}
    try:
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout, selectors.EVENT_READ)
            eof = False
            while True:
                remaining = timeout - (time.monotonic()-start)
                if remaining <= 0:
                    reason = "TIMEOUT"
                    break
                if eof:
                    try:
                        p.wait(timeout=remaining)
                        break
                    except subprocess.TimeoutExpired:
                        reason = "TIMEOUT"
                        break
                if not sel.select(min(remaining,0.1)):
                    continue
                data = os.read(p.stdout.fileno(),4096)
                if not data:
                    eof = True
                    continue
                if len(buf)+len(data)>cap:
                    buf.extend(data[:cap-len(buf)])
                    reason = "OUTPUT_LIMIT"
                    break
                buf.extend(data)
    except KeyboardInterrupt:
        reason = "INTERRUPTED"
    finally:
        # Only the new process group created for this probe.
        if reason != "EXITED" or p.poll() is None:
            try:
                os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
        p.wait()
        p.stdout.close()
    return {"status":reason,"returncode":p.returncode,
            "elapsed_seconds":round(time.monotonic()-start,3),
            "output":buf.decode("utf-8",errors="replace")}

def probe(names):
    results=[]
    for name in names:
        found=shutil.which(name)
        if found is None:
            results.append({"requested":Path(name).name,"status":"NOT_FOUND"})
            continue
        exe=Path(found).resolve()
        with tempfile.TemporaryDirectory(prefix="pt1-probe-") as tmp:
            base=Path(tmp)
            dirs={k:base/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config",
                  "XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state",
                  "XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
            for d in dirs.values():
                d.mkdir(mode=0o700)
            env={"PATH":os.defpath,"LC_ALL":"C","QT_QPA_PLATFORM":"offscreen",
                 **{k:str(v) for k,v in dirs.items()}}
            # Deliberately omit DISPLAY, WAYLAND_DISPLAY, DBUS and inherited user config.
            flags={f:capture([str(exe),f],base,env) for f in ("--version","--help")}
        results.append({"requested":Path(name).name,"binary_name":exe.name,
                        "binary_sha256":hashlib.sha256(exe.read_bytes()).hexdigest(),
                        "status":"PROBED","queries":flags})
    return {"schema":1,"scope":"CLI capability probe only; no ROM loaded",
            "native_replay":"NOT_RUN","results":results}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("executables",nargs="*",default=["mgba","mgba-qt"])
    args=p.parse_args()
    print(json.dumps(probe(args.executables),indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
