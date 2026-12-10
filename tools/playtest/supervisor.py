"""PT1.2B.2A: bounded POSIX supervision of a trusted native runner.

Only increasing, phase-valid frame heartbeats count as progress. Log chatter
does not reset the watchdog. Signals target the new process group, never an
existing emulator. This is process supervision, not an OS security sandbox.
"""
import math
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import threading
import time

PROGRESS = re.compile(rb"PT1_PROGRESS (boot|replay) ([0-9]{1,6})")

def supervise(argv, cwd, env, *, boot, budget, wall=180.0, stall=10.0,
              grace=2.0, cap=65536, cancel_after=None, suspend_after=None):
    if os.name!="posix":
        raise ValueError("POSIX process groups required")
    if not all(math.isfinite(v) and v>0 for v in (wall,stall,grace)) or cap<1:
        raise ValueError("invalid supervisor limits")
    start=time.monotonic()
    last=start
    buf=bytearray()
    pending=bytearray()
    protocol_log=bytearray()
    protocol_cap=128*1024
    read_fd,write_fd=os.pipe()
    child_env={**env,"PT1_PROTOCOL_FD":str(write_fd)}
    phase=None
    frame=None
    count=0
    cleanup=False
    reason=None
    signals=[]
    stop_at=None
    kill_at=None
    cancelled=False
    suspended=False
    old={}
    def request_cancel(signum, unused):
        nonlocal cancelled
        cancelled=True
    # Avoid raising inside Popen or pipe reads; the monitor handles cancellation.
    if threading.current_thread() is threading.main_thread():
        for sig in (signal.SIGINT,signal.SIGTERM):
            old[sig]=signal.signal(sig,request_cancel)
    p=None
    def send(sig):
        try:
            os.killpg(p.pid,sig)
            signals.append(signal.Signals(sig).name)
        except ProcessLookupError:
            pass
    def stop(why):
        nonlocal reason,stop_at
        if reason is None:
            reason=why
            stop_at=time.monotonic()
            send(signal.SIGTERM)
    def line(raw):
        nonlocal phase,frame,count,last,cleanup,suspended
        raw=raw.rstrip(b"\r")
        if raw==b"PT1_CLEANUP complete":
            if cleanup:
                stop("PROTOCOL_ERROR")
            cleanup=True
            return
        if cleanup:
            stop("PROTOCOL_ERROR")
            return
        match=PROGRESS.fullmatch(raw)
        if not match:
            stop("PROTOCOL_ERROR")
            return
        q=match[1].decode()
        n=int(match[2])
        limit=boot if q=="boot" else budget
        valid=(n<=limit and (
            (phase is None and q=="boot" and n==0) or
            (q==phase and 0<n-frame<=30) or
            (phase=="boot" and frame==boot and q=="replay" and n==0)))
        if not valid:
            stop("PROTOCOL_ERROR")
            return
        phase,frame=q,n
        count+=1
        last=time.monotonic()
        if cancel_after is not None and q=="replay" and n>=cancel_after:
            stop("CANCEL_REQUESTED")
        if suspend_after is not None and q=="replay" and n>=suspend_after and not suspended and reason is None:
            suspended=True
            send(signal.SIGSTOP)
    try:
        try:
            p=subprocess.Popen(argv,cwd=cwd,env=child_env,stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                               pass_fds=(write_fd,),start_new_session=True)
        except OSError as exc:
            return {"status":"START_ERROR","returncode":None,"output":str(exc),
                    "reaped":True,"heartbeat_count":0,"last_progress":None,
                    "cleanup_marker":False,"signals":[],"protocol_output":"","protocol_version":2}
        finally:
            os.close(write_fd)
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ,"log")
            sel.register(read_fd,selectors.EVENT_READ,"protocol")
            while True:
                now=time.monotonic()
                if cancelled:
                    stop("CANCEL_REQUESTED")
                if reason is None:
                    if now-start>=wall:
                        stop("WALL_TIMEOUT")
                    elif now-last>=stall:
                        stop("STALL_TIMEOUT")
                if stop_at is not None and kill_at is None and now-stop_at>=grace:
                    send(signal.SIGKILL)
                    kill_at=now
                if kill_at is not None and now-kill_at>=2.0:
                    break
                if not sel.get_map():
                    if p.poll() is not None:
                        break
                    time.sleep(0.02)
                    continue
                for key,_ in sel.select(0.05):
                    data=os.read(key.fd,4096)
                    if not data:
                        sel.unregister(key.fileobj)
                        if key.data=="protocol" and pending:
                            stop("PROTOCOL_ERROR")
                            pending.clear()
                        continue
                    if key.data=="log":
                        room=cap-len(buf)
                        buf.extend(data[:room])
                        if len(data)>room:
                            stop("OUTPUT_LIMIT")
                        continue
                    room=protocol_cap-len(protocol_log)
                    protocol_log.extend(data[:room])
                    if len(data)>room:
                        stop("PROTOCOL_ERROR")
                        pending.clear()
                        continue
                    pending.extend(data)
                    while b"\n" in pending:
                        raw,_,rest=pending.partition(b"\n")
                        pending=bytearray(rest)
                        line(raw)
                    if len(pending)>64:
                        stop("PROTOCOL_ERROR")
                        pending.clear()
    except KeyboardInterrupt:
        if p is not None:
            stop("CANCEL_REQUESTED")
    finally:
        if p is not None:
            # On unexpected exceptions or an undrained pipe, avoid leaving the
            # trusted runner alive. A group that deliberately escapes is out of scope.
            if p.poll() is None:
                send(signal.SIGKILL)
                try:
                    p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
            p.stdout.close()
        os.close(read_fd)
        for sig,handler in old.items():
            signal.signal(sig,handler)
    return {"status":reason or "EXITED","returncode":p.returncode,
            "elapsed_seconds":round(time.monotonic()-start,3),
            "output":buf.decode("utf-8",errors="replace"),
            "protocol_version":2,"protocol_output":protocol_log.decode("utf-8",errors="replace"),
            "heartbeat_count":count,
            "last_progress":None if phase is None else {"phase":phase,"frames":frame},
            "cleanup_marker":cleanup,"signals":signals,"reaped":p.returncode is not None}
