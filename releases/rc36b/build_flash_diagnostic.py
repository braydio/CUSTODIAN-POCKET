#!/usr/bin/env python3
"""Run in a fresh extracted RC36B rc28 directory; diagnostic build only."""
from pathlib import Path
import subprocess, sys, hashlib
def replace(path,old,new):
    p=Path(path)
    s=p.read_text()
    assert s.count(old)==1,path
    p.write_text(s.replace(old,new))
replace("persistence.h","static u32 save_generation;","static u32 save_generation;\n/* Diagnostic-only: expose raw device ID without changing probe policy. */\nstatic unsigned flash_observed_id;")
replace("persistence.h","flash_command(0xf0);return id==0x1362||id==0x09c2;","flash_command(0xf0);flash_observed_id=id;return id==0x1362||id==0x09c2;")
replace("ui_rc4.h",'if(menu_message)ui_right(p,231,130,"Load failed",U_WARN);ui_footer(p,"D-pad select","A confirm");','if(menu_message)ui_right(p,231,130,"Load failed",U_WARN);{char id[5];const char *digits="0123456789ABCDEF";for(int j=0;j<4;j++)id[j]=digits[(flash_observed_id>>(12-4*j))&15];id[4]=0;ui_text(p,9,138,"DIAG ID",U_WARN);ui_text(p,48,138,id,U_TEXT);}ui_footer(p,"D-pad select","A confirm");')
subprocess.run([sys.executable,"build.py","--packed"],check=True)
digest=hashlib.sha256(Path("custodian.gba").read_bytes()).hexdigest()
print("Diagnostic ROM SHA256:",digest)
assert digest=="c378934dedf88034dfedc1179039043e138dcf10eef3103423839c8dda1870fc","Build differs from pinned diagnostic"
