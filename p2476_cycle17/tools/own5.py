from own2h import *
import own2h
base=own2h.T
s=base.replace("struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }","struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain, v: u8 }").replace("d: life };","d: life, v: u8(3) };")
i=s.index('fn end(');j=s.index('HELP')
own2h.T=s[:i]+"""fn end(l: Lease, want: u8) -> unit { let Lease { p, a, d, v } = l; assert(v == want); let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(d); deallocate(a, f); unit }
"""+s[j:]
V={'loan_write':"loan_write(l) { |r| replace(r@v, u8(9)) }",'loan_write field':"loan_write(l@v) { |r| replace(r, u8(9)) }",'replace @':"replace(l@v, u8(9))"}
for k,w in V.items():
    go(k+' plain',f"let old = {w}; end(l, u8(9));")
    go(k+' one arm any',f"let m = if ({I}) {{ let old = {w}; l }} else {{ l }}; end(m, if ({I}) {{ u8(9) }} else {{ u8(3) }});")
    go(k+' one arm wrong 3',f"let m = if ({I}) {{ let old = {w}; l }} else {{ l }}; end(m, u8(3));",good=False)
    go(k+' one arm wrong 9',f"let m = if ({I}) {{ let old = {w}; l }} else {{ l }}; end(m, u8(9));",good=False)
    go(k+' else arm wrong 3',f"let m = if ({I}) {{ l }} else {{ let old = {w}; l }}; end(m, u8(3));",good=False)
    go(k+' both arms',f"let m = if ({I}) {{ let old = {w}; l }} else {{ let old = {w}; l }}; end(m, u8(9));")
go('read number',f"let m = if ({I}) {{ let z = loan_read(l) {{ |r| read(r@v) }}; assert(z == u8(3)); l }} else {{ l }}; end(m, u8(3));")
# slot, storage: before a node is made
own2h.T=base[:base.index('struct Lease')]+base[base.index('struct Node'):base.index('fn end(')]+base[base.index('HELP'):]
t=own2h.T;a=t.index('let s = into_slot');b=t.index('unit } }')
own2h.T=t[:a]+'BODY '+t[b:]
go('storage',f"let q = if ({I}) {{ raw }} else {{ raw }}; let s = into_slot<Node>(q); let f = erase_slot<Node>(s); deallocate(allocation, f);")
go('slot',f"let s0 = into_slot<Node>(raw); let s = if ({I}) {{ s0 }} else {{ s0 }}; let f = erase_slot<Node>(s); deallocate(allocation, f);")
go('raw plain',f"deallocate(allocation, raw);")
go('raw same',f"let q = if ({I}) {{ raw }} else {{ raw }}; deallocate(allocation, q);")
t=own2h.T
own2h.T=t.replace('let OneBacking { allocation, raw } = bundle;','')
go('grant',f"let b = if ({I}) {{ bundle }} else {{ bundle }}; let OneBacking {{ allocation, raw }} = b; deallocate(allocation, raw);")
