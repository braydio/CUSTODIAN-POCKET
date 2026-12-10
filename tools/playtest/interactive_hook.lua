-- Runs only at a completed neutral step boundary in the disposable replay.
local decision = 0
local issued_right, issued_a, waits = false, false, 0
local function next_command(name)
    emu:setKeys(0)
    decision=decision+1
    assert(decision<=5,"decision budget exhausted")
    local stem=string.format("decision-%02d",decision)
    local f=assert(io.open(Cfg.out.."/"..stem..".tmp","w"))
    assert(f:write(tostring(total)," ",name,"\n"));assert(f:close())
    assert(os.rename(Cfg.out.."/"..stem..".tmp",Cfg.out.."/"..stem..".ready"))
    -- Blocking read: no emulator frames advance. External supervisor remains live.
    local pipe=assert(io.open(Cfg.out.."/decision.fifo","r"))
    local line=pipe:read("*l");pipe:close()
    local seq,cmd=(line or ""):match("^(%d+) ([A-Z]+)$")
    assert(tonumber(seq)==decision,"wrong decision sequence")
    if cmd=="STOP" then
        assert(issued_right and issued_a,"premature stop")
        finish("REPLAY_COMPLETE","interactive selection stopped");return
    end
    assert(decision<5,"no remaining decision budget")
    local label=string.format("policy_%02d_",decision)
    if cmd=="WAIT" then
        waits=waits+1;assert(waits<=2,"wait budget exhausted")
        table.insert(Cfg.steps,{label=label.."wait",frames=30,mask=0})
    else
        local mask
        if cmd=="RIGHT" and not issued_right and not issued_a then issued_right=true;mask=16
        elseif cmd=="A" and issued_right and not issued_a then issued_a=true;mask=1
        else error("unsupported or repeated command") end
        table.insert(Cfg.steps,{label=label..cmd:lower(),frames=18,mask=mask})
        table.insert(Cfg.steps,{label=label.."release",frames=30,mask=0})
    end
end
