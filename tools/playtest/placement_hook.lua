-- PT2C.5 fixed storage objective. No arbitrary command masks.
local decision, progress = 0, 0
local commands = {"RIGHT","SELECT","LEFT","LEFT","PLACE","STOP"}
local function next_command(name)
    emu:setKeys(0)
    decision=decision+1
    assert(decision<=6,"decision budget exhausted")
    local stem=string.format("decision-%02d",decision)
    local f=assert(io.open(Cfg.out.."/"..stem..".tmp","w"))
    assert(f:write(tostring(total)," ",name,"\n"));assert(f:close())
    assert(os.rename(Cfg.out.."/"..stem..".tmp",Cfg.out.."/"..stem..".ready"))
    local pipe=assert(io.open(Cfg.out.."/decision.fifo","r"))
    local line=pipe:read("*l");pipe:close()
    local seq,cmd=(line or ""):match("^(%d+) ([A-Z]+)$")
    assert(tonumber(seq)==decision,"wrong decision sequence")
    if cmd=="ABORT" then finish("ERROR","placement observation refused");return end
    assert(cmd==commands[progress+1],"unexpected command order")
    progress=progress+1
    if cmd=="STOP" then finish("REPLAY_COMPLETE","interactive placement stopped");return end
    local mask,hold,release,label
    if cmd=="RIGHT" then mask,hold,release,label=16,18,30,"right"
    elseif cmd=="SELECT" then mask,hold,release,label=1,18,30,"a"
    elseif cmd=="LEFT" then mask,hold,release,label=32,6,18,"left"
    elseif cmd=="PLACE" then mask,hold,release,label=1,18,90,"place"
    else error("unsupported command") end
    local stem=string.format("policy_%02d_",decision)
    table.insert(Cfg.steps,{label=stem..label,frames=hold,mask=mask})
    table.insert(Cfg.steps,{label=stem.."release",frames=release,mask=0})
end
