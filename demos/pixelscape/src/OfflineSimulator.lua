local M={}
-- One production unit per minute, consuming one supply per unit.
-- Returns a new snapshot; caller must persist atomically under world ownership.
function M.advance(state, now)
    for _,v in ipairs({state.savedAt,state.stock,state.capacity,state.supplies,now}) do
        assert(type(v)=='number' and v>=0 and v<math.huge and v%1==0)
    end
    assert(state.stock<=state.capacity)
    local elapsed=math.min(86400,math.max(0,now-state.savedAt))
    local units=math.min(math.floor(elapsed/60),state.capacity-state.stock,state.supplies)
    return {savedAt=math.max(state.savedAt,now),stock=state.stock+units,capacity=state.capacity,supplies=state.supplies-units},units
end
return M
