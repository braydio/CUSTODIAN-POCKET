"""PT1.2B.2B: isolated cartridge flash fixtures, never import arbitrary saves."""
import json
from pathlib import Path
import re
import stat
import pt1

FLASH_SIZE=131072
CONTROL_ROM="0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085"
BLANK=b"\xff"*FLASH_SIZE
NAME="fixture.sav"

def read_fixture(path):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size!=FLASH_SIZE:
        raise ValueError("fixture must be a single-link regular 128 KiB file")
    data=path.read_bytes()
    if len(data)!=FLASH_SIZE:
        raise ValueError("fixture length changed during read")
    return data

def source_fixture(run):
    run=run.resolve(strict=True)
    if not re.fullmatch(r"pt1-[0-9a-f]{32}",run.name):
        raise ValueError("resume source must be a managed disposable PT1 run")
    manifest=json.loads((run/"manifest.json").read_text())
    report=json.loads((run/"runner-report.json").read_text())
    flash=report.get("flash_fixture") or {}
    if (manifest.get("rom_sha256")!=CONTROL_ROM or manifest.get("rom")!=run.name+".gba" or
        report.get("termination")!="COMPLETED" or report.get("status")!="REPLAY_EVIDENCE_COMPLETE" or
        not flash.get("ready") or not flash.get("valid_size") or
        report.get("gameplay_acceptance")!="NOT_ASSESSED"):
        raise ValueError("source must be a completed matching flash-fixture run")
    path=run/NAME
    data=read_fixture(path)
    if data==BLANK or pt1.sha(data)!=flash.get("final_sha256"):
        raise ValueError("source fixture blank or changed since report")
    return path,data

def prepare_fixture(run, manifest, resume_from=None):
    if manifest.get("rom_sha256")!=CONTROL_ROM:
        raise ValueError("flash fixture mode is limited to the pinned RC34C.3 control")
    source,data=(None,BLANK) if resume_from is None else source_fixture(resume_from)
    path=run/NAME
    with path.open("xb") as f:
        f.write(data)
    initial=pt1.sha(data)
    manifest["initial_save_sha256"]=initial
    manifest["flash_fixture"]={"mode":"blank" if source is None else "cold_copy",
                               "geometry":"FLASH1M","bytes":FLASH_SIZE}
    (run/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return path,source,initial

def inspect_fixture(path, source, initial, process):
    result={"ready":"PT1_FLASH1M ready" in process["output"].splitlines(),
            "initial_sha256":initial,"valid_size":False,"final_sha256":None,
            "changed":None,"source_unchanged":source is None}
    try:
        data=read_fixture(path)
        result.update(valid_size=True,final_sha256=pt1.sha(data),
                      changed=pt1.sha(data)!=initial,non_erased_bytes=sum(x!=255 for x in data))
    except (OSError,ValueError) as exc:
        result["error"]=str(exc)
    if source is not None:
        try:
            result["source_unchanged"]=pt1.sha(read_fixture(source))==initial
        except (OSError,ValueError):
            result["source_unchanged"]=False
    return result
