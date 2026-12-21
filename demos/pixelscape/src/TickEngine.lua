local M = {}
function M.new()
    local self = {tick=0, pending={}, carry=0, sequence=0}
    function self:schedule(delay, action)
        assert(type(delay)=='number' and delay>=1 and delay%1==0)
        assert(type(action)=='function')
        self.sequence=self.sequence+1
        local job={due=self.tick+delay, id=self.sequence, action=action}
        self.pending[#self.pending+1]=job
        return job.id
    end
    function self:cancel(id)
        for i,job in ipairs(self.pending) do
            if job.id==id then table.remove(self.pending,i); return true end
        end
        return false
    end
    function self:advance(ms)
        assert(type(ms)=='number' and ms>=0 and ms<math.huge and ms%1==0)
        self.carry=self.carry+ms
        local steps=math.min(10,math.floor(self.carry/600))
        local errors={}
        for _=1,steps do
            self.carry=self.carry-600
            self.tick=self.tick+1
            local due={}
            for i=#self.pending,1,-1 do
                local job=self.pending[i]
                if job.due<=self.tick then table.remove(self.pending,i); due[#due+1]=job end
            end
            table.sort(due,function(a,b) return a.id<b.id end)
            for _,job in ipairs(due) do
                local ok,err=pcall(job.action,self.tick)
                if not ok then errors[#errors+1]={id=job.id,error=tostring(err)} end
            end
        end
        return steps,errors
    end
    return self
end
return M
