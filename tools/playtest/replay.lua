-- PT1 replay engine; generated config is prepended by pt1.py.
-- Frame callbacks count completed emulator frames, not simulation ticks.
local Cfg = PT1_CONFIG
local file = nil
local frame_id, key_id, crash_id, reset_id, stop_id = nil,nil,nil,nil,nil
local finished = false
local step, offset, total = 1, 0, 0
local start_frame = nil
local function log(msg) console:log("PT1: "..msg) end
local function finish(status, detail)
    if finished then return end
    finished = true
    pcall(function() emu:setKeys(0) end)
    for _,id in pairs({frame_id,key_id,crash_id,reset_id,stop_id}) do
        pcall(function() callbacks:remove(id) end)
    end
    if file then file:close(); file=nil end
    local f = io.open(Cfg.out.."/result.txt","w")
    if f then f:write(status,"\n",tostring(total),"\n",detail,"\n");f:close() end
    log(status.." "..detail)
end
local function screenshot(name)
    emu:screenshot(Cfg.out.."/"..name..".png")
end
local function on_keys()
    if finished then return end
    local ok, err = pcall(function() emu:setKeys(Cfg.steps[step].mask) end)
    if not ok then finish("ERROR",tostring(err)) end
end
local function on_frame()
    if finished then return end
    local ok,err = pcall(function()
        local now = emu:currentFrame()
        -- The GBA end-of-frame callback can run before the counter advances.
        if start_frame == nil then start_frame = now end
        if now ~= start_frame + total then error("nonconsecutive emulator frame") end
        local s=Cfg.steps[step]
        total=total+1;offset=offset+1
        file:write(string.format("%d,%d,%d,%d,%s\n",total,now,s.mask,emu:getKeys(),s.label))
        -- Retain more of the trace on a watchdog kill; not a durability guarantee.
        if total%30==0 then file:flush() end
        if offset==s.frames then
            screenshot(string.format("%03d_%s",step,s.label))
            file:flush()
            step=step+1;offset=0
            if step>#Cfg.steps then finish("REPLAY_COMPLETE","visual review required");return end
        end
        emu:setKeys(Cfg.steps[step].mask)
    end)
    if not ok then finish("ERROR",tostring(err)) end
end
local ok,err=pcall(function()
    assert(emu and emu:platform()==0,"load the disposable GBA ROM first")
    local raw=emu:checksum(0)
    local hex=raw:gsub(".",function(c) return string.format("%02x",string.byte(c)) end)
    assert(hex==Cfg.crc32,"loaded ROM CRC32 mismatch: "..hex)
    assert(not io.open(Cfg.out.."/result.txt","r"),"run directory already used")
    assert(not io.open(Cfg.out.."/inputs.csv","r"),"run directory already started")
    file=assert(io.open(Cfg.out.."/inputs.csv","w"))
    file:write("relative_frame,emulator_frame,requested_mask,observed_mask,label\n")
    screenshot("000_initial")
    key_id=callbacks:add("keysRead",on_keys)
    frame_id=callbacks:add("frame",on_frame)
    crash_id=callbacks:add("crashed",function() finish("ERROR","emulator crash") end)
    reset_id=callbacks:add("reset",function() finish("ERROR","emulator reset") end)
    stop_id=callbacks:add("stop",function() finish("ERROR","emulator stopped") end)
    emu:setKeys(Cfg.steps[1].mask)
    log("ready; resume emulator and do not touch physical controls")
end)
if not ok then
    if file then finish("ERROR",tostring(err)) else log("REFUSED "..tostring(err)) end
end
